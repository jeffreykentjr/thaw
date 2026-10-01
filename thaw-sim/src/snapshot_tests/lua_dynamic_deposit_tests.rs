use super::*;

#[test]
fn lua_added_deposit_has_a_stable_id_and_restores_exactly() {
    let config = load_config("route_phased");
    let code = include_str!("../../content/lua_new_ore_deposit.lua");
    let mut original = Sim::new(config.clone());
    let ids_before: BTreeSet<u32> = {
        let world = original.world();
        let mut nodes = world.query::<&ResourceNodeId>();
        nodes.iter(world).map(|id| id.0).collect()
    };
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    original.run(&Script::new(), 8);

    let deposits: Vec<_> = {
        let world = original.world();
        let mut nodes = world.query::<(
            &ResourceNodeId,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
            &ResourceQuality,
        )>();
        nodes
            .iter(world)
            .filter(|(id, zone, kind, _, _)| {
                !ids_before.contains(&id.0)
                    && zone.0.0 == 2
                    && kind.0 == ResourceType::GeothermalOre
            })
            .map(|(id, _, _, quantity, quality)| {
                (
                    id.0,
                    quantity.current,
                    quantity.max,
                    quantity.regen_rate,
                    quality.0,
                )
            })
            .collect()
    };
    assert_eq!(deposits.len(), 1);
    assert_eq!(
        (deposits[0].1, deposits[0].2, deposits[0].3, deposits[0].4),
        (12.0, 12.0, 0.25, 0.7)
    );
    let deposit_id = deposits[0].0;
    assert!(!ids_before.contains(&deposit_id));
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
    let expected = original.run(&Script::new(), 4);
    let mut restored = Sim::new(config.clone());
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);

    let mut repeated = Sim::new(config);
    repeated
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    repeated.run(&Script::new(), 8);
    let repeated_id = {
        let world = repeated.world();
        let mut nodes = world.query::<(
            &ResourceNodeId,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
        )>();
        nodes
            .iter(world)
            .find(|(_, zone, kind, quantity)| {
                zone.0.0 == 2 && kind.0 == ResourceType::GeothermalOre && quantity.max == 12.0
            })
            .map(|(id, _, _, _)| id.0)
            .unwrap()
    };
    assert_eq!(repeated_id, deposit_id);
}
