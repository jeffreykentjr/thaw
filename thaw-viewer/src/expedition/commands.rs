//! Translate UI choices back to the offers from the selected scientist.
use thaw_protocol::*;

pub fn action(cmd: &SeatCommand, id: u32, obs: &Observation, info: &EpisodeInfo) -> Option<Action> {
    let a = &obs.available_actions;
    let args = &cmd.arguments;
    let number = |key: &str| u32::try_from(args[key].as_u64()?).ok();
    match cmd.tool.as_str() {
        "move_to" if a.can_move => {
            let zone = number("target_zone").or_else(|| {
                let here = obs.self_state.as_ref()?.current_zone;
                let edge = number("target_route")?;
                let r = info.routes.iter().find(|r| r.route_id == edge)?;
                if r.zone_a == here {
                    Some(r.zone_b)
                } else if r.zone_b == here {
                    Some(r.zone_a)
                } else {
                    None
                }
            })?;
            Some(Action::Move {
                target: info.zones.iter().find(|z| z.zone_id == zone)?.position,
            })
        }
        "gather" => {
            let resource_node = args["resource_node"].as_u64()?;
            a.can_gather
                .iter()
                .any(|r| r.node_id == resource_node)
                .then_some(Action::Gather { resource_node })
        }
        "process" => {
            let input_slot = number("input_slot")?;
            let station = args["station"].as_u64()?;
            let offer = a.can_process.iter().find(|r| {
                r.station_id == station && r.processable_inventory_slots.contains(&input_slot)
            })?;
            let building_material = match args.get("building_material") {
                Some(value) => value.as_bool()?,
                None => false,
            };
            // Never substitute a default product for a stale recipe choice.
            let mut recipes = offer.recipes.iter().filter(|r| r.input_slot == input_slot);
            let recipe_id = match args.get("recipe_id") {
                Some(value) if !building_material => {
                    let id = value.as_str()?;
                    Some(recipes.find(|r| r.recipe_id == id)?.recipe_id.clone())
                }
                None if building_material || recipes.next().is_none() => None,
                _ => return None,
            };
            if building_material
                && !obs.self_state.as_ref()?.inventory.iter().any(|s| {
                    s.slot_index == input_slot && s.item_type.as_deref() == Some("GeothermalOre")
                })
            {
                return None;
            }
            Some(Action::Process {
                input_slot: input_slot as usize,
                station,
                building_material,
                recipe_id,
            })
        }
        "deposit" => {
            let target = args["target"].as_u64()?;
            let slot = number("slot")?;
            a.can_deposit
                .iter()
                .any(|r| r.target_id == target && r.depositable_inventory_slots.contains(&slot))
                .then_some(Action::Deposit {
                    target,
                    slot: slot as usize,
                })
        }
        "build" => {
            // The seat offers construction at the scientist's feet. Reject
            // a click from before a move instead of building at a new site.
            let position = obs.self_state.as_ref()?.position;
            if args["x"].as_f64()? as f32 != position.x || args["y"].as_f64()? as f32 != position.y
            {
                return None;
            }
            let build = a.can_build.as_ref()?.buildable.iter().find(|b| {
                b.unlocked
                    && b.can_afford
                    && b.structure_type == args["structure_type"].as_str().unwrap_or_default()
            })?;
            let structure_type = match build.structure_type.as_str() {
                "CommRelay" => StructureType::CommRelay,
                "FieldStation" => StructureType::FieldStation,
                _ => return None,
            };
            Some(Action::Build {
                structure_type,
                position,
            })
        }
        "repair" => {
            let target = number("target")?;
            a.can_repair
                .iter()
                .any(|r| r.structure_id == target)
                .then_some(Action::Repair {
                    target: target.into(),
                })
        }
        "maintain" => {
            let subsystem = a
                .can_maintain
                .iter()
                .find(|s| s.eq_ignore_ascii_case(args["subsystem"].as_str().unwrap_or_default()))?
                .clone();
            Some(Action::Maintenance { subsystem })
        }
        "interact" => {
            let interaction_id = number("interaction_id")?;
            a.can_interact
                .iter()
                .any(|r| r.available && r.interaction_id == interaction_id)
                .then_some(Action::Interact { interaction_id })
        }
        "repel" => {
            let zone = number("zone")?;
            let r = a.can_repel.as_ref()?;
            (r.in_leviathan_zone && r.leviathan_zone == Some(zone))
                .then_some(Action::Repel { zone })
        }
        "quarantine" => {
            let target = number("target")?;
            a.can_quarantine
                .as_ref()?
                .targets
                .contains(&target)
                .then_some(Action::Quarantine { target })
        }
        "send_message" => {
            let target = match args["to"].as_str() {
                Some("all") => MessageTarget::Broadcast,
                Some(s) => MessageTarget::Agent(s.parse().ok()?),
                None => MessageTarget::Agent(number("to")?),
            };
            let offer = a.can_send_message.as_ref()?;
            if let MessageTarget::Agent(k) = target
                && (k == id || !offer.agents_in_comm_range.contains(&k))
            {
                return None;
            }
            let text = args["note"].as_str()?;
            if text.trim().is_empty() || args["kind"] != "note" {
                return None;
            }
            let payload = MessagePayload::Note { text: text.into() };
            if payload.is_too_long()
                || payload.bandwidth_cost() > offer.bandwidth_remaining
                || info
                    .bandwidth_budget
                    .channels
                    .as_ref()
                    .is_some_and(|kinds| !kinds.iter().any(|k| k == payload.kind()))
            {
                return None;
            }
            Some(Action::SendMessage {
                message: Message {
                    sender: id,
                    tick: obs.tick,
                    payload,
                },
                target,
            })
        }
        _ => None,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{Value, json};
    use thaw_sim::local::LocalGame;

    fn desk() -> (Observation, EpisodeInfo) {
        let game = LocalGame::new(
            include_str!("../../../episodes/play/first_supply.toml"),
            None,
        )
        .unwrap();
        (game.observations()[0].clone(), game.metadata().clone())
    }

    fn command(tool: &str, arguments: Value) -> SeatCommand {
        SeatCommand {
            turn_id: 1,
            source: "click".into(),
            tool: tool.into(),
            arguments,
        }
    }

    #[test]
    fn a_move_invalidates_a_build_click_even_if_the_relay_is_still_affordable() {
        let (mut obs, info) = desk();
        let relay = obs
            .available_actions
            .can_build
            .as_mut()
            .unwrap()
            .buildable
            .iter_mut()
            .find(|b| b.structure_type == "CommRelay")
            .unwrap();
        relay.can_afford = true;
        let p = obs.self_state.as_ref().unwrap().position;
        let c = command(
            "build",
            json!({"structure_type":"CommRelay","x":p.x,"y":p.y}),
        );
        assert!(matches!(
            action(&c, 0, &obs, &info),
            Some(Action::Build { .. })
        ));
        obs.self_state.as_mut().unwrap().position.x += 1.;
        assert!(action(&c, 0, &obs, &info).is_none());
    }

    #[test]
    fn processing_preserves_the_selected_recipe_and_requires_a_current_offer() {
        let (mut obs, info) = desk();
        obs.available_actions.can_process = vec![ProcessTarget {
            station_id: 0,
            position: Position2D::default(),
            open_slots: 1,
            processable_inventory_slots: vec![1, 2],
            recipes: vec![ProcessRecipeChoice {
                input_slot: 1,
                recipe_id: "obsidian_to_ceramic".into(),
                output_item: "Ceramic".into(),
                yield_factor: 0.6,
                additional_inputs: vec![],
            }],
        }];
        let mut c = command(
            "process",
            json!({"station":0,"input_slot":1,"recipe_id":"obsidian_to_ceramic"}),
        );
        assert!(matches!(action(&c, 0, &obs, &info),
            Some(Action::Process { recipe_id: Some(id), .. }) if id == "obsidian_to_ceramic"));
        c.arguments["input_slot"] = json!(2);
        assert!(action(&c, 0, &obs, &info).is_none());
        c.arguments["input_slot"] = json!(1);
        c.arguments["recipe_id"] = json!(123);
        assert!(action(&c, 0, &obs, &info).is_none());
        c.arguments = json!({"station":0,"input_slot":1});
        assert!(action(&c, 0, &obs, &info).is_none());
    }

    #[test]
    fn notes_must_fit_the_current_budget_and_channel() {
        let (mut obs, mut info) = desk();
        let c = command(
            "send_message",
            json!({"to":"1","kind":"note","note":"The relay needs repairs."}),
        );
        assert!(matches!(
            action(&c, 0, &obs, &info),
            Some(Action::SendMessage {
                target: MessageTarget::Agent(1),
                ..
            })
        ));
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .bandwidth_remaining = 1;
        assert!(action(&c, 0, &obs, &info).is_none());
        let small = command(
            "send_message",
            json!({"to":"all","kind":"note","note":"All clear."}),
        );
        assert!(action(&small, 0, &obs, &info).is_some());
        info.bandwidth_budget.channels = Some(vec!["Ping".into()]);
        assert!(action(&small, 0, &obs, &info).is_none());
    }
}
