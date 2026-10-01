use super::*;

const SCRIPT: &str = include_str!("../../content/lua_research_world_rules.lua");

fn deposit_resources(choice: Option<ItemType>) -> (Vec<ResourceType>, Sim, EpisodeConfig) {
    let config = load_config("tech_choice_dev");
    let mut sim = Sim::new(config.clone());
    let original_node_ids: BTreeSet<u32> = {
        let world = sim.world();
        let mut nodes = world.query::<&ResourceNodeId>();
        nodes.iter(world).map(|id| id.0).collect()
    };
    sim.world()
        .insert_resource(LuaModRuntime::new(SCRIPT).unwrap());

    if let Some(item_type) = choice {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        for (id, mut inventory) in agents.iter_mut(world) {
            if id.0 == 0 {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: item_type.clone(),
                    quantity: 1,
                    quality: 1.0,
                });
            }
        }
        sim.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    }

    sim.run(&Script::new(), 6);
    let added_resources = {
        let world = sim.world();
        let mut nodes = world.query::<(
            &ResourceNodeId,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
        )>();
        nodes
            .iter(world)
            .filter(|(id, zone, _, _)| !original_node_ids.contains(&id.0) && zone.0.0 == 2)
            .map(|(_, _, kind, quantity)| (kind.0.clone(), quantity.max))
            .map(|(kind, max)| {
                assert_eq!(max, 12.0);
                kind
            })
            .collect()
    };
    (added_resources, sim, config)
}

#[test]
fn lua_rules_can_read_a_committed_research_choice_and_restore_exactly() {
    let (none, _, _) = deposit_resources(None);
    assert!(none.is_empty());

    for (choice, expected) in [
        (ItemType::HeatCell, ResourceType::GeothermalOre),
        (ItemType::FuelRod, ResourceType::CryoCrystal),
    ] {
        let (added, mut original, config) = deposit_resources(Some(choice));
        assert_eq!(added, vec![expected]);
        assert!(
            original
                .world()
                .resource::<LuaModRuntime>()
                .state
                .continuation["deposit_added"]
                .as_bool()
                .unwrap()
        );

        let saved = save_world(original.world()).unwrap();
        let expected_continuation = original.run(&Script::new(), 5);
        let mut restored = Sim::new(config);
        restored
            .world()
            .insert_resource(LuaModRuntime::new(SCRIPT).unwrap());
        load_world(restored.world(), &saved).unwrap();
        assert_eq!(restored.run(&Script::new(), 5), expected_continuation);
    }
}
