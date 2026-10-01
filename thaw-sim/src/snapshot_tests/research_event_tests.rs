use super::*;
use thaw_sim::config::{DisasterEffect, DisasterSchedule, DisasterTrigger};

#[test]
fn research_choice_can_trigger_a_world_event_and_restore_exactly() {
    let mut config = load_config("tech_choice_dev");
    config.disasters = vec![DisasterSchedule {
        id: 82,
        trigger: DisasterTrigger::WhenResearchComplete {
            node_id: "thermal_focus".into(),
        },
        effect: DisasterEffect::ResourceBoom {
            zones: vec![1],
            resource_type: "geothermal_ore".into(),
            quantity: 12.0,
            quality: 0.8,
        },
        enabled: true,
    }];
    let mut sim = Sim::new(config.clone());
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        for (id, mut inventory) in agents.iter_mut(world) {
            if id.0 == 0 {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: ItemType::HeatCell,
                    quantity: 1,
                    quality: 1.0,
                });
            }
        }
    }
    let initial_ore_nodes = {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType)>();
        nodes
            .iter(world)
            .filter(|(zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
            .count()
    };

    sim.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    assert!(
        sim.world()
            .resource::<TechState>()
            .unlocked
            .contains("thermal_focus")
    );
    sim.tick(&[]);
    assert!(
        sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&82)
    );
    let ore_nodes_after_research = {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType)>();
        nodes
            .iter(world)
            .filter(|(zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
            .count()
    };
    assert_eq!(ore_nodes_after_research, initial_ore_nodes + 1);

    let saved = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 5);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 5), expected);
}

#[test]
fn research_event_opens_a_route_and_route_changes_restore_exactly() {
    let mut config = load_config("research_route_unlock_dev");
    config.disasters.push(DisasterSchedule {
        id: 1,
        trigger: DisasterTrigger::AtTick { tick: 4 },
        effect: DisasterEffect::SetRouteOpen {
            route_id: 0,
            open: false,
        },
        enabled: true,
    });
    assert!(
        config
            .resources
            .iter()
            .any(|resource| { resource.zone_id == 4 && resource.resource_type == "cryo_crystal" })
    );

    let route_is_open = |sim: &mut Sim, route_id| {
        let world = sim.world();
        let mut routes = world.query::<(&RouteId, &Traversable)>();
        routes
            .iter(world)
            .find(|(id, _)| id.0 == route_id)
            .map(|(_, traversable)| traversable.0)
            .expect("configured route exists")
    };

    let mut sim = Sim::new(config.clone());
    assert!(!route_is_open(&mut sim, 4));
    assert!(route_is_open(&mut sim, 0));
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::HeatCell,
            quantity: 1,
            quality: 1.0,
        });
    }

    sim.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    assert!(
        sim.world()
            .resource::<TechState>()
            .unlocked
            .contains("thermal_focus")
    );
    sim.tick(&[]);
    assert!(route_is_open(&mut sim, 4));
    assert!(route_is_open(&mut sim, 0));

    let snapshot = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 5);
    assert!(!route_is_open(&mut sim, 0));
    assert!(route_is_open(&mut sim, 4));

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 5), expected);
    assert!(!route_is_open(&mut restored, 0));
    assert!(route_is_open(&mut restored, 4));
}

#[test]
fn research_unlocks_a_structure_and_the_seat_sees_the_change() {
    let mut config = load_config("tech_choice_dev");
    config.params.build_range = 100.0;
    config.params.build_duration_comm_relay = 1;
    config.tech_tree.as_mut().unwrap().nodes[1]
        .effects
        .push(TechEffect::UnlockStructure {
            structure: StructureType::CommRelay,
        });

    let mut sim = Sim::new(config.clone());
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::HeatCell,
            quantity: 1,
            quality: 1.0,
        });
        inventory.slots[1] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 10,
            quality: 1.0,
        });
    }

    let observe_building = |messages: Vec<Vec<u8>>| -> Observation {
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .expect("agent 0 observation");
        rmp_serde::from_slice(&message[12..]).expect("observation decodes")
    };
    let is_relay_unlocked = |observation: &Observation| {
        observation
            .available_actions
            .can_build
            .as_ref()
            .unwrap()
            .buildable
            .iter()
            .find(|row| row.structure_type == "CommRelay")
            .unwrap()
            .unlocked
    };

    let before_research = observe_building(sim.tick(&[]));
    assert!(!is_relay_unlocked(&before_research));
    let build_position = {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &Position)>();
        let (_, position) = agents
            .iter(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        thaw_sim::config::Position2D {
            x: position.0.x + 10.0,
            y: position.0.y,
        }
    };
    let build = Action::Build {
        structure_type: StructureType::CommRelay,
        position: build_position,
    };
    sim.tick(&[(0, build.clone())]);
    let denied = {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &ActionOutcome)>();
        agents
            .iter(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0")
            .1
            .clone()
    };
    assert!(matches!(denied.result, ActionResult::FailedPrecondition));
    assert!(
        denied
            .detail
            .as_deref()
            .unwrap()
            .contains("locked by research")
    );
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &Inventory)>();
        let (_, inventory) = agents
            .iter(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        assert_eq!(inventory.slots[1].as_ref().unwrap().quantity, 10);
    }

    sim.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    let after_research = observe_building(sim.tick(&[]));
    assert!(is_relay_unlocked(&after_research));
    let snapshot = save_world(sim.world()).unwrap();
    let build_script = Script::from([(5, vec![(0, build.clone())]), (6, vec![(0, build.clone())])]);
    let expected = sim.run(&build_script, 6);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&build_script, 6), expected);
    let has_relay = {
        let world = restored.world();
        let mut structures = world.query::<&Structure>();
        structures
            .iter(world)
            .any(|structure| structure.structure_type == StructureType::CommRelay)
    };
    assert!(has_relay, "the unlocked structure can now be built");
}
