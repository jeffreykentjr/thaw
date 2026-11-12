//! Small actual-loader and actual-placement controls over recorded approaches.
use super::*;

fn recorded() -> Replay {
    crate::adapter::replay_from_recording(include_bytes!(
        "../tests/station_fixtures/ice_station_intervals.thawrec"
    ))
    .unwrap()
}

pub(super) fn isolated(name: &str) -> bool {
    if std::env::var_os("THAW_STATION_INTERVAL_CHILD").is_some() {
        crate::palette::set_isometric(true);
        return false;
    }
    // The rendered-ground palette is process-global. Keep this test's real
    // isometric ground away from other tests, without changing their palette.
    let mut command = std::process::Command::new(std::env::current_exe().unwrap());
    command
        .args(["--exact", name, "--nocapture", "--test-threads=1"])
        .env("THAW_STATION_INTERVAL_CHILD", "1");
    if std::env::var_os("THAW_STATION_INTERVAL_TRACE").is_some() {
        command
            .stdout(std::process::Stdio::inherit())
            .stderr(std::process::Stdio::inherit());
    }
    let output = command.output().unwrap();
    println!("{}", String::from_utf8_lossy(&output.stdout));
    eprintln!("{}", String::from_utf8_lossy(&output.stderr));
    assert!(output.status.success(), "isolated station control failed");
    true
}

fn prepared(source: &Replay, owner: usize) -> ReplayRes {
    prepared_with_cancel(source, owner, None)
}

fn prepared_with_cancel(source: &Replay, owner: usize, cancel: Option<u64>) -> ReplayRes {
    // Only owner zero performed the recorded mission. Other owners are
    // controlled permutations of that trajectory, not historical actions.
    let mut replay = recorded();
    for frame in &mut replay.frames {
        frame.agents.swap(0, owner);
        if cancel.is_some_and(|tick| frame.tick >= tick && frame.tick < 289) {
            let agent = &mut frame.agents[owner];
            agent.action = "idle".into();
            agent.progress = None;
            agent.target = None;
            agent.last = Some("process".into());
            agent.last_result = Some("canceled".into());
            agent.last_tick = cancel;
        }
    }
    crate::art::station_layout::carry_into_prefix(source, &mut replay);
    replay.register::<BeatTable>();
    replay.register::<EyeMemo>();
    ReplayRes(replay)
}

fn pose(replay: &ReplayRes, anchors: &StationAnchors, owner: usize, tick: f32) -> Transform {
    eye_pose(
        replay,
        None,
        FogHistory::Off,
        Some(anchors),
        owner,
        tick,
        tick / crate::fx::tick_rate(&replay.episode),
    )
    .unwrap()
}

fn loaded_assembly_parts(app: &mut App, owner: usize, console: bool) -> Vec<Vec<Vec3>> {
    let mut query = app
        .world_mut()
        .query::<(Entity, &Mesh3d, &GlobalTransform)>();
    let meshes = app.world().resource::<Assets<Mesh>>();
    let mut names: Vec<_> = (1..=7)
        .map(|part| format!("service_bay_{owner}_Cube.{part:03}"))
        .collect();
    if console {
        names.extend(
            [
                "console_shell",
                "console_face",
                "console_rail_0",
                "console_mount_0",
                "console_rail_1",
                "console_mount_1",
            ]
            .map(|name| format!("service_bay_{owner}_{name}")),
        );
    }
    names
        .into_iter()
        .map(|name| {
            query
                .iter(app.world())
                .filter(|(entity, _, _)| {
                    let mut ancestor = *entity;
                    loop {
                        if app
                            .world()
                            .get::<Name>(ancestor)
                            .is_some_and(|n| n.as_str() == name)
                        {
                            return true;
                        }
                        let Some(parent) = app.world().get::<ChildOf>(ancestor) else {
                            return false;
                        };
                        ancestor = parent.parent();
                    }
                })
                .flat_map(|(_, mesh, world)| {
                    meshes
                        .get(&mesh.0)
                        .unwrap()
                        .triangles()
                        .unwrap()
                        .flat_map(|triangle| {
                            triangle
                                .vertices
                                .map(|vertex| world.transform_point(vertex))
                        })
                })
                .collect()
        })
        .collect()
}

#[test]
fn farther_stance_rejects_unreachable_original_work_assembly() {
    if isolated("ego::station_tests::farther_stance_rejects_unreachable_original_work_assembly") {
        return;
    }
    let result = check_complete_history_work_camera(WorkCameraCandidate::Farther);
    assert_eq!(
        result.contacts.len(),
        8,
        "Every original bay is physically unreachable from this farther marker"
    );
}

#[test]
fn five_unit_console_rejects_partial_physical_reach() {
    if isolated("ego::station_tests::five_unit_console_rejects_partial_physical_reach") {
        return;
    }
    let result = check_complete_history_work_camera(WorkCameraCandidate::ConsoleFive);
    assert!(
        result.frames.is_empty(),
        "Framing may pass while physical reach fails"
    );
    assert_eq!(result.contacts.len(), 6);
    assert!(result.contacts.iter().all(|(owner, _, _)| *owner != 1));
}

#[test]
fn complete_history_actual_camera_and_contact_on_six_unit_console() {
    if isolated(
        "ego::station_tests::complete_history_actual_camera_and_contact_on_six_unit_console",
    ) {
        return;
    }
    let result = check_complete_history_work_camera(WorkCameraCandidate::ConsoleSix);
    assert!(
        result.frames.is_empty(),
        "Actual propagated camera crops the full work assembly: {:?}",
        result.frames
    );
    assert!(
        result.contacts.is_empty(),
        "Existing contactpoint cannot reach physical console: {:?}",
        result.contacts
    );
}

enum WorkCameraCandidate {
    Farther,
    ConsoleFive,
    ConsoleSix,
}

struct WorkCameraResult {
    frames: Vec<(f32, Vec2, Vec2, usize)>,
    contacts: Vec<(usize, f32, f32)>,
}

fn physical_rotation_distance(a: Quat, b: Quat) -> f64 {
    let normalize = |q: Quat| {
        let q = q.to_array().map(f64::from);
        let norm = q.iter().map(|v| v * v).sum::<f64>().sqrt();
        assert!(norm.is_finite() && norm > 0.);
        q.map(|v| v / norm)
    };
    let a = normalize(a);
    let b = normalize(b);
    let sign = if a.iter().zip(b).map(|(x, y)| x * y).sum::<f64>() < 0. {
        -1.
    } else {
        1.
    };
    let chord = a
        .iter()
        .zip(b)
        .map(|(x, y)| (x - sign * y).powi(2))
        .sum::<f64>()
        .sqrt();
    4. * (chord * 0.5).min(1.).asin()
}

#[test]
fn normalized_rotation_control_distinguishes_real_orientation_changes() {
    let q = Quat::from_xyzw(-3.4060468e-9, 0.9877819, 0.15584253, 2.1588658e-8);
    assert_eq!(physical_rotation_distance(q, q), 0.);
    assert_eq!(physical_rotation_distance(q, -q), 0.);
    let changed = Quat::from_rotation_y(0.1) * q;
    assert!((physical_rotation_distance(q, changed) - 0.1).abs() < 1e-6);
    assert!(
        physical_rotation_distance(q, changed) >= 1e-5,
        "A different orientation must fail the unchanged resize tolerance"
    );
}

fn check_complete_history_work_camera(candidate: WorkCameraCandidate) -> WorkCameraResult {
    let console = !matches!(candidate, WorkCameraCandidate::Farther);
    let six = matches!(candidate, WorkCameraCandidate::ConsoleSix);
    let complete = crate::adapter::replay_from_recording(include_bytes!(
        "../tests/station_fixtures/ice_work_history.thawrec"
    ))
    .unwrap();
    assert_eq!(complete.frames.len(), 269);
    assert!(
        complete
            .frames
            .windows(2)
            .all(|pair| pair[1].tick == pair[0].tick + 1)
    );
    let mut app = if six {
        crate::art::station_layout::tests::front_console_six_runtime_candidate_app_with_replay(
            ReplayRes(complete),
        )
    } else if console {
        crate::art::station_layout::tests::front_console_runtime_candidate_app_with_replay(
            ReplayRes(complete),
        )
    } else {
        crate::art::station_layout::tests::work_assembly_runtime_candidate_app_with_replay(
            ReplayRes(complete),
        )
    };
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let mut markers = app.world_mut().query::<(&Name, &GlobalTransform)>();
    for (owner, bay) in layout.bays.iter().enumerate() {
        let at = markers
            .iter(app.world())
            .find(|(name, _)| name.as_str() == format!("fx_service_approach_{owner}"))
            .unwrap()
            .1
            .translation();
        assert_eq!(bay.approach, at.xz());
        let gap = if six {
            6.35
        } else if console {
            7.35
        } else {
            12.5
        };
        assert!((bay.approach.distance(bay.contact.xz()) - gap).abs() < 0.01);
        if console {
            let parent = app.world().get::<ChildOf>(bay.owner).unwrap().parent();
            let name = app.world().get::<Name>(parent).unwrap();
            assert!(
                name.as_str().contains("console_face"),
                "contact must be on the appended physical face: {name}"
            );
            assert!(bay.outward.dot(-Vec2::Y) > 0.99);
        }
        assert!(layout.segment_clear(bay.approach, bay.approach, 2.0));
    }
    crate::art::station_layout::tests::install_camera_primary(&mut app, 270., &FogView::default());
    let installed = app.world().resource::<ReplayRes>().0.clone();
    // The complete bench and its display/ports, excluding only the standing pad.
    let assemblies: Vec<_> = (0..4)
        .map(|owner| loaded_assembly_parts(&mut app, owner, console))
        .collect();
    assert!(assemblies.iter().flatten().all(|part| !part.is_empty()));
    let vertices: Vec<_> = assemblies[0].iter().flatten().copied().collect();
    assert!(!vertices.is_empty());
    println!(
        "THAW_LOADED_WORK_ASSEMBLY {}",
        serde_json::json!({"vertices": vertices.iter().map(|v| v.to_array()).collect::<Vec<_>>()})
    );
    app.world_mut().spawn((
        Window {
            resolution: (1920, 1080).into(),
            ..default()
        },
        PrimaryWindow,
    ));
    let camera = app
        .world_mut()
        .spawn((
            Camera3d::default(),
            IsoCamera,
            Projection::Perspective(PerspectiveProjection {
                aspect_ratio: 16. / 9.,
                ..default()
            }),
            Transform::IDENTITY,
        ))
        .id();
    app.init_resource::<bevy::render::texture::ManualTextureViews>()
        .add_message::<bevy::window::WindowCreated>()
        .add_message::<bevy::window::WindowResized>()
        .add_message::<bevy::window::WindowScaleFactorChanged>()
        .insert_resource(CameraRig::new(CameraMode::Ego, 1., true))
        .insert_resource(Focus::Scientist(0))
        .insert_resource(FogLayerAt(crate::overlay_fog::fog_layer_at))
        .add_systems(
            PostUpdate,
            (
                fit_ego_camera,
                crate::camera::fit_iso_camera,
                bevy::render::camera::camera_system,
            )
                .chain()
                .before(TransformSystems::Propagate),
        );
    let mut failed_default = Vec::new();
    let mut failed_contacts = Vec::new();
    for full in [false, true] {
        for installed_primary in [false, true] {
            for historical_fog in [false, true] {
                let mut replay = if full { installed.clone() } else { recorded() };
                crate::art::station_layout::carry_into_prefix(&installed, &mut replay);
                // A fresh source has no installed wrapper unless this control publishes it.
                if !installed_primary {
                    let mut clean = if full {
                        crate::adapter::replay_from_recording(include_bytes!(
                            "../tests/station_fixtures/ice_work_history.thawrec"
                        ))
                        .unwrap()
                    } else {
                        recorded()
                    };
                    crate::art::station_layout::carry_into_prefix(&installed, &mut clean);
                    replay = clean;
                } else {
                    crate::art::installed_terrain::carry_into_prefix(&installed, &mut replay);
                }
                replay.register::<BeatTable>();
                replay.register::<EyeMemo>();
                replay.register::<crate::derived::FogTable>();
                for tick in [240., 270.] {
                    let fog = if historical_fog {
                        crate::overlay_fog::fog_layer_at(&replay, tick, Focus::Scientist(0))
                    } else {
                        FogView::default()
                    };
                    app.insert_resource(ReplayRes(replay.clone()))
                        .insert_resource(fog)
                        .insert_resource(Playback {
                            tick,
                            playing: false,
                            speed_idx: 0,
                            following: false,
                        });
                    app.update();
                    let world = app.world();
                    let at = world.get::<GlobalTransform>(camera).unwrap();
                    let Projection::Perspective(projection) =
                        world.get::<Projection>(camera).unwrap()
                    else {
                        panic!("Expected actual perspective camera")
                    };
                    let half_v = (projection.fov * 0.5).tan();
                    let half_h = half_v * projection.aspect_ratio;
                    let mut min = Vec2::splat(f32::MAX);
                    let mut max = Vec2::splat(f32::MIN);
                    let mut behind = 0;
                    for vertex in &vertices {
                        let local = at.affine().inverse().transform_point3(*vertex);
                        behind += usize::from(local.z >= 0.);
                        let normalized =
                            Vec2::new(local.x / -local.z / half_h, local.y / -local.z / half_v);
                        min = min.min(normalized);
                        max = max.max(normalized);
                    }
                    println!(
                        "THAW_ACTUAL_WORK_CAMERA {}",
                        serde_json::json!({
                            "full_history":full, "installed_primary":installed_primary, "historical_fog":historical_fog,
                            "tick":tick, "camera_world_matrix":at.to_matrix().to_cols_array(),
                            "fov":projection.fov, "aspect":projection.aspect_ratio,
                            "assembly_vertices":vertices.len(), "frame_min":min.to_array(), "frame_max":max.to_array(), "behind":behind,
                            "focus":"scientist0", "action":world.resource::<ReplayRes>().frame(tick).agents[0].action,
                        })
                    );
                    if full
                        && installed_primary
                        && !historical_fog
                        && (behind > 0 || min.abs().max(max.abs()).max_element() >= 0.95)
                    {
                        failed_default.push((tick, min, max, behind));
                    }
                }
            }
        }
    }
    // Controlled owner permutations verify each bay, not historical four-owner work.
    for (owner, parts) in assemblies.iter().enumerate() {
        let mut replay = installed.clone();
        for frame in &mut replay.frames {
            frame.agents.swap(0, owner);
        }
        replay.register::<BeatTable>();
        replay.register::<EyeMemo>();
        for tick in [240., 270.] {
            app.insert_resource(ReplayRes(replay.clone()))
                .insert_resource(Focus::Scientist(owner))
                .insert_resource(FogView::default())
                .insert_resource(Playback {
                    tick,
                    playing: false,
                    speed_idx: 0,
                    following: false,
                });
            app.update();
            let at = app.world().get::<GlobalTransform>(camera).unwrap();
            let Projection::Perspective(projection) =
                app.world().get::<Projection>(camera).unwrap()
            else {
                unreachable!()
            };
            let half_v = (projection.fov * 0.5).tan();
            for (part, points) in parts.iter().enumerate() {
                let mut min = Vec2::splat(f32::MAX);
                let mut max = Vec2::splat(f32::MIN);
                let mut behind = 0;
                for vertex in points {
                    let local = at.affine().inverse().transform_point3(*vertex);
                    behind += usize::from(local.z >= 0.);
                    let p = Vec2::new(
                        local.x / -local.z / half_v / projection.aspect_ratio,
                        local.y / -local.z / half_v,
                    );
                    min = min.min(p);
                    max = max.max(p);
                }
                println!(
                    "THAW_OWNED_ASSEMBLY_PART {}",
                    serde_json::json!({"owner":owner,"controlled":owner!=0,"tick":tick,"part":part+1,"vertices":points.len(),"frame_min":min.to_array(),"frame_max":max.to_array(),"behind":behind})
                );
                if behind > 0 || min.abs().max(max.abs()).max_element() >= 0.95 {
                    failed_default.push((tick, min, max, behind));
                }
            }
            let replay = app.world().resource::<ReplayRes>();
            let layout = crate::art::station_layout::inputs(replay).unwrap();
            let contact = layout.bays[owner].contact;
            let eye = app.world().get::<Transform>(camera).unwrap();
            let reach = view_model_reach(
                BeatKind::Process,
                crate::fx::beats::IMPACT,
                1.,
                work_settled(replay, owner, tick),
                projection.fov,
                projection.aspect_ratio,
                *eye,
                Some(contact),
            );
            let touch =
                eye.transform_point(reach.transform_point(contact_point(BeatKind::Process)));
            println!(
                "THAW_OWNED_CONTACT {}",
                serde_json::json!({"owner":owner,"tick":tick,"eye":eye.translation.to_array(),"contact":contact.to_array(),"touch":touch.to_array(),"error":touch.distance(contact),"limits":"Existing viewmodel impact contactpoint only; not actual skinned wrists/wholebody/contact acceptance"})
            );
            if touch.distance(contact) >= 0.05 {
                failed_contacts.push((owner, tick, touch.distance(contact)));
            }
        }
    }
    if six {
        // Resizing must select the actual viewport's pitch history, not a
        // cached16:9 history. Compare against a fresh derived-table consumer.
        let mut replay = installed.clone();
        replay.register::<BeatTable>();
        replay.register::<EyeMemo>();
        app.insert_resource(ReplayRes(replay))
            .insert_resource(Focus::Scientist(0))
            .insert_resource(FogView::default())
            .insert_resource(Playback {
                tick: 270.,
                playing: false,
                speed_idx: 0,
                following: false,
            });
        for width in [1440, 1920] {
            let mut primary = app
                .world_mut()
                .query_filtered::<Entity, With<PrimaryWindow>>();
            let window = primary.single(app.world()).unwrap();
            let mut windows = app
                .world_mut()
                .query_filtered::<&mut Window, With<PrimaryWindow>>();
            windows
                .single_mut(app.world_mut())
                .unwrap()
                .resolution
                .set(width as f32, 1080.);
            app.world_mut().write_message(bevy::window::WindowResized {
                window,
                width: width as f32,
                height: 1080.,
            });
            app.update();
            let source = app.world().resource::<ReplayRes>();
            let mut fresh = source.0.clone();
            fresh.derived = default();
            fresh.memo = default();
            crate::art::station_layout::carry_into_prefix(source, &mut fresh);
            crate::art::installed_terrain::carry_into_prefix(source, &mut fresh);
            fresh.register::<BeatTable>();
            fresh.register::<EyeMemo>();
            let expected = eye_pose_with_aspect(
                &ReplayRes(fresh),
                None,
                FogHistory::Off,
                Some(app.world().resource::<StationAnchors>()),
                0,
                270.,
                270. / crate::fx::tick_rate(&source.episode),
                width as f32 / 1080.,
            )
            .unwrap();
            let actual = app.world().get::<Transform>(camera).unwrap();
            println!(
                "THAW_ACTUAL_RESIZE_CAMERA {}",
                serde_json::json!({
                    "width":width, "actual_rotation":actual.rotation.to_array(),
                    "expected_rotation":expected.rotation.to_array(),
                    "actual_position":actual.translation.to_array(),
                    "expected_position":expected.translation.to_array(),
                    "angle_between":actual.rotation.angle_between(expected.rotation),
                })
            );
            assert!(actual.translation.distance(expected.translation) < 1e-5);
            assert!(physical_rotation_distance(actual.rotation, expected.rotation) < 1e-5);
            let Projection::Perspective(projection) =
                app.world().get::<Projection>(camera).unwrap()
            else {
                unreachable!()
            };
            assert_eq!(projection.aspect_ratio, width as f32 / 1080.);
            let world = app.world().get::<GlobalTransform>(camera).unwrap();
            let half_v = (projection.fov * 0.5).tan();
            for vertex in &vertices {
                let local = world.affine().inverse().transform_point3(*vertex);
                assert!(local.z < 0.);
                let p = Vec2::new(
                    local.x / -local.z / half_v / projection.aspect_ratio,
                    local.y / -local.z / half_v,
                );
                assert!(
                    p.abs().max_element() < 0.95,
                    "Actual published resize frustum crops assembly at width{width}: {p:?}"
                );
            }
        }
    }
    WorkCameraResult {
        frames: failed_default,
        contacts: failed_contacts,
    }
}

#[test]
fn close_station_stance_rejects_infeasible_complete_frame() {
    if isolated("ego::station_tests::close_station_stance_rejects_infeasible_complete_frame") {
        return;
    }
    let mut app = crate::art::station_layout::tests::rear_runtime_candidate_app_with_replay(
        ReplayRes(recorded()),
    );
    let layout = crate::art::station_layout::tests::wait(&mut app);
    for (owner, bay) in layout.bays.iter().enumerate() {
        let eye = Vec3::new(bay.approach.x, 9.9419346, bay.approach.y);
        assert!(
            framed_assembly_pitch(bay, &layout.task_vertices[owner], eye, 16. / 9.).is_none(),
            "A too-close stance cannot certify the complete assembly"
        );
    }
}

#[test]
fn observed_camp_approach_requires_known_owned_destination() {
    if isolated("ego::station_tests::observed_camp_approach_requires_known_owned_destination") {
        return;
    }
    let complete = crate::adapter::replay_from_recording(include_bytes!(
        "../tests/station_fixtures/ice_work_history.thawrec"
    ))
    .unwrap();
    let mut app =
        crate::art::station_layout::tests::front_console_runtime_candidate_app_with_replay(
            ReplayRes(complete),
        );
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>().0.clone();
    let tick = 180.;
    let mut replay = source.clone();
    replay.register::<BeatTable>();
    assert_eq!(verb(&replay.frame(tick).agents[0].action), "move");
    assert_eq!(
        replay.frame(tick).agents[0].target.as_deref(),
        Some(format!("zone {}", layout.zone).as_str())
    );
    let desired = (layout.bays[0].task_focus.xz() - layout.bays[0].approach).normalize();
    let heading = |replay: &Replay, fog: Option<&FogView>| {
        raw_heading_from(
            replay,
            EgoInputs { fog, anchors: None },
            0,
            tick,
            false,
            Some(Vec2::new(100., 100.)),
            true,
            16.0 / 9.0,
        )
    };
    assert_eq!(heading(&replay, None), Some(desired));
    let hidden = FogView {
        on: true,
        focus: Some(0),
        zones: [(layout.zone, crate::overlay_fog::FogState::Never)]
            .into_iter()
            .collect(),
        ..default()
    };
    let fresh = |source: &Replay, installed: bool| {
        let mut clean = source.clone();
        clean.derived = default();
        clean.memo = default();
        if installed {
            crate::art::station_layout::carry_into_prefix(&replay, &mut clean);
        }
        clean.register::<BeatTable>();
        clean
    };
    let bare = fresh(&replay, false);
    assert_eq!(
        heading(&replay, Some(&hidden)),
        heading(&bare, Some(&hidden))
    );
    assert_ne!(heading(&replay, Some(&hidden)), Some(desired));
    for (action, target) in [("idle", None), ("move", Some("zone 999999"))] {
        let mut changed = source.clone();
        for frame in &mut changed.frames {
            if frame.tick <= tick as u64 {
                frame.agents[0].action = action.into();
                frame.agents[0].target = target.map(str::to_owned);
            }
        }
        let installed = fresh(&changed, true);
        let bare = fresh(&changed, false);
        assert_eq!(heading(&installed, None), heading(&bare, None));
        assert_ne!(heading(&installed, None), Some(desired));
    }
    // Later work cannot introduce this destination into the current frame.
    let mut future = source.clone();
    for frame in &mut future.frames {
        if frame.tick > tick as u64 {
            frame.agents[0].action = "idle".into();
            frame.agents[0].target = None;
        }
    }
    assert_eq!(heading(&fresh(&future, true), None), Some(desired));
    let mut prefix = source.clone();
    prefix.frames.retain(|frame| frame.tick <= tick as u64);
    assert_eq!(heading(&fresh(&prefix, true), None), Some(desired));
    // A missing marker invalidates the actual loaded ownership snapshot.
    let mut markers = app.world_mut().query::<(Entity, &Name)>();
    let marker = markers
        .iter(app.world())
        .find(|(_, name)| name.as_str() == "fx_service_approach_0")
        .unwrap()
        .0;
    app.world_mut().despawn(marker);
    for _ in 0..3 {
        app.update();
    }
    let unowned = app.world().resource::<ReplayRes>();
    assert!(crate::art::station_layout::inputs(unowned).is_none());
    assert_eq!(
        heading(unowned, None),
        heading(&fresh(unowned, false), None)
    );
    assert_ne!(heading(unowned, None), Some(desired));
}

#[test]
fn recorded_loaded_work_keeps_complete_owned_housing_visible() {
    if isolated("ego::station_tests::recorded_loaded_work_keeps_complete_owned_housing_visible") {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    crate::art::station_layout::tests::wait(&mut app);
    let mut query = app
        .world_mut()
        .query::<(Entity, &Mesh3d, &GlobalTransform)>();
    let meshes = app.world().resource::<Assets<Mesh>>();
    // These are the exported display housings above the four service bays.
    // Read their installed mesh vertices and transforms, rather than using
    // the contact point alone as a proxy for a readable working assembly.
    let housing: Vec<Vec<Vec3>> = (0..4)
        .map(|owner| {
            let prefix = format!("service_bay_{owner}_Cube.007");
            query
                .iter(app.world())
                .filter(|(entity, _, _)| {
                    let mut entity = *entity;
                    loop {
                        if app
                            .world()
                            .get::<Name>(entity)
                            .is_some_and(|name| name.as_str() == prefix)
                        {
                            return true;
                        }
                        let Some(parent) = app.world().get::<ChildOf>(entity) else {
                            return false;
                        };
                        entity = parent.parent();
                    }
                })
                .flat_map(|(_, mesh, world)| {
                    meshes
                        .get(&mesh.0)
                        .unwrap()
                        .triangles()
                        .unwrap()
                        .flat_map(|tri| tri.vertices.map(|p| world.transform_point(p)))
                })
                .collect()
        })
        .collect();
    assert!(housing.iter().all(|vertices| !vertices.is_empty()));
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    let half_h = (HFOV_DEG.to_radians() * 0.5).tan();
    let half_v = (vertical_fov(16.0 / 9.0) * 0.5).tan();
    let mut cropped = Vec::new();
    for (owner, vertices) in housing.iter().enumerate() {
        let replay = prepared(source, owner);
        if owner == 0 {
            for tick in [
                180.0, 190.0, 195.0, 197.0, 198.0, 200.0, 210.0, 220.0, 230.0, 240.0,
            ] {
                let at =
                    eye_ground(&replay, None, FogHistory::Off, Some(anchors), owner, tick).unwrap();
                println!(
                    "acquisition tick={tick} target={:?} ground={at:?} raw={:?} look={:?}",
                    replay.frame(tick).agents[owner].target,
                    raw_heading_from(
                        &replay,
                        EgoInputs {
                            fog: None,
                            anchors: Some(anchors)
                        },
                        owner,
                        tick,
                        false,
                        Some(at),
                        true,
                        16.0 / 9.0,
                    ),
                    eye_look(
                        &replay,
                        Some(&replay),
                        FogHistory::Off,
                        Some(anchors),
                        owner,
                        tick
                    )
                );
            }
        }
        for tick in [240.0, 270.0] {
            let eye = pose(&replay, anchors, owner, tick);
            let layout = crate::art::station_layout::inputs(&replay).unwrap();
            let body = crate::agents::placed_position(
                &replay,
                &FogView::default(),
                owner,
                tick,
                replay.agent_position(owner, tick).unwrap(),
                false,
            );
            assert!(body.distance(layout.bays[owner].approach) < 0.01);
            assert!(
                eye.translation.xz().distance(body) < 0.01,
                "the working eye must stay over its scientist"
            );
            assert!(
                layout.segment_clear(body, body, 2.0),
                "the working root remains outside actual raised decks"
            );
            println!(
                "housing owner={owner} tick={tick} eye={eye:?} contact={:?} body={:?} eye_ground={:?}",
                crate::art::station_layout::inputs(&replay).unwrap().bays[owner].contact,
                crate::agents::placed_position(
                    &replay,
                    &FogView::default(),
                    owner,
                    tick,
                    replay.agent_position(owner, tick).unwrap(),
                    false
                ),
                eye_ground(&replay, None, FogHistory::Off, Some(anchors), owner, tick)
            );
            for vertex in vertices {
                let local = eye.compute_affine().inverse().transform_point3(*vertex);
                let ratios = Vec2::new(local.x / -local.z / half_h, local.y / -local.z / half_v);
                if local.z >= 0.0 || ratios.abs().max_element() >= 0.95 {
                    cropped.push((owner, tick, *vertex, ratios));
                }
            }
        }
    }
    println!("owned housing cropped vertices: {cropped:?}");
    assert!(
        cropped.is_empty(),
        "complete owned task housing must remain in view"
    );
}

#[test]
fn recorded_loaded_approach_preserves_actual_peer_gap() {
    if isolated("ego::station_tests::recorded_loaded_approach_preserves_actual_peer_gap") {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    crate::art::station_layout::tests::wait(&mut app);
    let replay = app.world().resource::<ReplayRes>();
    let fog = FogView::default();
    let mut failures = Vec::new();
    let mut minimum = (f32::MAX, 0.0);
    for step in 0..=900 {
        let tick = 180.0 + step as f32 * 0.02;
        let at = |owner| {
            let raw = replay.agent_position(owner, tick).unwrap();
            crate::agents::placed_position(replay, &fog, owner, tick, raw, true)
        };
        let distance = at(0).distance(at(3));
        if distance < minimum.0 {
            minimum = (distance, tick);
        }
        if distance + 0.001 < crate::art::avoidance::PAIR_GAP {
            failures.push((tick, distance));
        }
    }
    println!("actual approach peer gap minimum {minimum:?}; failures {failures:?}");
    for owner in [0, 3] {
        let tick = minimum.1;
        let unpushed = crate::agents::drawn_unpushed(replay, &fog, owner, tick, true).unwrap();
        let push = crate::art::avoidance::scientist_push(replay, &fog, owner, tick, true);
        let layout = crate::art::station_layout::inputs(replay).unwrap();
        println!(
            "gap stage owner={owner} tick={tick} unpushed={unpushed:?} push={push:?} before_clear={:?} final={:?} clear_before={}",
            unpushed + push,
            layout.clear(unpushed + push, 2.0),
            layout.clear_at(unpushed + push, 2.0)
        );
    }
    assert!(
        failures.is_empty(),
        "final loaded placement must preserve the existing peer gap"
    );
}

#[test]
fn recorded_loaded_station_transitions_are_continuous() {
    if isolated("ego::station_tests::recorded_loaded_station_transitions_are_continuous") {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    let fog = FogView::default();
    // Arrival, processing, completion, delivery and departure on each of
    // the three used routes. Each tested neighborhood is consecutive in
    // the fixture; sparse gaps outside them are not covered by this test.
    let transitions = [
        197.0, 198.0, 288.0, 289.0, 290.0, 485.0, 486.0, 576.0, 577.0, 578.0, 779.0, 780.0, 870.0,
        871.0,
    ];
    for owner in 0..4 {
        let replay = prepared(source, owner);
        if owner == 0 {
            for tick in [197.99, 198.01, 779.99, 780.01] {
                let p = replay.agent_position(owner, tick).unwrap();
                let unpushed =
                    crate::agents::unpushed_position(&replay, &fog, owner, tick, p, false);
                let push = crate::art::avoidance::scientist_push(&replay, &fog, owner, tick, false);
                let final_at = layout.clear(unpushed + push, 2.0);
                println!(
                    "placement-stage owner={owner} tick={tick} raw={p:?} unpushed={unpushed:?} push={push:?} final={final_at:?} action={}",
                    replay.frame(tick).agents[owner].action
                );
            }
        }
        for tick in transitions {
            let body = |t| {
                let p = replay.agent_position(owner, t).unwrap();
                crate::agents::placed_position(&replay, &fog, owner, t, p, false)
            };
            let before = body(tick - 0.01);
            let after = body(tick + 0.01);
            let eye_before = pose(&replay, anchors, owner, tick - 0.01);
            let eye_after = pose(&replay, anchors, owner, tick + 0.01);
            let body_step = before.distance(after);
            let eye_step = eye_before.translation.distance(eye_after.translation);
            let turn = eye_before.rotation.angle_between(eye_after.rotation).abs();
            println!(
                "owner={owner} tick={tick} body_step={body_step} eye_step={eye_step} turn={turn}"
            );
            // A 0.02 tick interval is 1/3000 second in this recording.
            // Half a world unit detects a placement jump, rather than
            // imposing an unrelated speed limit on the whole animation.
            assert!(body_step < 0.5, "body jump at {tick}, owner {owner}");
            assert!(eye_step < 0.5, "eye jump at {tick}, owner {owner}");
            assert!(
                turn < 2.0_f32.to_radians(),
                "eye turn at {tick}, owner {owner}"
            );
            assert!(after.is_finite() && eye_after.translation.is_finite());
            assert!(layout.clear(after, 2.0).distance(after) < 0.02);
        }
    }
}

#[test]
fn recorded_loaded_routes_keep_body_and_eye_continuity_inside_the_intervals() {
    if isolated(
        "ego::station_tests::recorded_loaded_routes_keep_body_and_eye_continuity_inside_the_intervals",
    ) {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    let fog = FogView::default();
    let ranges = [
        (160, 210),
        (270, 315),
        (450, 500),
        (555, 602),
        (750, 800),
        (845, 890),
    ];
    let mut bodies = 0;
    let mut eyes = 0;
    let mut largest = (0.0_f32, 0.0_f32, 0.0_f32);
    for owner in 0..4 {
        let replay = prepared(source, owner);
        for (lo, hi) in ranges {
            // Both neighboring frames are real consecutive records. Check
            // the absolute sample-grid edges too, without crossing a gap.
            for cell in (lo + 1) * 4..hi * 4 {
                let tick = cell as f32 / 4.0;
                for ahead in [false, true] {
                    let body = |t| {
                        let p = replay.agent_position(owner, t).unwrap();
                        crate::agents::placed_position(&replay, &fog, owner, t, p, ahead)
                    };
                    let before = body(tick - 0.01);
                    let after = body(tick + 0.01);
                    let step = before.distance(after);
                    if step >= 0.5 {
                        for t in [tick - 0.01, tick + 0.01] {
                            let p = replay.agent_position(owner, t).unwrap();
                            let unpushed =
                                crate::agents::unpushed_position(&replay, &fog, owner, t, p, ahead);
                            let push = crate::art::avoidance::scientist_push(
                                &replay, &fog, owner, t, ahead,
                            );
                            println!(
                                "route stage owner={owner} tick={t} ahead={ahead} raw={p:?} unpushed={unpushed:?} push={push:?} before_clear={:?} placed={:?}",
                                unpushed + push,
                                body(t)
                            );
                        }
                    }
                    assert!(before.is_finite() && after.is_finite());
                    assert!(
                        step < 0.5,
                        "route body jump owner={owner} tick={tick} ahead={ahead}: {step}"
                    );
                    assert!(
                        layout.clear_at(after, 2.0),
                        "route body intersects loaded solid owner={owner} tick={tick} ahead={ahead}"
                    );
                    largest.0 = largest.0.max(step);
                    bodies += 1;
                }
                if cell % 4 == 0 {
                    let before = pose(&replay, anchors, owner, tick - 0.01);
                    let after = pose(&replay, anchors, owner, tick + 0.01);
                    let step = before.translation.distance(after.translation);
                    let turn = before.rotation.angle_between(after.rotation).abs();
                    if step >= 0.5 {
                        for t in [tick - 0.01, tick + 0.01] {
                            let at =
                                eye_ground(&replay, None, FogHistory::Off, Some(anchors), owner, t)
                                    .unwrap();
                            let work = work_offset(&replay, None, Some(anchors), owner, t, at);
                            println!(
                                "route eye stage owner={owner} tick={t} ground_spot={at:?} work={work:?} ground_before={} ground_after={} eye={:?}",
                                ground(&replay, None, at),
                                ground(&replay, None, at + work.step),
                                pose(&replay, anchors, owner, t)
                            );
                        }
                    }
                    assert!(before.translation.is_finite() && after.translation.is_finite());
                    assert!(
                        step < 0.5,
                        "route eye jump owner={owner} tick={tick}: {step}"
                    );
                    assert!(
                        turn < 2.0_f32.to_radians(),
                        "route eye turn owner={owner} tick={tick}: {turn}"
                    );
                    largest.1 = largest.1.max(step);
                    largest.2 = largest.2.max(turn);
                    eyes += 1;
                }
            }
        }
        println!("completed recorded route owner={owner}");
    }
    println!(
        "recorded route controls: {bodies} body pairs, {eyes} eye pairs; largest steps/turn={largest:?}"
    );
    assert_eq!(
        layout.held_path_count(),
        0,
        "recorded routes must progress, not pass by holding"
    );
}

#[test]
fn recorded_loaded_process_acquires_its_owned_bay() {
    if isolated("ego::station_tests::recorded_loaded_process_acquires_its_owned_bay") {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    assert!(anchors.service.is_none(), "this scene has per-owner bays");
    let mut missed = Vec::new();
    for owner in 0..4 {
        let replay = prepared(source, owner);
        for tick in [200.0, 220.0, 240.0, 270.0] {
            let at =
                eye_ground(&replay, None, FogHistory::Off, Some(anchors), owner, tick).unwrap();
            let work = work_offset(&replay, None, Some(anchors), owner, tick, at);
            let eye = pose(&replay, anchors, owner, tick);
            let target = eye
                .compute_affine()
                .inverse()
                .transform_point3(layout.bays[owner].contact);
            let beat = replay.table::<BeatTable>().unwrap().active(owner, tick);
            println!(
                "owner={owner} tick={tick} zone={:?} beat={beat:?} at={at:?} eye={:?} target_local={target:?} work={work:?} settled={}",
                replay.frame(tick).agents[owner].zone,
                eye.translation,
                work_settled(&replay, owner, tick)
            );
            if tick == 240.0 {
                assert!(
                    work.weight > 0.99,
                    "settled process must approach its actual bay"
                );
            }
            // Acquisition at 200 and 220 remains rate-limited. At 270 the
            // first observed process has had 1.2 seconds to turn and settle.
            if tick == 270.0 {
                assert!(target.z < 0.0);
                let horizontal = target.x.abs() / -target.z;
                let vertical = target.y.abs() / -target.z;
                if horizontal >= (HFOV_DEG.to_radians() * 0.5).tan() * 0.5
                    || vertical >= (vertical_fov(16.0 / 9.0) * 0.5).tan()
                {
                    missed.push((owner, tick, horizontal, vertical));
                }
                let contact = layout.bays[owner].contact;
                assert_eq!(
                    work_site(
                        &replay,
                        None,
                        Some(anchors),
                        beat.unwrap().0,
                        tick,
                        eye.translation
                    ),
                    Some(contact),
                    "settled work must acquire this owner's actual loaded mesh"
                );
                // This is a reachability control at the settled actual eye,
                // using the existing impact pose and contact tolerance. It
                // does not claim a historical impact occurred at tick 270.
                let reach = view_model_reach(
                    BeatKind::Process,
                    crate::fx::beats::IMPACT,
                    1.0,
                    work_settled(&replay, owner, tick),
                    vertical_fov(16.0 / 9.0),
                    16.0 / 9.0,
                    eye,
                    Some(contact),
                );
                let touch =
                    eye.transform_point(reach.transform_point(contact_point(BeatKind::Process)));
                println!(
                    "settled owner={owner} contact={contact:?} reachable_touch={touch:?} error={}",
                    touch.distance(contact)
                );
                assert!(
                    touch.distance(contact) < 0.05,
                    "owned contact is unreachable, owner {owner}"
                );
            }
        }
    }
    assert!(missed.is_empty(), "unframed owned contacts: {missed:?}");
    assert_eq!(
        layout.held_path_count(),
        0,
        "acquired work cannot pass by holding a failed route"
    );
}

#[test]
fn loaded_process_cancel_control_is_causal_and_continuous() {
    if isolated("ego::station_tests::loaded_process_cancel_control_is_causal_and_continuous") {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    let fog = FogView::default();
    for owner in 0..4 {
        // A controlled cancellation at240 is not in the winning schedule.
        // Frames before that boundary remain the actual recorded frames.
        let cancelled = prepared_with_cancel(source, owner, Some(240));
        let original = prepared(source, owner);
        assert_eq!(
            pose(&cancelled, anchors, owner, 220.0),
            pose(&original, anchors, owner, 220.0)
        );
        let p = cancelled.agent_position(owner, 240.0).unwrap();
        let before = crate::agents::placed_position(&cancelled, &fog, owner, 239.99, p, false);
        let after = crate::agents::placed_position(&cancelled, &fog, owner, 240.01, p, false);
        assert!(before.distance(after) < 0.5);
        let before = pose(&cancelled, anchors, owner, 239.99);
        let after = pose(&cancelled, anchors, owner, 240.01);
        assert!(before.translation.distance(after.translation) < 0.5);
        assert!(before.rotation.angle_between(after.rotation).abs() < 2.0_f32.to_radians());
        assert!(
            layout
                .clear(after.translation.xz(), 4.0)
                .distance(after.translation.xz())
                < 0.02
        );
        let recovered = pose(&cancelled, anchors, owner, 315.0);
        assert!(recovered.translation.is_finite());
        let at = eye_ground(
            &cancelled,
            None,
            FogHistory::Off,
            Some(anchors),
            owner,
            315.0,
        )
        .unwrap();
        assert_eq!(
            work_offset(&cancelled, None, Some(anchors), owner, 315.0, at).weight,
            0.0
        );
        let at = eye_ground(
            &cancelled,
            None,
            FogHistory::Off,
            Some(anchors),
            owner,
            283.0,
        )
        .unwrap();
        assert_eq!(
            work_offset(&cancelled, None, Some(anchors), owner, 283.0, at).weight,
            0.0,
            "the actual cancellation releases within the approach-out window"
        );
    }
}

#[test]
fn living_return_uses_bounded_causal_loaded_samples() {
    if isolated("ego::station_tests::living_return_uses_bounded_causal_loaded_samples") {
        return;
    }
    let replay = crate::adapter::replay_from_recording(include_bytes!(
        "../tests/station_fixtures/living_return_interval.thawrec"
    ))
    .unwrap();
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(replay));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    let mut replay = source.0.clone();
    replay.register::<BeatTable>();
    replay.register::<EyeMemo>();
    let replay = ReplayRes(replay);
    let fog = FogView::default();
    for owner in 0..4 {
        for tick in [180.0, 190.0, 199.99, 200.0, 200.01, 210.0] {
            for ahead in [false, true] {
                let samples = crate::agents::compound_samples(&replay, owner, tick, ahead).unwrap();
                assert!(samples.len() <= 75);
                let (_, hi) =
                    crate::art::motion_plan::body_window(&replay, owner, tick, ahead).unwrap();
                assert!(samples.iter().all(|(at, w)| *at <= hi && *w > 0.0));
                if !ahead {
                    assert!(samples.iter().all(|(at, _)| *at <= tick));
                }
                let p = replay.agent_position(owner, tick).unwrap();
                let body = crate::agents::placed_position(&replay, &fog, owner, tick, p, ahead);
                assert!(body.is_finite() && layout.clear_at(body, 2.0));
            }
        }
        let before = pose(&replay, anchors, owner, 199.99);
        let after = pose(&replay, anchors, owner, 200.01);
        assert!(before.translation.distance(after.translation) < 0.5);
        assert!(before.rotation.angle_between(after.rotation).abs() < 2.0_f32.to_radians());
    }
    // A causal prefix must reproduce the same actual placed body/eye at200.
    let mut prefix = source.0.clone();
    prefix.frames.retain(|f| f.tick <= 200);
    prefix.register::<BeatTable>();
    prefix.register::<EyeMemo>();
    let prefix = ReplayRes(prefix);
    for owner in 0..4 {
        assert_eq!(
            pose(&replay, anchors, owner, 200.0),
            pose(&prefix, anchors, owner, 200.0)
        );
    }
    assert_eq!(
        layout.held_path_count(),
        0,
        "actual living return cannot freeze at safehold"
    );
}

#[test]
fn loaded_station_samples_follow_prefix_frame_replacement_reset_and_fog() {
    if isolated(
        "ego::station_tests::loaded_station_samples_follow_prefix_frame_replacement_reset_and_fog",
    ) {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let anchors = app.world().resource::<StationAnchors>();
    let visible = FogView::default();
    let hidden = FogView {
        on: true,
        focus: Some(0),
        dimmed_agents: [1, 2, 3].into_iter().collect(),
        ..default()
    };
    let unpushed = |replay: &Replay, fog: &FogView, tick| {
        let p = replay.agent_position(0, tick).unwrap();
        crate::agents::unpushed_position(replay, fog, 0, tick, p, false)
    };
    let full = prepared(source, 0);
    for cut in [197, 200, 289, 780] {
        let mut prefix = recorded();
        prefix.frames.retain(|f| f.tick <= cut);
        crate::art::station_layout::carry_into_prefix(source, &mut prefix);
        prefix.register::<BeatTable>();
        prefix.register::<EyeMemo>();
        let prefix = ReplayRes(prefix);
        assert_eq!(
            pose(&full, anchors, 0, cut as f32),
            pose(&prefix, anchors, 0, cut as f32)
        );
        assert_eq!(
            unpushed(&full, &visible, cut as f32),
            unpushed(&prefix, &visible, cut as f32)
        );
    }
    // The real moving owner is alone on this route. A controlled copy puts
    // all four scientists together on that trajectory, outside the camp,
    // to make visibility actually change the consumed avoidance step.
    let mut crowded = prepared(source, 0);
    for frame in &mut crowded.frames {
        let point = (frame.agents[0].x, frame.agents[0].y);
        for agent in &mut frame.agents {
            agent.x = point.0.map(|x| x + 100.0);
            agent.y = point.1.map(|y| y + 100.0);
        }
    }
    let placed = |replay: &Replay, fog: &FogView| {
        let p = replay.agent_position(0, 180.0).unwrap();
        crate::agents::placed_position(replay, fog, 0, 180.0, p, false)
    };
    let expected_visible = placed(&crowded, &visible);
    let fresh = crowded.clone();
    let expected_hidden = placed(&fresh, &hidden);
    assert_ne!(
        expected_visible, expected_hidden,
        "controlled co-location actually has fog-dependent avoidance"
    );
    assert_eq!(placed(&crowded, &hidden), expected_hidden);
    assert_eq!(placed(&crowded, &visible), expected_visible);

    let mut changed = prepared(source, 0);
    let _ = unpushed(&changed, &visible, 200.0);
    let mut correction = changed
        .frames
        .iter()
        .find(|f| f.tick == 200)
        .unwrap()
        .clone();
    correction.agents[0].x = Some(30.0);
    changed.push_frame(correction);
    let fresh = changed.clone();
    assert_eq!(
        unpushed(&changed, &visible, 200.0),
        unpushed(&fresh, &visible, 200.0)
    );
    assert_ne!(
        unpushed(&changed, &visible, 200.0),
        unpushed(&full, &visible, 200.0)
    );

    changed.reset_keeping_tables();
    assert!(crate::art::station_layout::inputs(&changed).is_none());
    assert!(crate::agents::compound_samples(&changed, 0, 200.0, false).is_none());
    changed.episode = source.episode.clone();
    changed.map = source.map.clone();
    for frame in source.frames.iter().filter(|f| f.tick <= 200) {
        changed.push_frame(frame.clone());
    }
    assert!(
        crate::art::station_layout::inputs(&changed).is_none(),
        "reset does not inherit a different run's station"
    );
    crate::art::station_layout::carry_into_prefix(source, &mut changed);
    assert_eq!(
        unpushed(&changed, &visible, 200.0),
        unpushed(&full, &visible, 200.0)
    );
}

#[test]
fn unobserved_station_geometry_does_not_change_body_or_eye() {
    if isolated("ego::station_tests::unobserved_station_geometry_does_not_change_body_or_eye") {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let never = FogView {
        on: true,
        focus: Some(0),
        zones: [(layout.zone, crate::overlay_fog::FogState::Never)].into(),
        ..default()
    };
    let mut unloaded = recorded();
    unloaded.register::<BeatTable>();
    unloaded.register::<EyeMemo>();
    let unloaded = ReplayRes(unloaded);
    let loaded = prepared(source, 0);
    for tick in [2.0, 197.0, 200.0, 289.0, 780.0] {
        let eye = |replay: &ReplayRes| {
            eye_pose(
                replay,
                Some(&never),
                FogHistory::Current(&never),
                None,
                0,
                tick,
                tick / crate::fx::tick_rate(&replay.episode),
            )
            .unwrap()
        };
        let body = |replay: &ReplayRes| {
            let p = replay.agent_position(0, tick).unwrap();
            crate::agents::placed_position(replay, &never, 0, tick, p, false)
        };
        assert_eq!(body(&loaded), body(&unloaded), "private body at {tick}");
        assert_eq!(eye(&loaded), eye(&unloaded), "private eye at {tick}");
    }
    // The fallback heading is exercised independently of a work/move beat.
    let camp = loaded.map.zones.iter().find(|z| z.is_outpost).unwrap();
    let center = Vec2::new(camp.x, camp.y);
    for owner in 0..4 {
        assert_eq!(
            start_heading(&loaded, Some(&never), owner, center),
            start_heading(&unloaded, Some(&never), owner, center)
        );
    }
}

#[test]
fn recorded_loaded_actor_roots_are_continuous_in_three_dimensions() {
    if isolated(
        "ego::station_tests::recorded_loaded_actor_roots_are_continuous_in_three_dimensions",
    ) {
        return;
    }
    let mut app =
        crate::art::station_layout::tests::rear_candidate_app_with_replay(ReplayRes(recorded()));
    let layout = crate::art::station_layout::tests::wait(&mut app);
    let source = app.world().resource::<ReplayRes>();
    let fog = FogView::default();
    let mut largest = (0.0_f32, 0, 0.0, false);
    let mut failures = Vec::new();
    let mut pairs = 0;
    for owner in 0..4 {
        let replay = prepared(source, owner);
        let known = crate::art::regions::regions(&replay);
        let terrain_only = crate::art::station_layout::tests::without_layout(&replay);
        let generation = replay.generation;
        let layout_revision = crate::art::station_layout::revision(&replay);
        let terrain_revision = crate::art::installed_terrain::inputs(&replay).map(|s| s.revision);
        for (lo, hi) in [
            (160, 210),
            (270, 315),
            (450, 500),
            (555, 602),
            (750, 800),
            (845, 890),
        ] {
            for cell in ((lo + 1) * 4)..(hi * 4) {
                let tick = cell as f32 * 0.25;
                for ahead in [false, true] {
                    let root = |t: f32| {
                        let p = replay.agent_position(owner, t).unwrap();
                        let render =
                            crate::agents::placed_position(&replay, &fog, owner, t, p, ahead);
                        let state = &replay.frame(t).agents[owner];
                        let motion =
                            crate::art::iso_world::observed_motion(&replay, state, t, owner);
                        let root = crate::art::iso_world::scientist_root_position(
                            &replay, &known, owner, t, render, ahead, motion,
                        );
                        assert!(root.is_finite() && layout.clear_at(root.xz(), 2.0));
                        // Root bob is part of the rendered transform. A root
                        // is not a sole, so this control does not establish
                        // complete feet or skin clearance against the mesh.
                        root
                    };
                    let before = root(tick - 0.01);
                    let after = root(tick + 0.01);
                    let distance = before.distance(after);
                    pairs += 1;
                    if distance > largest.0 {
                        largest = (distance, owner, tick, ahead);
                    }
                    if distance >= 0.5 {
                        failures.push((owner, tick, ahead, before, after));
                        for (t, root) in [(tick - 0.01, before), (tick + 0.01, after)] {
                            let at = root.xz();
                            let loaded =
                                crate::art::iso_surface::visible_ground_height(at, &known, &replay);
                            let base = crate::art::iso_surface::visible_ground_height(
                                at,
                                &known,
                                &terrain_only,
                            );
                            let supports = layout.support_triangles(at);
                            let owners: Vec<_> = supports
                                .iter()
                                .map(|(id, _, _)| {
                                    (*id, app.world().get::<Name>(*id).map(Name::as_str))
                                })
                                .collect();
                            println!(
                                "root stage owner={owner} tick={t} ahead={ahead} root={root:?} loaded_floor={loaded} underlying_floor={base} bob={} supports={supports:?} names={owners:?} generation={generation} layout_revision={layout_revision} terrain_revision={terrain_revision:?}",
                                root.y - loaded
                            );
                        }
                    }
                }
            }
        }
        assert_eq!(replay.generation, generation);
        assert_eq!(
            crate::art::station_layout::revision(&replay),
            layout_revision
        );
        assert_eq!(
            crate::art::installed_terrain::inputs(&replay).map(|s| s.revision),
            terrain_revision
        );
    }
    println!(
        "actual actor roots: {pairs} pairs; largest={largest:?}; failing_count={}; first_failures={:?}",
        failures.len(),
        &failures[..failures.len().min(20)]
    );
    assert!(failures.is_empty(), "actual 3D actor-root jumps remain");
    assert_eq!(
        layout.held_path_count(),
        0,
        "3D root continuity cannot pass by frozen safehold"
    );
}
