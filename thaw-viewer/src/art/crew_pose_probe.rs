//! Explicit CPU pose diagnosis with actual GLB, skin, animation and support
//! installation. Output is a provisional geometry sample, not an art gate.
use bevy::mesh::{
    VertexAttributeValues,
    skinning::{SkinnedMesh, SkinnedMeshInverseBindposes},
};
use bevy::{animation::graph::AnimationGraphHandle, ecs::system::RunSystemOnce, prelude::*};
use serde_json::{Value, json};
use std::{collections::BTreeMap, fs, path::Path};

#[cfg(not(target_arch = "wasm32"))]
#[test]
#[ignore = "explicit record and fresh geometry output; CPU installed buffer budget, not a rendered pose verdict"]
fn optional_station_geometry_budget() {
    // Without its inputs the probe stops here, before it changes a setting
    // that every other test in the process reads.
    let record = std::env::var("THAW_GEOMETRY_RECORD").unwrap();
    let output = std::env::var("THAW_GEOMETRY_OUTPUT").unwrap();
    crate::palette::set_isometric(true);
    let replay = crate::adapter::replay_from_recording(&fs::read(&record).unwrap()).unwrap();
    let mut app = super::station_layout::tests::rear_candidate_app_with_replay(
        crate::replay::ReplayRes(replay),
    );
    let layout = super::station_layout::tests::wait(&mut app);
    let replay = app.world().resource::<crate::replay::ReplayRes>();
    let known = super::regions::regions(replay);
    let mut baseline =
        super::terrain_prepare::BaselineBuilder::new(std::sync::Arc::new(replay.map.clone()));
    while !baseline.step() {}
    let pb = crate::playback::Playback {
        tick: 270.,
        playing: false,
        speed_idx: 0,
        following: false,
    };
    let view =
        super::iso_world::terrain_view(replay, &pb, &crate::overlay_fog::FogView::default(), None);
    let mut builder = super::terrain_prepare::KnownBuilder::new(
        std::sync::Arc::new(baseline.finish()),
        std::sync::Arc::new(replay.map.clone()),
        &super::regions::regions(replay),
        known,
        view.fields,
    );
    while !builder.step() {}
    let prepared = builder.finish();
    let stamp = super::iso_world::PrimaryTerrain {
        map: std::sync::Arc::new(replay.map.clone()),
        key: super::geometry::LayoutKey::new(replay),
        applied: std::sync::Arc::from(prepared.inputs.known.clone()),
        foundation: None,
    };
    let handle = app
        .world_mut()
        .resource_mut::<Assets<Mesh>>()
        .add(prepared.build.mesh);
    app.world_mut().spawn((
        Mesh3d(handle),
        stamp,
        Transform::IDENTITY,
        Visibility::Inherited,
    ));
    let server = app.world().resource::<AssetServer>().clone();
    for (owner, bay) in layout.bays.iter().enumerate() {
        let at = bay.approach;
        let root = app
            .world_mut()
            .spawn((
                super::iso_world::IsoAgent::for_test(owner),
                Transform::from_xyz(at.x, 0., at.y)
                    .with_scale(Vec3::splat(super::iso_world::SCIENTIST_ROOT_SCALE)),
                Visibility::Inherited,
            ))
            .id();
        let scene = match owner % 3 {
            0 => "mesh/thaw_scientist_surveyor.glb#Scene0",
            1 => "mesh/thaw_scientist_engineer.glb#Scene0",
            _ => "mesh/thaw_scientist_biologist.glb#Scene0",
        };
        app.world_mut().spawn((
            ChildOf(root),
            WorldAssetRoot(server.load(scene)),
            Transform::from_scale(Vec3::splat(super::iso_world::SCIENTIST_SHELL_SCALE)),
            Visibility::Inherited,
        ));
    }
    let output = std::path::PathBuf::from(output);
    assert!(
        !output.exists(),
        "Geometry diagnostic requires a fresh output"
    );
    let mut last = String::new();
    for _ in 0..1000 {
        app.update();
        let path = output.clone();
        let result = app
            .world_mut()
            .run_system_once(
                move |geometry: crate::devtools::geometry_dump::InstalledGeometry| {
                    geometry.write(&path, 270.)
                },
            )
            .unwrap();
        match result {
            Ok(()) => {
                let data: Value = serde_json::from_slice(&fs::read(&output).unwrap()).unwrap();
                assert_eq!(data["primary"].as_array().unwrap().len(), 1);
                for owner in 0..4 {
                    assert!(
                        data["crew"]
                            .as_array()
                            .unwrap()
                            .iter()
                            .any(|mesh| mesh["owner"] == owner && mesh.get("skin").is_some())
                    );
                }
                println!(
                    "THAW_GEOMETRY_BUDGET {}",
                    json!({"record": record,
                    "bytes": fs::metadata(&output).unwrap().len(), "output": output,
                    "primary_meshes":1, "station_meshes":data["station"].as_array().unwrap().len(),
                    "crew_meshes":data["crew"].as_array().unwrap().len(),
                    "limits":"Actual CPU primary constructor and four loaded static rest-pose crew; full unrestricted recorded map. Serialization budget only, not actual rendered installation, animation or sole contact."})
                );
                return;
            }
            Err(error) => {
                assert!(!error.starts_with("Support geometry requires"), "{error}");
                assert!(
                    !output.exists(),
                    "Output failure after creation must remain preserved: {error}"
                );
                last = error;
            }
        }
        std::thread::sleep(std::time::Duration::from_millis(5));
    }
    panic!("Actual loaded geometry budget probe did not complete: {last}");
}

#[test]
#[ignore = "external authored stance fixture requires explicit original own prefix, loaded GLB and unique output"]
fn current_loaded_authored_stance() {
    let input = std::env::var("THAW_CREW_REFERENCE").unwrap();
    let reference: Value = serde_json::from_slice(&fs::read(input).unwrap()).unwrap();
    let output = std::env::var("THAW_CREW_OUTPUT").unwrap();
    let record = std::env::var("THAW_CREW_RECORD").unwrap();
    let phases: Vec<f64> = std::env::var("THAW_CREW_PHASES")
        .unwrap()
        .split(',')
        .map(|s| s.parse().unwrap())
        .collect();
    assert!(
        !phases.is_empty() && phases.len() <= 4,
        "at most four explicit phases"
    );
    let seq = reference["sequence"].as_u64().unwrap();
    let mut hello = None;
    let mut replay = crate::replay::ReplayRes::default();
    let mut seat_world = crate::seat::model::SeatWorld::default();
    let mut frames = crate::seat::model::SeatFrames::default();
    for m in crate::seat::link::parse_capture(&fs::read_to_string(record).unwrap())
        .unwrap()
        .into_iter()
        .filter(|m| m.seq() <= seq)
    {
        match m {
            thaw_protocol::seat::SeatServerMessage::Hello(h) => {
                if hello.is_none() {
                    let (r, w) = crate::seat::model::replay_from_hello(&h);
                    replay = crate::replay::ReplayRes(r);
                    replay.register::<crate::fx::beats::BeatTable>();
                    seat_world = w;
                }
                hello = Some(h);
            }
            thaw_protocol::seat::SeatServerMessage::View(v) => {
                crate::seat::model::grow_nodes(&mut replay, &v.obs);
                let (f, s) = crate::seat::model::frames_from_view(
                    &replay,
                    &mut seat_world,
                    hello.as_ref().unwrap(),
                    v.tick,
                    &v.obs,
                );
                replay.push_frame(f);
                frames.push(s);
            }
            _ => {}
        }
    }
    let seat = hello.unwrap().seat as usize;
    let tick = replay.frames.last().unwrap().tick;
    assert_eq!(tick as f64, reference["tick"].as_f64().unwrap());
    let own = &replay.frames.last().unwrap().agents[seat];
    assert!(own.own_action_observed && own.own_work_pending && own.action.starts_with("gather"));
    assert!(
        own.own_gather_support
            .as_ref()
            .is_some_and(|s| s.permits(Some(130)))
    );
    let fog = frames.fog_view(tick as f32, seat);
    let modern_root = crate::agents::visual_position(
        &replay,
        &fog,
        seat,
        tick as f32,
        replay.agent_position(seat, tick as f32).unwrap(),
    );

    assert_eq!(
        modern_root.to_array(),
        [
            reference["root"][0].as_f64().unwrap() as f32,
            reference["root"][2].as_f64().unwrap() as f32
        ],
        "original public actor root must remain reachable in current source"
    );
    let asset_root = std::env::var("THAW_CREW_ASSET_ROOT").unwrap();
    let file = Path::new(reference["actual_loaded_source_path"].as_str().unwrap())
        .file_name()
        .unwrap()
        .to_str()
        .unwrap();
    let bytes = fs::read(Path::new(&asset_root).join(file)).unwrap();
    assert!(
        bytes == fs::read(reference["actual_loaded_source_path"].as_str().unwrap()).unwrap(),
        "staged source bytes must match original reference"
    );
    assert!(
        fs::read(Path::new(&asset_root).join("thaw_station.glb")).unwrap()
            == include_bytes!("../../assets/mesh/thaw_station.glb"),
        "station must be the current compiled bundled asset"
    );
    assert!(
        fs::read(Path::new(&asset_root).join("thaw_scientist_clips.glb")).unwrap()
            == include_bytes!("../../assets/mesh/thaw_scientist_clips.glb"),
        "library must be the current compiled bundled asset"
    );
    let known = super::presentation::known_resource_regions(&replay, &fog);
    let mut app = App::new();
    app.add_plugins((
        MinimalPlugins,
        AssetPlugin {
            file_path: asset_root.clone(),
            ..default()
        },
        bevy::world_serialization::WorldSerializationPlugin,
        bevy::transform::TransformPlugin,
        bevy::image::ImagePlugin::default(),
        bevy::mesh::MeshPlugin,
        bevy::gltf::GltfPlugin::default(),
        bevy::camera::visibility::VisibilityPlugin,
        bevy::animation::AnimationPlugin,
    ))
    .init_asset::<StandardMaterial>()
    .init_asset::<AnimationClip>()
    .init_asset::<bevy::shader::Shader>()
    .add_plugins(bevy::pbr::PbrPlugin::default());
    assert!(app.get_sub_app(bevy::render::RenderApp).is_none());
    app.finish();
    app.cleanup();
    let server = app.world().resource::<AssetServer>().clone();
    let library_gltf: Handle<bevy::gltf::Gltf> = server.load("thaw_scientist_clips.glb");
    let station_gltf: Handle<bevy::gltf::Gltf> = server.load("thaw_station.glb");
    let camps: Vec<_> = known
        .iter()
        .filter(|r| r.biome == super::regions::Biome::Camp)
        .collect();
    assert!(!camps.is_empty(), "public prefix must retain original camp");
    for camp in camps {
        app.world_mut().spawn((
            StationProbeRoot,
            WorldAssetRoot(server.load("thaw_station.glb#Scene0")),
            Transform::from_xyz(
                camp.center.x,
                super::iso_world::height_at(camp.center) + 0.5,
                camp.center.y,
            ),
            Visibility::Inherited,
        ));
    }
    let mut baseline =
        super::terrain_prepare::BaselineBuilder::new(std::sync::Arc::new(replay.map.clone()));
    while !baseline.step() {}
    let pb = crate::playback::Playback {
        tick: tick as f32,
        playing: false,
        speed_idx: 0,
        following: false,
    };
    let view = super::iso_world::terrain_view(&replay, &pb, &fog, Some(&frames));
    let mut builder = super::terrain_prepare::KnownBuilder::new(
        std::sync::Arc::new(baseline.finish()),
        std::sync::Arc::new(replay.map.clone()),
        &super::regions::regions(&replay),
        known.clone(),
        view.fields,
    );
    while !builder.step() {}
    let prepared = builder.finish();
    let key = super::geometry::LayoutKey::new(&replay);
    let stamp = super::iso_world::PrimaryTerrain {
        map: std::sync::Arc::new(replay.map.clone()),
        key: key.clone(),
        applied: std::sync::Arc::from(prepared.inputs.known.clone()),
        foundation: None,
    };
    let primary = app
        .world_mut()
        .resource_mut::<Assets<Mesh>>()
        .add(prepared.build.mesh);
    let primary_entity = app
        .world_mut()
        .spawn((
            Mesh3d(primary.clone()),
            stamp,
            Transform::IDENTITY,
            Visibility::Inherited,
        ))
        .id();
    app.world_mut().insert_resource(replay);
    app.world_mut()
        .run_system_once(super::installed_terrain::register)
        .unwrap();
    let world = app.world();
    super::installed_terrain::publish(
        world.resource::<crate::replay::ReplayRes>(),
        &primary,
        Some((
            world.get::<Mesh3d>(primary_entity).unwrap(),
            world
                .get::<super::iso_world::PrimaryTerrain>(primary_entity)
                .unwrap(),
        )),
        world.resource::<Assets<Mesh>>(),
        key,
        &known,
    );
    assert!(
        super::installed_terrain::inputs(world.resource::<crate::replay::ReplayRes>()).is_some()
    );
    let gltf: Handle<bevy::gltf::Gltf> = server.load(file.to_owned());
    let scene = server.load(format!("{file}#Scene0"));
    let clip: Handle<AnimationClip> = server.load("thaw_scientist_clips.glb#Animation2");
    let p = &reference["root"];
    // Reproduce the exact original physical scene context. Modern public-root
    // conversion is reported separately; this is not a current runtime carry.
    let root = app
        .world_mut()
        .spawn((
            Transform::from_xyz(
                p[0].as_f64().unwrap() as f32,
                p[1].as_f64().unwrap() as f32,
                p[2].as_f64().unwrap() as f32,
            ),
            Visibility::Inherited,
        ))
        .id();
    let original_bones = reference["actual_animation_raw_bone_world"]
        .as_object()
        .unwrap();
    let root_matrix = Mat4::from_cols_array(
        &original_bones["CharacterArmature"]
            .as_array()
            .unwrap()
            .iter()
            .map(|x| x.as_f64().unwrap() as f32)
            .collect::<Vec<_>>()
            .try_into()
            .unwrap(),
    );
    let source_bytes = bytes;
    let json_len = u32::from_le_bytes(source_bytes[12..16].try_into().unwrap()) as usize;
    let doc: Value = serde_json::from_slice(&source_bytes[20..20 + json_len]).unwrap();
    let armature = doc["nodes"]
        .as_array()
        .unwrap()
        .iter()
        .find(|n| n["name"] == "CharacterArmature")
        .unwrap();
    let t = armature["translation"]
        .as_array()
        .map(|a| {
            Vec3::new(
                a[0].as_f64().unwrap() as f32,
                a[1].as_f64().unwrap() as f32,
                a[2].as_f64().unwrap() as f32,
            )
        })
        .unwrap_or(Vec3::ZERO);
    let r = armature["rotation"]
        .as_array()
        .map(|a| {
            Quat::from_xyzw(
                a[0].as_f64().unwrap() as f32,
                a[1].as_f64().unwrap() as f32,
                a[2].as_f64().unwrap() as f32,
                a[3].as_f64().unwrap() as f32,
            )
        })
        .unwrap_or(Quat::IDENTITY);
    let s = armature["scale"]
        .as_array()
        .map(|a| {
            Vec3::new(
                a[0].as_f64().unwrap() as f32,
                a[1].as_f64().unwrap() as f32,
                a[2].as_f64().unwrap() as f32,
            )
        })
        .unwrap_or(Vec3::ONE);
    let scene_parent = root_matrix * Mat4::from_scale_rotation_translation(s, r, t).inverse();
    *app.world_mut().get_mut::<Transform>(root).unwrap() = Transform::from_matrix(scene_parent);
    app.world_mut().spawn((
        WorldAssetRoot(scene.clone()),
        Transform::default(),
        Visibility::Inherited,
        ChildOf(root),
    ));
    let mut ready = false;
    let mut previous_players = Vec::new();
    let mut stable_updates = 0;
    for _ in 0..500 {
        app.update();
        if server.is_loaded_with_dependencies(gltf.id())
            && server.is_loaded_with_dependencies(library_gltf.id())
            && server.is_loaded_with_dependencies(station_gltf.id())
            && server.is_loaded_with_dependencies(clip.id())
            && loaded_world_roots_ready(app.world_mut())
            && app
                .world()
                .resource::<Assets<bevy::gltf::Gltf>>()
                .get(&gltf)
                .is_some()
            && app
                .world()
                .resource::<Assets<AnimationClip>>()
                .get(&clip)
                .is_some()
            && app
                .world()
                .resource::<Assets<bevy::gltf::Gltf>>()
                .get(&library_gltf)
                .is_some()
            && app
                .world_mut()
                .query::<&SkinnedMesh>()
                .iter(app.world())
                .next()
                .is_some()
        {
            if app
                .world()
                .resource::<Assets<bevy::gltf::Gltf>>()
                .get(&station_gltf)
                .is_none()
                || station_triangles(app.world_mut()).is_empty()
            {
                continue;
            }
            let players: Vec<_> = app
                .world_mut()
                .query_filtered::<Entity, With<AnimationPlayer>>()
                .iter(app.world())
                .collect();
            if players.len() == 1 && players == previous_players {
                stable_updates += 1;
            } else {
                stable_updates = 0;
            }
            previous_players = players;
            // Multiple GLTF label loads can replace a spawned world. Require
            // completed dependencies and a stable actual player before posing.
            if stable_updates >= 4 {
                ready = true;
                break;
            }
        } else {
            stable_updates = 0;
            previous_players.clear();
        }
        std::thread::sleep(std::time::Duration::from_millis(5));
    }
    assert!(ready, "actual authored GLB/skin/clip load must complete");
    let loaded = app
        .world()
        .resource::<Assets<bevy::gltf::Gltf>>()
        .get(&gltf)
        .unwrap();
    // WorldAssetRoot uses the serialized world asset, while Gltf's scene
    // list uses scenes. Their labels share Scene0 but have different types.
    assert_eq!(loaded.animations.len(), 5);
    let library = app
        .world()
        .resource::<Assets<bevy::gltf::Gltf>>()
        .get(&library_gltf)
        .unwrap();
    assert_eq!(library.animations[2], clip);
    assert_eq!(library.named_animations.get("Kneel_Down"), Some(&clip));
    assert!(
        loaded.animations.iter().all(|h| app
            .world()
            .resource::<Assets<AnimationClip>>()
            .get(h)
            .is_some()),
        "all five actual suit clips must be installed"
    );
    let mut graph = AnimationGraph::new();
    let node = graph.add_clip(clip.clone(), 1., graph.root);
    let graph = app
        .world_mut()
        .resource_mut::<Assets<AnimationGraph>>()
        .add(graph);
    let players: Vec<_> = app
        .world_mut()
        .query::<(Entity, &AnimationPlayer)>()
        .iter(app.world())
        .map(|(e, _)| e)
        .collect();
    assert_eq!(players.len(), 1);
    let player = players[0];
    app.world_mut()
        .entity_mut(player)
        .insert(AnimationGraphHandle(graph));
    let duration = app
        .world()
        .resource::<Assets<AnimationClip>>()
        .get(&clip)
        .unwrap()
        .duration();
    loaded_duration_control(&mut app, player, node, duration, original_bones);
    let mut snapshots = Vec::new();
    for phase in phases.iter().copied() {
        let seek = authored_seek(phase, duration)
            .expect("requested phase must round to an f32 seek before the loaded clip duration");
        app.world_mut()
            .get_mut::<AnimationPlayer>(player)
            .unwrap()
            .play(node)
            .set_speed(0.)
            .set_seek_time(seek);
        app.update();
        app.update();
        let effective = app
            .world()
            .get::<AnimationPlayer>(player)
            .unwrap()
            .animation(node)
            .unwrap()
            .seek_time();
        assert_eq!(effective, seek, "actual admitted clip seek must not wrap");
        let mut value = snapshot(app.world_mut(), original_bones, &doc);
        value["requested_phase_seconds"] = json!(phase);
        value["actual_seek_f32"] = json!(effective);
        snapshots.push(value);
    }
    app.world_mut()
        .get_mut::<AnimationPlayer>(player)
        .unwrap()
        .play(node)
        .set_speed(0.)
        .set_seek_time(phases[0] as f32);
    app.update();
    app.update();
    let repeat = snapshot(app.world_mut(), original_bones, &doc);
    assert_eq!(
        repeat["actual_animation_raw_bone_world"], snapshots[0]["actual_animation_raw_bone_world"],
        "reverse seek bone control"
    );
    assert_eq!(
        repeat["meshes"], snapshots[0]["meshes"],
        "reverse seek loaded mesh control"
    );
    let terrain_triangles = mesh_triangles(
        app.world()
            .resource::<Assets<Mesh>>()
            .get(&primary)
            .unwrap(),
        Mat4::IDENTITY,
    );
    let station_triangles = station_triangles(app.world_mut());
    assert!(!terrain_triangles.is_empty() && !station_triangles.is_empty());
    let data = json!({"actual_consumed_asset_root":asset_root,"actual_consumed_scene_label":format!("{file}#Scene0"),"actual_consumed_animation_label":"thaw_scientist_clips.glb#Animation2","support":{"current_primary_installed_and_published":true,"primary_transform":Mat4::IDENTITY.to_cols_array(),"terrain_triangles":terrain_triangles,"station_triangles":station_triangles,"station_source":"thaw_station.glb","limits":"Current public-prefix primary constructor installed as actual Mesh3d and published through InstalledTerrain consumer; actual bundled station GLB static primitives transformed at production public Camp roots. CPU only; no actual renderer install."},"sequence":seq,"tick":tick,"original_public_own_prefix":true,"modern_public_root_xz":modern_root.to_array(),"original_physical_root":reference["root"],"actual_loaded_source_path":reference["actual_loaded_source_path"],"authored_clip":"Kneel_Down","clip_duration":duration,"five_suit_clips_loaded":true,"reverse_seek_first_phase_equal":true,"snapshots":snapshots,"limits":"Actual current dependency Bevy AssetServer/Gltf/Mesh/skin/AnimationPlayer CPU installation; no RenderApp. Explicit authored phases under unchanged original physical root and public own prefix. Reach/support/whole-tool/temporal/renderers/art gates remain open. No root, rig, finger or camera correction."});
    let mut f = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(output)
        .unwrap();
    serde_json::to_writer(&mut f, &data).unwrap();
}

fn authored_seek(phase: f64, duration: f32) -> Option<f32> {
    let seek = phase as f32;
    (phase.is_finite() && phase >= 0. && duration.is_finite() && seek < duration).then_some(seek)
}

fn loaded_world_roots_ready(world: &mut World) -> bool {
    use bevy::world_serialization::{WorldInstance, WorldInstanceSpawner};
    let roots: Vec<_> = world
        .query::<(Entity, &WorldAssetRoot)>()
        .iter(world)
        .map(|(e, root)| (e, root.id()))
        .collect();
    let server = world.resource::<AssetServer>();
    let spawner = world.resource::<WorldInstanceSpawner>();
    !roots.is_empty()
        && roots.iter().all(|(e, id)| {
            server.is_loaded_with_dependencies(*id)
                && world
                    .get::<WorldInstance>(*e)
                    .is_some_and(|instance| spawner.instance_is_ready(**instance))
        })
}

fn loaded_duration_control(
    app: &mut App,
    player: Entity,
    node: bevy::animation::graph::AnimationNodeIndex,
    duration: f32,
    original_bones: &serde_json::Map<String, Value>,
) {
    let rest: Vec<_> = app
        .world_mut()
        .query::<(Entity, &Transform)>()
        .iter(app.world())
        .map(|(e, t)| (e, *t))
        .collect();
    let last = duration.next_down();
    let rounded_terminal = f64::from(duration).next_down();
    assert!(last > 0. && authored_seek(f64::from(last), duration) == Some(last));
    assert!(rounded_terminal < f64::from(duration));
    assert_eq!(rounded_terminal as f32, duration);
    assert_eq!(authored_seek(rounded_terminal, duration), None);
    assert_eq!(authored_seek(f64::from(duration), duration), None);
    let mut controls = Vec::new();
    for seek in [0., last, duration, rounded_terminal as f32] {
        app.world_mut()
            .get_mut::<AnimationPlayer>(player)
            .unwrap()
            .stop_all();
        for &(e, t) in &rest {
            *app.world_mut().get_mut::<Transform>(e).unwrap() = t;
        }
        app.world_mut()
            .get_mut::<AnimationPlayer>(player)
            .unwrap()
            .play(node)
            .set_speed(0.)
            .set_seek_time(seek);
        app.update();
        app.update();
        let effective = app
            .world()
            .get::<AnimationPlayer>(player)
            .unwrap()
            .animation(node)
            .unwrap()
            .seek_time();
        controls.push((effective, bone_matrices(app.world_mut(), original_bones)));
    }
    assert_eq!(controls[0].0, 0.);
    assert_eq!(controls[1].0, last);
    assert_ne!(
        controls[1].1["Head"], controls[0].1["Head"],
        "last admitted seek must actually sample the kneeling head"
    );
    assert_eq!(
        controls[2].0, 0.,
        "speed-zero terminal seek wraps to clip start"
    );
    assert_eq!(controls[3].0, 0.);
    assert_eq!(controls[2].1, controls[0].1);
    assert_eq!(controls[3].1, controls[0].1);
    eprintln!(
        "THAW_CREW_DURATION_CONTROL {}",
        json!({"loaded_duration_f32":duration,"last_admitted_seek_f32":last,"last_admitted_head":controls[1].1["Head"],"start_head":controls[0].1["Head"],"terminal_effective_seek_f32":controls[2].0,"rounded_below_duration_effective_seek_f32":controls[3].0,"terminal_bones_match_start":true,"last_admitted_head_differs_start":true})
    );
    app.world_mut()
        .get_mut::<AnimationPlayer>(player)
        .unwrap()
        .stop_all();
    for (e, t) in rest {
        *app.world_mut().get_mut::<Transform>(e).unwrap() = t;
    }
    app.update();
}

fn bone_matrices(
    world: &mut World,
    original_bones: &serde_json::Map<String, Value>,
) -> BTreeMap<String, [f32; 16]> {
    world
        .query::<(&Name, &GlobalTransform)>()
        .iter(world)
        .filter(|(n, _)| original_bones.contains_key(n.as_str()))
        .map(|(n, t)| {
            (
                n.as_str().to_owned(),
                Mat4::from(t.affine()).to_cols_array(),
            )
        })
        .collect()
}

fn snapshot(
    world: &mut World,
    original_bones: &serde_json::Map<String, Value>,
    doc: &Value,
) -> Value {
    let bones = bone_matrices(world, original_bones);
    let entities: Vec<_> = world
        .query::<(Entity, &Mesh3d, &SkinnedMesh)>()
        .iter(world)
        .map(|(e, m, s)| (e, m.0.clone(), s.clone()))
        .collect();
    let mut meshes = Vec::new();
    for (e, handle, skin) in entities {
        let mesh = world.resource::<Assets<Mesh>>().get(&handle).unwrap();
        let p = mesh
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .as_float3()
            .unwrap();
        let VertexAttributeValues::Uint16x4(j) =
            mesh.attribute(Mesh::ATTRIBUTE_JOINT_INDEX).unwrap()
        else {
            panic!("actual joint index");
        };
        let VertexAttributeValues::Float32x4(w) =
            mesh.attribute(Mesh::ATTRIBUTE_JOINT_WEIGHT).unwrap()
        else {
            panic!("actual joint weight");
        };
        let bind = world
            .resource::<Assets<SkinnedMeshInverseBindposes>>()
            .get(&skin.inverse_bindposes)
            .unwrap();
        let m: Vec<_> = skin
            .joints
            .iter()
            .zip(bind.iter())
            .map(|(e, b)| Mat4::from(world.get::<GlobalTransform>(*e).unwrap().affine()) * b)
            .collect();
        let posed: Vec<_> = p
            .iter()
            .zip(j)
            .zip(w)
            .map(|((p, j), w)| {
                let mut out = Vec3::ZERO;
                for i in 0..4 {
                    out += m[j[i] as usize].transform_point3(Vec3::from_array(*p)) * w[i];
                }
                out.to_array()
            })
            .collect();
        let mut parent = e;
        let name = loop {
            if let Some(n) = world.get::<Name>(parent)
                && doc["nodes"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .any(|v| v["name"] == n.as_str() && v.get("mesh").is_some())
            {
                break n.as_str().to_owned();
            }
            parent = world.get::<ChildOf>(parent).unwrap().parent();
        };
        let material = world
            .get::<bevy::gltf::GltfMaterialName>(e)
            .unwrap()
            .0
            .clone();
        let indices: Vec<_> = mesh.indices().unwrap().iter().collect();
        meshes.push(json!({"mesh":name,"material":material,"posed_vertices":posed,"source_indices":indices}));
    }
    meshes.sort_by(|a, b| {
        (a["mesh"].as_str(), a["material"].as_str())
            .cmp(&(b["mesh"].as_str(), b["material"].as_str()))
    });
    json!({"actual_animation_raw_bone_world":bones,"meshes":meshes})
}

#[derive(Component)]
struct StationProbeRoot;
fn mesh_triangles(mesh: &Mesh, transform: Mat4) -> Vec<[[f32; 3]; 3]> {
    let p = mesh
        .attribute(Mesh::ATTRIBUTE_POSITION)
        .unwrap()
        .as_float3()
        .unwrap();
    let indices: Vec<_> = mesh.indices().unwrap().iter().collect();
    let (triangles, remainder) = indices.as_chunks::<3>();
    assert!(
        remainder.is_empty(),
        "loaded triangle topology must be complete"
    );
    triangles
        .iter()
        .map(|i| {
            i.map(|j| {
                transform
                    .transform_point3(Vec3::from_array(p[j]))
                    .to_array()
            })
        })
        .collect()
}
fn station_triangles(world: &mut World) -> Vec<[[f32; 3]; 3]> {
    let entities: Vec<_> = world
        .query::<(Entity, &Mesh3d, &GlobalTransform)>()
        .iter(world)
        .map(|(e, m, t)| (e, m.0.clone(), Mat4::from(t.affine())))
        .collect();
    let mut out = Vec::new();
    for (e, m, t) in entities {
        let mut cursor = e;
        loop {
            if world.get::<StationProbeRoot>(cursor).is_some() {
                out.extend(mesh_triangles(
                    world.resource::<Assets<Mesh>>().get(&m).unwrap(),
                    t,
                ));
                break;
            }
            let Some(parent) = world.get::<ChildOf>(cursor) else {
                break;
            };
            cursor = parent.parent();
        }
    }
    out
}

#[test]
fn authored_seek_refuses_inputs_that_round_to_terminal_f32() {
    let duration = 0.8_f32;
    let below = f64::from(duration).next_down();
    assert!(below < f64::from(duration));
    assert_eq!(authored_seek(below, duration), None);
    assert_eq!(authored_seek(f64::from(duration), duration), None);
    assert_eq!(
        authored_seek(f64::from(duration.next_down()), duration),
        Some(duration.next_down())
    );
    assert_eq!(authored_seek(0., duration), Some(0.));
    for phase in [-0.1, f64::NAN, f64::INFINITY] {
        assert_eq!(authored_seek(phase, duration), None);
    }
}

#[test]
fn support_export_keeps_every_index_and_world_transform() {
    use bevy::{
        asset::RenderAssetUsages,
        mesh::{Indices, PrimitiveTopology},
    };
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD,
    );
    mesh.insert_attribute(
        Mesh::ATTRIBUTE_POSITION,
        vec![[0., 0., 0.], [1., 0., 0.], [0., 0., 1.], [1., 0., 1.]],
    );
    mesh.insert_indices(Indices::U32(vec![0, 2, 1, 1, 2, 3]));
    let transform = Mat4::from_scale_rotation_translation(
        Vec3::new(2., 3., 4.),
        Quat::IDENTITY,
        Vec3::new(5., 6., 7.),
    );
    assert_eq!(
        mesh_triangles(&mesh, transform),
        vec![
            [[5., 6., 7.], [5., 6., 11.], [7., 6., 7.]],
            [[7., 6., 7.], [5., 6., 11.], [7., 6., 11.]]
        ]
    );
}

#[test]
fn station_export_excludes_geometry_outside_loaded_station_root() {
    use bevy::{
        asset::RenderAssetUsages,
        mesh::{Indices, PrimitiveTopology},
    };
    let mut world = World::new();
    world.init_resource::<Assets<Mesh>>();
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD,
    );
    mesh.insert_attribute(
        Mesh::ATTRIBUTE_POSITION,
        vec![[0., 0., 0.], [1., 0., 0.], [0., 0., 1.]],
    );
    mesh.insert_indices(Indices::U32(vec![0, 1, 2]));
    let handle = world.resource_mut::<Assets<Mesh>>().add(mesh);
    let station = world.spawn(StationProbeRoot).id();
    let intermediate = world.spawn(ChildOf(station)).id();
    world.spawn((
        Mesh3d(handle.clone()),
        GlobalTransform::from_translation(Vec3::new(5., 6., 7.)),
        ChildOf(intermediate),
    ));
    world.spawn((
        Mesh3d(handle),
        GlobalTransform::from_translation(Vec3::new(100., 100., 100.)),
    ));
    assert_eq!(
        station_triangles(&mut world),
        vec![[[5., 6., 7.], [6., 6., 7.], [5., 6., 8.]]]
    );
    world.entity_mut(station).remove::<StationProbeRoot>();
    assert!(station_triangles(&mut world).is_empty());
}

#[test]
#[should_panic(expected = "loaded triangle topology must be complete")]
fn support_export_rejects_incomplete_topology() {
    use bevy::{
        asset::RenderAssetUsages,
        mesh::{Indices, PrimitiveTopology},
    };
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD,
    );
    mesh.insert_attribute(
        Mesh::ATTRIBUTE_POSITION,
        vec![[0., 0., 0.], [1., 0., 0.], [0., 0., 1.]],
    );
    mesh.insert_indices(Indices::U32(vec![0, 1, 2, 0]));
    mesh_triangles(&mesh, Mat4::IDENTITY);
}
