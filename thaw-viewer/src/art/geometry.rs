//! Prepared public near-field geometry. Camera input only installs completed
//! meshes; it never runs a scatter constructor. The current map owns one set
//! of handles and at most two preparation jobs. Obsolete results are rejected.

use super::{
    iso_eye_ground::{EyeGround, EyeOnly, GroundBuilder},
    iso_eye_zone::{EyeZone, Layer, ZoneBuilder, ZoneDetail},
    iso_horizon::FrozenTerrain,
    regions::{self, Biome, Region},
};
use crate::{
    camera::CameraRig,
    live::ViewState,
    overlay_fog::FogView,
    replay::{MapData, ReplayRes},
};
use bevy::camera::visibility::RenderLayers;
use bevy::light::{NotShadowCaster, NotShadowReceiver};
use bevy::prelude::*;
use bevy::render::render_resource::SparseBufferUpdateJobs;
use bevy::render::render_resource::{CachedPipeline, CachedPipelineState, PipelineCache};
use bevy::render::{ExtractSchedule, MainWorld, RenderApp};
use std::collections::{BTreeMap, HashSet};

/// Every public input to the static terrain helpers. Resource positions and
/// resolved biomes belong to the separate detail keys below. A resource at
/// either reference vent can change mass_height even before its biome shows.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct LayoutKey {
    zones: Vec<(u32, u32, u32, bool)>,
    routes: Vec<(Option<u32>, [u32; 4])>,
    reference_vents: [bool; 2],
    patches: Vec<usize>,
}

impl LayoutKey {
    pub(crate) fn new(replay: &ReplayRes) -> Self {
        Self {
            zones: replay
                .map
                .zones
                .iter()
                .map(|z| (z.id, z.x.to_bits(), z.y.to_bits(), z.is_outpost))
                .collect(),
            routes: replay
                .map
                .routes
                .iter()
                .map(|r| {
                    (
                        r.id,
                        [
                            r.a[0].to_bits(),
                            r.a[1].to_bits(),
                            r.b[0].to_bits(),
                            r.b[1].to_bits(),
                        ],
                    )
                })
                .collect(),
            reference_vents: [1, 2].map(|zone| {
                replay
                    .map
                    .resources
                    .iter()
                    .any(|n| n.zone_id == zone && n.resource_type == "geothermal_ore")
            }),
            patches: super::landform_patch::visible_indices(&regions::regions(replay), &replay.map),
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
struct GroundKey {
    layout: LayoutKey,
    positions: Vec<[u32; 2]>,
    station: u64,
}
impl GroundKey {
    fn new(layout: &LayoutKey, map: &MapData) -> Self {
        let mut positions: Vec<_> = map
            .resources
            .iter()
            .filter_map(|n| n.position())
            .map(|p| [p.x.to_bits(), p.y.to_bits()])
            .collect();
        positions.sort_unstable();
        positions.dedup();
        Self {
            layout: layout.clone(),
            positions,
            station: 0,
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
struct ZoneKey {
    layout: LayoutKey,
    zone: u32,
    biome: u8,
    warm: Vec<(u32, bool)>,
    station: u64,
}
impl ZoneKey {
    fn new(layout: &LayoutKey, region: &Region, regions: &[Region]) -> Self {
        Self {
            layout: layout.clone(),
            zone: region.zone,
            biome: region.biome as u8,
            warm: regions
                .iter()
                .filter(|r| matches!(r.biome, Biome::VentField | Biome::MossHollow | Biome::Camp))
                .map(|r| (r.zone, r.biome == Biome::Camp))
                .collect(),
            station: 0,
        }
    }
}

#[derive(Clone, PartialEq, Eq)]
enum JobKey {
    Ground(GroundKey),
    Zone(ZoneKey),
}
enum Prepared {
    Ground(Box<EyeGround>),
    Zone(Box<ZoneDetail>),
}
struct GroundHandles {
    forms: Option<Handle<Mesh>>,
    ice: Option<Handle<Mesh>>,
}
struct ZoneHandles([Option<Handle<Mesh>>; 4]);
type SceneParts<'w, 's> = Query<
    'w,
    's,
    (
        Option<&'static Mesh3d>,
        Option<&'static MeshMaterial3d<StandardMaterial>>,
        Option<&'static MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>>,
        Option<&'static EyeZone>,
        Has<EyeOnly>,
        Option<&'static Visibility>,
    ),
    Or<(With<EyeOnly>, With<Mesh3d>)>,
>;
enum ExpectedMaterial<'a> {
    Standard(Option<&'a Handle<StandardMaterial>>),
    Thermal(Option<&'a Handle<super::iso_thermal_material::ThermalTerrainMaterial>>),
}

fn part_matches(
    parts: &SceneParts,
    entity: Entity,
    expected: &Option<Handle<Mesh>>,
    material: ExpectedMaterial,
    zone: Option<(u32, Layer)>,
) -> bool {
    let part = parts.get(entity);
    let Some(expected) = expected else {
        // A genuinely empty constructor layer needs no drawable or material.
        return part.is_err() || part.is_ok_and(|(mesh, _, _, _, _, _)| mesh.is_none());
    };
    let Ok((Some(mesh), standard, thermal, eye_zone, true, _)) = part else {
        return false;
    };
    mesh.0 == *expected
        && match material {
            ExpectedMaterial::Standard(expected) => {
                thermal.is_none()
                    && expected
                        .zip(standard)
                        .is_some_and(|(expected, actual)| actual.0 == *expected)
            }
            ExpectedMaterial::Thermal(expected) => {
                standard.is_none()
                    && expected
                        .zip(thermal)
                        .is_some_and(|(expected, actual)| actual.0 == *expected)
            }
        }
        && match (zone, eye_zone) {
            (None, None) => true,
            (Some((id, layer)), Some(actual)) => actual.zone == id && actual.layer == layer,
            _ => false,
        }
}

impl GroundHandles {
    fn matches(
        &self,
        slot: &GroundSlot,
        parts: &SceneParts,
        frozen: Option<&FrozenTerrain>,
        materials: &DetailMaterials,
    ) -> bool {
        part_matches(
            parts,
            slot.parts[0],
            &self.forms,
            ExpectedMaterial::Thermal(frozen.map(|f| &f.0)),
            None,
        ) && part_matches(
            parts,
            slot.parts[1],
            &self.ice,
            ExpectedMaterial::Standard(materials.ice.as_ref()),
            None,
        )
    }
}
impl ZoneHandles {
    fn matches(&self, slot: &ZoneSlot, parts: &SceneParts, materials: &DetailMaterials) -> bool {
        let layers = [Layer::Stones, Layer::Scuffs, Layer::Frost, Layer::Meltwater];
        self.0.iter().enumerate().all(|(index, mesh)| {
            part_matches(
                parts,
                slot.parts[index],
                mesh,
                ExpectedMaterial::Standard(materials.zones.as_ref().map(|m| &m[index])),
                Some((slot.zone, layers[index])),
            )
        })
    }
}
#[derive(Resource, Default)]
struct DetailMaterials {
    ice: Option<Handle<StandardMaterial>>,
    zones: Option<[Handle<StandardMaterial>; 4]>,
}

#[cfg(not(target_arch = "wasm32"))]
type Work = bevy::tasks::Task<Prepared>;
#[cfg(target_arch = "wasm32")]
enum Work {
    Ground(Box<GroundBuilder>),
    Zone(Box<ZoneBuilder>),
}

#[derive(Resource, Default)]
pub(crate) struct Geometry {
    generation: u64,
    session: Option<(Option<String>, String, Option<u64>)>,
    layout: Option<LayoutKey>,
    epoch: u64,
    ground: Option<(GroundKey, GroundHandles)>,
    zones: BTreeMap<u32, (ZoneKey, ZoneHandles)>,
    jobs: Vec<(JobKey, Work)>,
}

impl Geometry {
    fn update_keys(
        &mut self,
        replay: &ReplayRes,
        layout: LayoutKey,
        ground: &GroundKey,
        zones: &[ZoneKey],
    ) {
        let session = (
            replay.episode.run_id.clone(),
            replay.episode.config.clone(),
            replay.episode.seed,
        );
        let reset =
            self.session.as_ref() != Some(&session) || self.layout.as_ref() != Some(&layout);
        if self.generation != replay.generation || reset {
            // Public discovery changes the replay generation. Reinstall into
            // the new epoch, retaining only construction with identical inputs.
            self.epoch = self.epoch.wrapping_add(1);
            self.generation = replay.generation;
            if reset {
                self.ground = None;
                self.zones.clear();
            }
            self.session = Some(session);
            self.layout = Some(layout);
        }
        if self.ground.as_ref().is_some_and(|(key, _)| key != ground) {
            self.ground = None;
        }
        self.zones.retain(|_, (key, _)| zones.contains(key));
        // Running workers retain their bounded slots. Polling accepts only
        // results whose construction inputs still match the current keys.
    }
}

#[derive(Component)]
struct InstalledGround(GroundKey, u64);
#[derive(Component)]
struct InstalledZone(ZoneKey, u64);

/// Previous render frame's prepared asset IDs. Consumers must request
/// immutable new handles: changing an existing asset ID does not prove that
/// its new contents have replaced the previous GPU representation.
#[derive(Resource, Default)]
pub(crate) struct GpuAssets {
    meshes: HashSet<AssetId<Mesh>>,
    materials: HashSet<bevy::asset::UntypedAssetId>,
    images: HashSet<AssetId<Image>>,
    pub(crate) frame: u64,
    pipelines_idle: bool,
    compatible: HashSet<super::terrain_pipeline::Replacement>,
    requested: HashSet<super::terrain_pipeline::Replacement>,
    pub(super) camera: Option<crate::camera::CameraMode>,
}
impl GpuAssets {
    /// Submit this frame's actual old owner and immutable replacement IDs.
    /// Call again while pending; obsolete requests disappear at extraction.
    pub(crate) fn request_replacement(
        &mut self,
        replacement: super::terrain_pipeline::Replacement,
    ) {
        self.requested.insert(replacement);
    }
    pub(crate) fn replacement_ready(
        &self,
        replacement: &super::terrain_pipeline::Replacement,
    ) -> bool {
        self.frame != 0 && self.pipelines_idle && self.compatible.contains(replacement)
    }
    pub(crate) fn ready(
        &self,
        meshes: &[AssetId<Mesh>],
        materials: &[bevy::asset::UntypedAssetId],
        images: &[AssetId<Image>],
    ) -> bool {
        self.frame != 0
            && self.pipelines_idle
            && meshes.iter().all(|id| self.meshes.contains(id))
            && materials.iter().all(|id| self.materials.contains(id))
            && images.iter().all(|id| self.images.contains(id))
    }
}

/// A read-only renderer fact. False during preparation, a stale public key,
/// scene teardown, or pipeline compilation. No simulation state is added.
#[derive(Resource, Default)]
pub(crate) struct GeometryReadiness {
    generation: Option<u64>,
    geometry: bool,
    pipelines_idle: bool,
    complete_frames: u8,
    meshes: Vec<AssetId<Mesh>>,
    images: Vec<AssetId<Image>>,
}
impl GeometryReadiness {
    pub(crate) fn ready(&self) -> bool {
        self.geometry && self.complete_frames >= 3
    }

    pub(crate) fn ready_for(&self, generation: u64) -> bool {
        self.generation == Some(generation) && self.ready()
    }
}

#[derive(SystemSet, Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub(crate) struct GeometryReadinessUpdate;

#[derive(SystemSet, Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub(super) struct GeometryInstallation;

pub(crate) fn register(app: &mut App) {
    app.init_resource::<Geometry>()
        .init_resource::<GeometryReadiness>()
        .init_resource::<GpuAssets>()
        .init_resource::<DetailMaterials>()
        .init_resource::<super::iso_horizon::RingCache>()
        .add_systems(
            Update,
            prepare
                .after(crate::overlay_fog::FogCompute)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            Update,
            install
                .in_set(GeometryInstallation)
                .after(prepare)
                .before(super::iso_eye_ground::show_eye_ground)
                .before(super::iso_eye_zone::show_eye_zones)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(PostUpdate, readiness.in_set(GeometryReadinessUpdate));
    if let Some(render) = app.get_sub_app_mut(RenderApp) {
        render.add_systems(ExtractSchedule, report_pipelines);
    }
}

/// Bevy cannot use this single placeholder descriptor below three storage
/// buffers and instead uploads on the CPU. Every real compute/render shader
/// still blocks readiness. Shared by live probes and fixed capture settling.
pub(crate) fn pipeline_blocks_readiness(
    descriptor: &bevy::render::render_resource::PipelineDescriptor,
    storage_buffers_per_stage: u32,
    sparse_jobs_empty: Option<bool>,
) -> bool {
    use bevy::render::render_resource::{ComputePipelineDescriptor, PipelineDescriptor};
    let PipelineDescriptor::ComputePipelineDescriptor(compute) = descriptor else {
        return true;
    };
    !(storage_buffers_per_stage < 3
        && sparse_jobs_empty == Some(true)
        && **compute
            == (ComputePipelineDescriptor {
                label: Some("sparse buffer update pipeline".into()),
                ..default()
            }))
}
fn pipeline_entries_idle<'a>(
    pipelines: impl Iterator<Item = &'a CachedPipeline>,
    storage_limit: u32,
    sparse_jobs_empty: Option<bool>,
) -> bool {
    let mut any = false;
    let complete = pipelines.into_iter().all(|pipeline| {
        if !pipeline_blocks_readiness(&pipeline.descriptor, storage_limit, sparse_jobs_empty) {
            return true;
        }
        any = true;
        matches!(pipeline.state, CachedPipelineState::Ok(_))
    });
    complete && any
}

pub(crate) fn pipelines_idle(
    cache: &PipelineCache,
    storage_limit: u32,
    sparse_jobs_empty: Option<bool>,
) -> bool {
    // Permanent shader failures leave Bevy's waiting-ID set while retaining
    // Err in the processed cache. Inspect every state, not just waiting IDs.
    pipeline_entries_idle(cache.pipelines(), storage_limit, sparse_jobs_empty)
}

#[derive(bevy::ecs::system::SystemParam)]
struct CompiledPasses<'w> {
    sparse_jobs: Option<Res<'w, SparseBufferUpdateJobs>>,
    base: Option<Res<'w, bevy::pbr::SpecializedMaterialPipelineCache>>,
    prepass: Option<Res<'w, bevy::pbr::SpecializedPrepassMaterialPipelineCache>>,
    shadow: Option<Res<'w, bevy::pbr::SpecializedShadowMaterialPipelineCache>>,
}

fn report_pipelines(
    mut main: ResMut<MainWorld>,
    cache: Res<PipelineCache>,
    device: Res<bevy::render::renderer::RenderDevice>,
    meshes: Res<bevy::render::render_asset::RenderAssets<bevy::render::mesh::RenderMesh>>,
    images: Res<bevy::render::render_asset::RenderAssets<bevy::render::texture::GpuImage>>,
    materials: Res<
        bevy::render::erased_render_asset::ErasedRenderAssets<bevy::pbr::PreparedMaterial>,
    >,
    pipelines: CompiledPasses,
) {
    let camera = main.get_resource::<CameraRig>().map(|rig| rig.mode);
    if let Some(mut assets) = main.get_resource_mut::<GpuAssets>() {
        let replacements = std::mem::take(&mut assets.requested);
        assets.camera = camera;
        assets.compatible.clear();
        for replacement in replacements {
            if replacement.old_material.type_id() != replacement.new_material.type_id() {
                continue;
            }
            let (Some(old), Some(new), Some(old_material), Some(new_material)) = (
                meshes.get(replacement.old_mesh),
                meshes.get(replacement.new_mesh),
                materials.get(replacement.old_material),
                materials.get(replacement.new_material),
            ) else {
                continue;
            };
            if super::terrain_pipeline::same_specialization(
                old,
                new,
                &old_material.properties,
                &new_material.properties,
            ) && super::terrain_pipeline::owner_compiled(
                replacement.owner,
                &cache,
                pipelines.base.as_deref(),
                pipelines.prepass.as_deref(),
                pipelines.shadow.as_deref(),
            ) {
                assets.compatible.insert(replacement);
            }
        }
        assets.meshes.clear();
        assets.meshes.extend(
            meshes
                .iter()
                .filter(|(_, mesh)| mesh.vertex_count > 0)
                .map(|(id, _)| id),
        );
        assets.images.clear();
        assets.images.extend(images.iter().map(|(id, _)| id));
        assets.materials.clear();
        assets.materials.extend(materials.iter().map(|(id, _)| id));
        assets.pipelines_idle = pipelines_idle(
            &cache,
            device.limits().max_storage_buffers_per_shader_stage,
            pipelines.sparse_jobs.as_ref().map(|jobs| jobs.is_empty()),
        );
        assets.frame = assets.frame.wrapping_add(1).max(1);
    }
    if let Some(mut ready) = main.get_resource_mut::<GeometryReadiness>() {
        ready.pipelines_idle = pipelines_idle(
            &cache,
            device.limits().max_storage_buffers_per_shader_stage,
            pipelines.sparse_jobs.as_ref().map(|jobs| jobs.is_empty()),
        ) && ready.meshes.iter().all(|id| meshes.get(*id).is_some())
            && ready.images.iter().all(|id| images.get(*id).is_some());
    }
}

fn current_keys(replay: &ReplayRes) -> (LayoutKey, GroundKey, Vec<ZoneKey>) {
    let layout = LayoutKey::new(replay);
    let regions = regions::regions(replay);
    let mut ground = GroundKey::new(&layout, &replay.map);
    ground.station = super::station_layout::revision(replay);
    let zones = regions
        .iter()
        .map(|r| {
            let mut key = ZoneKey::new(&layout, r, &regions);
            key.station = ground.station;
            key
        })
        .collect();
    (layout, ground, zones)
}

fn prepare(
    mut cache: ResMut<Geometry>,
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut detail_materials: ResMut<DetailMaterials>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let (layout, ground, zones) = current_keys(&replay);
    cache.update_keys(&replay, layout, &ground, &zones);
    let mut index = 0;
    while index < cache.jobs.len() {
        let ready = poll(&mut cache.jobs[index].1);
        if let Some(result) = ready {
            let (key, _) = cache.jobs.remove(index);
            match (key, result) {
                (JobKey::Ground(key), Prepared::Ground(detail)) if key == ground => {
                    cache.ground = Some((
                        key,
                        GroundHandles {
                            forms: detail.forms.map(|m| meshes.add(m)),
                            ice: detail.ice.map(|m| meshes.add(m)),
                        },
                    ));
                }
                (JobKey::Zone(key), Prepared::Zone(detail)) if zones.contains(&key) => {
                    let handles = [detail.stones, detail.scuffs, detail.frost, detail.meltwater]
                        .map(|mesh| mesh.map(|m| meshes.add(m)));
                    cache.zones.insert(key.zone, (key, ZoneHandles(handles)));
                }
                _ => {}
            }
        } else {
            index += 1;
        }
    }
    // Publicly known zones precede optional prefetch, in map order. All map
    // zones are eventually prepared, so commander and repeat camera entry do
    // not defer a full synchronous build to the player's gesture.
    let candidates = std::iter::once(JobKey::Ground(ground.clone())).chain(
        zones
            .iter()
            .filter(|z| regions::region_known(&fog, z.zone))
            .chain(
                zones
                    .iter()
                    .filter(|z| !regions::region_known(&fog, z.zone)),
            )
            .cloned()
            .map(JobKey::Zone),
    );
    let regions = regions::regions(&replay);
    for key in candidates {
        if cache.jobs.len() >= 2 {
            break;
        }
        let cached = match &key {
            JobKey::Ground(k) => cache.ground.as_ref().is_some_and(|(old, _)| old == k),
            JobKey::Zone(k) => cache.zones.get(&k.zone).is_some_and(|(old, _)| old == k),
        };
        if !cached && !cache.jobs.iter().any(|(old, _)| old == &key) {
            let work = work(&key, &replay, &regions);
            cache.jobs.push((key, work));
        }
    }
    if cache
        .ground
        .as_ref()
        .is_some_and(|(_, handles)| handles.ice.is_some())
    {
        detail_materials.ice.get_or_insert_with(|| {
            materials.add(StandardMaterial {
                base_color: LinearRgba::rgb(0.20, 0.52, 0.85).into(),
                perceptual_roughness: 0.25,
                ..default()
            })
        });
    }
    if !cache.zones.is_empty() {
        detail_materials.zones.get_or_insert_with(|| {
            super::iso_eye_zone::detail_materials(&mut materials, &mut images)
        });
    }
}

pub(super) fn future_draws(
    world: &World,
    frozen: &Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
) -> Option<Vec<super::surface_layers::Draw>> {
    use super::surface_layers::Draw;
    if !world.get_resource::<CameraRig>()?.mode.is_ego() {
        return Some(vec![]);
    }
    let replay = world.resource::<ReplayRes>();
    let fog = world.resource::<FogView>();
    let cache = world.resource::<Geometry>();
    let material = world.resource::<DetailMaterials>();
    let (layout, ground, zones) = current_keys(replay);
    if cache.layout.as_ref() != Some(&layout) {
        return None;
    }
    let (key, handles) = cache.ground.as_ref()?;
    if key != &ground {
        return None;
    }
    let mut draws = vec![];
    if let Some(mesh) = &handles.forms {
        draws.push(Draw::thermal(mesh.clone(), frozen, world.resource())?);
    }
    if let Some(mesh) = &handles.ice {
        draws.push(Draw::standard(
            mesh.clone(),
            material.ice.as_ref()?,
            world.resource(),
            false,
            false,
        )?);
    }
    for key in zones
        .into_iter()
        .filter(|key| regions::region_known(fog, key.zone))
    {
        let (cached, handles) = cache.zones.get(&key.zone)?;
        if *cached != key {
            return None;
        }
        for (index, mesh) in handles.0.iter().enumerate() {
            if let Some(mesh) = mesh {
                draws.push(Draw::standard(
                    mesh.clone(),
                    &material.zones.as_ref()?[index],
                    world.resource(),
                    index != 0,
                    index != 0,
                )?);
            }
        }
    }
    Some(draws)
}

#[cfg(not(target_arch = "wasm32"))]
fn work(key: &JobKey, replay: &ReplayRes, regions: &[Region]) -> Work {
    let map = replay.map.clone();
    let station = super::station_layout::inputs(replay);
    let regions = regions.to_vec();
    let key = key.clone();
    bevy::tasks::AsyncComputeTaskPool::get().spawn(async move {
        match key {
            JobKey::Ground(_) => {
                let mut builder = GroundBuilder::new(map).with_station(station);
                while !builder.step() {}
                Prepared::Ground(Box::new(builder.finish()))
            }
            JobKey::Zone(key) => {
                let region = regions
                    .iter()
                    .find(|r| r.zone == key.zone)
                    .expect("public zone")
                    .clone();
                let mut builder = ZoneBuilder::new(region, regions, map).with_station(station);
                while !builder.step() {}
                Prepared::Zone(Box::new(builder.finish()))
            }
        }
    })
}
#[cfg(not(target_arch = "wasm32"))]
fn poll(work: &mut Work) -> Option<Prepared> {
    bevy::tasks::block_on(bevy::tasks::poll_once(work))
}

#[cfg(target_arch = "wasm32")]
fn work(key: &JobKey, replay: &ReplayRes, regions: &[Region]) -> Work {
    let map = &replay.map;
    let station = super::station_layout::inputs(replay);
    match key {
        JobKey::Ground(_) => Work::Ground(Box::new(
            GroundBuilder::new(map.clone()).with_station(station),
        )),
        JobKey::Zone(key) => Work::Zone(Box::new(
            ZoneBuilder::new(
                regions
                    .iter()
                    .find(|r| r.zone == key.zone)
                    .expect("public zone")
                    .clone(),
                regions.to_vec(),
                map.clone(),
            )
            .with_station(station),
        )),
    }
}
#[cfg(target_arch = "wasm32")]
fn poll(work: &mut Work) -> Option<Prepared> {
    // Each worker gets a small frame slice. A step is one cell, footprint,
    // or vertex, never a complete zone or map. No async executor can drain
    // the remaining work inside this frame on a browser's single thread.
    let start = bevy::platform::time::Instant::now();
    while start.elapsed().as_secs_f64() < 0.004 {
        let complete = match work {
            Work::Ground(b) => b.step(),
            Work::Zone(b) => b.step(),
        };
        if complete {
            let replacement = Work::Ground(Box::new(GroundBuilder::new(MapData::default())));
            return Some(match std::mem::replace(work, replacement) {
                Work::Ground(b) => Prepared::Ground(Box::new((*b).finish())),
                Work::Zone(b) => Prepared::Zone(Box::new((*b).finish())),
            });
        }
    }
    None
}

#[derive(Component, Clone)]
struct GroundSlot {
    epoch: u64,
    parts: [Entity; 2],
}
#[derive(Component, Clone)]
struct ZoneSlot {
    zone: u32,
    epoch: u64,
    parts: [Entity; 4],
}

fn ground_slot(commands: &mut Commands, epoch: u64) -> (Entity, GroundSlot) {
    let root = commands
        .spawn((
            DespawnOnExit(ViewState::Ready),
            Transform::default(),
            Visibility::Inherited,
        ))
        .id();
    let parts = std::array::from_fn(|_| {
        commands
            .spawn((
                EyeOnly,
                RenderLayers::layer(0),
                ChildOf(root),
                Transform::default(),
                Visibility::Hidden,
            ))
            .id()
    });
    let slot = GroundSlot { epoch, parts };
    commands.entity(root).insert(slot.clone());
    (root, slot)
}
fn zone_slot(commands: &mut Commands, zone: u32, epoch: u64) -> (Entity, ZoneSlot) {
    let root = commands
        .spawn((
            DespawnOnExit(ViewState::Ready),
            Transform::default(),
            Visibility::Inherited,
        ))
        .id();
    let layers = [Layer::Stones, Layer::Scuffs, Layer::Frost, Layer::Meltwater];
    let parts = std::array::from_fn(|index| {
        let mut entity = commands.spawn((
            EyeOnly,
            RenderLayers::layer(0),
            EyeZone {
                zone,
                layer: layers[index],
            },
            ChildOf(root),
            Transform::default(),
            Visibility::Hidden,
        ));
        if layers[index] != Layer::Stones {
            entity.insert((NotShadowCaster, NotShadowReceiver));
        }
        entity.id()
    });
    let slot = ZoneSlot { zone, epoch, parts };
    commands.entity(root).insert(slot.clone());
    (root, slot)
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn install(
    mut commands: Commands,
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    cache: Res<Geometry>,
    terrain: Option<Res<super::iso_world::IsoTerrain>>,
    fog: Res<FogView>,
    frozen: Option<Res<FrozenTerrain>>,
    mut detail_materials: ResMut<DetailMaterials>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
    grounds: Query<(Entity, &GroundSlot, Option<&InstalledGround>)>,
    zones: Query<(Entity, &ZoneSlot, Option<&InstalledZone>)>,
    parts: SceneParts,
    mut ready: ResMut<GeometryReadiness>,
) {
    // Same-session thermal preparation may change the public layout before
    // its new surface is renderable. Keep the previous installed detail
    // slots with that surface until the atomic primary replacement.
    if terrain
        .as_ref()
        .is_some_and(|terrain| terrain.layout() != &LayoutKey::new(&replay))
    {
        ready.complete_frames = 0;
        return;
    }
    for (root, slot, _) in &grounds {
        if slot.epoch != cache.epoch {
            commands.entity(root).despawn();
            ready.complete_frames = 0;
        }
    }
    for (root, slot, _) in &zones {
        if slot.epoch != cache.epoch {
            commands.entity(root).despawn();
            ready.complete_frames = 0;
        }
    }
    if !rig.mode.is_ego() {
        return;
    }
    let Some(frozen) = frozen else {
        return;
    };
    let (_, ground_key, zone_keys) = current_keys(&replay);
    // Empty slots have no drawable mesh. Allocate them once in public map
    // and layer order, so worker completion and later reveals cannot reorder
    // transparent marks or opaque detail. Installation never constructs a mesh.
    let (root, slot, installed) = grounds
        .iter()
        .find(|(_, slot, _)| slot.epoch == cache.epoch)
        .map(|(root, slot, installed)| (root, slot.clone(), installed.map(|old| old.0.clone())))
        .unwrap_or_else(|| {
            let (root, slot) = ground_slot(&mut commands, cache.epoch);
            (root, slot, None)
        });
    let ground_intact = cache.ground.as_ref().is_some_and(|(key, handles)| {
        *key == ground_key && handles.matches(&slot, &parts, Some(&frozen), &detail_materials)
    });
    if installed.as_ref() != Some(&ground_key) || !ground_intact {
        if let Some((key, handles)) = &cache.ground
            && *key == ground_key
        {
            if let Some(mesh) = &handles.forms {
                commands
                    .entity(slot.parts[0])
                    .remove::<MeshMaterial3d<StandardMaterial>>()
                    .insert((
                        EyeOnly,
                        Mesh3d(mesh.clone()),
                        MeshMaterial3d(frozen.0.clone()),
                    ));
            } else {
                commands.entity(slot.parts[0]).remove::<Mesh3d>();
            }
            if let Some(mesh) = &handles.ice {
                let material = detail_materials
                    .ice
                    .get_or_insert_with(|| {
                        materials.add(StandardMaterial {
                            base_color: LinearRgba::rgb(0.20, 0.52, 0.85).into(),
                            perceptual_roughness: 0.25,
                            ..default()
                        })
                    })
                    .clone();
                commands
                    .entity(slot.parts[1])
                    .remove::<MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>>()
                    .insert((EyeOnly, Mesh3d(mesh.clone()), MeshMaterial3d(material)));
            } else {
                commands.entity(slot.parts[1]).remove::<Mesh3d>();
            }
            commands
                .entity(root)
                .insert(InstalledGround(key.clone(), cache.epoch));
            ready.complete_frames = 0;
        } else if installed.is_some() {
            commands.entity(root).remove::<InstalledGround>();
            for part in slot.parts {
                commands.entity(part).remove::<Mesh3d>();
            }
            ready.complete_frames = 0;
        }
    }
    for key in zone_keys {
        let (root, slot, installed) = zones
            .iter()
            .find(|(_, slot, _)| slot.epoch == cache.epoch && slot.zone == key.zone)
            .map(|(root, slot, installed)| (root, slot.clone(), installed.map(|old| old.0.clone())))
            .unwrap_or_else(|| {
                let (root, slot) = zone_slot(&mut commands, key.zone, cache.epoch);
                (root, slot, None)
            });
        let intact = cache.zones.get(&key.zone).is_some_and(|(old, handles)| {
            *old == key && handles.matches(&slot, &parts, &detail_materials)
        });
        if installed.as_ref() == Some(&key) && intact {
            continue;
        }
        let required = regions::region_known(&fog, key.zone);
        if let Some((old, handles)) = cache.zones.get(&key.zone)
            && *old == key
        {
            let materials = detail_materials
                .zones
                .get_or_insert_with(|| {
                    super::iso_eye_zone::detail_materials(&mut materials, &mut images)
                })
                .clone();
            let layers = [Layer::Stones, Layer::Scuffs, Layer::Frost, Layer::Meltwater];
            for (((part, mesh), material), layer) in slot
                .parts
                .into_iter()
                .zip(&handles.0)
                .zip(materials)
                .zip(layers)
            {
                if let Some(mesh) = mesh {
                    commands
                        .entity(part)
                        .remove::<MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>>()
                        .insert((EyeOnly, EyeZone { zone: key.zone, layer }, Mesh3d(mesh.clone()), MeshMaterial3d(material)));
                } else {
                    commands.entity(part).remove::<Mesh3d>();
                }
            }
            commands
                .entity(root)
                .insert(InstalledZone(key, cache.epoch));
            if required {
                ready.complete_frames = 0;
            }
        } else if installed.is_some() {
            commands.entity(root).remove::<InstalledZone>();
            for part in slot.parts {
                commands.entity(part).remove::<Mesh3d>();
            }
            if required {
                ready.complete_frames = 0;
            }
        }
    }
}

type PrimaryDrawables<'w, 's> = Query<
    'w,
    's,
    (
        &'static Mesh3d,
        &'static super::iso_world::PrimaryTerrain,
        Option<&'static Visibility>,
        Option<&'static MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>>,
    ),
>;

/// Visibility of the actual public layer roots, independent of queue bookkeeping.
#[derive(bevy::ecs::system::SystemParam)]
struct PublicLayers<'w, 's> {
    replay: Res<'w, ReplayRes>,
    fog: Res<'w, FogView>,
    playback: Option<Res<'w, crate::playback::Playback>>,
    surface_preparation: Option<Res<'w, super::surface_prepare::SurfacePreparation>>,
    terrain: Option<Res<'w, super::iso_world::IsoTerrain>>,
    primary: PrimaryDrawables<'w, 's>,
    station_parts: Query<'w, 's, &'static Mesh3d>,
    station_anchors: Query<'w, 's, &'static GlobalTransform>,
    station_materials: Query<'w, 's, &'static MeshMaterial3d<StandardMaterial>>,
    dressing: Query<
        'w,
        's,
        (
            &'static super::iso_dressing::DressingZone,
            &'static Visibility,
        ),
    >,
    richness: Query<
        'w,
        's,
        (
            &'static super::iso_richness::ColonyZone,
            &'static Visibility,
        ),
    >,
    sites: Query<
        'w,
        's,
        (
            &'static super::iso_geothermal_site::GeothermalSite,
            &'static Visibility,
        ),
    >,
}
impl PublicLayers<'_, '_> {
    fn primary_valid(&self, meshes: &Assets<Mesh>) -> bool {
        self.terrain.as_ref().is_none_or(|terrain| {
            self.primary
                .single()
                .is_ok_and(|(mesh, source, visibility, material)| {
                    let known: Vec<_> = regions::regions(&self.replay)
                        .into_iter()
                        .filter(|region| regions::region_known(&self.fog, region.zone))
                        .collect();
                    visibility.is_some_and(|vis| *vis != Visibility::Hidden)
                        && mesh.0 == terrain.surface()
                        && &source.key == terrain.layout()
                        && terrain.layout() == &LayoutKey::new(&self.replay)
                        && super::installed_terrain::same_regions(&source.applied, &known)
                        && material.is_some_and(|material| material.0 == terrain.material())
                        && meshes
                            .get(&mesh.0)
                            .is_some_and(|mesh| mesh.count_vertices() > 0)
                })
        })
    }
    fn consistent(&self) -> bool {
        let matches = |required: bool, visibility: &Visibility| {
            required == (*visibility != Visibility::Hidden)
        };
        self.dressing.iter().all(|(zone, visibility)| {
            matches(regions::region_known(&self.fog, zone.zone()), visibility)
        }) && self.richness.iter().all(|(zone, visibility)| {
            matches(regions::region_known(&self.fog, zone.zone()), visibility)
        }) && self.sites.iter().all(|(site, visibility)| {
            matches(
                super::iso_geothermal_site::site_visible(&self.replay.map, &self.fog, site.zone()),
                visibility,
            )
        })
    }
}

fn thermal_images(
    material: &super::iso_thermal_material::ThermalTerrainMaterial,
    image_ids: &mut Vec<AssetId<Image>>,
) {
    use bevy::asset::VisitAssetDependencies;
    // ExtendedMaterial does not visit either its base or its extension.
    material.base.visit_dependencies(&mut |id| {
        if let Ok(id) = id.try_typed::<Image>() {
            image_ids.push(id);
        }
    });
    image_ids.extend([
        material.extension.layers_albedo.id(),
        material.extension.layers_normal.id(),
        material.extension.macro_noise.id(),
        material.extension.route_distance.id(),
        material.extension.coastal_face.id(),
    ]);
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn readiness(
    state: Res<State<ViewState>>,
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    cache: Res<Geometry>,
    grounds: Query<(&GroundSlot, &InstalledGround, &Visibility)>,
    zones: Query<(&ZoneSlot, &InstalledZone, &Visibility)>,
    detail: SceneParts,
    frozen: Option<Res<FrozenTerrain>>,
    detail_materials: Res<DetailMaterials>,
    meshes: Res<Assets<Mesh>>,
    materials: Res<Assets<StandardMaterial>>,
    thermal: Option<Res<Assets<super::iso_thermal_material::ThermalTerrainMaterial>>>,
    mut ready: ResMut<GeometryReadiness>,
    discovery: Option<Res<super::discovery::DiscoveryRefresh>>,
    public_layers: PublicLayers,
) {
    use bevy::asset::VisitAssetDependencies;
    // Waiting includes the web's raw-asset download. Terrain keys may read
    // and cache baked patches, so do not inspect geometry until Ready.
    if *state.get() != ViewState::Ready {
        ready.generation = None;
        ready.geometry = false;
        ready.pipelines_idle = false;
        ready.complete_frames = 0;
        ready.meshes.clear();
        ready.images.clear();
        return;
    }
    if ready.generation != Some(replay.generation) {
        ready.complete_frames = 0;
        ready.pipelines_idle = false;
        ready.generation = Some(replay.generation);
    }
    let mut mesh_ids = Vec::new();
    let mut image_ids = Vec::new();
    let mut drawable_assets = public_layers.primary_valid(&meshes);
    drawable_assets &= super::station_layout::drawable(
        super::presentation::station_layout().is_some() || super::basin::matches(&replay.map),
        &replay,
        &fog,
        &meshes,
        &public_layers.station_parts,
        &public_layers.station_anchors,
    );
    if let Some(layout) = super::station_layout::inputs(&replay) {
        for (owner, id) in layout.draw_meshes.iter() {
            mesh_ids.push(*id);
            let material = public_layers
                .station_materials
                .get(*owner)
                .ok()
                .and_then(|handle| materials.get(&handle.0));
            drawable_assets &= material.is_some();
            if let Some(material) = material {
                material.visit_dependencies(&mut |id| {
                    if let Ok(id) = id.try_typed::<Image>() {
                        image_ids.push(id);
                    }
                });
            }
        }
    }
    if let Some(terrain) = &public_layers.terrain {
        mesh_ids.push(terrain.surface().id());
        let material = thermal
            .as_ref()
            .and_then(|assets| assets.get(&terrain.material()));
        drawable_assets &= material.is_some();
        if let Some(material) = material {
            thermal_images(material, &mut image_ids);
        }
    }
    if rig.mode.is_ego() {
        let frame = public_layers
            .playback
            .as_ref()
            .and_then(|pb| replay.try_frame(pb.tick));
        for (mesh, material, thermal_handle, zone, eye_only, visibility) in &detail {
            if !eye_only {
                continue;
            }
            let Some(mesh) = mesh else {
                continue;
            };
            let required =
                zone.is_none_or(|zone| super::iso_eye_zone::layer_shows(&fog, frame, *zone));
            drawable_assets &=
                visibility.is_some_and(|vis| required == (*vis != Visibility::Hidden));
            if zone.is_some_and(|zone| !regions::region_known(&fog, zone.zone)) {
                continue;
            }
            mesh_ids.push(mesh.0.id());
            drawable_assets &= meshes.get(&mesh.0).is_some_and(|m| m.count_vertices() > 0);
            if let Some(handle) = material {
                drawable_assets &= materials.contains(&handle.0);
            }
            if let Some(material) = material.and_then(|h| materials.get(&h.0)) {
                material.visit_dependencies(&mut |id| {
                    if let Ok(id) = id.try_typed::<Image>() {
                        image_ids.push(id);
                    }
                });
            }
            if let Some(handle) = thermal_handle {
                drawable_assets &= thermal
                    .as_ref()
                    .is_some_and(|assets| assets.contains(&handle.0));
            }
            if let Some(material) =
                thermal_handle.and_then(|h| thermal.as_ref().and_then(|assets| assets.get(&h.0)))
            {
                thermal_images(material, &mut image_ids);
            }
        }
    }
    // Terrain/detail images intentionally retain only render-world data.
    // Their existence is validated by report_pipelines, not main Assets.
    mesh_ids.sort_unstable();
    image_ids.sort_unstable();
    image_ids.dedup();
    if ready.meshes != mesh_ids || ready.images != image_ids {
        ready.complete_frames = 0;
        ready.pipelines_idle = false;
        ready.meshes = mesh_ids;
        ready.images = image_ids;
    }
    let (_, ground, keys) = current_keys(&replay);
    ready.geometry = *state.get() == ViewState::Ready
        && cache.generation == replay.generation
        && discovery
            .as_ref()
            .is_none_or(|refresh| !refresh.required_pending(&fog))
        && public_layers
            .surface_preparation
            .as_ref()
            .is_none_or(|preparation| !preparation.pending())
        && drawable_assets
        && public_layers.consistent()
        && (!rig.mode.is_ego()
            || (cache.ground.as_ref().is_some_and(|(key, handles)| {
                *key == ground
                    && grounds.iter().any(|(slot, installed, visibility)| {
                        *visibility != Visibility::Hidden
                            && installed.0 == ground
                            && installed.1 == cache.epoch
                            && slot.epoch == cache.epoch
                            && handles.matches(slot, &detail, frozen.as_deref(), &detail_materials)
                    })
            }) && keys
                .iter()
                .filter(|key| regions::region_known(&fog, key.zone))
                .all(|key| {
                    cache.zones.get(&key.zone).is_some_and(|(cached, handles)| {
                        cached == key
                            && zones.iter().any(|(slot, installed, visibility)| {
                                *visibility != Visibility::Hidden
                                    && &installed.0 == key
                                    && installed.1 == cache.epoch
                                    && slot.epoch == cache.epoch
                                    && slot.zone == key.zone
                                    && handles.matches(slot, &detail, &detail_materials)
                            })
                    })
                })));
    if !ready.geometry || !ready.pipelines_idle {
        ready.complete_frames = 0;
    } else {
        ready.complete_frames = ready.complete_frames.saturating_add(1);
    }
}

#[cfg(test)]
pub(crate) fn mesh_bytes(mesh: &Mesh) -> Vec<u8> {
    let mut bytes = format!("{:?}:{:?}", mesh.primitive_topology(), mesh.indices()).into_bytes();
    for (attribute, values) in mesh.attributes() {
        bytes.extend_from_slice(format!("{attribute:?}").as_bytes());
        bytes.extend_from_slice(values.get_bytes());
    }
    bytes
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;
    use crate::camera::CameraMode;
    use crate::overlay_fog::FogState;
    use crate::replay::{Replay, SAMPLE_REPLAY};
    use bevy::render::render_resource::{
        BindGroupLayoutDescriptor, ComputePipelineDescriptor, PipelineDescriptor,
    };

    #[test]
    fn loading_readiness_does_not_initialize_raw_terrain_patches() {
        // A cold process detects premature initialization even if other
        // constructor tests have already populated the process-wide cache.
        const CHILD: &str = "THAW_LOADING_READINESS_TEST_CHILD";
        const CASE: &str =
            "art::geometry::tests::loading_readiness_does_not_initialize_raw_terrain_patches";
        if std::env::var_os(CHILD).is_none() {
            let output = std::process::Command::new(std::env::current_exe().unwrap())
                .env(CHILD, "1")
                .args(["--exact", CASE, "--nocapture"])
                .output()
                .unwrap();
            let proof = String::from_utf8_lossy(&output.stdout);
            assert!(
                output.status.success()
                    && proof.contains("running 1 test")
                    && proof.contains(&format!("test {CASE} ... ok"))
                    && proof.contains("test result: ok. 1 passed; 0 failed; 0 ignored;"),
                "{}{}",
                proof,
                String::from_utf8_lossy(&output.stderr)
            );
            print!("{proof}");
            return;
        }
        assert!(!super::super::landform_patch::patches_initialized());
        let mut app = App::new();
        app.insert_resource(sample())
            .insert_resource(State::new(ViewState::Waiting))
            .init_resource::<CameraRig>()
            .init_resource::<FogView>()
            .init_resource::<Geometry>()
            .init_resource::<DetailMaterials>()
            .init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<StandardMaterial>>()
            .init_resource::<GeometryReadiness>()
            .add_systems(PostUpdate, readiness);
        let seed_previous_ready = |app: &mut App| {
            let mut ready = app.world_mut().resource_mut::<GeometryReadiness>();
            ready.geometry = true;
            ready.pipelines_idle = true;
            ready.complete_frames = 3;
            ready.meshes.push(Handle::<Mesh>::default().id());
            ready.images.push(Handle::<Image>::default().id());
        };
        seed_previous_ready(&mut app);
        app.update();
        assert!(
            !super::super::landform_patch::patches_initialized(),
            "loading must not initialize the raw terrain cache"
        );
        let ready = app.world().resource::<GeometryReadiness>();
        assert!(!ready.ready());
        assert!(!ready.pipelines_idle);
        assert_eq!(ready.complete_frames, 0);
        assert!(ready.meshes.is_empty() && ready.images.is_empty());

        app.insert_resource(State::new(ViewState::Ready));
        app.update();
        assert!(super::super::landform_patch::patches_initialized());
        assert!(!app.world().resource::<GeometryReadiness>().ready());
        app.insert_resource(State::new(ViewState::Waiting));
        seed_previous_ready(&mut app);
        app.update();
        let ready = app.world().resource::<GeometryReadiness>();
        assert!(!ready.ready());
        assert!(!ready.pipelines_idle);
        assert!(ready.meshes.is_empty() && ready.images.is_empty());
    }

    #[test]
    fn publication_rejects_removed_or_empty_cpu_mesh_despite_previous_gpu_facts() {
        use super::super::{surface_layers, terrain_pipeline::Replacement};
        let mut world = World::new();
        let mut meshes = Assets::<Mesh>::default();
        let original = Mesh::from(Cuboid::default());
        let old = meshes.add(original.clone());
        let new = meshes.add(original.clone());
        let mut materials = Assets::<StandardMaterial>::default();
        let material = materials.add(StandardMaterial::default());
        let draw = surface_layers::Draw::standard(new.clone(), &material, &materials, false, false)
            .unwrap();
        world.insert_resource(meshes);
        world.insert_resource(materials);
        let owner = world
            .spawn((Mesh3d(old.clone()), MeshMaterial3d(material.clone())))
            .id();
        let replacement = Replacement {
            owner,
            old_mesh: old.id(),
            new_mesh: new.id(),
            old_material: material.id().untyped(),
            new_material: material.id().untyped(),
        };
        // A completed prior report remains present when the current CPU asset
        // is removed. The production handoff must reject that stale proof.
        world.insert_resource(GpuAssets {
            meshes: HashSet::from([new.id()]),
            materials: HashSet::from([material.id().untyped()]),
            frame: 1,
            pipelines_idle: true,
            compatible: HashSet::from([replacement]),
            ..default()
        });
        assert!(surface_layers::uploaded(
            &mut world,
            std::slice::from_ref(&draw),
            &[]
        ));
        world
            .resource_mut::<Assets<Mesh>>()
            .remove(new.id())
            .unwrap();
        assert!(!surface_layers::uploaded(
            &mut world,
            std::slice::from_ref(&draw),
            &[]
        ));
        world
            .resource_mut::<Assets<Mesh>>()
            .insert(new.id(), original)
            .unwrap();
        assert!(surface_layers::uploaded(
            &mut world,
            std::slice::from_ref(&draw),
            &[]
        ));
        world
            .resource_mut::<Assets<Mesh>>()
            .insert(
                new.id(),
                Mesh::new(bevy::mesh::PrimitiveTopology::TriangleList, default()),
            )
            .unwrap();
        assert!(!surface_layers::uploaded(&mut world, &[draw], &[]));
    }

    fn sample() -> ReplayRes {
        ReplayRes(Replay::from_json(SAMPLE_REPLAY).unwrap())
    }

    #[test]
    fn old_primary_stays_sampleable_but_cannot_complete_a_new_layout() {
        use bevy::ecs::system::RunSystemOnce;
        fn valid(layers: PublicLayers, meshes: Res<Assets<Mesh>>) -> bool {
            layers.primary_valid(&meshes)
        }
        let mut app = world();
        assert!(app.world_mut().run_system_once(valid).unwrap());
        let handle = app
            .world()
            .resource::<super::super::iso_world::IsoTerrain>()
            .surface();
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            let mut node = replay.map.resources[0].clone();
            node.id = 456789;
            node.zone_id = 1;
            node.resource_type = "geothermal_ore".into();
            replay.map.resources.push(node);
            replay.generation += 1;
        }
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert!(
            super::super::installed_terrain::inputs(app.world().resource::<ReplayRes>()).is_some(),
            "actual old terrain remains usable while preparing its replacement"
        );
        assert!(app.world().resource::<Assets<Mesh>>().contains(&handle));
        assert!(
            !app.world_mut().run_system_once(valid).unwrap(),
            "current-layout readiness must not depend only on a retained pending flag"
        );
    }

    #[test]
    fn changed_layout_keeps_actual_detail_slots_until_primary_replacement() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = world();
        let replay = app.world().resource::<ReplayRes>();
        let (layout, ground, zones) = current_keys(replay);
        let mesh = app
            .world()
            .resource::<super::super::iso_world::IsoTerrain>()
            .surface();
        let mut cache = Geometry {
            layout: Some(layout),
            session: Some((
                replay.episode.run_id.clone(),
                replay.episode.config.clone(),
                replay.episode.seed,
            )),
            epoch: 9,
            ground: Some((
                ground,
                GroundHandles {
                    forms: Some(mesh.clone()),
                    ice: None,
                },
            )),
            ..default()
        };
        for key in zones {
            cache.zones.insert(
                key.zone,
                (
                    key,
                    ZoneHandles(std::array::from_fn(|_| Some(mesh.clone()))),
                ),
            );
        }
        app.insert_resource(cache)
            .init_resource::<GeometryReadiness>()
            .init_resource::<DetailMaterials>();
        let mut rig = CameraRig::default();
        rig.mode = CameraMode::Ego;
        app.insert_resource(rig);
        app.world_mut().run_system_once(install).unwrap();
        let mut parts = app
            .world_mut()
            .query_filtered::<(Entity, &Mesh3d), With<EyeOnly>>();
        let before: Vec<_> = parts
            .iter(app.world())
            .map(|(entity, mesh)| (entity, mesh.0.id()))
            .collect();
        assert!(
            !before.is_empty(),
            "production install must create real detail drawables"
        );
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            let mut node = replay.map.resources[0].clone();
            node.id = 123456;
            node.zone_id = 1;
            node.resource_type = "geothermal_ore".into();
            replay.map.resources.push(node);
            replay.generation += 1;
        }
        app.world_mut().run_system_once(prepare).unwrap();
        assert_eq!(app.world().resource::<Geometry>().epoch, 10);
        assert!(
            !app.world().resource::<Geometry>().jobs.is_empty(),
            "production replacement must be queued"
        );
        app.world_mut().run_system_once(install).unwrap();
        let after: Vec<_> = parts
            .iter(app.world())
            .map(|(entity, mesh)| (entity, mesh.0.id()))
            .collect();
        assert_eq!(
            before, after,
            "pending geometry cannot tear down old surface-compatible detail"
        );
        assert_eq!(
            app.world()
                .resource::<super::super::iso_world::IsoTerrain>()
                .surface(),
            mesh
        );
        assert_eq!(
            app.world().resource::<GeometryReadiness>().complete_frames,
            0
        );
    }

    #[test]
    fn upload_facts_reject_unreported_new_handles_and_missing_dependencies() {
        let mut meshes = Assets::<Mesh>::default();
        let mesh = || {
            Mesh::new(
                bevy::mesh::PrimitiveTopology::TriangleList,
                bevy::asset::RenderAssetUsages::default(),
            )
        };
        let old = meshes.add(mesh());
        let new = meshes.add(mesh());
        let material = Assets::<StandardMaterial>::default().add(StandardMaterial::default());
        let image = Assets::<Image>::default().add(Image::default());
        let requested = [new.id()];
        let materials = [material.id().untyped()];
        let images = [image.id()];
        let mut facts = GpuAssets::default();
        assert!(!facts.ready(&[], &[], &[]));
        facts.frame = 1;
        facts.pipelines_idle = true;
        facts.meshes.insert(old.id());
        facts.materials.extend(materials);
        facts.images.extend(images);
        assert!(
            !facts.ready(&requested, &materials, &images),
            "old upload cannot fulfill a new handle"
        );
        facts.meshes.insert(new.id());
        assert!(facts.ready(&requested, &materials, &images));
        facts.materials.clear();
        assert!(!facts.ready(&requested, &materials, &images));
        facts.materials.extend(materials);
        facts.images.clear();
        assert!(!facts.ready(&requested, &materials, &images));
        facts.images.extend(images);
        facts.pipelines_idle = false;
        assert!(!facts.ready(&requested, &materials, &images));
    }

    fn world() -> App {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<crate::focus::Focus>()
            .init_resource::<super::super::beasts::FaunaHistory>()
            .init_resource::<super::super::fauna_footprint::Footprints>();
        app.world_mut()
            .run_system_once(super::super::installed_terrain::register)
            .unwrap();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert!(
            super::super::installed_terrain::inputs(app.world().resource::<ReplayRes>()).is_some()
        );
        app
    }

    #[test]
    fn removed_primary_with_changed_fog_clears_installed_snapshot() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = world();
        let surface = app
            .world()
            .resource::<super::super::iso_world::IsoTerrain>()
            .surface();
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(&surface);
        app.world_mut().resource_mut::<FogView>().on = true;
        let zones: Vec<_> = app
            .world()
            .resource::<ReplayRes>()
            .map
            .zones
            .iter()
            .map(|z| z.id)
            .collect();
        for zone in zones {
            app.world_mut()
                .resource_mut::<FogView>()
                .zones
                .insert(zone, FogState::Never);
        }
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let retained = super::super::installed_terrain::inputs(app.world().resource::<ReplayRes>());
        assert!(
            retained.is_none(),
            "removed actual mesh must clear installed snapshot even when fog knowledge changed"
        );
    }

    #[test]
    fn hidden_actual_primary_rejects_validity() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = world();
        let entity = app
            .world_mut()
            .query_filtered::<Entity, With<super::super::iso_world::PrimaryTerrain>>()
            .single(app.world())
            .unwrap();
        app.world_mut()
            .entity_mut(entity)
            .insert(Visibility::Hidden);
        let valid = app
            .world_mut()
            .run_system_once(|layers: PublicLayers, meshes: Res<Assets<Mesh>>| {
                layers.primary_valid(&meshes)
            })
            .unwrap();
        assert!(!valid, "hidden actual primary must not be ready");
    }

    #[test]
    fn hidden_required_eye_detail_rejects_readiness() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = lifecycle_app();
        app.update();
        app.world_mut()
            .run_system_once(super::super::iso_eye_zone::show_eye_zones)
            .unwrap();
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        let entity = app
            .world_mut()
            .query_filtered::<(Entity, &EyeZone), With<Mesh3d>>()
            .iter(app.world())
            .find(|(_, zone)| zone.layer == Layer::Stones)
            .map(|(entity, _)| entity)
            .unwrap();
        app.world_mut()
            .entity_mut(entity)
            .insert(Visibility::Hidden);
        app.world_mut().run_system_once(readiness).unwrap();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "required hidden eye detail must not stay ready"
        );
    }

    #[test]
    fn eye_layer_visibility_matches_thaw_fog_and_parent_roots() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = lifecycle_app();
        app.insert_resource(crate::playback::Playback {
            tick: 0.0,
            playing: false,
            speed_idx: 0,
            following: false,
        });
        app.update();
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        // Both displayed and deliberately hidden thaw layers use the exact
        // production show policy. Concealing or exposing either is invalid.
        let parts: Vec<_> = app
            .world_mut()
            .query_filtered::<(Entity, &EyeZone, &Visibility), With<Mesh3d>>()
            .iter(app.world())
            .map(|(e, z, v)| (e, *z, *v))
            .collect();
        assert_eq!(parts.len(), 4);
        for (entity, _, previous) in &parts {
            app.world_mut()
                .entity_mut(*entity)
                .insert(if *previous == Visibility::Hidden {
                    Visibility::Inherited
                } else {
                    Visibility::Hidden
                });
            app.world_mut().run_system_once(readiness).unwrap();
            assert!(!app.world().resource::<GeometryReadiness>().ready());
            app.world_mut().entity_mut(*entity).insert(*previous);
            settle(&mut app);
            assert!(app.world().resource::<GeometryReadiness>().ready());
        }
        for (entity, _, previous) in app
            .world_mut()
            .query_filtered::<(Entity, &Visibility), Or<(With<InstalledGround>, With<InstalledZone>)>>()
            .iter(app.world())
            .map(|(e, v)| (e, (), *v))
            .collect::<Vec<_>>()
        {
            app.world_mut()
                .entity_mut(entity)
                .insert(Visibility::Hidden);
            app.world_mut().run_system_once(readiness).unwrap();
            assert!(
                !app.world().resource::<GeometryReadiness>().ready(),
                "a hidden required parent conceals its descendants"
            );
            app.world_mut().entity_mut(entity).insert(previous);
            settle(&mut app);
            assert!(app.world().resource::<GeometryReadiness>().ready());
        }
        let (entity, zone, _) = parts[0];
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(zone.zone, FogState::Never);
        app.update();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "changed required upload set resets settled readiness"
        );
        settle(&mut app);
        assert!(
            app.world().resource::<GeometryReadiness>().ready(),
            "forbidden detail is legitimately hidden"
        );
        app.world_mut()
            .entity_mut(entity)
            .insert(Visibility::Inherited);
        app.world_mut().run_system_once(readiness).unwrap();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "unknown but drawn detail is not complete"
        );
        app.world_mut()
            .run_system_once(super::super::iso_eye_zone::show_eye_zones)
            .unwrap();
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
    }

    #[test]
    fn actual_public_layer_visibility_must_match_current_permission() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<crate::focus::Focus>()
            .init_resource::<super::super::beasts::FaunaHistory>()
            .init_resource::<super::super::fauna_footprint::Footprints>();
        app.world_mut()
            .run_system_once(super::super::installed_terrain::register)
            .unwrap();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let check = |layers: PublicLayers, meshes: Res<Assets<Mesh>>| {
            layers.consistent() && layers.primary_valid(&meshes)
        };
        assert!(app.world_mut().run_system_once(check).unwrap());
        let root = app
            .world_mut()
            .query_filtered::<Entity, With<super::super::iso_richness::ColonyZone>>()
            .iter(app.world())
            .next()
            .expect("actual richness builder emits known decoration");
        app.world_mut().entity_mut(root).insert(Visibility::Hidden);
        assert!(
            !app.world_mut().run_system_once(check).unwrap(),
            "finished bookkeeping cannot accept a hidden known root"
        );
        app.world_mut()
            .entity_mut(root)
            .insert(Visibility::Inherited);
        assert!(app.world_mut().run_system_once(check).unwrap());
        app.world_mut().resource_mut::<FogView>().on = true;
        let zones: Vec<_> = app
            .world()
            .resource::<ReplayRes>()
            .map
            .zones
            .iter()
            .map(|z| z.id)
            .collect();
        for zone in zones {
            app.world_mut()
                .resource_mut::<FogView>()
                .zones
                .insert(zone, FogState::Never);
        }
        app.update();
        app.update();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert!(
            app.world_mut().run_system_once(check).unwrap(),
            "unknown roots stay hidden without delaying completeness"
        );
        app.world_mut()
            .entity_mut(root)
            .insert(Visibility::Inherited);
        assert!(
            !app.world_mut().run_system_once(check).unwrap(),
            "a visible forbidden root is also incomplete"
        );
        app.world_mut().entity_mut(root).insert(Visibility::Hidden);
        assert!(app.world_mut().run_system_once(check).unwrap());
        let primary = app
            .world_mut()
            .query_filtered::<Entity, With<super::super::iso_world::PrimaryTerrain>>()
            .single(app.world())
            .unwrap();
        app.world_mut().entity_mut(primary).remove::<Mesh3d>();
        assert!(
            !app.world_mut().run_system_once(check).unwrap(),
            "a missing actual primary is not a complete renderer"
        );
    }

    #[test]
    fn unused_sparse_placeholder_requires_its_complete_descriptor_and_empty_jobs() {
        let descriptor = || ComputePipelineDescriptor {
            label: Some("sparse buffer update pipeline".into()),
            ..default()
        };
        for limit in [0, 1, 2, 3, 8] {
            for jobs in [None, Some(false), Some(true)] {
                assert_eq!(
                    pipeline_blocks_readiness(
                        &PipelineDescriptor::ComputePipelineDescriptor(Box::new(descriptor())),
                        limit,
                        jobs,
                    ),
                    limit >= 3 || jobs != Some(true)
                );
            }
        }
        let mutations: [fn(&mut ComputePipelineDescriptor); 7] = [
            |c| c.label = Some("another missing compute shader".into()),
            |c| {
                c.shader = bevy::asset::uuid_handle!("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa");
            },
            |c| c.layout.push(BindGroupLayoutDescriptor::new("real", &[])),
            |c| c.entry_point = Some("real_work".into()),
            |c| c.shader_defs.push("REAL_WORK".into()),
            |c| c.immediate_size = 4,
            |c| c.zero_initialize_workgroup_memory = !c.zero_initialize_workgroup_memory,
        ];
        for mutate in mutations {
            let mut compute = descriptor();
            mutate(&mut compute);
            assert!(pipeline_blocks_readiness(
                &PipelineDescriptor::ComputePipelineDescriptor(Box::new(compute)),
                0,
                Some(true),
            ));
        }
        assert!(pipeline_blocks_readiness(
            &PipelineDescriptor::RenderPipelineDescriptor(Box::default()),
            0,
            Some(true),
        ));
    }

    #[test]
    fn empty_caches_and_permanent_errors_do_not_establish_renderer_readiness() {
        assert!(!pipeline_entries_idle(std::iter::empty(), 0, Some(true)));
        let placeholder = CachedPipeline {
            descriptor: PipelineDescriptor::ComputePipelineDescriptor(Box::new(
                ComputePipelineDescriptor {
                    label: Some("sparse buffer update pipeline".into()),
                    ..default()
                },
            )),
            state: CachedPipelineState::Queued,
        };
        assert!(!pipeline_entries_idle(
            [&placeholder].into_iter(),
            0,
            Some(true)
        ));
        for state in [
            CachedPipelineState::Queued,
            CachedPipelineState::Err(bevy::shader::ShaderCacheError::ShaderNotLoaded(
                Handle::<Shader>::default().id(),
            )),
            CachedPipelineState::Err(bevy::shader::ShaderCacheError::CreateShaderModule(
                "permanent failure removed from the waiting queue".into(),
            )),
        ] {
            let real = CachedPipeline {
                descriptor: PipelineDescriptor::ComputePipelineDescriptor(Box::default()),
                state,
            };
            for entries in [[&placeholder, &real], [&real, &placeholder]] {
                assert!(!pipeline_entries_idle(entries.into_iter(), 0, Some(true)));
            }
        }
    }

    #[test]
    fn public_keys_include_layout_baked_patches_clearances_and_biomes() {
        let mut replay = sample();
        let (layout, ground, keys) = current_keys(&replay);
        replay.episode.seed = Some(777);
        replay.frames.clear();
        for node in &mut replay.map.resources {
            node.quantity_max = Some(12.0);
            node.regen_rate = Some(0.8);
            node.quality = Some(0.9);
            node.requires_thaw_level = 0.9;
            node.id += 1000;
        }
        assert_eq!(
            (layout.clone(), ground.clone(), keys.clone()),
            current_keys(&replay)
        );
        replay.map.resources[0].x = Some(13.0);
        replay.map.resources[0].y = Some(17.0);
        assert_ne!(ground, current_keys(&replay).1);
        assert_eq!(layout, current_keys(&replay).0);
        replay.map.zones[0].x += 1.0;
        assert_ne!(layout, current_keys(&replay).0);
        let mut other = sample();
        other.map.routes.reverse();
        assert_ne!(layout, current_keys(&other).0);
        let mut route = sample();
        route.map.routes[0].id = None;
        assert_ne!(layout, current_keys(&route).0);
        let mut patch = layout.clone();
        patch.patches.push(usize::MAX);
        assert_ne!(layout, patch);
    }

    fn cached_sample(replay: &ReplayRes) -> Geometry {
        let (layout, ground, zones) = current_keys(replay);
        Geometry {
            generation: replay.generation,
            session: Some((
                replay.episode.run_id.clone(),
                replay.episode.config.clone(),
                replay.episode.seed,
            )),
            layout: Some(layout),
            epoch: 7,
            ground: Some((
                ground,
                GroundHandles {
                    forms: None,
                    ice: None,
                },
            )),
            zones: zones
                .into_iter()
                .map(|key| (key.zone, (key, ZoneHandles(std::array::from_fn(|_| None)))))
                .collect(),
            ..default()
        }
    }

    #[test]
    fn discovery_retains_only_identical_constructor_inputs() {
        let mut replay = sample();
        let index = replay
            .map
            .resources
            .iter()
            .position(|n| n.zone_id == 3)
            .unwrap();
        let node = replay.map.resources.remove(index);
        let before = super::super::iso_eye_ground::eye_ground_mesh(&replay);
        let mut cache = cached_sample(&replay);
        let old_epoch = cache.epoch;
        replay.map.resources.push(node);
        replay.generation += 1;
        let (layout, ground, zones) = current_keys(&replay);
        cache.update_keys(&replay, layout, &ground, &zones);
        assert_eq!(cache.epoch, old_epoch + 1);
        assert!(
            cache.ground.is_some(),
            "node discovery did not change ground inputs"
        );
        assert!(
            !cache.zones.contains_key(&3),
            "the newly known biome needs new detail"
        );
        assert_eq!(cache.zones.len(), zones.len() - 1);
        let after = super::super::iso_eye_ground::eye_ground_mesh(&replay);
        assert_eq!(
            before.forms.as_ref().map(mesh_bytes),
            after.forms.as_ref().map(mesh_bytes)
        );
        assert_eq!(
            before.ice.as_ref().map(mesh_bytes),
            after.ice.as_ref().map(mesh_bytes)
        );

        // Warm biomes influence stone color in other zones as well. Their
        // discovery must invalidate every dependent zone, while reusing ground.
        let index = replay
            .map
            .resources
            .iter()
            .position(|n| n.zone_id == 6)
            .unwrap();
        let node = replay.map.resources.remove(index);
        let mut cache = cached_sample(&replay);
        replay.map.resources.push(node);
        replay.generation += 1;
        let (layout, ground, zones) = current_keys(&replay);
        cache.update_keys(&replay, layout, &ground, &zones);
        assert!(cache.ground.is_some());
        assert!(
            cache.zones.is_empty(),
            "warm membership changed every zone key"
        );
    }

    #[test]
    fn changed_positions_prune_ground_and_identity_changes_clear_all_detail() {
        let mut replay = sample();
        let mut cache = cached_sample(&replay);
        let count = cache.zones.len();
        replay.map.resources[0].x = Some(13.0);
        replay.map.resources[0].y = Some(17.0);
        replay.generation += 1;
        let (layout, ground, zones) = current_keys(&replay);
        cache.update_keys(&replay, layout, &ground, &zones);
        assert!(cache.ground.is_none());
        assert_eq!(
            cache.zones.len(),
            count,
            "zone constructors ignore node positions"
        );

        for change in 0..4 {
            let mut replay = sample();
            let mut cache = cached_sample(&replay);
            match change {
                0 => replay.episode.run_id = Some("another run".into()),
                1 => replay.episode.config.push_str("-other"),
                2 => replay.episode.seed = Some(777),
                _ => replay.map.zones[0].x += 1.0,
            }
            let (layout, ground, zones) = current_keys(&replay);
            cache.update_keys(&replay, layout, &ground, &zones);
            assert!(cache.ground.is_none());
            assert!(cache.zones.is_empty());
            assert_eq!(
                cache.epoch, 8,
                "identity changes invalidate installed epochs"
            );
        }
    }

    #[test]
    fn reused_handles_require_new_epoch_installation_and_render_readiness() {
        let mut app = lifecycle_app();
        app.update();
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        let old_root = app
            .world_mut()
            .query_filtered::<Entity, With<InstalledGround>>()
            .single(app.world())
            .unwrap();
        let old_mesh = app
            .world()
            .resource::<Geometry>()
            .ground
            .as_ref()
            .unwrap()
            .1
            .forms
            .clone()
            .unwrap();
        let mut replay = sample();
        app.world_mut().resource_mut::<Geometry>().session = Some((
            replay.episode.run_id.clone(),
            replay.episode.config.clone(),
            replay.episode.seed,
        ));
        replay.generation += 1;
        app.world_mut().resource_mut::<ReplayRes>().generation = replay.generation;
        let (layout, ground, zones) = current_keys(&replay);
        app.world_mut()
            .resource_mut::<Geometry>()
            .update_keys(&replay, layout, &ground, &zones);
        app.update();
        assert!(!app.world().resource::<GeometryReadiness>().ready());
        assert!(app.world().get_entity(old_root).is_err());
        let epoch = app.world().resource::<Geometry>().epoch;
        let installed = app
            .world_mut()
            .query::<&InstalledGround>()
            .single(app.world())
            .unwrap();
        assert_eq!(installed.1, epoch);
        assert_eq!(
            app.world()
                .resource::<Geometry>()
                .ground
                .as_ref()
                .unwrap()
                .1
                .forms
                .as_ref()
                .unwrap(),
            &old_mesh
        );
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        let root = app
            .world_mut()
            .query_filtered::<Entity, With<InstalledGround>>()
            .single(app.world())
            .unwrap();
        app.world_mut().entity_mut(root).insert(Visibility::Hidden);
        app.update();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "reused construction must actually be visible"
        );
        app.world_mut()
            .entity_mut(root)
            .insert(Visibility::Inherited);
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(old_mesh.id());
        app.update();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "reused handles do not authorize a removed owned mesh"
        );
    }

    pub(crate) fn lifecycle_app() -> App {
        let replay = sample();
        let (layout, ground, keys) = current_keys(&replay);
        let known = keys[0].zone;
        let mut fog = FogView {
            on: true,
            ..default()
        };
        for key in &keys {
            fog.zones.insert(key.zone, FogState::Never);
        }
        fog.zones.insert(known, FogState::InView);
        let mut assets = Assets::<Mesh>::default();
        let mut mesh = Mesh::new(
            bevy::mesh::PrimitiveTopology::TriangleList,
            bevy::asset::RenderAssetUsages::default(),
        );
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_POSITION,
            vec![[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]],
        );
        let mesh = assets.add(mesh);
        let mut cache = Geometry {
            layout: Some(layout),
            epoch: 7,
            ground: Some((
                ground,
                GroundHandles {
                    forms: Some(mesh.clone()),
                    ice: None,
                },
            )),
            ..default()
        };
        let first = keys.into_iter().find(|k| k.zone == known).unwrap();
        cache.zones.insert(
            known,
            (
                first,
                ZoneHandles(std::array::from_fn(|_| Some(mesh.clone()))),
            ),
        );
        let mut app = App::new();
        let mut rig = CameraRig::default();
        rig.mode = CameraMode::Ego;
        let mut thermal =
            Assets::<super::super::iso_thermal_material::ThermalTerrainMaterial>::default();
        let mut images = Assets::<Image>::default();
        let bindings: Vec<_> = (0..6).map(|_| images.add(Image::default())).collect();
        let frozen = thermal.add(super::super::iso_thermal_material::ThermalTerrainMaterial {
            base: StandardMaterial {
                base_color_texture: Some(bindings[0].clone()),
                ..default()
            },
            extension: super::super::iso_thermal_material::ThermalExtension {
                layers_albedo: bindings[1].clone(),
                layers_normal: bindings[2].clone(),
                macro_noise: bindings[3].clone(),
                route_distance: bindings[4].clone(),
                coastal_face: bindings[5].clone(),
                uniform: default(),
            },
        });
        app.insert_resource(replay)
            .insert_resource(assets)
            .insert_resource(fog)
            .insert_resource(cache)
            .insert_resource(rig)
            .insert_resource(State::new(ViewState::Ready))
            .insert_resource(FrozenTerrain(frozen))
            .insert_resource(thermal)
            .insert_resource(images)
            .init_resource::<Assets<StandardMaterial>>()
            .init_resource::<Assets<Image>>()
            .init_resource::<GeometryReadiness>()
            .init_resource::<DetailMaterials>()
            .add_systems(Update, install)
            .add_systems(
                Update,
                (
                    super::super::iso_eye_ground::show_eye_ground,
                    super::super::iso_eye_zone::show_eye_zones,
                )
                    .after(install),
            )
            .add_systems(PostUpdate, readiness.in_set(GeometryReadinessUpdate));
        app
    }
    fn settle(app: &mut App) {
        for _ in 0..3 {
            app.world_mut()
                .resource_mut::<GeometryReadiness>()
                .pipelines_idle = true;
            app.update();
        }
    }

    pub(crate) fn render_frame(app: &mut App) {
        // These CPU fixtures supply the preceding render report separately
        // from the actual installation and main-world readiness schedules.
        app.world_mut()
            .resource_mut::<GeometryReadiness>()
            .pipelines_idle = true;
    }

    pub(crate) fn constructor_probe_controls(app: &mut App, mut tick: impl FnMut(&mut App)) {
        use super::super::player_readiness::PlayerReadiness;
        use bevy::ecs::system::RunSystemOnce;
        let complete = |app: &mut App| {
            // Use the real bounded async workers and result polling. There is
            // no synchronous spawner or separately fabricated installed marker.
            for _ in 0..10_000 {
                app.world_mut().run_system_once(prepare).unwrap();
                let cache = app.world().resource::<Geometry>();
                let keys = current_keys(app.world().resource::<ReplayRes>()).2;
                let fog = app.world().resource::<FogView>();
                if cache.ground.is_some()
                    && keys
                        .iter()
                        .filter(|k| regions::region_known(fog, k.zone))
                        .all(|key| cache.zones.contains_key(&key.zone))
                {
                    return;
                }
                std::thread::sleep(std::time::Duration::from_millis(1));
            }
            panic!("actual async constructors did not finish");
        };
        app.world_mut().spawn(EyeOnly);
        complete(app);
        for _ in 0..6 {
            tick(app);
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        let empty_layers = {
            let cache = app.world().resource::<Geometry>();
            let ground = &cache.ground.as_ref().unwrap().1;
            usize::from(ground.forms.is_none())
                + usize::from(ground.ice.is_none())
                + cache
                    .zones
                    .values()
                    .flat_map(|(_, h)| &h.0)
                    .filter(|h| h.is_none())
                    .count()
        };
        assert!(
            empty_layers > 0,
            "real valid empty layers also finish installation"
        );

        let ground = app
            .world_mut()
            .resource_mut::<Geometry>()
            .ground
            .take()
            .unwrap();
        tick(app);
        assert!(
            !app.world().resource::<PlayerReadiness>().ready(),
            "zones cannot substitute for ground"
        );
        assert!(
            app.world_mut()
                .query::<&InstalledZone>()
                .iter(app.world())
                .next()
                .is_some()
        );
        app.world_mut().resource_mut::<Geometry>().ground = Some(ground);
        for _ in 0..2 {
            tick(app);
            assert!(!app.world().resource::<PlayerReadiness>().ready());
        }
        for _ in 0..6 {
            tick(app);
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());

        let zone = app
            .world()
            .resource::<Geometry>()
            .zones
            .keys()
            .copied()
            .find(|zone| regions::region_known(app.world().resource::<FogView>(), *zone))
            .unwrap();
        let prepared = app
            .world_mut()
            .resource_mut::<Geometry>()
            .zones
            .remove(&zone)
            .unwrap();
        tick(app);
        assert!(
            !app.world().resource::<PlayerReadiness>().ready(),
            "ground cannot substitute for a required zone"
        );
        app.world_mut()
            .resource_mut::<Geometry>()
            .zones
            .insert(zone, prepared);
        for _ in 0..6 {
            tick(app);
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());

        for ground in [true, false] {
            let root = if ground {
                app.world_mut()
                    .query_filtered::<Entity, With<InstalledGround>>()
                    .single(app.world())
                    .unwrap()
            } else {
                app.world_mut()
                    .query::<(Entity, &ZoneSlot, &InstalledZone)>()
                    .iter(app.world())
                    .find(|(_, slot, _)| slot.zone == zone)
                    .unwrap()
                    .0
            };
            app.world_mut().despawn(root);
            tick(app);
            assert!(
                !app.world().resource::<PlayerReadiness>().ready(),
                "lost installed constructor must rewarm"
            );
            for _ in 0..6 {
                tick(app);
            }
            assert!(app.world().resource::<PlayerReadiness>().ready());
        }

        let old_epoch = app.world().resource::<Geometry>().epoch;
        app.world_mut().resource_mut::<ReplayRes>().generation += 1;
        tick(app);
        assert!(!app.world().resource::<PlayerReadiness>().ready());
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "old installed generation cannot settle"
        );
        complete(app);
        assert!(app.world().resource::<Geometry>().epoch > old_epoch);
        for _ in 0..2 {
            tick(app);
            assert!(!app.world().resource::<PlayerReadiness>().ready());
        }
        for _ in 0..6 {
            tick(app);
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
        app.world_mut()
            .insert_resource(State::new(ViewState::Waiting));
        tick(app);
        assert!(!app.world().resource::<PlayerReadiness>().ready());
        app.world_mut()
            .insert_resource(State::new(ViewState::Ready));
        for _ in 0..2 {
            tick(app);
            assert!(!app.world().resource::<PlayerReadiness>().ready());
        }
        for _ in 0..6 {
            tick(app);
        }
        assert!(app.world().resource::<PlayerReadiness>().ready());
    }

    #[test]
    fn actual_thermal_dependencies_include_base_and_all_five_extension_images() {
        let mut app = lifecycle_app();
        app.update();
        let handle = &app.world().resource::<FrozenTerrain>().0;
        let material = app
            .world()
            .resource::<Assets<super::super::iso_thermal_material::ThermalTerrainMaterial>>()
            .get(handle)
            .unwrap();
        let mut images = Vec::new();
        thermal_images(material, &mut images);
        assert_eq!(images.len(), 6);
        assert_eq!(images.iter().collect::<HashSet<_>>().len(), 6);
        let required = &app.world().resource::<GeometryReadiness>().images;
        assert!(
            images.iter().all(|id| required.contains(id)),
            "actual readiness requires every shader binding in its render report"
        );
    }
    #[test]
    fn installed_public_geometry_survives_camera_entry_and_resets_readiness() {
        let mut app = lifecycle_app();
        app.update();
        assert!(!app.world().resource::<GeometryReadiness>().ready());
        settle(&mut app);
        assert!(
            app.world().resource::<GeometryReadiness>().ready(),
            "never-seen optional zones do not block a restricted view"
        );
        let first = app
            .world_mut()
            .query_filtered::<Entity, With<InstalledGround>>()
            .single(app.world())
            .unwrap();
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Follow;
        app.update();
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Ego;
        app.update();
        settle(&mut app);
        assert_eq!(
            first,
            app.world_mut()
                .query_filtered::<Entity, With<InstalledGround>>()
                .single(app.world())
                .unwrap(),
            "a repeat camera gesture reuses the installed geometry"
        );
        app.world_mut().resource_mut::<Geometry>().epoch += 1;
        app.update();
        assert!(
            app.world().get::<InstalledGround>(first).is_none(),
            "previous session cannot count as installed"
        );
        assert!(!app.world().resource::<GeometryReadiness>().ready());
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        app.world_mut()
            .insert_resource(State::new(ViewState::Waiting));
        app.update();
        assert!(!app.world().resource::<GeometryReadiness>().ready());
        app.world_mut()
            .insert_resource(State::new(ViewState::Ready));
        // Collect the new required handles before simulating fresh render
        // reports. The report from Waiting cannot settle the restored scene.
        app.update();
        let ready = app.world().resource::<GeometryReadiness>();
        assert!(!ready.ready());
        assert!(!ready.pipelines_idle);
        assert!(!ready.meshes.is_empty());
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        app.world_mut().resource_mut::<FogView>().on = false;
        app.update();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "commander requires every visible zone"
        );
    }
    #[test]
    fn completion_and_reveal_order_preserve_settled_zone_layer_slots() {
        let mut direct = lifecycle_app();
        let mut reversed = lifecycle_app();
        let fill = |app: &mut App, reverse: bool| {
            let keys = current_keys(app.world().resource::<ReplayRes>()).2;
            let mesh = app
                .world()
                .resource::<Geometry>()
                .ground
                .as_ref()
                .unwrap()
                .1
                .forms
                .as_ref()
                .unwrap()
                .clone();
            let mut order = keys;
            if reverse {
                order.reverse();
            }
            for key in order {
                let zone = key.zone;
                app.world_mut().resource_mut::<Geometry>().zones.insert(
                    zone,
                    (
                        key,
                        ZoneHandles(std::array::from_fn(|_| Some(mesh.clone()))),
                    ),
                );
                app.world_mut()
                    .resource_mut::<FogView>()
                    .zones
                    .insert(zone, FogState::InView);
                if reverse {
                    app.update();
                }
            }
            app.update();
        };
        // One run completes/reveals every zone before entry; the other enters
        // with one zone and publishes the remaining results in reverse order.
        fill(&mut direct, false);
        reversed.update();
        fill(&mut reversed, true);
        let dump = |app: &mut App| {
            let mut slots: Vec<_> = app
                .world_mut()
                .query::<(Entity, &ZoneSlot, &InstalledZone)>()
                .iter(app.world())
                .map(|(entity, slot, installed)| {
                    let layers = slot.parts.map(|child| {
                        let zone = app.world().get::<EyeZone>(child).unwrap();
                        let mesh = app.world().get::<Mesh3d>(child).unwrap();
                        (child.to_bits(), zone.layer, mesh.0.id())
                    });
                    (entity.to_bits(), slot.zone, installed.0.clone(), layers)
                })
                .collect();
            slots.sort_by_key(|slot| slot.1);
            slots
        };
        assert_eq!(dump(&mut direct), dump(&mut reversed));
        let mut generations = reversed.world().resource::<Geometry>().epoch;
        generations += 1;
        reversed.world_mut().resource_mut::<Geometry>().epoch = generations;
        reversed.update();
        settle(&mut reversed);
        assert!(reversed.world().resource::<GeometryReadiness>().ready());
        assert_eq!(
            reversed
                .world_mut()
                .query::<&ZoneSlot>()
                .iter(reversed.world())
                .count(),
            current_keys(reversed.world().resource::<ReplayRes>())
                .2
                .len(),
            "reset leaves one slot per public zone"
        );
    }

    #[test]
    fn stale_ground_key_and_missing_installed_mesh_cannot_be_ready() {
        let mut app = lifecycle_app();
        app.update();
        settle(&mut app);
        let mut node = app.world().resource::<ReplayRes>().map.resources[0].clone();
        node.x = Some(12.0);
        node.y = Some(19.0);
        app.world_mut()
            .resource_mut::<ReplayRes>()
            .map
            .resources
            .push(node);
        app.update();
        assert!(!app.world().resource::<GeometryReadiness>().ready());
        let count = app
            .world_mut()
            .query::<&InstalledGround>()
            .iter(app.world())
            .count();
        assert_eq!(count, 0, "stale ground entity was removed");
    }

    #[test]
    fn missing_real_required_mesh_and_material_reject_readiness_then_repair() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = lifecycle_app();
        let replay = app.world().resource::<ReplayRes>();
        let regions = regions::regions(replay);
        let region = regions.iter().find(|region| region.zone == 1).unwrap();
        let detail = super::super::iso_eye_zone::zone_detail(region, &regions, replay);
        assert!(detail.stones.as_ref().unwrap().count_vertices() > 0);
        let key = current_keys(replay)
            .2
            .into_iter()
            .find(|key| key.zone == 1)
            .unwrap();
        let handles = [detail.stones, detail.scuffs, detail.frost, detail.meltwater]
            .map(|mesh| mesh.map(|mesh| app.world_mut().resource_mut::<Assets<Mesh>>().add(mesh)));
        let expected_stones = handles[0].clone().unwrap();
        app.world_mut().resource_mut::<Geometry>().zones.clear();
        app.world_mut()
            .resource_mut::<Geometry>()
            .zones
            .insert(1, (key, ZoneHandles(handles)));
        for state in app.world_mut().resource_mut::<FogView>().zones.values_mut() {
            *state = FogState::Never;
        }
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(1, FogState::InView);
        app.update();
        settle(&mut app);
        assert!(app.world().resource::<GeometryReadiness>().ready());
        let stone = app
            .world_mut()
            .query::<(Entity, &EyeZone)>()
            .iter(app.world())
            .find(|(_, zone)| zone.zone == 1 && zone.layer == Layer::Stones)
            .map(|(entity, _)| entity)
            .unwrap();
        let ground = app
            .world_mut()
            .query::<&GroundSlot>()
            .single(app.world())
            .unwrap()
            .parts[0];
        for (entity, component) in [
            (stone, 0),
            (stone, 1),
            (stone, 3),
            (stone, 4),
            (ground, 0),
            (ground, 2),
        ] {
            match component {
                0 => {
                    app.world_mut().entity_mut(entity).remove::<Mesh3d>();
                }
                1 => {
                    app.world_mut()
                        .entity_mut(entity)
                        .remove::<MeshMaterial3d<StandardMaterial>>();
                }
                2 => {
                    app.world_mut().entity_mut(entity).remove::<MeshMaterial3d<super::super::iso_thermal_material::ThermalTerrainMaterial>>();
                }
                3 => {
                    app.world_mut().entity_mut(entity).remove::<EyeOnly>();
                }
                _ => {
                    app.world_mut().entity_mut(entity).remove::<EyeZone>();
                }
            }
            // The installed marker and cache key survive, exactly as in the
            // independent review's failing real-stone counterexample.
            app.world_mut().run_system_once(readiness).unwrap();
            assert!(!app.world().resource::<GeometryReadiness>().ready());
            app.update();
            assert!(
                !app.world().resource::<GeometryReadiness>().ready(),
                "a required repair must rewarm"
            );
            assert_eq!(app.world().get::<Mesh3d>(stone).unwrap().0, expected_stones);
            settle(&mut app);
            assert!(
                app.world().resource::<GeometryReadiness>().ready(),
                "actual installation repaired the removed component"
            );
        }
        let empty_ice = app
            .world_mut()
            .query::<&GroundSlot>()
            .single(app.world())
            .unwrap()
            .parts[1];
        assert!(app.world().get::<Mesh3d>(empty_ice).is_none());
        app.world_mut()
            .entity_mut(empty_ice)
            .insert(Mesh3d(expected_stones.clone()))
            .remove::<EyeOnly>();
        app.world_mut().run_system_once(readiness).unwrap();
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "an unexpected drawable is not a legitimate empty layer"
        );
        app.update();
        settle(&mut app);
        assert!(app.world().get::<Mesh3d>(empty_ice).is_none());
        assert!(app.world().resource::<GeometryReadiness>().ready());
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(&expected_stones);
        app.update();
        settle(&mut app);
        assert!(
            !app.world().resource::<GeometryReadiness>().ready(),
            "a cached handle cannot stand in for a missing mesh asset"
        );
    }
}
