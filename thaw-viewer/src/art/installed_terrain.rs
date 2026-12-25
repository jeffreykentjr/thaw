//! Height inputs of the primary surface that is actually installed.
//!
//! Live records and fog remain in the replay. Only the pure ground sampler
//! uses this renderer snapshot while a replacement is being prepared. A
//! replay used by an offline builder has no installed snapshot and samples
//! its own map as before. No serialized or protocol fields are added.

use std::any::Any;
use std::sync::{Arc, Mutex};

use bevy::prelude::*;

use crate::replay::{DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

use super::geometry::LayoutKey;
use super::regions::Region;

#[derive(Clone)]
pub(crate) struct InstalledInputs {
    pub(crate) map: Arc<MapData>,
    pub(crate) known: Arc<[Region]>,
    pub(crate) revision: u64,
    pub(crate) foundation: Option<Arc<super::station_foundation::Installed>>,
}

#[derive(Clone, Default)]
struct Snapshot {
    inputs: Option<InstalledInputs>,
    key: Option<LayoutKey>,
    known_key: Vec<(u32, [u32; 3], super::regions::Biome)>,
    revision: u64,
}

/// The derived-table lifecycle clears renderer height inputs when the model
/// resets. Frames never update this wrapper; actual mesh installation does.
#[derive(Default)]
struct InstalledTerrain(Mutex<Snapshot>);

impl DerivedTable for InstalledTerrain {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, _: &Frame) {}
    fn truncate_from(&mut self, _: u64) {}
    fn clear(&mut self) {
        let snapshot = self.0.get_mut().unwrap_or_else(|e| e.into_inner());
        *snapshot = Snapshot {
            revision: snapshot.revision.wrapping_add(1),
            ..default()
        };
    }
    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(InstalledTerrain(Mutex::new(
            self.0.lock().unwrap_or_else(|e| e.into_inner()).clone(),
        )))
    }
    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(crate) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<InstalledTerrain>();
}

/// Stand in for newly drawn terrain.
#[cfg(test)]
pub(crate) fn redraw(replay: &mut Replay) {
    replay.register::<InstalledTerrain>();
    let table = replay.table::<InstalledTerrain>().unwrap();
    table.0.lock().unwrap().revision += 1;
}

/// A read-only copy of the actual installed map and applied known-region
/// inputs. None before a primary drawable is installed and after reset.
pub(crate) fn inputs(replay: &Replay) -> Option<InstalledInputs> {
    replay
        .table::<InstalledTerrain>()?
        .0
        .lock()
        .unwrap_or_else(|e| e.into_inner())
        .inputs
        .clone()
}

/// Keep the actual drawn height inputs when resolving a causal frame prefix.
/// Copy no history-derived tables or presentation caches from the live replay.
pub(crate) fn carry_into_prefix(source: &Replay, prefix: &mut Replay) {
    let Some(table) = source.table::<InstalledTerrain>() else {
        return;
    };
    let snapshot = table.0.lock().unwrap_or_else(|e| e.into_inner()).clone();
    prefix.register::<InstalledTerrain>();
    *prefix
        .table::<InstalledTerrain>()
        .unwrap()
        .0
        .lock()
        .unwrap_or_else(|e| e.into_inner()) = snapshot;
}

pub(crate) fn revision(replay: &Replay) -> u64 {
    replay.table::<InstalledTerrain>().map_or(0, |table| {
        let snapshot = table.0.lock().unwrap_or_else(|e| e.into_inner());
        snapshot
            .inputs
            .as_ref()
            .map_or(snapshot.revision, |inputs| inputs.revision)
    })
}

pub(crate) fn clear(replay: Res<ReplayRes>) {
    if let Some(table) = replay.table::<InstalledTerrain>() {
        let mut snapshot = table.0.lock().unwrap_or_else(|e| e.into_inner());
        *snapshot = Snapshot {
            revision: snapshot.revision.wrapping_add(1),
            ..default()
        };
    }
}

pub(super) fn same_regions(a: &[Region], b: &[Region]) -> bool {
    a.len() == b.len()
        && a.iter().zip(b).all(|(a, b)| {
            a.zone == b.zone
                && a.center.to_array().map(f32::to_bits) == b.center.to_array().map(f32::to_bits)
                && a.radius.to_bits() == b.radius.to_bits()
                && a.biome == b.biome
        })
}

/// Publish only a matching actual primary Mesh3d and nonempty Mesh. Inputs
/// come from its constructor/applied-height stamp. A pending key or region
/// list cannot relabel an existing drawable.
pub(super) fn publish(
    replay: &Replay,
    expected: &Handle<Mesh>,
    drawable: Option<(&Mesh3d, &super::iso_world::PrimaryTerrain)>,
    meshes: &Assets<Mesh>,
    key: LayoutKey,
    known: &[Region],
) {
    let Some(table) = replay.table::<InstalledTerrain>() else {
        return;
    };
    if drawable.is_none_or(|(draw, _)| draw.0 != *expected)
        || meshes
            .get(expected)
            .is_none_or(|mesh| mesh.count_vertices() == 0)
    {
        let mut snapshot = table.0.lock().unwrap_or_else(|e| e.into_inner());
        if snapshot.inputs.is_some() {
            *snapshot = Snapshot {
                revision: snapshot.revision.wrapping_add(1),
                ..default()
            };
        }
        return;
    }
    let source = drawable.unwrap().1;
    if source.key != key || !same_regions(&source.applied, known) {
        // An old drawable stays usable while a newer layout is pending.
        // Pending metadata cannot relabel an old constructor's mesh.
        return;
    }
    let map = source.map.clone();
    let known_key: Vec<_> = known
        .iter()
        .map(|r| {
            (
                r.zone,
                [
                    r.center.x.to_bits(),
                    r.center.y.to_bits(),
                    r.radius.to_bits(),
                ],
                r.biome,
            )
        })
        .collect();
    let mut snapshot = table.0.lock().unwrap_or_else(|e| e.into_inner());
    let same_foundation =
        snapshot
            .inputs
            .as_ref()
            .is_some_and(|old| match (&old.foundation, &source.foundation) {
                (None, None) => true,
                (Some(a), Some(b)) => Arc::ptr_eq(a, b),
                _ => false,
            });
    if snapshot.key.as_ref() == Some(&key) && snapshot.known_key == known_key && same_foundation {
        return;
    }
    snapshot.revision = snapshot.revision.wrapping_add(1);
    snapshot.inputs = Some(InstalledInputs {
        map,
        known: source.applied.clone(),
        revision: snapshot.revision,
        foundation: source.foundation.clone(),
    });
    snapshot.key = Some(key);
    snapshot.known_key = known_key;
}

#[cfg(test)]
mod tests {
    use super::super::iso_surface::{ground_height_on_map, visible_ground_height};
    use super::super::regions::{self, Biome};
    use super::*;
    use bevy::ecs::system::RunSystemOnce;

    fn model() -> ReplayRes {
        let mut replay = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        replay.register::<InstalledTerrain>();
        ReplayRes(replay)
    }

    #[test]
    fn metadata_without_the_matching_primary_drawable_cannot_publish() {
        let replay = model();
        let map = Arc::new(replay.map.clone());
        let key = LayoutKey::new(&replay);
        let mut meshes = Assets::<Mesh>::default();
        let handle = meshes.add(Cuboid::default());
        let wrong = Mesh3d(meshes.add(Cuboid::default()));
        publish(&replay, &handle, None, &meshes, key.clone(), &[]);
        publish(
            &replay,
            &handle,
            (Some(&wrong)).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: map.clone(),
                key: (key.clone()).clone(),
                applied: Arc::from([]),
                foundation: None,
            })),
            &meshes,
            key.clone(),
            &[],
        );
        assert!(inputs(&replay).is_none());
        let drawable = Mesh3d(handle.clone());
        meshes.remove(&handle);
        publish(
            &replay,
            &handle,
            (Some(&drawable)).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: map.clone(),
                key: (key.clone()).clone(),
                applied: Arc::from([]),
                foundation: None,
            })),
            &meshes,
            key.clone(),
            &[],
        );
        assert!(inputs(&replay).is_none());
        let empty = meshes.add(Mesh::new(
            bevy::mesh::PrimitiveTopology::TriangleList,
            bevy::asset::RenderAssetUsages::MAIN_WORLD,
        ));
        publish(
            &replay,
            &empty,
            (Some(&Mesh3d(empty.clone()))).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: map.clone(),
                key: (key.clone()).clone(),
                applied: Arc::from([]),
                foundation: None,
            })),
            &meshes,
            key.clone(),
            &[],
        );
        assert!(inputs(&replay).is_none());
        let valid = meshes.add(Cuboid::default());
        publish(
            &replay,
            &valid,
            (Some(&Mesh3d(valid.clone()))).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map,
                key: (key).clone(),
                applied: Arc::from([]),
                foundation: None,
            })),
            &meshes,
            key,
            &[],
        );
        assert!(inputs(&replay).is_some());
        let before = revision(&replay);
        meshes.remove(&valid);
        publish(
            &replay,
            &valid,
            (Some(&Mesh3d(valid.clone()))).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: Arc::new(replay.map.clone()),
                key: (LayoutKey::new(&replay)).clone(),
                applied: Arc::from([]),
                foundation: None,
            })),
            &meshes,
            LayoutKey::new(&replay),
            &[],
        );
        assert!(
            inputs(&replay).is_none(),
            "removed primary has no installed height snapshot"
        );
        assert!(revision(&replay) > before);
    }

    #[test]
    fn existing_primary_cannot_publish_a_new_layout_from_metadata_alone() {
        let replay = model();
        let mut old = ReplayRes(replay.0.clone());
        old.map.resources.retain(|node| {
            ![1, 2].contains(&node.zone_id) || node.resource_type != "geothermal_ore"
        });
        let mut meshes = Assets::<Mesh>::default();
        let handle = meshes.add(super::super::iso_world::public_baseline(&old.map));
        let mut world = World::new();
        let root = world
            .spawn((
                Mesh3d(handle.clone()),
                super::super::iso_world::PrimaryTerrain {
                    map: Arc::new(old.map.clone()),
                    key: LayoutKey::new(&old),
                    applied: Arc::from([]),
                    foundation: None,
                },
            ))
            .id();
        publish(
            &replay,
            &handle,
            world
                .get::<Mesh3d>(root)
                .zip(world.get::<super::super::iso_world::PrimaryTerrain>(root)),
            &meshes,
            LayoutKey::new(&old),
            &[],
        );
        let p = Vec2::new(-132.0, -11.0);
        let installed = visible_ground_height(p, &[], &replay);
        // No mesh/constructor output is installed by this metadata call.
        publish(
            &replay,
            &handle,
            world
                .get::<Mesh3d>(root)
                .zip(world.get::<super::super::iso_world::PrimaryTerrain>(root)),
            &meshes,
            LayoutKey::new(&replay),
            &[],
        );
        assert_eq!(
            visible_ground_height(p, &[], &replay),
            installed,
            "existing old geometry cannot publish a newer layout from metadata alone"
        );
        let before = revision(&replay);
        let newer_known = regions::regions(&replay);
        publish(
            &replay,
            &handle,
            world
                .get::<Mesh3d>(root)
                .zip(world.get::<super::super::iso_world::PrimaryTerrain>(root)),
            &meshes,
            LayoutKey::new(&old),
            &newer_known,
        );
        assert_eq!(
            revision(&replay),
            before,
            "unapplied knowledge metadata cannot publish either"
        );
        assert!(inputs(&replay).unwrap().known.is_empty());
    }

    #[test]
    fn remembered_ground_tracks_installed_replacement_permissions_and_clone() {
        let replay = model();
        let mut old = ReplayRes(replay.0.clone());
        for node in &mut old.map.resources {
            if [1, 2].contains(&node.zone_id) && node.resource_type == "geothermal_ore" {
                node.resource_type = "unresolved".into();
            }
        }
        assert_eq!(old.map.resources.len(), replay.map.resources.len());
        let known = regions::regions(&replay);
        let mut meshes = Assets::<Mesh>::default();
        let p = Vec2::new(-132.0, -11.0);
        let old_height = ground_height_on_map(p, &[], &old.map);
        let next_height = ground_height_on_map(p, &[], &replay.map);
        assert!((next_height - old_height).abs() > 16.5);
        let install = |target: &ReplayRes,
                       source: &ReplayRes,
                       applied: &[Region],
                       meshes: &mut Assets<Mesh>| {
            let handle = meshes.add(super::super::iso_world::public_baseline(&source.map));
            let draw = Mesh3d(handle.clone());
            let primary = super::super::iso_world::PrimaryTerrain {
                map: Arc::new(source.map.clone()),
                key: LayoutKey::new(source),
                applied: Arc::from(applied),
                foundation: None,
            };
            publish(
                target,
                &handle,
                Some((&draw, &primary)),
                meshes,
                LayoutKey::new(source),
                applied,
            );
        };
        install(&replay, &old, &[], &mut meshes);
        for _ in 0..2 {
            assert_eq!(visible_ground_height(p, &known, &replay), old_height);
        }
        // A clone starts with fresh caches while retaining the installed surface.
        let clone = ReplayRes(replay.0.clone());
        assert_eq!(visible_ground_height(p, &known, &clone), old_height);
        // Publishing equal-count replacement inputs must change the cached height.
        install(&replay, &replay, &[], &mut meshes);
        assert_eq!(visible_ground_height(p, &known, &replay), next_height);
        assert_eq!(visible_ground_height(p, &known, &clone), old_height);
        // Warm a commander result, then narrow permission on that same surface.
        install(&replay, &replay, &known, &mut meshes);
        for point in [p, Vec2::new(90.0, 30.0), Vec2::new(180.0, 30.0)] {
            assert_eq!(
                visible_ground_height(point, &known, &replay),
                ground_height_on_map(point, &known, &replay.map)
            );
            assert_eq!(
                visible_ground_height(point, &[], &replay),
                ground_height_on_map(point, &[], &replay.map)
            );
        }
        assert_eq!(visible_ground_height(p, &[], &replay), next_height);
    }

    #[test]
    fn pending_thermal_and_new_known_inputs_do_not_move_the_installed_sampler() {
        let mut replay = model();
        let mut old = ReplayRes(replay.0.clone());
        old.map.resources.retain(|node| {
            ![1, 2].contains(&node.zone_id) || node.resource_type != "geothermal_ore"
        });
        let old_known = regions::regions(&old);
        let mut meshes = Assets::<Mesh>::default();
        let handle = meshes.add(super::super::iso_world::public_baseline(&old.map));
        let mut applied = old_known.clone();
        // No patch is applied to this baseline drawable.
        for region in &mut applied {
            region.biome = Biome::IceSheet;
        }
        let installed = Arc::new(old.map.clone());
        publish(
            &replay,
            &handle,
            (Some(&Mesh3d(handle.clone()))).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: installed.clone(),
                key: (LayoutKey::new(&old)).clone(),
                applied: Arc::from(applied.as_slice()),
                foundation: None,
            })),
            &meshes,
            LayoutKey::new(&old),
            &applied,
        );
        let revision_before = revision(&replay);
        let p = Vec2::new(-132.0, -11.0);
        let allowed = regions::regions(&replay);
        let expected = ground_height_on_map(p, &applied, &old.map);
        let pending = ground_height_on_map(p, &allowed, &replay.map);
        assert!((pending - expected).abs() > 16.5);
        assert_eq!(visible_ground_height(p, &allowed, &replay), expected);
        // Changing live public data alone does not publish or advance revision.
        replay.generation += 1;
        assert_eq!(revision(&replay), revision_before);
        assert_eq!(visible_ground_height(p, &allowed, &replay), expected);
        assert!(Arc::ptr_eq(&inputs(&replay).unwrap().map, &installed));
    }

    #[test]
    fn restricted_permission_uses_applied_regions_and_reset_forgets_commander_surface() {
        let mut replay = model();
        let known = regions::regions(&replay);
        let mut meshes = Assets::<Mesh>::default();
        let handle = meshes.add(Cuboid::default());
        let key = LayoutKey::new(&replay);
        publish(
            &replay,
            &handle,
            (Some(&Mesh3d(handle.clone()))).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: Arc::new(replay.map.clone()),
                key: (key.clone()).clone(),
                applied: Arc::from(known.as_slice()),
                foundation: None,
            })),
            &meshes,
            key.clone(),
            &known,
        );
        let first = revision(&replay);
        let restricted = &known[..1];
        let p = known.last().unwrap().center;
        assert_eq!(
            visible_ground_height(p, restricted, &replay),
            ground_height_on_map(p, restricted, &replay.map)
        );
        // New biome/shape metadata supplied by a caller cannot deform the stored region.
        let mut newer = known.clone();
        newer[0].biome = Biome::VentField;
        newer[0].center += Vec2::splat(123.0);
        assert_eq!(
            visible_ground_height(p, &newer[..1], &replay),
            ground_height_on_map(p, restricted, &replay.map)
        );
        publish(
            &replay,
            &handle,
            (Some(&Mesh3d(handle.clone()))).zip(Some(&super::super::iso_world::PrimaryTerrain {
                map: Arc::new(replay.map.clone()),
                key: (key).clone(),
                applied: Arc::from(&known[..1]),
                foundation: None,
            })),
            &meshes,
            key,
            &known[..1],
        );
        assert!(revision(&replay) > first);
        replay.reset_keeping_tables();
        assert!(inputs(&replay).is_none());
        assert!(revision(&replay) > first);
        let mut app = App::new();
        app.insert_resource(replay);
        app.world_mut().run_system_once(clear).unwrap();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
    }
}

#[cfg(test)]
mod thermal_camera_regression {
    use super::super::iso_world::{public_baseline, terrain_bounds};
    use super::super::{landform_patch, regions};
    use super::*;
    use crate::camera::{CameraMode, CameraRig, IsoCamera};
    use crate::ego::{EYE_HEIGHT, EgoAt};
    use bevy::ecs::system::RunSystemOnce;
    use bevy::mesh::{Indices, VertexAttributeValues};
    use bevy::window::PrimaryWindow;

    #[test]
    fn pending_thermal_discovery_keeps_actual_camera_clearance_on_installed_triangle() {
        // Palette is global in production. Keep this fixture's deliberate
        // mode change out of unrelated concurrent private-view tests.
        const CHILD: &str = "THAW_INSTALLED_CAMERA_TEST_CHILD";
        if std::env::var_os(CHILD).is_none() {
            let output = std::process::Command::new(std::env::current_exe().unwrap())
                .env(CHILD, "1")
                .args(["--exact", "art::installed_terrain::thermal_camera_regression::pending_thermal_discovery_keeps_actual_camera_clearance_on_installed_triangle", "--nocapture"])
                .output().unwrap();
            let proof = String::from_utf8_lossy(&output.stdout);
            assert!(output.status.success()
                && proof.contains("running 1 test")
                && proof.contains("test art::installed_terrain::thermal_camera_regression::pending_thermal_discovery_keeps_actual_camera_clearance_on_installed_triangle ... ok")
                && proof.contains("test result: ok. 1 passed; 0 failed; 0 ignored;"),
                "{}{}", proof, String::from_utf8_lossy(&output.stderr));
            print!("{proof}");
            return;
        }
        crate::palette::set_isometric(true);
        let mut next = ReplayRes(Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        next.register::<InstalledTerrain>();
        let mut previous = ReplayRes(next.0.clone());
        previous
            .map
            .resources
            .retain(|n| !(n.zone_id == 1 || n.zone_id == 2) || n.resource_type != "geothermal_ore");
        let mut old_mesh = public_baseline(&previous.map);
        let new_mesh = public_baseline(&next.map);
        assert_eq!(old_mesh.indices(), new_mesh.indices());
        let old = old_mesh
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .as_float3()
            .unwrap();
        let new = new_mesh
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .as_float3()
            .unwrap();
        let (vertex, rise) = old
            .iter()
            .zip(new)
            .enumerate()
            .map(|(i, (a, b))| (i, b[1] - a[1]))
            .max_by(|a, b| a.1.total_cmp(&b.1))
            .unwrap();
        let min = old
            .iter()
            .zip(new)
            .map(|(a, b)| b[1] - a[1])
            .fold(f32::MAX, f32::min);
        let p = Vec2::new(old[vertex][0], old[vertex][2]);
        let (lo, hi) = terrain_bounds(&next.map);
        // Apply the same old known-patch position update as production update_world.
        let old_known = regions::regions(&previous);
        let patches: Vec<_> = landform_patch::visible(&old_known, &previous.map).collect();
        if let Some(VertexAttributeValues::Float32x3(positions)) =
            old_mesh.attribute_mut(Mesh::ATTRIBUTE_POSITION)
        {
            for v in positions {
                v[1] += landform_patch::delta(Vec2::new(v[0], v[2]), &patches);
            }
        }
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(CameraRig::new(CameraMode::Ego, 1.0, true))
            .insert_resource(next)
            .insert_resource(crate::overlay_fog::FogView {
                on: true,
                ..default()
            })
            .insert_resource(EgoAt {
                frac: (p - lo) / (hi - lo),
                heading_deg: 0.0,
                lift: 0.0,
                pitch_deg: 8.0,
            })
            .init_resource::<Assets<Mesh>>();
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        let camera = app
            .world_mut()
            .spawn((
                IsoCamera,
                Projection::Perspective(default()),
                Transform::default(),
            ))
            .id();
        let handle = app.world_mut().resource_mut::<Assets<Mesh>>().add(old_mesh);
        let root = app
            .world_mut()
            .spawn((
                Mesh3d(handle.clone()),
                super::super::iso_world::PrimaryTerrain {
                    map: Arc::new(previous.map.clone()),
                    key: LayoutKey::new(&previous),
                    applied: Arc::from(old_known.as_slice()),
                    foundation: None,
                },
                Transform::default(),
                Visibility::Inherited,
            ))
            .id();
        // Metadata alone must leave the old-sampler counterexample intact.
        publish(
            app.world().resource::<ReplayRes>(),
            &handle,
            None,
            app.world().resource::<Assets<Mesh>>(),
            LayoutKey::new(&previous),
            &old_known,
        );
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        app.world_mut()
            .run_system_once(crate::ego::fit_ego_camera)
            .unwrap();
        let uninstalled_camera = app.world().get::<Transform>(camera).unwrap().translation;
        let uninstalled_sample = super::super::iso_surface::ground_height_on_map(
            uninstalled_camera.xz(),
            &old_known,
            &previous.map,
        );
        assert!(
            uninstalled_camera.y - uninstalled_sample - EYE_HEIGHT > 16.5,
            "the same isolated production fixture must reproduce premature current-map sampling"
        );
        publish(
            app.world().resource::<ReplayRes>(),
            &handle,
            app.world().get::<Mesh3d>(root).zip(
                app.world()
                    .get::<super::super::iso_world::PrimaryTerrain>(root),
            ),
            app.world().resource::<Assets<Mesh>>(),
            LayoutKey::new(&previous),
            &old_known,
        );
        app.world_mut()
            .run_system_once(crate::ego::fit_ego_camera)
            .unwrap();
        let mesh = app
            .world()
            .resource::<Assets<Mesh>>()
            .get(&app.world().get::<Mesh3d>(root).unwrap().0)
            .unwrap();
        let positions = mesh
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .as_float3()
            .unwrap();
        let camera_at = app.world().get::<Transform>(camera).unwrap().translation;
        let actual_p = Vec2::new(camera_at.x, camera_at.z);
        let Some(Indices::U32(indices)) = mesh.indices() else {
            unreachable!()
        };
        let installed = indices
            .as_chunks::<3>()
            .0
            .iter()
            .find_map(|tri| {
                let v = [tri[0], tri[1], tri[2]].map(|i| Vec3::from_array(positions[i as usize]));
                let a = Vec2::new(v[0].x, v[0].z);
                let b = Vec2::new(v[1].x, v[1].z);
                let c = Vec2::new(v[2].x, v[2].z);
                let area = (b - a).perp_dot(c - a);
                if area.abs() < 1e-6 {
                    return None;
                }
                let wb = (actual_p - a).perp_dot(c - a) / area;
                let wc = (b - a).perp_dot(actual_p - a) / area;
                let wa = 1. - wb - wc;
                (wa.min(wb).min(wc) >= -1e-5).then_some(wa * v[0].y + wb * v[1].y + wc * v[2].y)
            })
            .unwrap();
        let camera_at = app.world().get::<Transform>(camera).unwrap().translation;
        let replay = app.world().resource::<ReplayRes>();
        let actual_p = Vec2::new(camera_at.x, camera_at.z);
        let known = regions::regions(replay);
        let current = super::super::iso_surface::visible_ground_height(actual_p, &known, replay);
        println!(
            "THERMAL_PENDING vertex={vertex} point={p:?} actual_point={actual_p:?} installed={installed} current_sampler={current} camera={camera_at:?} max_rise={rise} min_rise={min} actual_clearance={} expected_current_clearance={}",
            camera_at.y - installed,
            EYE_HEIGHT
        );
        assert!(
            rise > 16.5,
            "public thermal additions materially change primary height"
        );
        assert!((camera_at.y - (current + EYE_HEIGHT)).abs() < 0.01);
        assert!(
            (camera_at.y - installed - EYE_HEIGHT).abs() < 0.001,
            "the camera's actual installed triangle retains eye clearance during replacement"
        );
        assert!(
            camera_at.y > installed,
            "addition does not put this production camera under the old terrain"
        );
        let old_sampler =
            super::super::iso_surface::visible_ground_height(actual_p, &old_known, &previous);
        println!(
            "OLD_INSTALLED old_sampler={old_sampler} actual_mesh_height={installed} camera_excess_over_old_eye={}",
            camera_at.y - installed - EYE_HEIGHT
        );
        assert!(
            (old_sampler - installed).abs() < 0.001,
            "the actual installed old primary triangle matches its public sampler"
        );
    }
}

#[cfg(test)]
mod receipt_contact_regression {
    use super::*;
    use crate::replay::{Replay, ReplayRes};
    use thaw_protocol::seat::SeatServerMessage;
    fn check_contact(retained_old: bool) {
        let messages = crate::seat::fixtures::capture();
        let mut hello = messages
            .iter()
            .find_map(|m| {
                if let SeatServerMessage::Hello(h) = m {
                    Some(h.clone())
                } else {
                    None
                }
            })
            .unwrap();
        hello.arm.fogged = false;
        let mut obs = messages
            .iter()
            .find_map(|m| {
                if let SeatServerMessage::View(v) = m {
                    Some(v.obs.clone())
                } else {
                    None
                }
            })
            .unwrap();
        let (_, mut seat_world) = crate::seat::model::replay_from_hello(&hello);
        let mut replay = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        replay.register::<InstalledTerrain>();
        replay.map.resources.clear();
        obs.known_nodes.clear();
        obs.agent.location = None;
        obs.agent.zone = Some(1);
        obs.agent.position = Some(thaw_protocol::seat::SeatPoint { x: -120.0, y: 60.0 });
        for z in &mut obs.world {
            z.resources.clear();
        }
        obs.world[0].zone_id = Some(1);
        obs.world[0]
            .resources
            .push(thaw_protocol::seat::SeatNodeView {
                node_id: Some(1001),
                resource_type: Some("GeothermalOre".into()),
                quantity: Some(10.0),
                quality: Some(1.0),
                quantity_max: Some(10.0),
                regen_rate: None,
                accessible: true,
                gathered_by: None,
                opens_at_thaw: None,
                melts_at_thaw: None,
            });
        obs.agent.last_action_outcome = Some(
            serde_json::json!({"action_executed":{"action_type":"gather","target":1001},"outcome_tick":110,"result":"success"}),
        );
        crate::seat::model::grow_nodes(&mut replay, &obs);
        let live = ReplayRes(replay);
        let mut old = ReplayRes(live.0.clone());
        if retained_old {
            old.map.resources.clear();
        }
        let mut meshes = Assets::<Mesh>::default();
        let old_regions = super::super::regions::regions(&old);
        let old_map = Arc::new(old.map.clone());
        let mut baseline = super::super::terrain_prepare::BaselineBuilder::new(old_map.clone());
        while !baseline.step() {}
        let mut known = super::super::terrain_prepare::KnownBuilder::new(
            Arc::new(baseline.finish()),
            old_map,
            &old_regions,
            old_regions.clone(),
            vec![],
        );
        while !known.step() {}
        let handle = meshes.add(known.finish().build.mesh);
        let drawn = Mesh3d(handle.clone());
        let stamp = super::super::iso_world::PrimaryTerrain {
            map: Arc::new(old.map.clone()),
            key: LayoutKey::new(&old),
            applied: old_regions.clone().into(),
            foundation: None,
        };
        publish(
            &live,
            &handle,
            Some((&drawn, &stamp)),
            &meshes,
            LayoutKey::new(&old),
            &old_regions,
        );
        assert!(inputs(&live).is_some());
        let (frame, seat_frame) =
            crate::seat::model::frames_from_view(&live, &mut seat_world, &hello, 110, &obs);
        let actual = frame.agents[hello.seat as usize]
            .gather_receipt
            .as_ref()
            .unwrap()
            .surface
            .unwrap();
        let mut retained = live.0.clone();
        retained.frames = vec![frame.clone()];
        let fog =
            crate::seat::model::SeatFrames(vec![seat_frame]).fog_view(110.0, hello.seat as usize);
        let agent = &frame.agents[hello.seat as usize];
        let eye = Vec3::new(agent.x.unwrap(), crate::ego::EYE_HEIGHT, agent.y.unwrap());
        let expected =
            crate::fx::beats::gather_surface(&ReplayRes(retained), &fog, 1001, 110.0, eye, Vec2::X)
                .unwrap();
        eprintln!(
            "INTEGRATED_CONTACT actual={actual:?} retained_installed={expected:?} retained_old={retained_old} delta_world={}",
            actual.world.distance(expected.world)
        );
        assert_eq!(
            actual.world, expected.world,
            "frozen observed contact must remain on the installed ground while public replacement prepares"
        );
    }
    #[test]
    fn observed_contact_uses_retained_installed_height_during_public_discovery() {
        check_contact(true);
    }
    #[test]
    fn settled_contact_matches_actual_installed_constructor() {
        check_contact(false);
    }
}
