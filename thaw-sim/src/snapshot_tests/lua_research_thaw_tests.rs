use super::*;

const SCRIPT: &str = include_str!("../../content/lua_research_thaw.lua");

fn zone_thaw(sim: &mut Sim, target_zone: u32) -> f32 {
    let world = sim.world();
    let mut zones = world.query::<(&ZoneId, &ThawState)>();
    zones
        .iter(world)
        .find_map(|(zone_id, thaw)| (zone_id.0 == target_zone).then_some(thaw.level))
        .expect("configured zone exists")
}

fn zone_resources_are_accessible(sim: &mut Sim, target_zone: u32) -> bool {
    let world = sim.world();
    let mut nodes = world.query::<(&CurrentZone, &Accessible)>();
    let access: Vec<_> = nodes
        .iter(world)
        .filter_map(|(zone, accessible)| (zone.0.0 == target_zone).then_some(accessible.0))
        .collect();
    !access.is_empty() && access.into_iter().all(|accessible| accessible)
}

#[test]
fn research_driven_lua_thaw_unlocks_ridge_resources_and_restores_exactly() {
    let config = load_config("tech_choice_dev");
    for (research, active_zone, inactive_zone) in [("thermal_focus", 5, 6), ("power_focus", 6, 5)] {
        let mut original = Sim::new(config.clone());
        original
            .world()
            .insert_resource(LuaModRuntime::new(SCRIPT).unwrap());

        // The script does nothing until the selected research is committed.
        original.run(&Script::new(), 3);
        assert_eq!(zone_thaw(&mut original, 5), 0.0);
        assert_eq!(zone_thaw(&mut original, 6), 0.0);

        original
            .world()
            .resource_mut::<TechState>()
            .unlocked
            .insert(research.to_string());
        assert!(
            original
                .world()
                .resource::<TechState>()
                .unlocked
                .contains(research)
        );

        original.run(&Script::new(), 6);
        let active_thaw = zone_thaw(&mut original, active_zone);
        assert!(
            (active_thaw - 0.3).abs() < 1e-6,
            "expected {research} to add 0.1 thaw per tick, got {active_thaw}"
        );
        assert_eq!(zone_thaw(&mut original, inactive_zone), 0.0);
        assert!(!zone_resources_are_accessible(&mut original, active_zone));

        let saved = save_world(original.world()).unwrap();
        let expected = original.run(&Script::new(), 8);
        assert!((zone_thaw(&mut original, active_zone) - 0.5).abs() < 1e-6);
        assert!(zone_resources_are_accessible(&mut original, active_zone));

        let mut restored = Sim::new(config.clone());
        restored
            .world()
            .insert_resource(LuaModRuntime::new(SCRIPT).unwrap());
        load_world(restored.world(), &saved).unwrap();
        assert_eq!(restored.run(&Script::new(), 8), expected);
        assert!((zone_thaw(&mut restored, active_zone) - 0.5).abs() < 1e-6);
        assert!(zone_resources_are_accessible(&mut restored, active_zone));
    }
}

#[test]
fn lua_thaw_rule_can_cool_a_zone_and_clamps_at_fully_frozen() {
    let config = load_config("tech_choice_dev");
    let mut sim = Sim::new(config);
    sim.world().insert_resource(
        LuaModRuntime::new(
            r#"function tick(tick, nodes, state, routes, researched, zones)
                return {{kind="adjust_zone_thaw", zone_id=5, thaw_delta=-0.2}}, state
            end"#,
        )
        .unwrap(),
    );
    {
        let world = sim.world();
        let mut zones = world.query::<(&ZoneId, &mut ThawState)>();
        let (_, mut thaw) = zones
            .iter_mut(world)
            .find(|(zone_id, _)| zone_id.0 == 5)
            .expect("zone 5 exists");
        thaw.level = 0.1;
    }

    sim.run(&Script::new(), 1);
    assert_eq!(zone_thaw(&mut sim, 5), 0.0);
    assert!(!zone_resources_are_accessible(&mut sim, 5));
}
