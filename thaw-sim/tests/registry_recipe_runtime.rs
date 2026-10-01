use std::process::{Child, Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

use serde_json::Value;

struct SimChild(Child);

impl Drop for SimChild {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

#[derive(serde::Deserialize)]
struct Endpoints {
    obs: String,
    act: String,
    ctrl: String,
}

fn control(ctrl: &zmq::Socket, request: Value) -> Value {
    ctrl.send(request.to_string().as_bytes(), 0)
        .expect("send control request");
    let bytes = ctrl.recv_bytes(0).expect("receive control response");
    let response: Value = serde_json::from_slice(&bytes).expect("decode control response");
    assert_eq!(response["status"], "ok", "control response: {response}");
    response
}

fn advance_one_tick(
    ctrl: &zmq::Socket,
    obs: &zmq::Socket,
    act: &zmq::Socket,
    actions_sent: &mut u64,
    action: Option<Value>,
) -> Value {
    if let Some(action) = action {
        let mut message = 0_u32.to_le_bytes().to_vec();
        message.extend(serde_json::to_vec(&action).expect("encode action"));
        act.send(message, 0).expect("send action");
        *actions_sent += 1;
    }
    control(
        ctrl,
        serde_json::json!({
            "type": "advance_ticks",
            "count": 1,
            "actions_sent": actions_sent,
        }),
    );

    loop {
        let message = obs.recv_bytes(0).expect("receive observation");
        assert!(message.len() >= 12, "observation message is truncated");
        let agent_id = u32::from_le_bytes(message[..4].try_into().unwrap());
        if agent_id == 0 {
            return serde_json::from_slice(&message[12..]).expect("decode observation");
        }
    }
}

#[test]
fn custom_recipe_is_offered_and_processes_into_its_declared_output() {
    let temp = tempfile::tempdir().unwrap();
    let registry = concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/content/registry_recipe_options.toml"
    );
    let endpoints_path = temp.path().join("endpoints.json");
    let episode_path = temp.path().join("nearby_cryo.toml");

    let mut episode: toml::Value = toml::from_str(include_str!(
        "../../episodes/processing_yield_research_dev.toml"
    ))
    .unwrap();
    let resources = episode["resources"].as_array_mut().unwrap();
    let cryo = resources
        .iter_mut()
        .find(|resource| resource["resource_type"].as_str() == Some("cryo_crystal"))
        .unwrap();
    cryo["zone_id"] = toml::Value::Integer(0);
    let xenoflora = resources
        .iter_mut()
        .find(|resource| resource["resource_type"].as_str() == Some("xenoflora_sample"))
        .unwrap();
    xenoflora["zone_id"] = toml::Value::Integer(0);
    std::fs::write(&episode_path, toml::to_string(&episode).unwrap()).unwrap();

    let child = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .args([
            "--config",
            episode_path.to_str().unwrap(),
            "--content-registry",
            registry,
            "--json-mode",
            "--manual-step",
            "--endpoints-file",
            endpoints_path.to_str().unwrap(),
            "--handshake-timeout",
            "10",
        ])
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    let mut child = SimChild(child);

    let deadline = Instant::now() + Duration::from_secs(10);
    while !endpoints_path.exists() {
        if let Some(status) = child.0.try_wait().unwrap() {
            panic!("sim exited before publishing endpoints: {status}");
        }
        assert!(Instant::now() < deadline, "sim did not publish endpoints");
        thread::sleep(Duration::from_millis(20));
    }
    let endpoints: Endpoints =
        serde_json::from_slice(&std::fs::read(&endpoints_path).unwrap()).unwrap();

    let context = zmq::Context::new();
    let act = context.socket(zmq::PUSH).unwrap();
    act.set_linger(0).unwrap();
    act.connect(&endpoints.act).unwrap();
    let obs = context.socket(zmq::SUB).unwrap();
    obs.set_linger(0).unwrap();
    obs.set_rcvtimeo(5000).unwrap();
    obs.connect(&endpoints.obs).unwrap();
    obs.set_subscribe(b"").unwrap();
    let ctrl = context.socket(zmq::REQ).unwrap();
    ctrl.set_linger(0).unwrap();
    ctrl.set_rcvtimeo(5000).unwrap();
    ctrl.connect(&endpoints.ctrl).unwrap();
    thread::sleep(Duration::from_millis(200));

    control(
        &ctrl,
        serde_json::json!({"type": "register", "agent_id": 0}),
    );
    control(
        &ctrl,
        serde_json::json!({"type": "register", "agent_id": 1}),
    );
    control(&ctrl, serde_json::json!({"type": "ready", "agent_id": 0}));
    control(&ctrl, serde_json::json!({"type": "ready", "agent_id": 1}));

    let mut actions_sent = 0;
    let initial = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
    let cryo_node = initial["available_actions"]["can_gather"]
        .as_array()
        .unwrap()
        .iter()
        .find(|target| target["resource_type"] == "CryoCrystal")
        .and_then(|target| target["node_id"].as_u64())
        .expect("nearby CryoCrystal gather offer");

    let mut observation = advance_one_tick(
        &ctrl,
        &obs,
        &act,
        &mut actions_sent,
        Some(serde_json::json!({"Gather": {"resource_node": cryo_node}})),
    );
    for _ in 0..4 {
        if observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .any(|slot| slot["item_type"] == "CryoCrystal")
        {
            break;
        }
        observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
    }
    let input_slot = observation["self_state"]["inventory"]
        .as_array()
        .unwrap()
        .iter()
        .find(|slot| slot["item_type"] == "CryoCrystal")
        .and_then(|slot| slot["slot_index"].as_u64())
        .expect("gathered CryoCrystal inventory slot");

    let choices = observation["available_actions"]["can_process"]
        .as_array()
        .unwrap()
        .iter()
        .flat_map(|station| station["recipes"].as_array().into_iter().flatten())
        .collect::<Vec<_>>();
    assert!(choices.iter().any(|choice| {
        choice["recipe_id"] == "cryo_crystal_to_heat_cell"
            && choice["output_item"] == "HeatCell"
            && (choice["yield_factor"].as_f64().unwrap() - 0.45).abs() < 0.000001
    }));
    let blend = choices
        .iter()
        .find(|choice| choice["recipe_id"] == "cryo_xenoflora_to_filter_compound")
        .expect("multi-input recipe is offered");
    assert_eq!(
        blend["additional_inputs"][0]["item_type"],
        "XenofloraSample"
    );
    assert_eq!(blend["additional_inputs"][0]["quantity_per_input"], 1);
    let cryo_quantity = observation["self_state"]["inventory"]
        .as_array()
        .unwrap()
        .iter()
        .find(|slot| slot["item_type"] == "CryoCrystal")
        .and_then(|slot| slot["quantity"].as_u64())
        .unwrap();

    // The recipe cannot start without its required raw ingredient and must
    // leave the primary input untouched on refusal.
    observation = advance_one_tick(
        &ctrl,
        &obs,
        &act,
        &mut actions_sent,
        Some(serde_json::json!({
            "Process": {
                "input_slot": input_slot,
                "station": 0,
                "building_material": false,
                "recipe_id": "cryo_xenoflora_to_filter_compound",
            }
        })),
    );
    assert_eq!(
        observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .find(|slot| slot["item_type"] == "CryoCrystal")
            .and_then(|slot| slot["quantity"].as_u64()),
        Some(cryo_quantity)
    );

    let xenoflora_node = observation["available_actions"]["can_gather"]
        .as_array()
        .unwrap()
        .iter()
        .find(|target| target["resource_type"] == "XenofloraSample")
        .and_then(|target| target["node_id"].as_u64())
        .expect("nearby XenofloraSample gather offer");
    let mut xenoflora_before = 0;
    for _ in 0..8 {
        observation = advance_one_tick(
            &ctrl,
            &obs,
            &act,
            &mut actions_sent,
            Some(serde_json::json!({"Gather": {"resource_node": xenoflora_node}})),
        );
        for _ in 0..4 {
            xenoflora_before = observation["self_state"]["inventory"]
                .as_array()
                .unwrap()
                .iter()
                .find(|slot| slot["item_type"] == "XenofloraSample")
                .and_then(|slot| slot["quantity"].as_u64())
                .unwrap_or(0);
            if xenoflora_before >= cryo_quantity * 2 {
                break;
            }
            observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
        }
        if xenoflora_before >= cryo_quantity {
            break;
        }
    }
    let required_xenoflora = cryo_quantity;
    assert!(
        xenoflora_before >= required_xenoflora,
        "gathered {xenoflora_before}, need {required_xenoflora} for {cryo_quantity} CryoCrystal"
    );

    observation = advance_one_tick(
        &ctrl,
        &obs,
        &act,
        &mut actions_sent,
        Some(serde_json::json!({
            "Process": {
                "input_slot": input_slot,
                "station": 0,
                "building_material": false,
                "recipe_id": "cryo_xenoflora_to_filter_compound",
            }
        })),
    );
    assert_eq!(
        observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .find(|slot| slot["item_type"] == "XenofloraSample")
            .and_then(|slot| slot["quantity"].as_u64()),
        Some(xenoflora_before),
        "extra ingredients are held until processing completes"
    );
    for _ in 0..4 {
        if observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .any(|slot| slot["item_type"] == "FilterCompound")
        {
            break;
        }
        observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
    }
    assert!(
        observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .any(|slot| slot["item_type"] == "FilterCompound")
    );
    let xenoflora_after = observation["self_state"]["inventory"]
        .as_array()
        .unwrap()
        .iter()
        .find(|slot| slot["item_type"] == "XenofloraSample")
        .and_then(|slot| slot["quantity"].as_u64())
        .unwrap_or(0);
    assert_eq!(
        xenoflora_after,
        xenoflora_before.saturating_sub(required_xenoflora)
    );
}

#[test]
fn custom_processed_good_completes_a_delivery_mission_without_changing_buffers() {
    let temp = tempfile::tempdir().unwrap();
    let source = std::fs::read_to_string(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/content/registry_custom_materials.toml"
    ))
    .unwrap();
    let registry = temp.path().join("materials_without_buffer_target.toml");
    std::fs::write(
        &registry,
        source.replace(
            "outpost_buffer = \"thermal\"\noutpost_buffer_amount = 10.0\n",
            "",
        ),
    )
    .unwrap();
    let episode = concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../episodes/custom_material_delivery_dev.toml"
    );
    let endpoints_path = temp.path().join("endpoints.json");
    let child = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .args([
            "--config",
            episode,
            "--content-registry",
            registry.to_str().unwrap(),
            "--json-mode",
            "--manual-step",
            "--endpoints-file",
            endpoints_path.to_str().unwrap(),
            "--handshake-timeout",
            "10",
        ])
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    let mut child = SimChild(child);

    let deadline = Instant::now() + Duration::from_secs(10);
    while !endpoints_path.exists() {
        if let Some(status) = child.0.try_wait().unwrap() {
            panic!("sim exited before publishing endpoints: {status}");
        }
        assert!(Instant::now() < deadline, "sim did not publish endpoints");
        thread::sleep(Duration::from_millis(20));
    }
    let endpoints: Endpoints =
        serde_json::from_slice(&std::fs::read(&endpoints_path).unwrap()).unwrap();

    let context = zmq::Context::new();
    let act = context.socket(zmq::PUSH).unwrap();
    act.set_linger(0).unwrap();
    act.connect(&endpoints.act).unwrap();
    let obs = context.socket(zmq::SUB).unwrap();
    obs.set_linger(0).unwrap();
    obs.set_rcvtimeo(5000).unwrap();
    obs.connect(&endpoints.obs).unwrap();
    obs.set_subscribe(b"").unwrap();
    let ctrl = context.socket(zmq::REQ).unwrap();
    ctrl.set_linger(0).unwrap();
    ctrl.set_rcvtimeo(5000).unwrap();
    ctrl.connect(&endpoints.ctrl).unwrap();
    thread::sleep(Duration::from_millis(200));

    control(
        &ctrl,
        serde_json::json!({"type": "register", "agent_id": 0}),
    );
    control(&ctrl, serde_json::json!({"type": "ready", "agent_id": 0}));

    let mut actions_sent = 0;
    let mut observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
    let initial_buffers = serde_json::json!({
        "thermal": observation["base_status"]["thermal"]["buffer"],
        "power": observation["base_status"]["power"]["buffer"],
        "biofilter": observation["base_status"]["biofilter"]["buffer"],
    });
    let obsidian_node = observation["available_actions"]["can_gather"]
        .as_array()
        .unwrap()
        .iter()
        .find(|target| target["resource_type"] == "obsidian")
        .and_then(|target| target["node_id"].as_u64())
        .expect("episode offers the Obsidian node");

    observation = advance_one_tick(
        &ctrl,
        &obs,
        &act,
        &mut actions_sent,
        Some(serde_json::json!({"Gather": {"resource_node": obsidian_node}})),
    );
    for _ in 0..4 {
        if observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .any(|slot| slot["item_type"] == "obsidian")
        {
            break;
        }
        observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
    }
    let obsidian_slot = observation["self_state"]["inventory"]
        .as_array()
        .unwrap()
        .iter()
        .find(|slot| slot["item_type"] == "obsidian")
        .and_then(|slot| slot["slot_index"].as_u64())
        .expect("gather action produces Obsidian");
    let ceramic_recipe = observation["available_actions"]["can_process"]
        .as_array()
        .unwrap()
        .iter()
        .flat_map(|target| target["recipes"].as_array().into_iter().flatten())
        .find(|recipe| recipe["recipe_id"] == "obsidian_to_ceramic")
        .expect("process action offers the registered Ceramic recipe");
    let recipe_slot = ceramic_recipe["input_slot"].as_u64().unwrap();
    assert_eq!(recipe_slot, obsidian_slot);

    observation = advance_one_tick(
        &ctrl,
        &obs,
        &act,
        &mut actions_sent,
        Some(serde_json::json!({
            "Process": {
                "input_slot": recipe_slot,
                "station": 0,
                "building_material": false,
                "recipe_id": "obsidian_to_ceramic",
            }
        })),
    );
    for _ in 0..4 {
        if observation["self_state"]["inventory"]
            .as_array()
            .unwrap()
            .iter()
            .any(|slot| slot["item_type"] == "ceramic")
        {
            break;
        }
        observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
    }
    let ceramic_slot = observation["self_state"]["inventory"]
        .as_array()
        .unwrap()
        .iter()
        .find(|slot| slot["item_type"] == "ceramic")
        .and_then(|slot| slot["slot_index"].as_u64())
        .expect("process action produces Ceramic");
    let outpost = observation["available_actions"]["can_deposit"]
        .as_array()
        .unwrap()
        .iter()
        .find(|target| target["target_id"] == 0)
        .expect("outpost delivery offer");
    assert!(
        outpost["accepts"]
            .as_array()
            .unwrap()
            .contains(&serde_json::json!("ceramic"))
    );
    assert!(
        outpost["depositable_inventory_slots"]
            .as_array()
            .unwrap()
            .contains(&serde_json::json!(ceramic_slot))
    );

    observation = advance_one_tick(
        &ctrl,
        &obs,
        &act,
        &mut actions_sent,
        Some(serde_json::json!({"Deposit": {"target": 0, "slot": ceramic_slot}})),
    );
    assert_eq!(
        serde_json::json!({
            "thermal": observation["base_status"]["thermal"]["buffer"],
            "power": observation["base_status"]["power"]["buffer"],
            "biofilter": observation["base_status"]["biofilter"]["buffer"],
        }),
        initial_buffers,
        "custom mission delivery must not feed built-in subsystem buffers"
    );
    let progress = observation["scenario_item_progress"]
        .as_array()
        .unwrap()
        .iter()
        .find(|item| item["item"] == "ceramic")
        .expect("mission reports Ceramic delivery progress");
    assert!(progress["delivered"].as_u64().unwrap() >= progress["required"].as_u64().unwrap());

    let mut last_score = serde_json::Value::Null;
    for _ in 0..5 {
        observation = advance_one_tick(&ctrl, &obs, &act, &mut actions_sent, None);
        ctrl.send(
            serde_json::json!({"type": "final_score"})
                .to_string()
                .as_bytes(),
            0,
        )
        .unwrap();
        last_score = serde_json::from_slice(&ctrl.recv_bytes(0).unwrap()).unwrap();
        if last_score["outcome"] == "win" {
            return;
        }
        assert_eq!(
            last_score["status"], "pending",
            "unexpected final score: {last_score}"
        );
    }
    panic!(
        "legal delivery did not win: tick {} final score {}",
        observation["tick"], last_score
    );
}
