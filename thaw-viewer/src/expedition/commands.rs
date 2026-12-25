//! Translate UI choices back to the offers from the selected scientist.
use thaw_protocol::*;

/// The far shore offers rallies without the ping used to give the count.
pub fn kinds(info: &EpisodeInfo) -> &'static [&'static str] {
    if super::ear::on(info)
        || info
            .bandwidth_budget
            .channels
            .as_ref()
            .is_some_and(|channels| channels.iter().any(|k| k == "Rally"))
    {
        &["rally", "note"]
    } else {
        &["note"]
    }
}

/// The count: every scientist called to the leviathan signals now, and the
/// player's own does with them if they stand under it.
pub fn own_signal(cmd: &SeatCommand, obs: &Observation) -> Option<Action> {
    if cmd.tool != "send_message" || cmd.arguments["kind"] != "count" {
        return None;
    }
    let offer = obs.available_actions.can_repel.as_ref()?;
    let zone = offer.leviathan_zone.filter(|_| offer.in_leviathan_zone)?;
    Some(Action::Repel { zone })
}

/// Words typed beside a call go out as a note of their own.
pub fn note_with(cmd: &SeatCommand, id: u32, tick: u64) -> Option<Action> {
    let args = &cmd.arguments;
    let text = args["note"].as_str().filter(|t| !t.trim().is_empty())?;
    if cmd.tool != "send_message" || args["kind"] == "note" {
        return None;
    }
    let target = match args["to"].as_str() {
        Some("all") => MessageTarget::Broadcast,
        Some(s) => MessageTarget::Agent(s.parse().ok()?),
        None => MessageTarget::Agent(u32::try_from(args["to"].as_u64()?).ok()?),
    };
    Some(Action::SendMessage {
        message: Message {
            sender: id,
            tick,
            payload: MessagePayload::Note { text: text.into() },
        },
        target,
    })
}

/// A receipt names the payload; the composer names the call.
pub fn kind_word(payload: &str) -> &'static str {
    match payload {
        "Rally" => "rally",
        "Ping" => "count",
        _ => "note",
    }
}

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
        "store_raw" => {
            let slot = number("slot")?;
            a.can_store_raw.contains(&slot).then_some(Action::StoreRaw {
                slot: slot as usize,
            })
        }
        "take_raw" => {
            let cache_slot = number("cache_slot")?;
            a.can_take_raw
                .contains(&cache_slot)
                .then_some(Action::TakeRaw {
                    cache_slot: cache_slot as usize,
                })
        }
        "give_raw" => {
            let target = number("target")?;
            let slot = number("slot")?;
            (target != id
                && a.can_give_raw
                    .iter()
                    .any(|r| r.agent_id == target && r.raw_inventory_slots.contains(&slot)))
            .then_some(Action::GiveRaw {
                target,
                slot: slot as usize,
            })
        }
        "publish_route" => {
            let route_id = number("route_id")?;
            a.can_publish_route
                .contains(&route_id)
                .then_some(Action::PublishRoute { route_id })
        }
        "set_team_marker" => {
            let board = a.can_set_team_marker.as_ref()?;
            let text = args["text"].as_str()?;
            (!text.trim().is_empty() && text.len() <= board.max_text_bytes as usize)
                .then(|| Action::SetTeamMarker { text: text.into() })
        }
        "claim_team_task" | "release_team_task" => {
            let owner = number("owner")?;
            let updated_tick = args["updated_tick"].as_u64()?;
            let marker = obs
                .team_markers
                .iter()
                .find(|m| m.owner == owner && m.updated_tick == updated_tick)?;
            if cmd.tool == "claim_team_task" {
                (marker.claimed_by.is_none() && args["text"].as_str()? == marker.text).then(|| {
                    Action::ClaimTeamTask {
                        owner,
                        updated_tick,
                        text: marker.text.clone(),
                    }
                })
            } else {
                (marker.claimed_by == Some(id)).then_some(Action::ReleaseTeamTask {
                    owner,
                    updated_tick,
                })
            }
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
            let kind = args["kind"].as_str()?;
            if !kinds(info).contains(&kind) && !(kind == "count" && super::ear::counted(info)) {
                return None;
            }
            let zone = || number("zone").filter(|z| info.zones.iter().any(|a| a.zone_id == *z));
            let payload = match kind {
                "note" => {
                    let text = args["note"].as_str()?;
                    if text.trim().is_empty() {
                        return None;
                    }
                    MessagePayload::Note { text: text.into() }
                }
                "rally" => MessagePayload::Rally {
                    zone_id: zone()?,
                    at_tick: args["at_tick"].as_u64().unwrap_or(obs.tick),
                },
                "count" => MessagePayload::Ping {
                    kind: PingKind::Go,
                    zone_id: zone()?,
                    position: None,
                },
                _ => return None,
            };
            let radio = &info.bandwidth_budget;
            let extra = note_with(cmd, id, obs.tick).map_or(0, |a| match a {
                Action::SendMessage { message, .. } => message.payload.bandwidth_cost(),
                _ => 0,
            });
            let cost = super::ear::send_cost(&payload, info) + extra;
            if payload.is_too_long()
                || cost > offer.bandwidth_remaining
                || radio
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
    fn cargo_and_reports_must_match_the_selected_seat() {
        use super::super::view;
        let (mut obs, info) = desk();
        let a = &mut obs.available_actions;
        a.can_take_raw = vec![3];
        a.can_store_raw = vec![1];
        a.can_give_raw = vec![RawHandoffTarget {
            agent_id: 2,
            position: Position2D { x: 1., y: 2. },
            raw_inventory_slots: vec![1],
        }];
        a.can_publish_route = vec![13];
        obs.raw_cache = Some(RawCacheWire {
            slots: vec![InventorySlotWire {
                slot_index: 3,
                item_type: Some("CryoCrystal".into()),
                quantity: 2,
                quality: 0.75,
            }],
        });
        let seat = view::Memory::default().project(
            std::slice::from_ref(&obs),
            &view::episode(&info).unwrap(),
            0,
            vec![],
        );
        let shown = seat.available_actions;
        assert_eq!(shown.can_give_raw[0].agent_id, 2);
        assert_eq!(shown.can_take_raw, [3]);
        assert_eq!(shown.can_store_raw, [1]);
        assert_eq!(shown.can_publish_route, [13]);
        assert_eq!(seat.raw_cache.unwrap().slots[0].quality, 0.75);
        for cmd in [
            command("store_raw", json!({"slot":1})),
            command("take_raw", json!({"cache_slot":3})),
            command("publish_route", json!({"route_id":13})),
            command("give_raw", json!({"target":2, "slot":1})),
        ] {
            assert!(action(&cmd, 0, &obs, &info).is_some());
            assert!(action(&cmd, 0, &desk().0, &info).is_none());
        }
        for args in [json!({"target":1,"slot":1}), json!({"target":2,"slot":3})] {
            assert!(action(&command("give_raw", args), 0, &obs, &info).is_none());
        }
    }

    #[test]
    fn only_the_visible_task_can_be_claimed_and_only_its_claimant_can_release_it() {
        let (mut obs, info) = desk();
        obs.available_actions.can_set_team_marker = Some(TeamMarkerInfo {
            ttl_ticks: 60,
            max_text_bytes: 4,
        });
        let note = |s| command("set_team_marker", json!({"text":s}));
        assert!(action(&note("ore"), 0, &obs, &info).is_some());
        for s in ["  ", "ééé"] {
            assert!(action(&note(s), 0, &obs, &info).is_none());
        }
        obs.team_markers = vec![TeamMarkerWire {
            owner: 1,
            zone_id: 100,
            text: "ore".into(),
            updated_tick: 4,
            age_ticks: 0,
            ticks_remaining: 60,
            claimed_by: None,
        }];
        let claim = command(
            "claim_team_task",
            json!({"owner":1,"updated_tick":4,"text":"ore"}),
        );
        let release = command("release_team_task", json!({"owner":1,"updated_tick":4}));
        assert!(action(&claim, 0, &obs, &info).is_some());
        obs.team_markers[0].claimed_by = Some(0);
        assert!(action(&claim, 1, &obs, &info).is_none());
        assert!(action(&release, 1, &obs, &info).is_none());
        assert!(action(&release, 0, &obs, &info).is_some());
        obs.team_markers[0].claimed_by = None;
        obs.team_markers[0].updated_tick = 8;
        assert!(action(&claim, 0, &obs, &info).is_none());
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
