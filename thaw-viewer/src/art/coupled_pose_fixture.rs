//! Explicit CPU fixture for recorded placement, blended clips and work reach.
//! Renderer, continuous collision and art acceptance are separate consumers.
use super::*;
use bevy::ecs::system::RunSystemOnce;
use serde::Deserialize;
use serde_json::{Value, json};
use std::{collections::BTreeMap, fs, path::PathBuf, sync::Arc, time::Instant};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Input {
    mode: String,
    record: PathBuf,
    pack: PathBuf,
    override_root: PathBuf,
    reference: PathBuf,
    calibration: Option<PathBuf>,
    output: PathBuf,
    ticks: Vec<f32>,
}

fn admitted_ticks(ticks: &[f32], first: u64, last: u64) -> Result<(), &'static str> {
    if ticks.is_empty() || ticks.len() > 24 {
        return Err("one to 24 explicit phase ticks required");
    }
    if ticks
        .iter()
        .any(|t| !t.is_finite() || *t < first as f32 || *t > last as f32)
        || ticks.windows(2).any(|p| p[0] >= p[1])
    {
        return Err("phase ticks must be finite, increasing and within the actual record");
    }
    Ok(())
}

fn wire_frame_prefix(bytes: &[u8], count: usize) -> Result<Value, String> {
    use thaw_protocol::spectator::{SpectatorMessage, split_records};
    if count == 0 {
        return Err("nonempty actual wire frame prefix required".into());
    }
    let mut frames = Vec::with_capacity(count);
    for payload in split_records(bytes) {
        if let SpectatorMessage::Frame(frame) = SpectatorMessage::decode(payload)? {
            frames.push(serde_json::to_value(frame).map_err(|error| error.to_string())?);
            if frames.len() == count {
                break;
            }
        }
    }
    if frames.len() != count {
        return Err("actual recording lacks the complete required frame prefix".into());
    }
    Ok(json!(frames))
}

fn phase_ticks(replay: &Replay, requested: &[f32]) -> (Vec<f32>, Value) {
    let first = requested[0];
    let last = *requested.last().unwrap();
    let landmarks: Vec<_> = crate::fx::beats::pose_fixture_landmarks(
        replay.table::<crate::fx::beats::BeatTable>().unwrap(),
        0,
    )
    .into_iter()
    .filter(|(tick, _)| tick.is_finite() && *tick >= first && *tick <= last)
    .collect();
    let mut ticks = requested.to_vec();
    ticks.extend(landmarks.iter().map(|(tick, _)| *tick));
    ticks.sort_by(f32::total_cmp);
    ticks.dedup();
    (ticks, json!(landmarks))
}

fn skin_key(mesh: &Value) -> String {
    format!("{}:{}", mesh["owner"], mesh["name"])
}

fn owner_skins(data: &Value) -> Result<BTreeMap<String, &Value>, &'static str> {
    let mut result = BTreeMap::new();
    for mesh in data["crew"]
        .as_array()
        .ok_or("complete crew array required")?
    {
        if mesh["owner"] != 0 || mesh.get("skin").is_none() {
            continue;
        }
        if result.insert(skin_key(mesh), mesh).is_some() {
            return Err("duplicate owner0 primitive identity");
        }
    }
    if result.is_empty() {
        return Err("actual owner0 skinned primitives required");
    }
    Ok(result)
}

fn matrix_error(a: &Value, b: &Value) -> Result<f64, &'static str> {
    let a = a.as_array().ok_or("column-major matrix required")?;
    let b = b.as_array().ok_or("column-major matrix required")?;
    if a.len() != 16 || b.len() != 16 {
        return Err("complete column-major matrix required");
    }
    a.iter().zip(b).try_fold(0.0_f64, |max, (a, b)| {
        let (a, b) = (
            a.as_f64().ok_or("finite matrix required")?,
            b.as_f64().ok_or("finite matrix required")?,
        );
        if !a.is_finite() || !b.is_finite() {
            return Err("finite matrix required");
        }
        Ok(max.max((a - b).abs()))
    })
}

fn f32_vector_bits(value: &Value, width: usize) -> Result<Value, String> {
    let values = value.as_array().ok_or("actual float vector required")?;
    if values.len() != width {
        return Err("actual float vector width differs".into());
    }
    let bits: Result<Vec<u32>, String> = values
        .iter()
        .map(|number| {
            let number = number.as_f64().ok_or("actual numeric float required")?;
            let typed = number as f32;
            if !number.is_finite() || !typed.is_finite() {
                return Err("actual finite f32 required".into());
            }
            Ok(typed.to_bits())
        })
        .collect();
    Ok(json!(bits?))
}

fn f32_rows_bits(value: &Value, width: usize) -> Result<Value, String> {
    let rows = value.as_array().ok_or("actual float rows required")?;
    let bits: Result<Vec<Value>, String> =
        rows.iter().map(|row| f32_vector_bits(row, width)).collect();
    Ok(json!(bits?))
}

fn integer_vector(value: &Value) -> Result<&Value, String> {
    let values = value.as_array().ok_or("actual integer vector required")?;
    if values.iter().any(|number| number.as_u64().is_none()) {
        return Err("actual nonnegative integer indices required".into());
    }
    Ok(value)
}

fn integer_rows(value: &Value, width: usize) -> Result<&Value, String> {
    let rows = value.as_array().ok_or("actual integer rows required")?;
    for row in rows {
        if integer_vector(row)?.as_array().unwrap().len() != width {
            return Err("actual integer row width differs".into());
        }
    }
    Ok(value)
}

fn calibrate(actual: &Value, reference: &Value) -> Result<Value, String> {
    if actual["tick"].as_f64() != Some(270.0) || reference["tick"].as_f64() != Some(270.0) {
        return Err("original calibration requires actual FOLLOW work tick270".into());
    }
    let a = owner_skins(actual)?;
    let b = owner_skins(reference)?;
    if a.keys().ne(b.keys()) {
        return Err("calibration owner0 primitive inventory mismatch".into());
    }
    let mut maximum = 0.0_f64;
    let support_equal = support_inputs(actual)? == support_inputs(reference)?;
    let mut joint_count = 0;
    for (key, mesh) in a {
        let old = b[&key];
        // Both values describe loaded f32 attributes. A typed writer's decimal
        // representation and to_value's f64 storage must name identical bits.
        if f32_rows_bits(&mesh["positions"], 3)? != f32_rows_bits(&old["positions"], 3)? {
            return Err(format!("actual original topology differs: {key}/positions"));
        }
        if integer_vector(&mesh["indices"])? != integer_vector(&old["indices"])? {
            return Err(format!("actual original topology differs: {key}/indices"));
        }
        if integer_rows(&mesh["skin"]["joint_indices"], 4)?
            != integer_rows(&old["skin"]["joint_indices"], 4)?
        {
            return Err(format!(
                "actual original skin inputs differ: {key}/joint_indices"
            ));
        }
        for (field, width) in [("joint_weights", 4), ("inverse_bindposes", 16)] {
            if f32_rows_bits(&mesh["skin"][field], width)?
                != f32_rows_bits(&old["skin"][field], width)?
            {
                return Err(format!("actual original skin inputs differ: {key}/{field}"));
            }
        }
        maximum = maximum.max(matrix_error(
            &mesh["world_transform"],
            &old["world_transform"],
        )?);
        let joints = mesh["skin"]["joints"]
            .as_array()
            .ok_or("actual joint palette required")?;
        let old_joints = old["skin"]["joints"]
            .as_array()
            .ok_or("reference joint palette required")?;
        if joints.len() != old_joints.len() || joints.is_empty() {
            return Err(format!("actual palette count differs: {key}"));
        }
        for (joint, old_joint) in joints.iter().zip(old_joints) {
            if joint["name"] != old_joint["name"] || joint["name"].as_str().is_none() {
                return Err(format!("actual named palette order differs: {key}"));
            }
            maximum = maximum.max(matrix_error(
                &joint["world_transform"],
                &old_joint["world_transform"],
            )?);
            joint_count += 1;
        }
    }
    let result = json!({"tick":270,"owner":0,"actual_palette_entries_compared":joint_count,
        "maximum_world_matrix_component_error":maximum,"tolerance":0.0002,
        "complete_primary_station_and_bays_equal":support_equal,
        "passed":maximum <= 0.0002 && support_equal,
        "limits":"Actual named owner0 original palettes and primitive inputs plus complete primary/station geometry and bay targets; no forced historical matrices, renderer or contact verdict."});
    Ok(result)
}

fn support_mesh(mesh: &Value) -> Result<Value, String> {
    Ok(json!({"positions":f32_rows_bits(&mesh["positions"],3)?,
        "indices":integer_vector(&mesh["indices"])?,
        "world_transform":f32_vector_bits(&mesh["world_transform"],16)?}))
}

fn support_inputs(data: &Value) -> Result<Value, String> {
    let station: Result<Vec<String>, String> = data["station"]
        .as_array()
        .ok_or("actual complete station required")?
        .iter()
        .map(|mesh| {
            let mut typed = support_mesh(mesh)?;
            typed["name"] = mesh["name"].clone();
            serde_json::to_string(&typed).map_err(|error| error.to_string())
        })
        .collect();
    let mut station = station?;
    station.sort();
    let primary: Result<Vec<Value>, String> = data["primary"]
        .as_array()
        .ok_or("actual complete primary required")?
        .iter()
        .map(support_mesh)
        .collect();
    let bays: Result<Vec<Value>, String> = data["bays"]
        .as_array()
        .ok_or("actual complete bays required")?
        .iter()
        .map(|bay| {
            if bay["slot"].as_u64().is_none() {
                return Err("actual integer bay slot required".into());
            }
            Ok(
                json!({"slot":bay["slot"],"contact":f32_vector_bits(&bay["contact"],3)?,
                "approach":f32_vector_bits(&bay["approach"],2)?,
                "task_focus":f32_vector_bits(&bay["task_focus"],3)?}),
            )
        })
        .collect();
    Ok(json!({"primary":primary?,"station":station,"bays":bays?}))
}

fn compact(data: &Value) -> Value {
    json!({"tick":data["tick"],"station_revision":data["station_revision"],"bays":data["bays"],
        "crew":data["crew"].as_array().unwrap().iter().map(|m| json!({
            "entity":m["entity"],"owner":m["owner"],"name":m["name"],
            "mesh_handle":m["mesh_handle"],"world_transform":m["world_transform"],
            "joints":m.get("skin").map(|s| &s["joints"])})).collect::<Vec<_>>()})
}

fn static_inputs(data: &Value) -> Value {
    let mut crew: Vec<Value> = owner_skins(data).unwrap().into_values().cloned().collect();
    for mesh in &mut crew {
        mesh.as_object_mut().unwrap().remove("world_transform");
        if let Some(skin) = mesh.get_mut("skin") {
            skin.as_object_mut().unwrap().remove("joints");
        }
    }
    json!({"primary":data["primary"],"station":data["station"],"station_revision":data["station_revision"],"bays":data["bays"],"owner0_skins":crew})
}

fn snapshot(app: &mut App, tick: f32) -> Result<Value, String> {
    let mut data = app
        .world_mut()
        .run_system_once(
            move |geometry: crate::devtools::geometry_dump::InstalledGeometry| {
                geometry.snapshot(tick)
            },
        )
        .unwrap()?;
    data["sample"] = json!("explicit CPU fixture after production pose and transform propagation");
    Ok(data)
}

fn rigs_ready(world: &mut World) -> bool {
    let count = world.resource::<ReplayRes>().episode.agent_count;
    let mut rigs = world.query::<(&RigAnimation, &WorldAssetRoot)>();
    let clips = world.resource::<Assets<AnimationClip>>();
    let graphs = world.resource::<Assets<AnimationGraph>>();
    let server = world.resource::<AssetServer>();
    rigs.iter(world).count() == count
        && rigs.iter(world).all(|(rig, root)| {
            server.is_loaded_with_dependencies(root.id())
                && graphs.get(&rig.graph).is_some()
                && rig.clips.iter().all(|clip| clips.get(clip).is_some())
        })
}

fn bounded_write(path: &std::path::Path, data: &Value) {
    let bytes = serde_json::to_vec(data).unwrap();
    assert!(
        bytes.len() <= 64 * 1024 * 1024,
        "complete sample exceeds 64 MiB; refuse without truncation"
    );
    use std::io::Write;
    let mut file = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(path)
        .unwrap();
    file.write_all(&bytes).unwrap();
}

#[derive(Default)]
struct ExactPoseStability {
    previous: Option<Value>,
    unchanged_updates: usize,
}

impl ExactPoseStability {
    fn observe(&mut self, current: Value) -> bool {
        if self.previous.as_ref() == Some(&current) {
            self.unchanged_updates += 1;
        } else {
            self.unchanged_updates = 0;
        }
        self.previous = Some(current);
        self.unchanged_updates >= 4
    }
}

fn settled_snapshot(app: &mut App, tick: f32, output: &std::path::Path, label: &str) -> Value {
    let mut stability = ExactPoseStability::default();
    let mut trace = Vec::new();
    let mut last = None;
    for update in 1..=32 {
        // ManualDuration remains zero. Only production systems propagate the
        // actual requested phase; no transforms or animation times are forced.
        app.update();
        match snapshot(app, tick) {
            Ok(data) => {
                let settled = stability.observe(compact(&data));
                trace
                    .push(json!({"update":update,"unchanged_updates":stability.unchanged_updates}));
                if settled {
                    bounded_write(
                        &output.join(format!("settling-{label}.json")),
                        &json!({"tick":tick,"settled":true,"observations":trace}),
                    );
                    return data;
                }
                last = Some(data);
            }
            Err(error) => {
                stability = ExactPoseStability::default();
                trace.push(json!({"update":update,"snapshot_error":error}));
            }
        }
    }
    bounded_write(
        &output.join(format!("settling-{label}.json")),
        &json!({"tick":tick,"settled":false,"observations":trace}),
    );
    if let Some(data) = last {
        bounded_write(&output.join(format!("unsettled-{label}.json")), &data);
    }
    panic!(
        "actual phase did not settle exactly within 32 production updates; retained diagnostics"
    );
}

fn install_primary(app: &mut App) {
    assert!(
        app.world().resource::<IsoTerrain>().rime_material.is_none(),
        "secondary terrain overlap requires a separate complete fixture; refuse this primary-only lane"
    );
    let replay = app.world().resource::<ReplayRes>();
    let pb = app.world().resource::<crate::playback::Playback>();
    let fog = app.world().resource::<crate::overlay_fog::FogView>();
    let view = terrain_view(replay, pb, fog, None);
    let key = super::super::geometry::LayoutKey::new(replay);
    let map = Arc::new(replay.map.clone());
    let mut builder = super::super::terrain_prepare::BaselineBuilder::new(map.clone());
    while !builder.step() {}
    let baseline = Arc::new(builder.finish());
    let mut builder = super::super::terrain_prepare::KnownBuilder::new(
        baseline.clone(),
        map.clone(),
        &regions::regions(replay),
        view.regions,
        view.fields,
    );
    while !builder.step() {}
    let source = super::super::surface_prepare::PreparedSurface::primary_pose_fixture(
        map,
        baseline,
        builder.finish(),
    );
    let handle = app
        .world_mut()
        .resource_mut::<Assets<Mesh>>()
        .add(source.primary.mesh.clone());
    let material = app.world().resource::<IsoTerrain>().material();
    let (terrain, stamp) =
        IsoTerrain::prepared(source, key, view.key, handle.clone(), material, None);
    let mut query = app.world_mut().query::<(Entity, &PrimaryTerrain)>();
    let roots: Vec<_> = query.iter(app.world()).map(|(e, _)| e).collect();
    assert_eq!(roots.len(), 1, "one actual primary required");
    app.world_mut()
        .entity_mut(roots[0])
        .insert((Mesh3d(handle), stamp));
    app.insert_resource(terrain);
    app.world_mut().run_system_once(update_world).unwrap();
    assert!(super::super::installed_terrain::inputs(app.world().resource::<ReplayRes>()).is_some());
}

#[test]
#[ignore = "explicit original calibration then optional actual source-clock body phases; separate finite CPU admission"]
fn recorded_coupled_body_phases() {
    assert_eq!(
        std::env::var("THAW_ADMIT_COUPLED_POSE").unwrap(),
        "recorded-owner0"
    );
    let input: Input = serde_json::from_slice(
        &fs::read(std::env::var("THAW_COUPLED_POSE_INPUT").unwrap()).unwrap(),
    )
    .unwrap();
    assert!(matches!(input.mode.as_str(), "original" | "candidate"));
    assert!(!input.output.exists(), "fresh output directory required");
    fs::create_dir(&input.output).unwrap();
    let recording = fs::read(&input.record).unwrap();
    let mut replay = crate::adapter::replay_from_recording(&recording).unwrap();
    admitted_ticks(
        &input.ticks,
        replay.frames.first().unwrap().tick,
        replay.frames.last().unwrap().tick,
    )
    .unwrap();
    assert_eq!(
        replay
            .episode
            .tick_rate
            .unwrap_or(crate::fx::DEFAULT_TICK_RATE),
        60.0
    );
    let prefix = crate::adapter::replay_from_recording(include_bytes!(
        "../../tests/station_fixtures/ice_work_history.thawrec"
    ))
    .unwrap();
    assert_eq!(
        wire_frame_prefix(&recording, prefix.frames.len()).unwrap(),
        wire_frame_prefix(
            include_bytes!("../../tests/station_fixtures/ice_work_history.thawrec"),
            prefix.frames.len()
        )
        .unwrap(),
        "actual original ice history prefix required"
    );
    if input.mode == "original" {
        assert_eq!(input.ticks, vec![270.0]);
    } else {
        let calibration: Value = serde_json::from_slice(
            &fs::read(
                input
                    .calibration
                    .as_ref()
                    .expect("original calibration path required"),
            )
            .unwrap(),
        )
        .unwrap();
        assert_eq!(
            calibration["passed"], true,
            "original calibration must pass before new body phases"
        );
        assert_eq!(calibration["reference"], json!(input.reference));
        assert_eq!(calibration["record"], json!(input.record));
        assert_eq!(calibration["pack"], json!(input.pack));
    }
    let body = fs::read(input.override_root.join("mesh/thaw_scientist_surveyor.glb")).unwrap();
    let original = include_bytes!("../../assets/mesh/thaw_scientist_surveyor.glb");
    if input.mode == "original" {
        assert_eq!(body.as_slice(), original.as_slice());
    } else {
        assert_ne!(
            body.as_slice(),
            original.as_slice(),
            "optional body must differ from original"
        );
    }
    let pack =
        super::super::presentation::parse(&fs::read_to_string(&input.pack).unwrap()).unwrap();
    let appearance = pack.station_layout.as_ref().unwrap().clone();
    assert!(
        appearance.foundation
            && appearance.scale == 1.0
            && appearance.scene == "mesh/station-front-console-six.glb#Scene0"
    );
    let root = input.pack.parent().unwrap().join(&pack.root);
    let mut app = App::new();
    app.register_asset_source(
        "pack",
        bevy::asset::io::AssetSourceBuilder::platform_default(&root.to_string_lossy(), None),
    );
    super::super::presentation::install(pack);
    let installed = super::super::presentation::station_layout().unwrap();
    assert!(
        installed.scene == appearance.scene
            && installed.scale == appearance.scale
            && installed.foundation == appearance.foundation,
        "different global pack already installed"
    );
    crate::palette::set_isometric(true);
    crate::asset_source::init();
    replay.register::<crate::fx::beats::BeatTable>();
    let (ticks, landmarks) = if input.mode == "candidate" {
        phase_ticks(&replay, &input.ticks)
    } else {
        (input.ticks.clone(), json!([]))
    };
    bounded_write(
        &input.output.join("phase-plan.json"),
        &json!({"fixed_grid":input.ticks,"actual_beat_landmarks":landmarks,"complete_ticks":ticks}),
    );
    admitted_ticks(
        &ticks,
        replay.frames.first().unwrap().tick,
        replay.frames.last().unwrap().tick,
    )
    .unwrap();
    app.add_plugins((
        MinimalPlugins,
        AssetPlugin::default(),
        bevy::state::app::StatesPlugin,
        bevy::world_serialization::WorldSerializationPlugin,
        bevy::transform::TransformPlugin,
        bevy::image::ImagePlugin::default(),
        bevy::mesh::MeshPlugin,
        bevy::gltf::GltfPlugin::default(),
        bevy::camera::visibility::VisibilityPlugin,
        bevy::animation::AnimationPlugin,
    ))
    .insert_state(crate::live::ViewState::Ready)
    .init_asset::<bevy::shader::Shader>()
    .add_plugins(bevy::pbr::PbrPlugin::default())
    .init_asset::<StandardMaterial>()
    .init_asset::<AnimationClip>()
    .init_asset::<AnimationGraph>()
    .init_asset::<ThermalTerrainMaterial>()
    .init_resource::<super::super::iso_horizon::RingCache>()
    .init_resource::<super::super::beasts::FaunaHistory>()
    .init_resource::<super::super::fauna_footprint::Footprints>()
    .insert_resource(crate::focus::Focus::Scientist(0))
    .insert_resource(crate::overlay_fog::FogView::default())
    .insert_resource(crate::look::parse(crate::look::EMBEDDED, "full").unwrap())
    .insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(
        std::time::Duration::ZERO,
    ))
    .insert_resource(ReplayRes(replay))
    .insert_resource(crate::playback::Playback {
        tick: 270.0,
        playing: false,
        speed_idx: 0,
        following: false,
    });
    assert_eq!(
        crate::asset_source::register_art(&mut app, Some(&input.override_root)),
        1,
        "only surveyor override admitted"
    );
    assert!(app.get_sub_app(bevy::render::RenderApp).is_none());
    crate::fx::add_pose_fixture_systems(&mut app);
    app.add_systems(
        Update,
        (
            super::super::station_layout::update_layout,
            update_world,
            super::super::scientist_clips::build_resting_clips,
            update_rig_animations,
            mount_cargo_on_spine,
        )
            .chain(),
    );
    app.finish();
    app.cleanup();
    app.world_mut()
        .run_system_once(super::super::installed_terrain::register)
        .unwrap();
    app.world_mut()
        .run_system_once(super::super::station_layout::register)
        .unwrap();
    app.world_mut()
        .run_system_once(super::super::locomotion::register)
        .unwrap();
    app.world_mut().run_system_once(spawn_world).unwrap();
    let deadline = Instant::now() + std::time::Duration::from_secs(90);
    let mut previous = None;
    let mut stable_updates = 0;
    loop {
        app.update();
        if super::super::station_layout::inputs(app.world().resource::<ReplayRes>()).is_some()
            && rigs_ready(app.world_mut())
        {
            if let Ok(data) = snapshot(&mut app, 270.0) {
                let current = compact(&data);
                if previous.as_ref() == Some(&current) {
                    stable_updates += 1;
                } else {
                    stable_updates = 0;
                }
                previous = Some(current);
                if stable_updates >= 4 {
                    break;
                }
            } else {
                stable_updates = 0;
                previous = None;
            }
        } else {
            stable_updates = 0;
            previous = None;
        }
        assert!(
            Instant::now() < deadline,
            "complete loaded crew/station readiness refused after 90 seconds"
        );
        std::thread::sleep(std::time::Duration::from_millis(5));
    }
    install_primary(&mut app);
    let base = settled_snapshot(&mut app, 270.0, &input.output, "installed-primary");
    bounded_write(&input.output.join("actual-static-inputs.json"), &base);
    if input.mode == "original" {
        let reference: Value =
            serde_json::from_slice(&fs::read(&input.reference).unwrap()).unwrap();
        let mut result = calibrate(&base, &reference).unwrap();
        result["reference"] = json!(input.reference);
        result["record"] = json!(input.record);
        result["pack"] = json!(input.pack);
        bounded_write(&input.output.join("original-calibration.json"), &result);
        assert_eq!(
            result["passed"], true,
            "actual original palette differs; calibration retained, do not force old transforms"
        );
    }
    let fixed = static_inputs(&base);
    let mut phases = Vec::new();
    for (index, tick) in ticks.iter().copied().enumerate() {
        app.world_mut()
            .resource_mut::<crate::playback::Playback>()
            .tick = tick;
        let data = settled_snapshot(&mut app, tick, &input.output, &format!("forward-{index}"));
        if static_inputs(&data) != fixed {
            bounded_write(
                &input.output.join(format!("changed-inputs-{tick}.json")),
                &data,
            );
            panic!(
                "actual support/topology changed; retained full sample, require a new finite denominator"
            );
        }
        let mut phase = compact(&data);
        let replay = app.world().resource::<ReplayRes>();
        let state = &replay.try_frame(tick).unwrap().agents[0];
        phase["actual_action"] = json!(state.action);
        phase["actual_motion"] = json!(match observed_motion(replay, state, tick, 0) {
            AgentMotion::Walk => "walk",
            AgentMotion::Gather => "gather",
            AgentMotion::Process => "process",
            AgentMotion::Deposit => "deposit",
            AgentMotion::Build => "build",
            AgentMotion::Repair => "repair",
            AgentMotion::Repel => "repel",
            AgentMotion::Quarantine => "quarantine",
            AgentMotion::Message => "message",
            AgentMotion::Exhausted => "exhausted",
            AgentMotion::Idle => "idle",
        });
        phase["beat"]=json!(replay.table::<crate::fx::beats::BeatTable>().unwrap().active(0,tick)
            .map(|(b,u)|json!({"kind":format!("{:?}",b.kind),"progress":u,"start":b.start,"length":b.length,"event_tick":b.event_tick})));
        phase["reach"]=json!(app.world().resource::<crate::fx::bones::Reaches>().0.first().copied().flatten()
            .map(|r|json!({"target":r.target.to_array(),"weight":r.weight,"kind":format!("{:?}",r.kind)})));
        phases.push(phase);
    }
    bounded_write(
        &input.output.join("forward-phases-unverified.json"),
        &json!({"mode":input.mode,"source_ticks_per_second":60,
            "phases":phases,"reverse_seek_status":"UNVERIFIED"}),
    );
    let first = ticks[0];
    app.world_mut()
        .resource_mut::<crate::playback::Playback>()
        .tick = first;
    let reverse = compact(&settled_snapshot(&mut app, first, &input.output, "reverse"));
    bounded_write(&input.output.join("actual-reverse-seek.json"), &reverse);
    assert!(
        reverse == compact_phase(&phases[0]),
        "reverse seek actual palette/root/target control refused; retained forward UNVERIFIED and actual reverse samples"
    );
    bounded_write(
        &input.output.join("actual-phases.json"),
        &json!({"mode":input.mode,"source_ticks_per_second":60,
        "phases":phases,"reverse_seek_equal":true,"limits":"Production actor placement, clip blend, beat and bone systems with actual loaded CPU inputs. KnownBuilder primary installed through prepared terrain and production update publication. No RenderApp, full scene extraction, continuous collision, ego viewmodel or art verdict."}),
    );
}

fn compact_phase(phase: &Value) -> Value {
    let mut result = phase.clone();
    for field in ["actual_action", "actual_motion", "beat", "reach"] {
        result.as_object_mut().unwrap().remove(field);
    }
    result
}

#[test]
fn exact_pose_stability_requires_four_unchanged_updates_and_resets_on_change() {
    let original = json!({"matrix_component":1.0_f32});
    let changed = json!({"matrix_component":f32::from_bits(1.0_f32.to_bits() + 1)});
    let mut stability = ExactPoseStability::default();
    for _ in 0..4 {
        assert!(!stability.observe(original.clone()));
    }
    assert!(stability.observe(original.clone()));
    assert!(!stability.observe(changed.clone()));
    assert_eq!(stability.unchanged_updates, 0);
    for _ in 0..3 {
        assert!(!stability.observe(changed.clone()));
    }
    assert!(stability.observe(changed.clone()));
    let mut nonconverging = ExactPoseStability::default();
    for update in 0..32 {
        assert!(!nonconverging.observe(if update % 2 == 0 {
            original.clone()
        } else {
            changed.clone()
        }));
    }
}

#[test]
fn phase_bounds_refuse_clamping_and_duplicates() {
    assert!(admitted_ticks(&[180.0, 240.0, 270.0, 358.0], 2, 358).is_ok());
    for ticks in [
        vec![],
        vec![270.0, 270.0],
        vec![358.1],
        vec![f32::NAN],
        vec![270.0, 240.0],
        vec![1.0],
    ] {
        assert!(admitted_ticks(&ticks, 2, 358).is_err());
    }
    assert!(
        admitted_ticks(
            &(0..25).map(|i| 180.0 + i as f32).collect::<Vec<_>>(),
            2,
            358
        )
        .is_err()
    );
    use thaw_protocol::spectator::{SpectatorMessage, read_recording, write_record};
    let bytes = include_bytes!("../../tests/station_fixtures/ice_work_history.thawrec");
    let original = wire_frame_prefix(bytes, 269).unwrap();
    assert_eq!(original.as_array().unwrap().len(), 269);
    assert_eq!(original[0]["tick"], 2);
    assert_eq!(original[268]["tick"], 270);
    let mut messages = read_recording(bytes).unwrap();
    let encode = |messages: &[SpectatorMessage]| {
        let mut result = Vec::new();
        for message in messages {
            write_record(&mut result, &message.to_msgpack());
        }
        result
    };
    assert_eq!(
        wire_frame_prefix(&encode(&messages), 269).unwrap(),
        original
    );
    let first_frame = messages
        .iter()
        .position(|message| matches!(message, SpectatorMessage::Frame(_)))
        .unwrap();
    if let SpectatorMessage::Frame(frame) = &mut messages[first_frame] {
        frame.tick += 1;
    }
    assert_ne!(
        wire_frame_prefix(&encode(&messages), 269).unwrap(),
        original
    );
    messages.remove(first_frame);
    assert!(wire_frame_prefix(&encode(&messages), 269).is_err());
    assert!(wire_frame_prefix(bytes, 0).is_err());
}

#[test]
fn palette_matrix_comparison_catches_units_and_missing_columns() {
    let a = json!(Mat4::IDENTITY.to_cols_array());
    assert_eq!(matrix_error(&a, &a), Ok(0.0));
    assert_eq!(
        matrix_error(
            &a,
            &json!(Mat4::from_scale(Vec3::splat(100.0)).to_cols_array())
        ),
        Ok(99.0)
    );
    assert!(matrix_error(&a, &json!([1, 0, 0])).is_err());
}

#[test]
fn calibration_accepts_matching_inputs_and_refuses_pose_or_support_changes() {
    let matrix = json!(Mat4::IDENTITY.to_cols_array());
    let mesh = json!({"owner":0,"name":"body","positions":[[0,0,0],[1,0,0],[0,0,1]],
        "indices":[0,1,2],"world_transform":matrix,"skin":{"joint_indices":[[0,0,0,0]],
        "joint_weights":[[1,0,0,0]],"inverse_bindposes":[matrix],
        "joints":[{"name":"Root","world_transform":matrix}]}});
    let sample = json!({"tick":270.0,"primary":[{"positions":[[0,0,0]],"indices":[0,0,0],
        "world_transform":matrix}],"station":[],"bays":[],"crew":[mesh]});
    assert_eq!(calibrate(&sample, &sample).unwrap()["passed"], true);
    let mut changed = sample.clone();
    changed["crew"][0]["skin"]["joints"][0]["world_transform"][13] = json!(1);
    assert_eq!(calibrate(&changed, &sample).unwrap()["passed"], false);
    changed = sample.clone();
    changed["primary"][0]["positions"][0][1] = json!(1);
    assert_eq!(calibrate(&changed, &sample).unwrap()["passed"], false);
    changed = sample.clone();
    changed["crew"][0]["skin"]["joints"][0]["name"] = json!("foreign Root");
    assert!(calibrate(&changed, &sample).is_err());
    changed = sample.clone();
    changed["crew"][0]["indices"] = json!([0, 2, 1]);
    assert!(calibrate(&changed, &sample).is_err());

    let positions = [[0.2_f32, -0.7, 1.3], [0.3, 0.0, 1.0], [0.0, 0.0, 1.0]];
    let actual_positions = serde_json::to_value(positions).unwrap();
    let legacy_positions: Value =
        serde_json::from_slice(&serde_json::to_vec(&positions).unwrap()).unwrap();
    assert_ne!(actual_positions, legacy_positions);
    assert_eq!(
        f32_rows_bits(&actual_positions, 3).unwrap(),
        f32_rows_bits(&legacy_positions, 3).unwrap()
    );
    let weights = [[0.2_f32, 0.3, 0.5, 0.0]; 3];
    let binds = [Mat4::from_translation(Vec3::new(0.2, -0.7, 1.3)).to_cols_array()];
    let approach = Vec2::new(-46.0, 30.0).to_array();
    let mut actual = sample.clone();
    actual["crew"][0]["positions"] = actual_positions.clone();
    actual["crew"][0]["skin"]["joint_indices"] = json!(vec![[0_u16, 0, 0, 0]; 3]);
    actual["crew"][0]["skin"]["joint_weights"] = serde_json::to_value(weights).unwrap();
    actual["crew"][0]["skin"]["inverse_bindposes"] = serde_json::to_value(binds).unwrap();
    actual["primary"][0]["positions"] = actual_positions;
    actual["station"] = json!([{
        "name":"actual station", "positions":actual["primary"][0]["positions"],
        "indices":[0,1,2], "world_transform":matrix
    }]);
    actual["bays"] = json!([{"slot":0,"contact":positions[0],
        "approach":approach,"task_focus":positions[0]}]);
    let mut legacy = actual.clone();
    legacy["crew"][0]["positions"] = legacy_positions.clone();
    legacy["crew"][0]["skin"]["joint_weights"] =
        serde_json::from_slice(&serde_json::to_vec(&weights).unwrap()).unwrap();
    legacy["crew"][0]["skin"]["inverse_bindposes"] =
        serde_json::from_slice(&serde_json::to_vec(&binds).unwrap()).unwrap();
    legacy["primary"][0]["positions"] = legacy_positions.clone();
    legacy["station"][0]["positions"] = legacy_positions;
    legacy["bays"][0]["approach"] =
        serde_json::from_slice(&serde_json::to_vec(&approach).unwrap()).unwrap();
    for field in ["contact", "task_focus"] {
        legacy["bays"][0][field] =
            serde_json::from_slice(&serde_json::to_vec(&positions[0]).unwrap()).unwrap();
    }
    assert_eq!(calibrate(&actual, &legacy).unwrap()["passed"], true);
    let mut malformed = actual.clone();
    malformed["bays"][0]["approach"] = json!([-46.0_f32, 30.0, 0.0]);
    assert!(calibrate(&malformed, &legacy).is_err());
    let mut zero_approach = actual.clone();
    zero_approach["bays"][0]["approach"][1] = json!(0.0_f32);
    assert_eq!(
        calibrate(&zero_approach, &zero_approach).unwrap()["passed"],
        true
    );
    let mut negative_zero_approach = zero_approach.clone();
    negative_zero_approach["bays"][0]["approach"][1] = json!(-0.0_f32);
    assert_eq!(
        calibrate(&negative_zero_approach, &zero_approach).unwrap()["passed"],
        false
    );
    for path in [
        "/crew/0/positions/0/0",
        "/crew/0/skin/joint_weights/0/0",
        "/crew/0/skin/inverse_bindposes/0/12",
        "/primary/0/positions/0/0",
        "/station/0/positions/0/0",
        "/bays/0/contact/0",
        "/bays/0/approach/0",
        "/bays/0/task_focus/0",
    ] {
        let mut changed = actual.clone();
        let value = changed.pointer_mut(path).unwrap();
        let bits = (value.as_f64().unwrap() as f32).to_bits();
        *value = json!(f32::from_bits(bits + 1));
        assert!(match calibrate(&changed, &legacy) {
            Err(_) => true,
            Ok(result) => result["passed"] == false,
        });
    }
    let mut changed = actual.clone();
    changed["crew"][0]["skin"]["joint_weights"][0][3] = json!(-0.0_f32);
    assert!(calibrate(&changed, &legacy).is_err());
    changed = actual.clone();
    changed["crew"][0]["positions"][0] = json!([0.2, -0.7]);
    assert!(calibrate(&changed, &legacy).is_err());
    changed = actual.clone();
    changed["crew"][0]["positions"][0][0] = json!(f64::MAX);
    assert!(calibrate(&changed, &legacy).is_err());
    changed = actual.clone();
    changed["crew"][0]["indices"][0] = json!(0.0);
    assert!(calibrate(&changed, &legacy).is_err());
    changed = actual.clone();
    changed["crew"][0]["skin"]["joint_indices"][0] = json!([0, 0, 0]);
    assert!(calibrate(&changed, &legacy).is_err());
    changed = actual.clone();
    changed["crew"][0]["owner"] = json!(1);
    assert!(calibrate(&changed, &legacy).is_err());
}
