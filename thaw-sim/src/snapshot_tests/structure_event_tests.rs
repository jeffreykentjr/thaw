use super::*;
use thaw_sim::config::StructureType;
use thaw_sim::ecs::resources::DisasterTracker;

#[test]
fn a_completed_relay_triggers_a_visible_resource_boom_and_restores() {
    let mut config = load_config("relay_boom_dev");
    config.agents.spawn_zone = 1;
    config.max_ticks = Some(10);
    config.params.build_duration_comm_relay = 3;
    let mut original = Sim::new(config.clone());
    {
        let world = original.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 1,
            quality: 1.0,
        });
    }

    let initial_deposits = {
        let world = original.world();
        let mut resources = world.query::<(&CurrentZone, &ResourceNodeType)>();
        resources
            .iter(world)
            .filter(|(zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::XenofloraSample)
            .count()
    };
    let build = Script::from([(
        1,
        vec![(
            0,
            Action::Build {
                structure_type: StructureType::CommRelay,
                position: thaw_sim::config::Position2D { x: 70.0, y: 0.0 },
            },
        )],
    )]);

    original.run(&build, 2);
    let build_is_still_running = {
        let world = original.world();
        let mut agents = world.query::<(&AgentId, &OngoingAction)>();
        agents
            .iter(world)
            .any(|(agent, ongoing)| agent.0 == 0 && matches!(ongoing.action, Action::Build { .. }))
    };
    assert!(build_is_still_running, "the relay is not complete yet");
    assert!(
        original
            .world()
            .resource::<DisasterTracker>()
            .fired
            .is_empty()
    );
    let before_completion = save_world(original.world()).unwrap();
    let mut expected = Vec::new();
    let mut completion_tick = None;
    for _ in 0..(8 - original.tick_now()) {
        let next_tick = original.tick_now() + 1;
        expected.extend(original.run(&Script::new(), next_tick));
        let tick = expected.last().unwrap().0;
        let built_in_zone = {
            let world = original.world();
            let mut structures = world.query::<(&CurrentZone, &Structure)>();
            structures.iter(world).any(|(zone, structure)| {
                zone.0.0 == 1 && structure.structure_type == StructureType::CommRelay
            })
        };
        if built_in_zone && completion_tick.is_none() {
            completion_tick = Some(tick);
        }
        let fired_at = original
            .world()
            .resource::<DisasterTracker>()
            .fired
            .get(&12)
            .copied();
        if !built_in_zone {
            assert!(fired_at.is_none(), "construction has not completed yet");
        }
    }
    let completion_tick = completion_tick.expect("the build action completes in zone 1");
    let fired_at = original
        .world()
        .resource::<DisasterTracker>()
        .fired
        .get(&12)
        .copied()
        .expect("the completed relay triggers the event");
    assert!(
        fired_at >= completion_tick,
        "the event fires no earlier than the relay completion check"
    );
    let final_observation: Observation =
        rmp_serde::from_slice(&expected.last().unwrap().2[0][12..]).unwrap();
    assert!(final_observation.visible_resources.iter().any(|resource| {
        resource.zone_id == Some(1) && resource.resource_type == "XenofloraSample"
    }));
    let boom_count = {
        let world = original.world();
        let mut resources = world.query::<(&CurrentZone, &ResourceNodeType)>();
        resources
            .iter(world)
            .filter(|(zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::XenofloraSample)
            .count()
    };
    assert_eq!(boom_count, initial_deposits + 1);

    let mut restored = Sim::new(config);
    load_world(restored.world(), &before_completion).unwrap();
    assert_eq!(restored.run(&Script::new(), 8), expected);
}
