//! Live input captures must wait for the current first-person scene to load.
//! Generation markers belong to the actual near-field constructors, including
//! valid empty geometry. A zone marker cannot stand in for open ground.

use bevy::asset::{AssetId, VisitAssetDependencies};
use bevy::prelude::*;
use bevy::render::render_resource::{
    CachedPipeline, CachedPipelineState, ComputePipelineDescriptor, PipelineCache,
    PipelineDescriptor, SparseBufferUpdateJobs,
};
use bevy::render::renderer::RenderDevice;
use bevy::render::{ExtractSchedule, MainWorld, RenderApp};
use bevy::world_serialization::WorldAssetRoot;

use super::iso_thermal_material::ThermalTerrainMaterial;

#[derive(Component)]
pub struct GroundPrepared(pub u64);
#[derive(Component)]
pub struct ZonesPrepared(pub u64);

#[derive(Resource, Default)]
pub struct PlayerReadiness {
    generation: Option<u64>,
    complete_frames: u8,
    pipelines_ready: bool,
    pipeline_pending: Option<String>,
    disabled_sparse_pipelines: usize,
    last_wait: Option<String>,
}

impl PlayerReadiness {
    pub fn ready(&self) -> bool {
        self.complete_frames >= 3
    }

    fn observe(&mut self, generation: u64, complete: bool) {
        if self.generation != Some(generation) || !complete {
            self.complete_frames = 0;
        }
        self.generation = Some(generation);
        if complete {
            self.complete_frames = self.complete_frames.saturating_add(1);
        }
    }
}

pub fn register(app: &mut App) {
    app.init_resource::<PlayerReadiness>().add_systems(
        PostUpdate,
        update_readiness
            .after(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate)
            .before(crate::seat::controls::PlayerProbe)
            .run_if(|probe: Res<crate::seat::controls::UiProbe>| probe.0),
    );
    if let Some(render) = app.get_sub_app_mut(RenderApp) {
        render.add_systems(ExtractSchedule, report_pipelines);
    }
}

// Bevy 0.19 queues this placeholder even when the device cannot run sparse
// updates. Its buffers use full uploads instead. Match the complete descriptor
// and actual capability/job state so a missing shader for real work still fails.
fn disabled_sparse_update(
    descriptor: &PipelineDescriptor,
    storage_buffers: u32,
    sparse_jobs_empty: Option<bool>,
) -> bool {
    storage_buffers < 3
        && sparse_jobs_empty == Some(true)
        && matches!(
            descriptor,
            PipelineDescriptor::ComputePipelineDescriptor(compute)
                if **compute == (ComputePipelineDescriptor {
                    label: Some("sparse buffer update pipeline".into()),
                    ..default()
                })
        )
}

fn pipeline_status<'a>(
    pipelines: impl Iterator<Item = &'a CachedPipeline>,
    storage_buffers: u32,
    sparse_jobs_empty: Option<bool>,
) -> (bool, Option<String>, usize) {
    let mut any = false;
    let mut pending = None;
    let mut disabled = 0;
    let complete = pipelines.into_iter().all(|pipeline| {
        if disabled_sparse_update(&pipeline.descriptor, storage_buffers, sparse_jobs_empty) {
            disabled += 1;
            return true;
        }
        any = true;
        match &pipeline.state {
            CachedPipelineState::Ok(_) => true,
            state => {
                let state = match state {
                    CachedPipelineState::Queued => "queued".to_string(),
                    CachedPipelineState::Creating(_) => "creating".to_string(),
                    CachedPipelineState::Err(error) => {
                        format!("{error:?}").chars().take(768).collect()
                    }
                    CachedPipelineState::Ok(_) => unreachable!(),
                };
                let label = match &pipeline.descriptor {
                    PipelineDescriptor::RenderPipelineDescriptor(p) => &p.label,
                    PipelineDescriptor::ComputePipelineDescriptor(p) => &p.label,
                };
                pending = Some(format!("label={label:?} state={state}"));
                false
            }
        }
    });
    (complete && any, pending, disabled)
}

fn report_pipelines(
    mut main: ResMut<MainWorld>,
    pipelines: Res<PipelineCache>,
    device: Res<RenderDevice>,
    sparse_jobs: Option<Res<SparseBufferUpdateJobs>>,
) {
    if !main
        .get_resource::<crate::seat::controls::UiProbe>()
        .is_some_and(|p| p.0)
    {
        return;
    }
    if let Some(mut ready) = main.get_resource_mut::<PlayerReadiness>() {
        let storage_buffers = device.limits().max_storage_buffers_per_shader_stage;
        let sparse_jobs_empty = sparse_jobs.as_ref().map(|jobs| jobs.is_empty());
        (
            ready.pipelines_ready,
            ready.pipeline_pending,
            ready.disabled_sparse_pipelines,
        ) = pipeline_status(pipelines.pipelines(), storage_buffers, sparse_jobs_empty);
    }
}

fn image_ready(server: &AssetServer, images: &Assets<Image>, id: AssetId<Image>) -> bool {
    images.contains(id)
        && server
            .get_load_states(id)
            .is_none_or(|(state, _, recursive)| {
                matches!(state, bevy::asset::LoadState::Loaded)
                    && matches!(recursive, bevy::asset::RecursiveDependencyLoadState::Loaded)
            })
}

fn dependencies_ready(
    server: &AssetServer,
    images: &Assets<Image>,
    value: &impl VisitAssetDependencies,
) -> bool {
    let mut ready = true;
    value.visit_dependencies(&mut |id| {
        ready &= id.type_id() == std::any::TypeId::of::<Image>()
            && image_ready(server, images, id.typed::<Image>());
    });
    ready
}

fn thermal_material_ready(
    server: &AssetServer,
    images: &Assets<Image>,
    material: &ThermalTerrainMaterial,
) -> bool {
    // ExtendedMaterial's visitor does not enumerate its base or extension.
    // These are the five actual image bindings of the terrain shader.
    dependencies_ready(server, images, &material.base)
        && [
            &material.extension.layers_albedo,
            &material.extension.layers_normal,
            &material.extension.macro_noise,
            &material.extension.route_distance,
            &material.extension.coastal_face,
        ]
        .into_iter()
        .all(|image| image_ready(server, images, image.id()))
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn update_readiness(
    mut ready: ResMut<PlayerReadiness>,
    replay: Res<crate::replay::ReplayRes>,
    rig: Res<crate::camera::CameraRig>,
    state: Res<State<crate::live::ViewState>>,
    server: Res<AssetServer>,
    ground: Query<&GroundPrepared>,
    zones: Query<&ZonesPrepared>,
    roots: Query<&WorldAssetRoot, Without<super::presentation::StructureVariant>>,
    drawn: Query<(
        &Mesh3d,
        &InheritedVisibility,
        Option<&MeshMaterial3d<StandardMaterial>>,
        Option<&MeshMaterial3d<ThermalTerrainMaterial>>,
    )>,
    meshes: Res<Assets<Mesh>>,
    images: Res<Assets<Image>>,
    standard: Res<Assets<StandardMaterial>>,
    thermal: Option<Res<Assets<ThermalTerrainMaterial>>>,
    structures: Query<(&super::presentation::StructureVariants, &Visibility)>,
) {
    let generation = replay.generation;
    let constructors_ready =
        ground.iter().any(|p| p.0 == generation) && zones.iter().any(|p| p.0 == generation);
    let roots_ready = roots.iter().all(|root| {
        server
            .get_load_states(root.id())
            .is_some_and(|(state, _, recursive)| {
                matches!(state, bevy::asset::LoadState::Loaded)
                    && matches!(recursive, bevy::asset::RecursiveDependencyLoadState::Loaded)
            })
    });
    let mut any_mesh = false;
    let mut mesh_pending = None;
    let meshes_ready =
        drawn
            .iter()
            .filter(|(_, shown, _, _)| shown.get())
            .all(|(mesh, _, material, warm)| {
                any_mesh = true;
                let available = (material.is_some() || warm.is_some())
                    && meshes.contains(&mesh.0)
                    && material.is_none_or(|m| {
                        standard
                            .get(m.id())
                            .is_some_and(|m| dependencies_ready(&server, &images, m))
                    })
                    && warm.is_none_or(|m| {
                        thermal
                            .as_ref()
                            .and_then(|a| a.get(m.id()))
                            .is_some_and(|m| thermal_material_ready(&server, &images, m))
                    });
                if !available {
                    mesh_pending = Some(format!(
                        "{:?}: mesh={}, standard={}, thermal={}",
                        mesh.id(),
                        meshes.contains(&mesh.0),
                        material.is_some_and(|m| standard.get(m.id()).is_some()),
                        warm.is_some_and(|m| thermal
                            .as_ref()
                            .is_some_and(|a| a.get(m.id()).is_some()))
                    ));
                }
                available
            });
    let structures_ready = structures
        .iter()
        .all(|(s, v)| *v == Visibility::Hidden || s.settled);
    let complete = *state.get() == crate::live::ViewState::Ready
        && rig.mode.is_ego()
        && constructors_ready
        && roots_ready
        && meshes_ready
        && any_mesh
        && structures_ready
        && ready.pipelines_ready;
    ready.observe(generation, complete);
    if rig.mode.is_ego() && !complete {
        let wait = format!(
            "generation={generation} constructors={constructors_ready} roots={roots_ready} meshes={meshes_ready} any_mesh={any_mesh} structures={structures_ready} pipelines={} disabled_sparse_pipelines={} pipeline_pending={:?} mesh_pending={mesh_pending:?}",
            ready.pipelines_ready, ready.disabled_sparse_pipelines, ready.pipeline_pending
        );
        if ready.last_wait.as_ref() != Some(&wait) {
            info!("THAW_READY_WAIT {wait}");
            ready.last_wait = Some(wait);
        }
    } else {
        ready.last_wait = None;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_the_exact_disabled_sparse_placeholder_is_excluded() {
        use bevy::render::render_resource::BindGroupLayoutDescriptor;
        let placeholder = ComputePipelineDescriptor {
            label: Some("sparse buffer update pipeline".into()),
            ..default()
        };
        let descriptor = |p| PipelineDescriptor::ComputePipelineDescriptor(Box::new(p));
        for limit in [0, 2] {
            assert!(disabled_sparse_update(
                &descriptor(placeholder.clone()),
                limit,
                Some(true)
            ));
        }
        for (limit, jobs) in [(3, Some(true)), (0, Some(false)), (0, None)] {
            assert!(!disabled_sparse_update(
                &descriptor(placeholder.clone()),
                limit,
                jobs
            ));
        }
        let mut variants = Vec::new();
        let mut changed = placeholder.clone();
        changed.label = None;
        variants.push(changed);
        let mut changed = placeholder.clone();
        changed.label = Some("another compute pipeline".into());
        variants.push(changed);
        let mut changed = placeholder.clone();
        changed.layout = vec![BindGroupLayoutDescriptor::new("real layout", &[])];
        variants.push(changed);
        let mut changed = placeholder.clone();
        changed.immediate_size = 4;
        variants.push(changed);
        let mut changed = placeholder.clone();
        let mut shaders = Assets::<Shader>::default();
        changed.shader = shaders.add(Shader::from_wgsl("", "test compute"));
        variants.push(changed);
        let mut changed = placeholder.clone();
        changed.shader_defs = vec!["REAL_WORK".into()];
        variants.push(changed);
        let mut changed = placeholder.clone();
        changed.entry_point = Some("main".into());
        variants.push(changed);
        let mut changed = placeholder.clone();
        changed.zero_initialize_workgroup_memory = true;
        variants.push(changed);
        for changed in variants {
            assert!(!disabled_sparse_update(&descriptor(changed), 0, Some(true)));
        }
        assert!(!disabled_sparse_update(
            &PipelineDescriptor::RenderPipelineDescriptor(Box::new(
                bevy::render::render_resource::RenderPipelineDescriptor {
                    label: placeholder.label,
                    ..default()
                }
            )),
            0,
            Some(true)
        ));
    }

    #[test]
    fn empty_or_disabled_only_caches_and_real_pending_pipelines_are_not_ready() {
        let placeholder = CachedPipeline {
            descriptor: PipelineDescriptor::ComputePipelineDescriptor(Box::new(
                ComputePipelineDescriptor {
                    label: Some("sparse buffer update pipeline".into()),
                    ..default()
                },
            )),
            state: CachedPipelineState::Queued,
        };
        assert_eq!(
            pipeline_status(std::iter::empty(), 0, Some(true)),
            (false, None, 0)
        );
        assert_eq!(
            pipeline_status([&placeholder].into_iter(), 0, Some(true)),
            (false, None, 1)
        );
        let real_work = CachedPipeline {
            descriptor: PipelineDescriptor::RenderPipelineDescriptor(Box::default()),
            state: CachedPipelineState::Queued,
        };
        let (complete, pending, disabled) =
            pipeline_status([&placeholder, &real_work].into_iter(), 0, Some(true));
        assert!(!complete);
        assert!(pending.unwrap().contains("queued"));
        assert_eq!(disabled, 1);
        let (complete, pending, disabled) =
            pipeline_status([&placeholder].into_iter(), 3, Some(true));
        assert!(!complete);
        assert!(pending.unwrap().contains("sparse buffer update pipeline"));
        assert_eq!(disabled, 0);
        let shader_error = CachedPipeline {
            descriptor: PipelineDescriptor::ComputePipelineDescriptor(Box::default()),
            state: CachedPipelineState::Err(bevy::shader::ShaderCacheError::ShaderNotLoaded(
                Handle::<Shader>::default().id(),
            )),
        };
        let (complete, pending, disabled) =
            pipeline_status([&shader_error].into_iter(), 0, Some(true));
        assert!(!complete);
        assert!(pending.unwrap().contains("ShaderNotLoaded"));
        assert_eq!(disabled, 0);
    }

    #[test]
    fn a_replacement_or_lost_dependency_requires_three_new_complete_frames() {
        let mut ready = PlayerReadiness::default();
        for _ in 0..3 {
            ready.observe(8, true);
        }
        assert!(ready.ready());
        ready.observe(8, false);
        assert!(!ready.ready());
        for _ in 0..2 {
            ready.observe(8, true);
        }
        assert!(!ready.ready());
        ready.observe(8, true);
        assert!(ready.ready());
        ready.observe(9, true);
        assert!(!ready.ready());
    }

    #[test]
    fn real_mesh_texture_and_constructor_loss_cannot_leave_a_successful_probe() {
        use crate::camera::{CameraMode, CameraRig};
        use crate::live::ViewState;
        use crate::replay::{Replay, ReplayRes};
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, bevy::asset::AssetPlugin::default()));
        app.init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<Image>>()
            .init_resource::<Assets<StandardMaterial>>()
            .insert_resource(ReplayRes(Replay::default()))
            .insert_resource({
                let mut rig = CameraRig::default();
                rig.mode = CameraMode::Ego;
                rig
            })
            .insert_resource(State::new(ViewState::Ready))
            .insert_resource(PlayerReadiness {
                pipelines_ready: true,
                ..default()
            })
            .add_systems(Update, update_readiness);
        let mesh = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .add(Cuboid::default());
        let image = app
            .world_mut()
            .resource_mut::<Assets<Image>>()
            .add(Image::default());
        let material = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(StandardMaterial {
                base_color_texture: Some(image.clone()),
                ..default()
            });
        let entity = app
            .world_mut()
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(material),
                InheritedVisibility::VISIBLE,
            ))
            .id();
        app.world_mut().spawn(ZonesPrepared(0));
        for _ in 0..3 {
            app.update();
        }
        assert!(
            !app.world().resource::<PlayerReadiness>().ready(),
            "zone construction is not ground construction"
        );
        let ground = app.world_mut().spawn(GroundPrepared(0)).id();
        for _ in 0..3 {
            app.update();
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        let texture = app
            .world_mut()
            .resource_mut::<Assets<Image>>()
            .remove(image.id())
            .unwrap();
        app.update();
        assert!(
            !app.world().resource::<PlayerReadiness>().ready(),
            "unmanaged missing image is not loaded"
        );
        app.world_mut()
            .resource_mut::<Assets<Image>>()
            .insert(image.id(), texture)
            .unwrap();
        for _ in 0..3 {
            app.update();
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        let material = app
            .world_mut()
            .entity_mut(entity)
            .take::<MeshMaterial3d<StandardMaterial>>()
            .unwrap();
        app.update();
        assert!(
            !app.world().resource::<PlayerReadiness>().ready(),
            "a bare mesh is not a rendered material"
        );
        app.world_mut().entity_mut(entity).insert(material);
        for _ in 0..3 {
            app.update();
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        app.world_mut().despawn(ground);
        app.update();
        assert!(!app.world().resource::<PlayerReadiness>().ready());
        app.world_mut().spawn(GroundPrepared(0));
        app.world_mut().resource_mut::<ReplayRes>().generation = 1;
        for _ in 0..3 {
            app.update();
        }
        assert!(
            !app.world().resource::<PlayerReadiness>().ready(),
            "old generation markers do not complete a new scene"
        );
        app.world_mut().spawn((GroundPrepared(1), ZonesPrepared(1)));
        for _ in 0..3 {
            app.update();
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(mesh.id());
        app.update();
        assert!(!app.world().resource::<PlayerReadiness>().ready());
    }

    #[test]
    fn actual_near_field_constructors_survive_zone_markers_and_scene_reset() {
        use crate::camera::{CameraMode, CameraRig};
        use crate::replay::{Replay, ReplayRes};
        let mut app = App::new();
        let mut rig = CameraRig::default();
        rig.mode = CameraMode::Ego;
        app.insert_resource(rig)
            .insert_resource(ReplayRes(Replay::default()))
            .insert_resource(super::super::iso_horizon::FrozenTerrain(Handle::default()))
            .init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<StandardMaterial>>()
            .init_resource::<Assets<Image>>()
            .add_systems(
                Update,
                (
                    super::super::iso_eye_zone::spawn_eye_zones,
                    super::super::iso_eye_ground::spawn_eye_ground,
                )
                    .chain(),
            );
        // Another near-field entity existed before open ground was available.
        app.world_mut().spawn(super::super::iso_eye_ground::EyeOnly);
        app.update();
        assert_eq!(
            app.world_mut()
                .query::<&GroundPrepared>()
                .iter(app.world())
                .count(),
            1
        );
        assert_eq!(
            app.world_mut()
                .query::<&ZonesPrepared>()
                .iter(app.world())
                .count(),
            1
        );
        app.update();
        assert_eq!(
            app.world_mut()
                .query::<&GroundPrepared>()
                .iter(app.world())
                .count(),
            1
        );
        // Emulate the entities removed on exit from the loaded view.
        let owned: Vec<_> = app
            .world_mut()
            .query_filtered::<Entity, With<DespawnOnExit<crate::live::ViewState>>>()
            .iter(app.world())
            .collect();
        for entity in owned {
            app.world_mut().despawn(entity);
        }
        app.world_mut().resource_mut::<ReplayRes>().generation = 1;
        app.update();
        assert_eq!(
            app.world_mut()
                .query::<&GroundPrepared>()
                .iter(app.world())
                .map(|p| p.0)
                .collect::<Vec<_>>(),
            vec![1]
        );
        assert_eq!(
            app.world_mut()
                .query::<&ZonesPrepared>()
                .iter(app.world())
                .map(|p| p.0)
                .collect::<Vec<_>>(),
            vec![1]
        );
    }

    #[test]
    fn every_real_thermal_image_binding_must_survive_loss_and_recovery() {
        use super::super::iso_thermal_material::ThermalExtension;
        use crate::camera::{CameraMode, CameraRig};
        use crate::live::ViewState;
        use crate::replay::{Replay, ReplayRes};
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, bevy::asset::AssetPlugin::default()));
        let mut rig = CameraRig::default();
        rig.mode = CameraMode::Ego;
        app.init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<Image>>()
            .init_resource::<Assets<StandardMaterial>>()
            .init_resource::<Assets<ThermalTerrainMaterial>>()
            .insert_resource(ReplayRes(Replay::default()))
            .insert_resource(rig)
            .insert_resource(State::new(ViewState::Ready))
            .insert_resource(PlayerReadiness {
                pipelines_ready: true,
                ..default()
            })
            .add_systems(Update, update_readiness);
        let mesh = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .add(Cuboid::default());
        let images: Vec<_> = (0..6)
            .map(|_| {
                app.world_mut()
                    .resource_mut::<Assets<Image>>()
                    .add(Image::default())
            })
            .collect();
        let material = app
            .world_mut()
            .resource_mut::<Assets<ThermalTerrainMaterial>>()
            .add(ThermalTerrainMaterial {
                base: StandardMaterial {
                    base_color_texture: Some(images[0].clone()),
                    ..default()
                },
                extension: ThermalExtension {
                    layers_albedo: images[1].clone(),
                    layers_normal: images[2].clone(),
                    macro_noise: images[3].clone(),
                    route_distance: images[4].clone(),
                    coastal_face: images[5].clone(),
                    uniform: default(),
                },
            });
        app.world_mut().spawn((
            Mesh3d(mesh),
            MeshMaterial3d(material),
            InheritedVisibility::VISIBLE,
        ));
        app.world_mut().spawn((GroundPrepared(0), ZonesPrepared(0)));
        for _ in 0..3 {
            app.update();
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        for image in &images {
            let pixels = app
                .world_mut()
                .resource_mut::<Assets<Image>>()
                .remove(image.id())
                .unwrap();
            app.update();
            assert!(
                !app.world().resource::<PlayerReadiness>().ready(),
                "missing thermal shader image {:?}",
                image.id()
            );
            app.world_mut()
                .resource_mut::<Assets<Image>>()
                .insert(image.id(), pixels)
                .unwrap();
            for _ in 0..2 {
                app.update();
            }
            assert!(!app.world().resource::<PlayerReadiness>().ready());
            app.update();
            assert!(app.world().resource::<PlayerReadiness>().ready());
        }
    }
}
