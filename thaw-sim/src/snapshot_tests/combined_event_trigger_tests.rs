use super::*;
use thaw_sim::config::DisasterTrigger;
use thaw_sim::ecs::bundles::StructureBundle;
use thaw_sim::ecs::resources::DisasterTracker;

fn combined_event_config() -> EpisodeConfig {
    let mut config = load_config("research_build_thaw_unlock_dev");
    config.max_ticks = Some(8);
    config.agents.perception_range = 1.0;
    config.disasters[0].trigger = DisasterTrigger::AllOf {
        conditions: vec![
            DisasterTrigger::AtTick { tick: 3 },
            DisasterTrigger::WhenResearchComplete {
                node_id: "thermal_focus".into(),
            },
            DisasterTrigger::WhenStructureBuilt {
                structure: StructureType::CommRelay,
                zone_id: 3,
            },
            DisasterTrigger::AtThawLevel {
                zone: 3,
                level: 0.3,
            },
        ],
    };
    config
}

fn place_remote_relay(sim: &mut Sim) {
    sim.world().spawn(StructureBundle {
        structure_id: StructureId(999),
        position: Position(thaw_sim::config::Position2D { x: 90.0, y: 30.0 }),
        current_zone: CurrentZone(ZoneId(3)),
        structure: Structure {
            structure_type: StructureType::CommRelay,
            health: 100.0,
            max_health: 100.0,
            operational: true,
        },
    });
}

#[test]
fn combined_research_build_and_thaw_trigger_fires_at_the_scheduled_tick_and_restores() {
    let config = combined_event_config();
    let mut original = Sim::new(config.clone());
    place_remote_relay(&mut original);
    original
        .world()
        .resource_mut::<TechState>()
        .unlocked
        .insert("thermal_focus".into());
    {
        let mut zones = original.world().query::<(&ZoneId, &mut ThawState)>();
        let (_, mut thaw) = zones
            .iter_mut(original.world())
            .find(|(zone, _)| zone.0 == 3)
            .expect("basin zone");
        thaw.level = 0.3;
    }

    original.run(&Script::new(), 2);
    assert!(
        !original
            .world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&0)
    );
    let before_event = save_world(original.world()).unwrap();

    let expected = original.run(&Script::new(), 4);
    assert_eq!(expected[0].0, 3);
    assert_eq!(
        original.world().resource::<DisasterTracker>().fired.get(&0),
        Some(&3)
    );
    assert!(
        original
            .world()
            .query::<(&RouteId, &Traversable)>()
            .iter(original.world())
            .any(|(route, open)| route.0 == 4 && open.0)
    );

    let seat_zero: Observation = rmp_serde::from_slice(&expected[0].2[0][12..]).unwrap();
    assert!(
        seat_zero.events.iter().all(|event| {
            event.get("disaster_id").and_then(serde_json::Value::as_u64) != Some(0)
        })
    );

    let mut restored = Sim::new(config);
    load_world(restored.world(), &before_event).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
}

#[test]
fn a_condition_that_becomes_true_after_the_scheduled_tick_does_not_fire() {
    let config = combined_event_config();
    let mut sim = Sim::new(config);
    place_remote_relay(&mut sim);
    {
        let mut zones = sim.world().query::<(&ZoneId, &mut ThawState)>();
        let (_, mut thaw) = zones
            .iter_mut(sim.world())
            .find(|(zone, _)| zone.0 == 3)
            .expect("basin zone");
        thaw.level = 0.3;
    }

    sim.run(&Script::new(), 3);
    assert!(
        !sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&0)
    );
    sim.world()
        .resource_mut::<TechState>()
        .unlocked
        .insert("thermal_focus".into());
    sim.run(&Script::new(), 5);
    assert!(
        !sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&0)
    );
}
