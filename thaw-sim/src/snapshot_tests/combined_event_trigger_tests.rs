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

#[test]
fn shipped_research_build_thaw_example_opens_its_route_from_the_start() {
    fn observation(sim: &mut Sim, actions: &[(u32, Action)]) -> Observation {
        sim.tick(actions)
            .into_iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .map(|message| rmp_serde::from_slice(&message[12..]).unwrap())
            .expect("scientist zero observation")
    }

    fn item_slot(observation: &Observation, item: &str) -> Option<usize> {
        observation
            .self_state
            .as_ref()?
            .inventory
            .iter()
            .find(|slot| slot.item_type.as_deref() == Some(item) && slot.quantity > 0)
            .map(|slot| slot.slot_index as usize)
    }

    fn move_to(
        sim: &mut Sim,
        mut current: Observation,
        zone: u32,
        target: Position2D,
    ) -> Observation {
        if current.self_state.as_ref().unwrap().location.zone_id == Some(zone) {
            return current;
        }
        let from = current
            .self_state
            .as_ref()
            .unwrap()
            .location
            .zone_id
            .unwrap();
        assert!(current.visible_routes.iter().any(|route| {
            route.traversable
                && ((route.zone_a == from && route.zone_b == zone)
                    || (route.zone_b == from && route.zone_a == zone))
        }));
        current = observation(sim, &[(0, Action::Move { target })]);
        for _ in 0..500 {
            if current.self_state.as_ref().unwrap().location.zone_id == Some(zone) {
                return current;
            }
            current = observation(sim, &[]);
        }
        panic!("scientist did not reach zone {zone}");
    }

    fn gather_from_offer(sim: &mut Sim, mut current: Observation, item: &str) -> Observation {
        let node = current
            .available_actions
            .can_gather
            .iter()
            .find(|target| target.resource_type == item)
            .expect("the episode offers the requested resource")
            .node_id;
        current = observation(
            sim,
            &[(
                0,
                Action::Gather {
                    resource_node: node,
                },
            )],
        );
        for _ in 0..100 {
            if item_slot(&current, item).is_some() {
                return current;
            }
            current = observation(sim, &[]);
        }
        panic!("gathering {item} did not finish");
    }

    fn process_from_offer(
        sim: &mut Sim,
        mut current: Observation,
        input: &str,
        output: &str,
        building_material: bool,
    ) -> Observation {
        let slot = item_slot(&current, input).expect("gathered input is in inventory");
        let station = current
            .available_actions
            .can_process
            .iter()
            .find(|station| station.processable_inventory_slots.contains(&(slot as u32)))
            .expect("a processing station offers the gathered input")
            .station_id;
        current = observation(
            sim,
            &[(
                0,
                Action::Process {
                    input_slot: slot,
                    station,
                    building_material,
                    recipe_id: None,
                },
            )],
        );
        for _ in 0..100 {
            if item_slot(&current, output).is_some() {
                return current;
            }
            current = observation(sim, &[]);
        }
        panic!("processing {input} did not produce {output}");
    }

    let config = load_config("research_build_thaw_unlock_dev");
    let horizon = config.max_ticks.expect("example has a bounded horizon");
    let base = config.outpost.position;
    let zone_position = |zone_id| {
        config
            .map
            .zones
            .iter()
            .find(|zone| zone.zone_id == zone_id)
            .expect("configured zone")
            .position
    };
    let ore_site = zone_position(1);
    let relay_site = zone_position(3);
    let mut sim = Sim::new(config);
    let mut current = observation(&mut sim, &[]);

    current = move_to(&mut sim, current, 1, ore_site);
    current = gather_from_offer(&mut sim, current, "GeothermalOre");
    current = move_to(&mut sim, current, 0, base);
    current = process_from_offer(&mut sim, current, "GeothermalOre", "HeatCell", false);
    let heat_cell = item_slot(&current, "HeatCell").unwrap();
    let deposit = current
        .available_actions
        .can_deposit
        .iter()
        .find(|target| {
            target.accepts.iter().any(|item| item == "HeatCell")
                && target
                    .depositable_inventory_slots
                    .contains(&(heat_cell as u32))
        })
        .expect("outpost offers the HeatCell deposit");
    current = observation(
        &mut sim,
        &[(
            0,
            Action::Deposit {
                target: deposit.target_id,
                slot: heat_cell,
            },
        )],
    );
    assert!(
        current
            .research_unlocked
            .as_ref()
            .unwrap()
            .iter()
            .any(|node| node == "thermal_focus")
    );

    current = move_to(&mut sim, current, 3, relay_site);
    current = gather_from_offer(&mut sim, current, "CryoCrystal");
    current = move_to(&mut sim, current, 0, base);
    current = process_from_offer(&mut sim, current, "CryoCrystal", "BuildingMaterial", true);
    current = move_to(&mut sim, current, 3, relay_site);
    assert!(
        current
            .available_actions
            .can_build
            .as_ref()
            .unwrap()
            .buildable
            .iter()
            .any(|offer| offer.structure_type == "CommRelay" && offer.can_afford)
    );
    current = observation(
        &mut sim,
        &[(
            0,
            Action::Build {
                structure_type: StructureType::CommRelay,
                position: relay_site,
            },
        )],
    );
    let mut relay_built = false;
    for _ in 0..100 {
        relay_built = current.visible_structures.iter().any(|structure| {
            structure.structure_type == "CommRelay"
                && (structure.position.x - relay_site.x).abs() < 0.01
                && (structure.position.y - relay_site.y).abs() < 0.01
        });
        if relay_built {
            break;
        }
        current = observation(&mut sim, &[]);
    }
    assert!(relay_built, "the offered build completes in the basin");

    let mut route_opened = false;
    while current.tick < horizon {
        route_opened = current
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4 && route.traversable);
        if route_opened {
            break;
        }
        current = observation(&mut sim, &[]);
    }
    assert!(
        route_opened,
        "research, relay and thaw open the CryoCrystal route"
    );
    assert!(
        sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&0)
    );
    assert!(
        current
            .visible_zones
            .iter()
            .any(|zone| zone.zone_id == 3 && zone.thaw_level >= 0.3)
    );
}
