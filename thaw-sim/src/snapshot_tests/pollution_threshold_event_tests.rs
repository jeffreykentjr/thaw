use super::*;
use thaw_sim::ecs::resources::DisasterTracker;

#[test]
fn pollution_threshold_event_fires_after_restore_and_keeps_zone_views_filtered() {
    let config = load_config("pollution_threshold_event_dev");
    let mut original = Sim::new(config.clone());
    let geothermal = {
        let world = original.world();
        let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
        nodes
            .iter(world)
            .find(|(_, zone, kind)| zone.0.0 == 0 && kind.0 == ResourceType::GeothermalOre)
            .map(|(id, _, _)| u64::from(id.0))
            .expect("example has geothermal ore beside the outpost")
    };
    {
        let world = original.world();
        let mut scientists = world.query::<(
            &AgentId,
            &mut Position,
            &mut CurrentZone,
            &mut AgentLocation,
        )>();
        let (_, mut position, mut zone, mut location) = scientists
            .iter_mut(world)
            .find(|(id, ..)| id.0 == 1)
            .expect("second scientist");
        position.0 = thaw_sim::config::Position2D { x: 140.0, y: 0.0 };
        zone.0 = ZoneId(2);
        *location = AgentLocation::InZone(ZoneId(2));
    }

    let first_gather = Script::from([(
        1,
        vec![(
            0,
            Action::Gather {
                resource_node: geothermal,
            },
        )],
    )]);
    original.run(&first_gather, 7);
    assert!((original.world().resource::<ExtractionPollution>().level(0) - 0.25).abs() < 1e-6);
    assert!(
        original
            .world()
            .resource::<DisasterTracker>()
            .fired
            .is_empty(),
        "pollution below the 0.5 threshold does not trigger the event"
    );
    let snapshot_below_threshold = save_world(original.world()).unwrap();

    let second_gather = Script::from([(
        8,
        vec![(
            0,
            Action::Gather {
                resource_node: geothermal,
            },
        )],
    )]);
    let expected = original.run(&second_gather, 18);
    let fired_tick = *original
        .world()
        .resource::<DisasterTracker>()
        .fired
        .get(&1)
        .expect("crossing the threshold triggers the configured event");
    assert!(fired_tick >= 8);
    assert!((original.world().resource::<ExtractionPollution>().level(0) - 0.25).abs() < 1e-6);

    let observation_at = |trace: &Trace, tick: u64, agent: u32| {
        let message = trace
            .iter()
            .find(|row| row.0 == tick)
            .unwrap()
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice::<Observation>(&message[12..]).unwrap()
    };
    let local = observation_at(&expected, fired_tick, 0);
    assert_eq!(
        local
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == 0)
            .and_then(|zone| zone.extraction_pollution),
        Some(0.25),
        "the local scientist sees the cleanup through its normal zone view"
    );
    let remote = observation_at(&expected, fired_tick, 1);
    assert!(
        remote.visible_zones.iter().all(|zone| zone.zone_id != 0),
        "the event does not disclose pollution in an unseen zone"
    );

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot_below_threshold).unwrap();
    assert_eq!(restored.run(&second_gather, 18), expected);
}
