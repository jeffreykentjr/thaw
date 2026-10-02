use super::*;

const CONTROL_RULE: &str = include_str!("../../content/lua_control_thaw.lua");

fn zone_thaw(sim: &mut Sim, target_zone: u32) -> f32 {
    let world = sim.world();
    let mut zones = world.query::<(&ZoneId, &ThawState)>();
    zones
        .iter(world)
        .find_map(|(zone_id, thaw)| (zone_id.0 == target_zone).then_some(thaw.level))
        .expect("configured zone exists")
}

#[test]
fn used_control_starts_a_lua_effect_once_and_restores_exactly() {
    let config = load_config("operate_ice_gate_dev");
    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(LuaModRuntime::new(CONTROL_RULE).unwrap());

    original.tick(&[]);
    let used = original.tick(&[(0, Action::Interact { interaction_id: 2 })]);
    assert!(zone_thaw(&mut original, 1) < 0.01);
    assert!(
        original
            .world()
            .resource::<LuaModRuntime>()
            .state
            .continuation["shelf_thawed"]
            .is_null()
    );

    let saved_after_use = save_world(original.world()).unwrap();
    let thaw_before_activation = zone_thaw(&mut original, 1);
    original.tick(&[]);
    let used_control_observation: Observation = rmp_serde::from_slice(&used[0][12..]).unwrap();
    assert_eq!(
        used_control_observation.last_action_outcome.unwrap().result,
        "success"
    );
    let thaw_after_activation = zone_thaw(&mut original, 1);
    assert!(
        ((thaw_after_activation - thaw_before_activation) - 0.25).abs() < 0.001,
        "Lua should add one bounded quarter step after the control is used: before {thaw_before_activation}, after {thaw_after_activation}"
    );
    assert!(
        original
            .world()
            .resource::<LuaModRuntime>()
            .state
            .continuation["shelf_thawed"]
            .as_bool()
            .unwrap()
    );

    let saved_after_effect = save_world(original.world()).unwrap();
    let original_until = original.tick_now() + 3;
    let expected = original.run(&Script::new(), original_until);
    let mut restored = Sim::new(config.clone());
    restored
        .world()
        .insert_resource(LuaModRuntime::new(CONTROL_RULE).unwrap());
    load_world(restored.world(), &saved_after_effect).unwrap();
    let restored_until = restored.tick_now() + 3;
    assert_eq!(restored.run(&Script::new(), restored_until), expected);

    let mut restored_before_effect = Sim::new(config);
    restored_before_effect
        .world()
        .insert_resource(LuaModRuntime::new(CONTROL_RULE).unwrap());
    load_world(restored_before_effect.world(), &saved_after_use).unwrap();
    restored_before_effect.tick(&[]);
    assert_eq!(
        save_world(restored_before_effect.world())
            .unwrap()
            .canonical_bytes(),
        saved_after_effect.canonical_bytes(),
        "restoring after control use must run its Lua consequence exactly once"
    );
}
