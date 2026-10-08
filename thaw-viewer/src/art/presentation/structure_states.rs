//! Retained structure scenes selected from observed health and operation.
//! Variant children load once. A pending scene never removes the drawn one.

use std::collections::BTreeMap;

use bevy::ecs::system::SystemParam;
use bevy::prelude::*;
use bevy::world_serialization::{WorldAsset, WorldAssetRoot, WorldInstanceReady};

use super::{Appearance, asset_path};

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
enum State {
    Normal,
    Damaged,
    Inactive,
}

fn observed_state(appearance: &Appearance, hp: f32, operational: bool) -> State {
    let Some(states) = &appearance.states else {
        return State::Normal;
    };
    if !operational && states.inactive.is_some() {
        State::Inactive
    } else if hp.is_finite() && hp < 1.0 && states.damaged.is_some() {
        State::Damaged
    } else {
        State::Normal
    }
}

#[derive(Component)]
pub(crate) struct StructureVariants {
    scenes: BTreeMap<State, Entity>,
    requested: State,
    selected: State,
    pub(crate) settled: bool,
}

impl StructureVariants {
    pub(super) fn request(&mut self, appearance: &Appearance, hp: f32, operational: bool) {
        self.requested = observed_state(appearance, hp, operational);
    }
}

#[derive(Component)]
pub(crate) struct Variant;

type DrawableKey = (AssetId<Mesh>, AssetId<StandardMaterial>, u8);

fn scene_visibility(
    mut entity: Entity,
    stop: Option<Entity>,
    visibility: impl Fn(Entity) -> Option<Visibility>,
    parent: impl Fn(Entity) -> Option<Entity>,
) -> u8 {
    loop {
        if Some(entity) == stop {
            return 0;
        }
        match visibility(entity).unwrap_or(Visibility::Inherited) {
            Visibility::Hidden => return 1,
            Visibility::Visible => return 2,
            Visibility::Inherited => {}
        }
        let Some(next) = parent(entity) else {
            return 0;
        };
        entity = next;
    }
}

fn source_drawables(source: &WorldAsset) -> Option<Vec<DrawableKey>> {
    let mut query = source
        .world
        .try_query::<(Entity, &Mesh3d, &MeshMaterial3d<StandardMaterial>)>()?;
    let mut keys: Vec<_> = query
        .iter(&source.world)
        .map(|(entity, mesh, material)| {
            (
                mesh.id(),
                material.id(),
                scene_visibility(
                    entity,
                    None,
                    |e| source.world.get::<Visibility>(e).copied(),
                    |e| source.world.get::<ChildOf>(e).map(ChildOf::parent),
                ),
            )
        })
        .collect();
    keys.sort_unstable();
    keys.iter().any(|key| key.2 != 1).then_some(keys)
}

#[derive(Component)]
pub(crate) struct Instantiated;

fn instance_ready(event: On<WorldInstanceReady>, mut commands: Commands) {
    commands.entity(event.entity).insert(Instantiated);
}

fn spawn_variant(
    commands: &mut Commands,
    owner: Entity,
    state: State,
    handle: Handle<WorldAsset>,
) -> Entity {
    commands
        .spawn((
            Variant,
            Name::new(format!("structure {state:?} appearance")),
            ChildOf(owner),
            WorldAssetRoot(handle),
            Transform::IDENTITY,
            if state == State::Normal {
                Visibility::Inherited
            } else {
                Visibility::Hidden
            },
        ))
        .observe(instance_ready)
        .id()
}

#[derive(SystemParam)]
pub(crate) struct VariantAssets<'w> {
    server: Res<'w, AssetServer>,
    meshes: Res<'w, Assets<Mesh>>,
    materials: Res<'w, Assets<StandardMaterial>>,
    scenes: Res<'w, Assets<WorldAsset>>,
}

pub(super) fn spawn(
    commands: &mut Commands,
    server: &AssetServer,
    owner: Entity,
    appearance: &Appearance,
    hp: f32,
    operational: bool,
) {
    let states = appearance.states.as_ref().expect("state pack appearance");
    let mut scenes = BTreeMap::new();
    for (state, path) in std::iter::once((State::Normal, &appearance.scene))
        .chain(states.damaged.iter().map(|p| (State::Damaged, p)))
        .chain(states.inactive.iter().map(|p| (State::Inactive, p)))
    {
        let entity = spawn_variant(commands, owner, state, server.load(asset_path(path)));
        scenes.insert(state, entity);
    }
    commands.entity(owner).insert(StructureVariants {
        scenes,
        requested: observed_state(appearance, hp, operational),
        selected: State::Normal,
        settled: false,
    });
}

type Drawables<'w, 's> = Query<
    'w,
    's,
    (
        Option<&'static Mesh3d>,
        Option<&'static MeshMaterial3d<StandardMaterial>>,
        Option<&'static Children>,
        Option<&'static Visibility>,
    ),
    Without<Variant>,
>;

/// Validate actual instantiated descendants, not only the loader event.
fn drawable_scene(
    root: Entity,
    drawables: &Drawables,
    meshes: &Assets<Mesh>,
    materials: &Assets<StandardMaterial>,
    expected: &[DrawableKey],
    hierarchy: &Query<&Children>,
    parents: &Query<&ChildOf>,
) -> bool {
    let mut pending: Vec<Entity> = hierarchy
        .get(root)
        .map(|children| children.iter().collect())
        .unwrap_or_default();
    let mut actual = Vec::new();
    while let Some(entity) = pending.pop() {
        let Ok((mesh, material, children, visibility)) = drawables.get(entity) else {
            return false;
        };
        if let Some(mesh) = mesh {
            if meshes
                .get(mesh.id())
                .is_none_or(|mesh| mesh.count_vertices() == 0)
                || material.is_none_or(|m| !materials.contains(m.id()))
            {
                return false;
            }
            let (Some(material), Some(_visibility)) = (material, visibility) else {
                return false;
            };
            actual.push((
                mesh.id(),
                material.id(),
                scene_visibility(
                    entity,
                    Some(root),
                    |e| drawables.get(e).ok().and_then(|row| row.3.copied()),
                    |e| parents.get(e).ok().map(ChildOf::parent),
                ),
            ));
        } else if material.is_some() {
            return false;
        }
        if let Some(children) = children {
            pending.extend(children.iter());
        }
    }
    actual.sort_unstable();
    // Compare the source's complete multiset: one surviving drawable must not
    // hide another removed primitive, including repeated mesh handles.
    !actual.is_empty() && actual == expected
}

pub(crate) fn update(
    mut owners: Query<(&mut StructureVariants, &Visibility), Without<Variant>>,
    mut variants: Query<
        (
            Entity,
            &WorldAssetRoot,
            Option<&Instantiated>,
            &mut Visibility,
        ),
        With<Variant>,
    >,
    drawables: Drawables,
    assets: VariantAssets,
    hierarchy: Query<&Children>,
    parents: Query<&ChildOf>,
) {
    let VariantAssets {
        server,
        meshes,
        materials,
        scenes,
    } = assets;
    for (mut owner, visibility) in &mut owners {
        if *visibility == Visibility::Hidden {
            owner.settled = false;
            continue;
        }
        let desired = owner.scenes[&owner.requested];
        let ready = variants
            .get_mut(desired)
            .is_ok_and(|(_, root, instantiated, _)| {
                instantiated.is_some()
                    && server.is_loaded_with_dependencies(root.id())
                    && scenes
                        .get(root.id())
                        .and_then(source_drawables)
                        .is_some_and(|expected| {
                            drawable_scene(
                                desired, &drawables, &meshes, &materials, &expected, &hierarchy,
                                &parents,
                            )
                        })
            });
        if ready {
            owner.selected = owner.requested;
        }
        for (&state, &entity) in &owner.scenes {
            if let Ok((_, _, _, mut visibility)) = variants.get_mut(entity) {
                let wanted = if state == owner.selected {
                    Visibility::Inherited
                } else {
                    Visibility::Hidden
                };
                if *visibility != wanted {
                    *visibility = wanted;
                }
            }
        }
        owner.settled = ready && owner.selected == owner.requested;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::ecs::system::RunSystemOnce;

    fn valid_drawable(app: &mut App, parent: Entity) -> Entity {
        let mesh = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .add(Triangle3d::default());
        let material = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(StandardMaterial::default());
        app.world_mut()
            .spawn((
                ChildOf(parent),
                Mesh3d(mesh),
                MeshMaterial3d(material),
                Visibility::Inherited,
            ))
            .id()
    }

    fn drawables_ready(app: &mut App, root: Entity, expected: Vec<DrawableKey>) -> bool {
        app.world_mut()
            .run_system_once(
                move |drawables: Drawables,
                      meshes: Res<Assets<Mesh>>,
                      materials: Res<Assets<StandardMaterial>>,
                      hierarchy: Query<&Children>,
                      parents: Query<&ChildOf>| {
                    drawable_scene(
                        root, &drawables, &meshes, &materials, &expected, &hierarchy, &parents,
                    )
                },
            )
            .unwrap()
    }

    #[test]
    fn loader_marker_and_surviving_child_cannot_hide_missing_geometry() {
        let mut app = App::new();
        app.insert_resource(Assets::<Mesh>::default())
            .insert_resource(Assets::<StandardMaterial>::default());
        let root = app.world_mut().spawn(Instantiated).id();
        assert!(!drawables_ready(&mut app, root, vec![]));
        let first = valid_drawable(&mut app, root);
        let branch = app.world_mut().spawn(ChildOf(root)).id();
        let second = valid_drawable(&mut app, branch);
        let mut original = World::new();
        for entity in [first, second] {
            original.spawn((
                app.world().get::<Mesh3d>(entity).unwrap().clone(),
                app.world()
                    .get::<MeshMaterial3d<StandardMaterial>>(entity)
                    .unwrap()
                    .clone(),
            ));
        }
        let expected = source_drawables(&WorldAsset::new(original)).unwrap();
        assert!(drawables_ready(&mut app, root, expected.clone()));
        let mesh = app.world().get::<Mesh3d>(second).unwrap().id();
        let missing = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(mesh)
            .unwrap();
        assert!(!drawables_ready(&mut app, root, expected.clone()));
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .insert(mesh, missing)
            .unwrap();
        assert!(drawables_ready(&mut app, root, expected.clone()));
        let saved_mesh = app.world().get::<Mesh3d>(second).unwrap().clone();
        let saved_material = app
            .world()
            .get::<MeshMaterial3d<StandardMaterial>>(second)
            .unwrap()
            .clone();
        app.world_mut()
            .entity_mut(second)
            .remove::<(Mesh3d, MeshMaterial3d<StandardMaterial>)>();
        assert!(!drawables_ready(&mut app, root, expected.clone()));
        app.world_mut()
            .entity_mut(second)
            .insert((saved_mesh, saved_material));
        app.world_mut()
            .entity_mut(first)
            .remove::<MeshMaterial3d<StandardMaterial>>();
        assert!(!drawables_ready(&mut app, root, expected));
    }

    #[test]
    fn observed_health_and_operation_select_only_authored_states() {
        let pack = super::super::parse(r#"{"version":1,"structures":{"relay":{"scene":"normal.glb#Scene0","scale":1,"states":{"damaged":"damage.glb#Scene0","inactive":"inactive.glb#Scene0"}}}}"#).unwrap();
        let appearance = &pack.structures["relay"];
        for (hp, op, state) in [
            (1., true, State::Normal),
            (0.999, true, State::Damaged),
            (0., true, State::Damaged),
            (1., false, State::Inactive),
            (0.5, false, State::Inactive),
            (f32::NAN, true, State::Normal),
            (f32::INFINITY, true, State::Normal),
        ] {
            assert_eq!(observed_state(appearance, hp, op), state);
        }
        let mut damaged_only = appearance.clone();
        damaged_only.states.as_mut().unwrap().inactive = None;
        assert_eq!(observed_state(&damaged_only, 0.5, false), State::Damaged);
        assert_eq!(observed_state(&damaged_only, 1., false), State::Normal);
        let mut legacy = appearance.clone();
        legacy.states = None;
        assert_eq!(observed_state(&legacy, 0., false), State::Normal);
    }

    #[test]
    fn pack_rejects_state_paths_and_states_for_unrelated_asset_kinds() {
        for kind in ["resources", "fauna"] {
            assert!(super::super::parse(&format!(r#"{{"version":1,"{kind}":{{"relay":{{"scene":"normal.glb#Scene0","scale":1,"states":{{"damaged":"damage.glb#Scene0"}}}}}}}}"#)).is_err());
        }
        for path in [
            "../damage.glb#Scene0",
            "/damage.glb#Scene0",
            "damage.glb#Scene1",
            "damage.png",
            "",
        ] {
            assert!(super::super::parse(&format!(r#"{{"version":1,"structures":{{"relay":{{"scene":"normal.glb#Scene0","scale":1,"states":{{"damaged":"{path}"}}}}}}}}"#)).is_err());
        }
        assert!(super::super::parse(r#"{"version":1,"structures":{"relay":{"scene":"normal.glb#Scene0","scale":1,"states":{"unknown":"damage.glb#Scene0"}}}}"#).is_err());
        assert!(super::super::parse(r#"{"version":1,"structures":{"relay":{"scene":"normal.glb#Scene0","scale":1,"states":{}}}}"#).is_err());
    }

    #[test]
    fn structure_states_preserve_station_service_and_resource_contacts() {
        let pack = super::super::parse(
            r#"{"version":1,
            "resources":{"CryoCrystal":{"scene":"crystal.glb#Scene0","scale":1,"contacts":[[0,1,0]]}},
            "structures":{"comm_relay":{"scene":"relay.glb#Scene0","scale":0.65,"states":{"damaged":"damaged.glb#Scene0"}}},
            "station_service":{"scene":"panel.glb#Scene0","scale":7.3,"offset":[0,0.82,0.2],"input_port":[-0.22,0,0],"output_port":[0.22,0,0],"deposit_contact":[-0.22,0.17,0],"process_contact":[-0.22,0.2,-0.12]}}"#,
        )
        .unwrap();
        assert_eq!(pack.station_service.unwrap().scene, "panel.glb#Scene0");
        assert_eq!(pack.resources["CryoCrystal"].contacts, vec![[0., 1., 0.]]);
        let relay = &pack.structures["comm_relay"];
        assert_eq!(relay.scale, 0.65);
        assert_eq!(observed_state(relay, 0.65, true), State::Damaged);
        assert_eq!(observed_state(relay, 1., true), State::Normal);
    }

    #[test]
    fn real_instances_retain_previous_scene_until_complete_and_rewind_without_respawn() {
        use bevy::world_serialization::WorldSerializationPlugin;
        let mut app = App::new();
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin::default(),
            WorldSerializationPlugin,
        ))
        .insert_resource(Assets::<Mesh>::default())
        .insert_resource(Assets::<StandardMaterial>::default())
        .register_type::<Mesh3d>()
        .register_type::<MeshMaterial3d<StandardMaterial>>()
        .register_type::<Visibility>()
        .register_type::<Transform>()
        .register_type::<ChildOf>()
        .register_type::<Children>()
        .add_systems(Update, update);
        let mut handles = Vec::new();
        for _ in 0..3 {
            let mesh = app
                .world_mut()
                .resource_mut::<Assets<Mesh>>()
                .add(Triangle3d::default());
            let material = app
                .world_mut()
                .resource_mut::<Assets<StandardMaterial>>()
                .add(StandardMaterial::default());
            let mut scene = World::new();
            scene.spawn((
                Mesh3d(mesh),
                MeshMaterial3d(material),
                Visibility::Inherited,
                Transform::IDENTITY,
            ));
            handles.push(
                app.world()
                    .resource::<AssetServer>()
                    .add(WorldAsset::new(scene)),
            );
        }
        let owner = app
            .world_mut()
            .spawn((Visibility::Inherited, Transform::IDENTITY))
            .id();
        let variants = app
            .world_mut()
            .run_system_once(move |mut commands: Commands| {
                [State::Normal, State::Damaged, State::Inactive]
                    .into_iter()
                    .zip(handles.iter().cloned())
                    .map(|(state, handle)| {
                        (state, spawn_variant(&mut commands, owner, state, handle))
                    })
                    .collect::<BTreeMap<_, _>>()
            })
            .unwrap();
        app.world_mut().entity_mut(owner).insert(StructureVariants {
            scenes: variants.clone(),
            requested: State::Normal,
            selected: State::Normal,
            settled: false,
        });
        // The loader event must come from the real world instance spawner.
        assert!(
            variants
                .values()
                .all(|entity| app.world().get::<Instantiated>(*entity).is_none())
        );
        for _ in 0..12 {
            app.update();
        }
        assert!(
            variants
                .values()
                .all(|entity| app.world().get::<Instantiated>(*entity).is_some())
        );
        assert!(app.world().get::<StructureVariants>(owner).unwrap().settled);
        let count = app.world().entities().len();
        let damaged = variants[&State::Damaged];
        let child = app.world().get::<Children>(damaged).unwrap()[0];
        let saved = app.world().get::<Mesh3d>(child).unwrap().clone();
        app.world_mut().entity_mut(child).remove::<Mesh3d>();
        app.world_mut()
            .get_mut::<StructureVariants>(owner)
            .unwrap()
            .requested = State::Damaged;
        app.update();
        let state = app.world().get::<StructureVariants>(owner).unwrap();
        assert!(!state.settled);
        assert_eq!(state.selected, State::Normal);
        assert_eq!(
            *app.world()
                .get::<Visibility>(variants[&State::Normal])
                .unwrap(),
            Visibility::Inherited
        );
        assert_eq!(
            *app.world().get::<Visibility>(damaged).unwrap(),
            Visibility::Hidden
        );
        app.world_mut().entity_mut(child).insert(saved);
        app.update();
        assert_eq!(
            app.world()
                .get::<StructureVariants>(owner)
                .unwrap()
                .selected,
            State::Damaged
        );
        *app.world_mut().get_mut::<Visibility>(owner).unwrap() = Visibility::Hidden;
        app.world_mut()
            .get_mut::<StructureVariants>(owner)
            .unwrap()
            .requested = State::Inactive;
        app.update();
        assert!(!app.world().get::<StructureVariants>(owner).unwrap().settled);
        assert_eq!(
            app.world()
                .get::<StructureVariants>(owner)
                .unwrap()
                .selected,
            State::Damaged
        );
        *app.world_mut().get_mut::<Visibility>(owner).unwrap() = Visibility::Inherited;
        for state in [
            State::Inactive,
            State::Normal,
            State::Damaged,
            State::Normal,
        ] {
            app.world_mut()
                .get_mut::<StructureVariants>(owner)
                .unwrap()
                .requested = state;
            app.update();
            let installed = app.world().get::<StructureVariants>(owner).unwrap();
            assert!(installed.settled);
            assert_eq!(installed.selected, state);
            for (&kind, &entity) in &variants {
                assert_eq!(
                    *app.world().get::<Visibility>(entity).unwrap(),
                    if kind == state {
                        Visibility::Inherited
                    } else {
                        Visibility::Hidden
                    }
                );
            }
        }
        assert_eq!(app.world().entities().len(), count);
    }

    fn headless_gltf_app(pack_root: Option<&str>) -> App {
        use bevy::render::RenderPlugin;
        use bevy::winit::WinitPlugin;
        let mut app = App::new();
        if let Some(root) = pack_root {
            // Match production: named sources exist before AssetPlugin builds.
            app.register_asset_source(
                "pack",
                bevy::asset::io::AssetSourceBuilder::platform_default(root, None),
            );
        }
        app.add_plugins(AssetPlugin {
            file_path: format!("{}/assets", env!("CARGO_MANIFEST_DIR")),
            ..default()
        })
        .init_asset::<bevy::shader::Shader>()
        .init_asset_loader::<bevy::shader::ShaderLoader>()
        .insert_resource(bevy::image::CompressedImageFormatSupport(
            bevy::image::CompressedImageFormats::empty(),
        ));
        app.add_plugins(
            DefaultPlugins
                .build()
                .disable::<RenderPlugin>()
                .disable::<WinitPlugin>()
                .disable::<AssetPlugin>()
                .set(WindowPlugin {
                    primary_window: None,
                    exit_condition: bevy::window::ExitCondition::DontExit,
                    ..default()
                }),
        )
        .add_systems(Update, update);
        app.finish();
        app.cleanup();
        app
    }

    #[test]
    fn actual_gltf_structure_reaches_cpu_selection() {
        let mut app = headless_gltf_app(None);
        let handle = app
            .world()
            .resource::<AssetServer>()
            .load("mesh/thaw_transect_pylon.glb#Scene0");
        let owner = app
            .world_mut()
            .spawn((Visibility::Inherited, Transform::IDENTITY))
            .id();
        let variant = app
            .world_mut()
            .run_system_once(move |mut commands: Commands| {
                spawn_variant(&mut commands, owner, State::Normal, handle.clone())
            })
            .unwrap();
        app.world_mut().entity_mut(owner).insert(StructureVariants {
            scenes: BTreeMap::from([(State::Normal, variant)]),
            requested: State::Normal,
            selected: State::Normal,
            settled: false,
        });
        for _ in 0..300 {
            app.update();
            if app.world().get::<StructureVariants>(owner).unwrap().settled {
                return;
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        let root = app.world().get::<WorldAssetRoot>(variant).unwrap();
        let loaded = app
            .world()
            .resource::<AssetServer>()
            .get_load_states(root.id());
        let source = app
            .world()
            .resource::<Assets<WorldAsset>>()
            .get(root.id())
            .and_then(source_drawables);
        panic!(
            "actual GLB never selected: instantiated={}, load={loaded:?}, source={source:?}",
            app.world().get::<Instantiated>(variant).is_some()
        );
    }

    #[test]
    fn actual_pack_gltf_states_switch_and_rewind_without_replacing_instances() {
        struct OwnedDirectory(std::path::PathBuf);
        impl Drop for OwnedDirectory {
            fn drop(&mut self) {
                let _ = std::fs::remove_dir_all(&self.0);
            }
        }
        let directory = OwnedDirectory(std::env::temp_dir().join(format!(
            "thaw-structure-states-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        )));
        std::fs::create_dir(&directory.0).unwrap();
        // Existing geometry tests loader/selection, not authored damage art.
        for name in ["normal", "damaged", "inactive"] {
            std::fs::copy(
                concat!(
                    env!("CARGO_MANIFEST_DIR"),
                    "/assets/mesh/thaw_transect_pylon.glb"
                ),
                directory.0.join(format!("{name}.glb")),
            )
            .unwrap();
        }
        let pack = super::super::parse(
            r#"{"version":1,"structures":{"comm_relay":{"scene":"normal.glb#Scene0","scale":0.65,"states":{"damaged":"damaged.glb#Scene0","inactive":"inactive.glb#Scene0"}}}}"#,
        )
        .unwrap();
        let appearance = &pack.structures["comm_relay"];
        let mut app = headless_gltf_app(Some(directory.0.to_str().unwrap()));
        let owner = app
            .world_mut()
            .spawn((Visibility::Inherited, Transform::IDENTITY))
            .id();
        let initial = appearance.clone();
        app.world_mut()
            .run_system_once(move |mut commands: Commands, server: Res<AssetServer>| {
                spawn(&mut commands, &server, owner, &initial, 1., true);
            })
            .unwrap();
        for _ in 0..300 {
            app.update();
            let loaded = app.world().get::<StructureVariants>(owner).unwrap();
            if loaded.scenes.values().all(|entity| {
                app.world().get::<Instantiated>(*entity).is_some()
                    && app
                        .world()
                        .resource::<AssetServer>()
                        .is_loaded_with_dependencies(
                            app.world().get::<WorldAssetRoot>(*entity).unwrap().id(),
                        )
            }) {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        app.update();
        let scenes = app
            .world()
            .get::<StructureVariants>(owner)
            .unwrap()
            .scenes
            .clone();
        assert!(
            scenes
                .values()
                .all(|entity| app.world().get::<Instantiated>(*entity).is_some())
        );
        let count = app.world().entities().len();
        for (hp, operational, expected) in [
            (1., true, State::Normal),
            (0.65, true, State::Damaged),
            (0.65, false, State::Inactive),
            (1., true, State::Normal),
            (0.65, true, State::Damaged),
        ] {
            app.world_mut()
                .get_mut::<StructureVariants>(owner)
                .unwrap()
                .request(appearance, hp, operational);
            app.update();
            let current = app.world().get::<StructureVariants>(owner).unwrap();
            assert!(current.settled);
            assert_eq!(current.selected, expected);
            assert_eq!(current.scenes, scenes);
            assert_eq!(app.world().entities().len(), count);
            for (&state, &entity) in &scenes {
                assert_eq!(
                    *app.world().get::<Visibility>(entity).unwrap(),
                    if state == expected {
                        Visibility::Inherited
                    } else {
                        Visibility::Hidden
                    },
                );
            }
        }
        drop(app);
    }
}
