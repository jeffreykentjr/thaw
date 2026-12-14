//! Prepare replacement primary terrain and horizon without removing the
//! installed scene. Completion is preparation only; installation owns the
//! matching constructor stamp and height publication.

use std::sync::{
    Arc,
    atomic::{AtomicBool, Ordering},
};

use bevy::prelude::*;

use super::{
    geometry::{GpuAssets, LayoutKey},
    iso_corridor::DistanceImageBuilder,
    iso_horizon::RingBuilder,
    iso_world::{
        IsoTerrain, TerrainBuild, TerrainField, TerrainKnownKey, TerrainView, terrain_view,
    },
    regions::{self, Region},
    terrain_bank::{BankBuilder, PreparedBank},
    terrain_prepare::{BaselineBuilder, KnownBuilder, KnownInputs, KnownSurface},
};
use crate::{
    live::ViewState,
    overlay_fog::FogView,
    playback::Playback,
    replay::{MapData, ReplayRes},
};

pub(super) struct PreparedSurface {
    pub(super) map: Arc<MapData>,
    pub(super) primary: TerrainBuild,
    pub(super) horizon: Option<Mesh>,
    baseline: Arc<TerrainBuild>,
    pub(super) inputs: KnownInputs,
    pub(super) bank: Option<PreparedBank>,
    route_distance: Option<Image>,
}
impl PreparedSurface {
    #[cfg(all(test, not(target_arch = "wasm32")))]
    pub(crate) fn primary_pose_fixture(
        map: Arc<MapData>,
        baseline: Arc<TerrainBuild>,
        surface: KnownSurface,
    ) -> Self {
        Self {
            map,
            primary: surface.build,
            inputs: surface.inputs,
            baseline,
            horizon: None,
            bank: None,
            route_distance: None,
        }
    }

    fn nonempty(&self) -> bool {
        !self.map.zones.is_empty()
            && self.primary.mesh.count_vertices() > 0
            && self.inputs.complete(self.primary.sources.len(), &self.map)
            && self
                .bank
                .as_ref()
                .is_none_or(|bank| bank.complete(self.primary.sources.len()))
            && self
                .horizon
                .as_ref()
                .is_none_or(|mesh| mesh.count_vertices() > 0)
            && self
                .route_distance
                .as_ref()
                .is_none_or(|image| image.data.as_ref().is_some_and(|data| !data.is_empty()))
            && self.horizon.is_some() == self.route_distance.is_some()
    }
}

struct SurfaceBuilder {
    map: Arc<MapData>,
    primary: Option<BaselineBuilder>,
    baseline: Option<Arc<TerrainBuild>>,
    horizon: Option<RingBuilder>,
    applied: Option<KnownBuilder>,
    bank: Option<BankBuilder>,
    finished_bank: Option<PreparedBank>,
    distance: Option<DistanceImageBuilder>,
    finished_distance: Option<Image>,
    regions: Vec<Region>,
    known: Vec<Region>,
    fields: Vec<TerrainField>,
    finished_primary: Option<KnownSurface>,
    finished_horizon: Option<Mesh>,
}
impl SurfaceBuilder {
    fn new(
        map: Arc<MapData>,
        regions: &[Region],
        known: Vec<Region>,
        fields: Vec<TerrainField>,
    ) -> Self {
        let (lo, hi) = super::iso_world::terrain_bounds(&map);
        Self {
            distance: Some(DistanceImageBuilder::new(map.clone(), lo, hi)),
            finished_distance: None,
            primary: Some(BaselineBuilder::new(map.clone())),
            baseline: None,
            horizon: Some(RingBuilder::new(map.clone(), regions)),
            map,
            applied: None,
            bank: None,
            finished_bank: None,
            regions: regions.to_vec(),
            known,
            fields,
            finished_primary: None,
            finished_horizon: None,
        }
    }
    fn from_baseline(
        map: Arc<MapData>,
        regions: &[Region],
        known: Vec<Region>,
        fields: Vec<TerrainField>,
        baseline: Arc<TerrainBuild>,
    ) -> Self {
        Self {
            distance: None,
            finished_distance: None,
            applied: Some(KnownBuilder::new(
                baseline.clone(),
                map.clone(),
                regions,
                known,
                fields,
            )),
            map,
            primary: None,
            baseline: Some(baseline),
            horizon: None,
            bank: None,
            finished_bank: None,
            regions: vec![],
            known: vec![],
            fields: vec![],
            finished_primary: None,
            finished_horizon: None,
        }
    }
    fn step(&mut self) -> bool {
        if let Some(primary) = &mut self.primary {
            if primary.step() {
                self.applied = self.primary.take().map(|builder| {
                    let baseline = Arc::new(builder.finish());
                    self.baseline = Some(baseline.clone());
                    KnownBuilder::new(
                        baseline,
                        self.map.clone(),
                        &self.regions,
                        std::mem::take(&mut self.known),
                        std::mem::take(&mut self.fields),
                    )
                });
            }
            return false;
        }
        if let Some(applied) = &mut self.applied {
            if applied.step() {
                let source = self
                    .applied
                    .take()
                    .expect("complete attribute builder")
                    .finish();
                self.bank = Some(BankBuilder::new(source, &self.map));
            }
            return false;
        }
        if let Some(bank) = &mut self.bank {
            if bank.step() {
                let (source, bank) = self.bank.take().expect("complete bank builder").finish();
                self.finished_primary = Some(source);
                self.finished_bank = bank;
            }
            return false;
        }
        if let Some(horizon) = &mut self.horizon {
            if horizon.step() {
                self.finished_horizon = self.horizon.take().map(RingBuilder::finish);
            }
            return false;
        }
        if let Some(distance) = &mut self.distance {
            if distance.step() {
                self.finished_distance = self.distance.take().map(DistanceImageBuilder::finish);
            }
            return false;
        }
        true
    }
    fn finish(self) -> PreparedSurface {
        assert!(
            self.primary.is_none()
                && self.applied.is_none()
                && self.bank.is_none()
                && self.horizon.is_none()
                && self.distance.is_none(),
            "partial surface cannot finish"
        );
        let primary = self.finished_primary.expect("complete primary");
        PreparedSurface {
            map: self.map,
            primary: primary.build,
            inputs: primary.inputs,
            bank: self.finished_bank,
            route_distance: self.finished_distance,
            horizon: self.finished_horizon,
            baseline: self.baseline.expect("complete neutral baseline"),
        }
    }
}

#[cfg(not(target_arch = "wasm32"))]
type Work = bevy::tasks::Task<Option<PreparedSurface>>;
#[cfg(target_arch = "wasm32")]
type Work = Option<SurfaceBuilder>;

/// Every applied region/field and vent mouth used by the attribute constructor.
/// Ordered inputs reject late results after fog changes or a new public node.
#[derive(Clone, Debug, PartialEq, Eq)]
struct SurfaceKey {
    layout: LayoutKey,
    regions: Vec<(u32, [u32; 3], super::regions::Biome)>,
    known: TerrainKnownKey,
    vents: Vec<(u64, u32, [u32; 2])>,
    visible_vents: Vec<[u32; 2]>,
}
impl SurfaceKey {
    fn new(replay: &ReplayRes, regions: &[Region], view: &TerrainView, fog: &FogView) -> Self {
        Self {
            layout: LayoutKey::new(replay),
            regions: regions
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
                .collect(),
            known: view.key.clone(),
            vents: replay
                .map
                .resources
                .iter()
                .filter(|node| node.resource_type == "geothermal_ore")
                .filter_map(|node| {
                    super::iso_geothermal_site::contact_on_map(&replay.map, node)
                        .map(|at| (node.id, node.zone_id, [at.x.to_bits(), at.y.to_bits()]))
                })
                .collect(),
            visible_vents: replay
                .map
                .resources
                .iter()
                .filter(|node| node.resource_type == "geothermal_ore")
                .filter(|node| {
                    !fog.on
                        || fog
                            .node(node.id)
                            .is_some_and(|node| node.state == crate::overlay_fog::FogState::InView)
                })
                .filter_map(|node| super::iso_geothermal_site::contact_on_map(&replay.map, node))
                .map(|at| [at.x.to_bits(), at.y.to_bits()])
                .collect(),
        }
    }
}

struct Job {
    key: SurfaceKey,
    epoch: u64,
    cancel: Arc<AtomicBool>,
    work: Work,
}

/// One bounded worker slot survives cancellation until it drains. A reset
/// cannot spawn an unbounded number of already running native constructors.
#[derive(Resource, Default)]
pub(crate) struct SurfacePreparation {
    epoch: u64,
    target: Option<SurfaceKey>,
    prepared: Option<(SurfaceKey, PreparedSurface)>,
    job: Option<Job>,
    staged: Option<StagedSurface>,
    cached: Option<CachedShape>,
}
struct CachedShape {
    layout: LayoutKey,
    baseline: Arc<TerrainBuild>,
    horizon: Handle<Mesh>,
    route_distance: Handle<Image>,
}
impl SurfacePreparation {
    pub(super) fn pending(&self) -> bool {
        // CPU completion or detached GPU upload has not replaced the scene.
        // Only observing the matching actually installed layout clears this.
        self.target.is_some()
    }
    fn observe(&mut self, target: Option<SurfaceKey>) {
        if self.target == target {
            return;
        }
        self.target = target;
        self.prepared = None;
        self.staged = None;
        if self.cached.as_ref().is_some_and(|cached| {
            self.target
                .as_ref()
                .is_none_or(|key| key.layout != cached.layout)
        }) {
            self.cached = None;
        }
        if let Some(job) = &self.job
            && self
                .target
                .as_ref()
                .is_none_or(|key| key.layout != job.key.layout)
        {
            job.cancel.store(true, Ordering::Relaxed);
        }
    }
    fn accept(&mut self, key: SurfaceKey, epoch: u64, result: Option<PreparedSurface>) {
        if self.epoch == epoch
            && self.target.as_ref() == Some(&key)
            && let Some(surface) = result.filter(PreparedSurface::nonempty)
        {
            self.prepared = Some((key, surface));
        }
    }
}

/// Staged meshes are retained without touching the installed entities. A
/// matching CPU key is insufficient: each immutable handle must be prepared
/// in three distinct renderer frames before later atomic installation.
#[derive(Component)]
struct PendingBank;

struct StagedSurface {
    key: SurfaceKey,
    terrain: IsoTerrain,
    stamp: super::iso_world::PrimaryTerrain,
    bank_active: bool,
    primary: Handle<Mesh>,
    horizon: Handle<Mesh>,
    material: Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
    frozen: Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
    bank: Option<Handle<Mesh>>,
    replacements: Vec<super::terrain_pipeline::Replacement>,
    camera: Option<crate::camera::CameraMode>,
    observed_frame: u64,
    settled_frames: u8,
    layer_frame: u64,
    layer_frames: u8,
}

#[derive(bevy::ecs::system::SystemParam)]
struct InstalledScene<'w, 's> {
    camera: Option<Res<'w, crate::camera::CameraRig>>,
    terrain: Option<Res<'w, IsoTerrain>>,
    owners: Query<
        'w,
        's,
        (
            Entity,
            &'static Mesh3d,
            &'static MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>,
        ),
    >,
    primary: Query<'w, 's, Entity, With<super::iso_world::PrimaryTerrain>>,
    horizon: Query<'w, 's, Entity, With<super::iso_horizon::HorizonTerrain>>,
}

pub(super) fn register(app: &mut App) {
    app.init_resource::<SurfacePreparation>()
        .add_systems(
            OnExit(ViewState::Ready),
            (clear, super::surface_layers::clear),
        )
        .add_systems(
            Update,
            prepare
                .after(crate::overlay_fog::FogCompute)
                .before(super::iso_world::update_world)
                .before(super::iso_dressing::update_dressing)
                .before(super::iso_richness::update_richness)
                .before(super::iso_geothermal_site::update_sites)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            Update,
            stage
                .after(prepare)
                .before(super::discovery::begin)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            Update,
            construct_layers
                .after(stage)
                .before(super::discovery::begin)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            Update,
            publish
                .after(super::discovery::finish)
                .after(super::iso_dressing::update_dressing)
                .after(super::iso_richness::update_richness)
                .after(super::iso_resource_site::update_sites)
                .after(super::iso_geothermal_site::update_sites)
                .after(stage)
                .before(super::geometry::GeometryInstallation)
                .before(super::iso_world::update_world)
                .run_if(in_state(ViewState::Ready)),
        );
}
fn publish(world: &mut World) {
    world.resource_scope(|world, mut preparation: Mut<SurfacePreparation>| {
        let Some(staged) = preparation.staged.as_mut() else {
            return;
        };
        let Some(construction) = world.get_resource::<super::surface_layers::Construction>() else {
            return;
        };
        if construction.primary != staged.primary
            || construction.generation != world.resource::<ReplayRes>().generation
            || !world
                .resource::<super::discovery::DiscoveryRefresh>()
                .layers_finished()
        {
            staged.layer_frames = 0;
            return;
        }
        let root = construction.root;
        let Some((mut draws, excluded)) = super::surface_layers::draws(world, root) else {
            staged.layer_frames = 0;
            return;
        };
        let Some(detail) = super::geometry::future_draws(world, &staged.frozen) else {
            staged.layer_frames = 0;
            return;
        };
        draws.extend(detail);
        let uploaded = super::surface_layers::uploaded(world, &draws, &excluded);
        let frame = world.resource::<GpuAssets>().frame;
        if !uploaded || staged.settled_frames < 3 {
            staged.layer_frames = 0;
        } else if staged.layer_frame != frame {
            staged.layer_frames = staged.layer_frames.saturating_add(1);
        }
        staged.layer_frame = frame;
        if staged.layer_frames < 3 {
            return;
        }
        // No render extraction runs inside this exclusive handoff. The old
        // scene and height snapshot survive every failed preparation check.
        let staged = preparation.staged.take().expect("checked staged surface");
        let primary = staged.replacements[0].owner;
        let horizon = staged.replacements[1].owner;
        let old_bank = world.resource::<IsoTerrain>().bank();
        let new_bank = staged.terrain.bank();
        let old_roots: Vec<_> = world
            .query::<(
                Entity,
                Option<&super::iso_dressing::DressingZone>,
                Option<&super::iso_richness::ColonyZone>,
                Option<&super::iso_geothermal_site::GeothermalSite>,
                Option<&super::iso_geothermal_site::WarmCrevice>,
                Option<&super::iso_resource_site::CryoOutcrop>,
                Option<&super::iso_world::PublicRegionScenery>,
                Option<&super::surface_layers::StagedLayer>,
            )>()
            .iter(world)
            .filter(
                |(_, dressing, colony, geo, crevice, cryo, scenery, staged)| {
                    staged.is_none()
                        && (dressing.is_some()
                            || colony.is_some()
                            || geo.is_some()
                            || crevice.is_some()
                            || cryo.is_some()
                            || scenery.is_some_and(|scenery| {
                                !world
                                    .resource::<ReplayRes>()
                                    .map
                                    .zones
                                    .iter()
                                    .any(|zone| zone.id == scenery.zone() && zone.is_outpost)
                            }))
                },
            )
            .map(|(entity, ..)| entity)
            .collect();
        for entity in old_roots {
            world.despawn(entity);
        }
        let new_roots: Vec<_> = world
            .query::<(Entity, &super::surface_layers::StagedLayer)>()
            .iter(world)
            .filter(|(_, staged)| staged.0 == root)
            .map(|(entity, _)| entity)
            .collect();
        for entity in new_roots {
            world
                .entity_mut(entity)
                .remove::<super::surface_layers::StagedLayer>()
                .remove::<ChildOf>();
        }
        world.despawn(root);
        world.remove_resource::<super::surface_layers::Construction>();
        let map = staged.stamp.map.clone();
        world.entity_mut(primary).insert((
            Mesh3d(staged.primary.clone()),
            MeshMaterial3d(staged.material.clone()),
            staged.stamp,
        ));
        world.entity_mut(horizon).insert((
            Mesh3d(staged.horizon.clone()),
            MeshMaterial3d(staged.frozen.clone()),
        ));
        if let Some((entity, mesh)) = new_bank {
            world.entity_mut(entity).remove::<PendingBank>().insert((
                Mesh3d(mesh),
                MeshMaterial3d(staged.material.clone()),
                bevy::camera::visibility::RenderLayers::layer(0),
                if staged.bank_active {
                    Visibility::Inherited
                } else {
                    Visibility::Hidden
                },
            ));
        } else if let Some((entity, _)) = old_bank {
            world.despawn(entity);
        }
        world
            .resource_mut::<super::iso_horizon::RingCache>()
            .install(staged.key.layout, &map, staged.horizon);
        world.insert_resource(super::iso_horizon::FrozenTerrain(staged.frozen));
        world.insert_resource(staged.terrain);
        world
            .resource_mut::<super::discovery::DiscoveryRefresh>()
            .installed_surface();
    });
}

fn construct_layers(
    mut commands: Commands,
    preparation: Res<SurfacePreparation>,
    replay: Res<ReplayRes>,
    construction: Option<Res<super::surface_layers::Construction>>,
    mut refresh: ResMut<super::discovery::DiscoveryRefresh>,
) {
    let staged = preparation.staged.as_ref();
    if let Some(construction) = construction.as_ref() {
        if staged.is_some_and(|staged| {
            staged.primary == construction.primary && construction.generation == replay.generation
        }) {
            return;
        }
        commands.entity(construction.root).despawn();
        commands.remove_resource::<super::surface_layers::Construction>();
    }
    let Some(staged) = staged else {
        return;
    };
    let root = commands
        .spawn((
            DespawnOnExit(ViewState::Ready),
            Transform::default(),
            Visibility::Hidden,
        ))
        .id();
    // Use the currently public authoring map; the geometry key has already
    // matched the staged constructor. A further discovery restarts this
    // group without touching the visible predecessor.
    let map = Arc::new(replay.map.clone());
    commands.insert_resource(super::surface_layers::Construction::new(
        root,
        &replay,
        &map,
        staged.stamp.applied.clone(),
        staged.primary.clone(),
        staged.material.clone(),
    ));
    refresh.prepare_surface_layers(&replay);
}
fn clear(mut preparation: ResMut<SurfacePreparation>) {
    preparation.cached = None;
    preparation.epoch = preparation.epoch.wrapping_add(1);
    preparation.observe(None);
}
fn prepare(
    mut commands: Commands,
    banks: Query<Entity, With<PendingBank>>,
    mut preparation: ResMut<SurfacePreparation>,
    view: (
        Res<ReplayRes>,
        Res<Playback>,
        Res<FogView>,
        Option<Res<crate::seat::SeatFrames>>,
    ),
    terrain: Option<Res<IsoTerrain>>,
    assets: (ResMut<Assets<Mesh>>, ResMut<Assets<Image>>),
) {
    let (replay, pb, fog, frames) = view;
    let (mut meshes, mut images) = assets;
    let regions = regions::regions(&replay);
    let view = terrain_view(&replay, &pb, &fog, frames.as_deref());
    let key = SurfaceKey::new(&replay, &regions, &view, &fog);
    let target = terrain
        .filter(|terrain| *terrain.layout() != key.layout)
        .map(|_| key);
    preparation.observe(target);
    let current_bank = preparation
        .staged
        .as_ref()
        .and_then(|staged| staged.terrain.bank())
        .map(|(entity, _)| entity);
    for entity in &banks {
        if Some(entity) != current_bank {
            commands.entity(entity).despawn();
        }
    }
    if let Some(job) = &mut preparation.job
        && let Some(result) = poll(&mut job.work, &job.cancel)
    {
        let job = preparation.job.take().expect("polled job");
        let mut result = result;
        // Raw geometry remains valid across public field or fog changes.
        // Only a matching constructor layout and scene epoch may cache it.
        if preparation.epoch == job.epoch
            && preparation
                .target
                .as_ref()
                .is_some_and(|key| key.layout == job.key.layout)
            && let Some(surface) = &mut result
            && let Some(horizon) = surface.horizon.take()
            && let Some(distance) = surface.route_distance.take()
        {
            preparation.cached = Some(CachedShape {
                layout: job.key.layout.clone(),
                baseline: surface.baseline.clone(),
                horizon: meshes.add(horizon),
                route_distance: images.add(distance),
            });
        }
        preparation.accept(job.key, job.epoch, result);
    }
    if preparation.job.is_none()
        && preparation.staged.is_none()
        && preparation.prepared.is_none()
        && preparation.pending()
    {
        let cancel = Arc::new(AtomicBool::new(false));
        let map = Arc::new(replay.map.clone());
        preparation.job = Some(Job {
            key: preparation.target.clone().expect("pending target"),
            epoch: preparation.epoch,
            work: work(
                map,
                regions,
                view.regions,
                view.fields,
                cancel.clone(),
                preparation
                    .cached
                    .as_ref()
                    .map(|cached| cached.baseline.clone()),
            ),
            cancel,
        });
    }
}

fn stage(
    mut commands: Commands,
    mut preparation: ResMut<SurfacePreparation>,
    gpu: Option<ResMut<GpuAssets>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut image_assets: ResMut<Assets<Image>>,
    scene: InstalledScene,
    mut materials: ResMut<Assets<super::iso_thermal_material::ThermalTerrainMaterial>>,
) {
    use bevy::asset::VisitAssetDependencies;
    let (Some(mut gpu), Some(terrain)) = (gpu, scene.terrain.as_deref()) else {
        return;
    };
    let (Ok(primary_owner), Ok(horizon_owner)) = (scene.primary.single(), scene.horizon.single())
    else {
        if let Some(staged) = &mut preparation.staged {
            staged.settled_frames = 0;
        }
        return;
    };
    let (Ok((_, old_primary, old_material)), Ok((_, old_horizon, old_frozen))) = (
        scene.owners.get(primary_owner),
        scene.owners.get(horizon_owner),
    ) else {
        if let Some(staged) = &mut preparation.staged {
            staged.settled_frames = 0;
        }
        return;
    };
    if old_primary.0 != terrain.surface() || old_material.0 != terrain.material() {
        if let Some(staged) = &mut preparation.staged {
            staged.settled_frames = 0;
        }
        return;
    }
    let Some(template) = materials.get(&terrain.material()).cloned() else {
        return;
    };
    if preparation.staged.is_none()
        && let Some((key, mut source)) = preparation.prepared.take()
    {
        let empty = || {
            Mesh::new(
                bevy::mesh::PrimitiveTopology::TriangleList,
                bevy::asset::RenderAssetUsages::default(),
            )
        };
        if let Some(horizon) = source.horizon.take() {
            let Some(distance) = source.route_distance.take() else {
                preparation.prepared = Some((key, source));
                return;
            };
            preparation.cached = Some(CachedShape {
                layout: key.layout.clone(),
                baseline: source.baseline.clone(),
                horizon: meshes.add(horizon),
                route_distance: image_assets.add(distance),
            });
        }
        let Some((horizon, distance)) = preparation
            .cached
            .as_ref()
            .filter(|cached| cached.layout == key.layout)
            .map(|cached| (cached.horizon.clone(), cached.route_distance.clone()))
        else {
            preparation.prepared = Some((key, source));
            return;
        };
        let primary = meshes.add(std::mem::replace(&mut source.primary.mesh, empty()));
        let mut material = template;
        material.extension.uniform.look =
            super::iso_thermal_material::TerrainParams::for_map(&source.map);
        let (axis, side) = super::iso_world::coastal_axes(&source.map);
        let (lo, hi) = super::iso_world::terrain_bounds(&source.map);
        let site = &mut material.extension.uniform.site;
        site.coastal_axis = axis;
        site.coastal_side = side;
        site.route_rect = Vec4::new(lo.x, lo.y, hi.x - lo.x, hi.y - lo.y);
        site.field_enabled = Vec4::new(
            if source.inputs.globals.field {
                1.0
            } else {
                0.0
            },
            0.0,
            0.0,
            0.0,
        );
        site.vent_mouths = super::iso_thermal_material::site_mouths(
            key.visible_vents
                .iter()
                .map(|at| Vec2::new(f32::from_bits(at[0]), f32::from_bits(at[1]))),
        );
        material.extension.route_distance = distance;
        let frozen = materials.add(super::iso_horizon::frozen_material(&material));
        let material = materials.add(material);
        let bank = source
            .bank
            .as_mut()
            .and_then(|bank| bank.mesh.take())
            .map(|mesh| meshes.add(mesh));
        let mut replacements = vec![
            super::terrain_pipeline::Replacement {
                owner: primary_owner,
                old_mesh: old_primary.0.id(),
                new_mesh: primary.id(),
                old_material: old_material.0.id().untyped(),
                new_material: material.id().untyped(),
            },
            super::terrain_pipeline::Replacement {
                owner: horizon_owner,
                old_mesh: old_horizon.0.id(),
                new_mesh: horizon.id(),
                old_material: old_frozen.0.id().untyped(),
                new_material: frozen.id().untyped(),
            },
        ];
        if source.bank.as_ref().is_some_and(|bank| bank.active) {
            if let (Some((owner, old_mesh)), Some(new_mesh)) = (terrain.bank(), &bank)
                && let Ok((_, actual, actual_material)) = scene.owners.get(owner)
                && actual.0 == old_mesh
                && actual_material.0 == terrain.material()
            {
                replacements.push(super::terrain_pipeline::Replacement {
                    owner,
                    old_mesh: old_mesh.id(),
                    new_mesh: new_mesh.id(),
                    old_material: terrain.material().id().untyped(),
                    new_material: material.id().untyped(),
                });
            } else {
                preparation.prepared = None;
                return;
            }
        }
        let bank_active = source.bank.as_ref().is_some_and(|bank| bank.active);
        let bank_owner = bank.as_ref().map(|handle| {
            let owner = terrain.bank().map(|(owner, _)| owner).unwrap_or_else(|| {
                commands
                    .spawn((
                        DespawnOnExit(ViewState::Ready),
                        PendingBank,
                        Visibility::Hidden,
                        Transform::default(),
                    ))
                    .id()
            });
            (owner, handle.clone())
        });
        let (terrain, stamp) = IsoTerrain::prepared(
            source,
            key.layout.clone(),
            key.known.clone(),
            primary.clone(),
            material.clone(),
            bank_owner,
        );
        preparation.staged = Some(StagedSurface {
            key,
            terrain,
            stamp,
            bank_active,
            primary,
            horizon,
            material,
            frozen,
            bank,
            replacements,
            camera: scene.camera.as_ref().map(|rig| rig.mode),
            observed_frame: 0,
            settled_frames: 0,
            layer_frame: 0,
            layer_frames: 0,
        });
    }
    let target = preparation.target.clone();
    let Some(staged) = &mut preparation.staged else {
        return;
    };
    let camera = scene.camera.as_ref().map(|rig| rig.mode);
    if camera != staged.camera {
        staged.camera = camera;
        staged.settled_frames = 0;
        staged.layer_frames = 0;
    }
    let next_report = staged.observed_frame != gpu.frame;
    for &replacement in &staged.replacements {
        gpu.request_replacement(replacement);
    }
    staged.observed_frame = gpu.frame;
    let material = materials.get(&staged.material);
    let frozen = materials.get(&staged.frozen);
    let mut images = vec![];
    if let Some(material) = material {
        material.visit_dependencies(&mut |id| {
            if let Ok(id) = id.try_typed::<Image>() {
                images.push(id);
            }
        });
    }
    if let Some(material) = frozen {
        material.visit_dependencies(&mut |id| {
            if let Ok(id) = id.try_typed::<Image>() {
                images.push(id);
            }
        });
    }
    let mut mesh_ids = vec![staged.primary.id(), staged.horizon.id()];
    if staged.bank_active {
        let Some(handle) = &staged.bank else {
            staged.settled_frames = 0;
            return;
        };
        mesh_ids.push(handle.id());
    }
    let valid = target.as_ref() == Some(&staged.key)
        && gpu.camera == camera
        && !staged.stamp.map.zones.is_empty()
        && staged.terrain.layout() == &staged.key.layout
        && [&staged.primary, &staged.horizon]
            .into_iter()
            .all(|handle| {
                meshes
                    .get(handle)
                    .is_some_and(|mesh| mesh.count_vertices() > 0)
            })
        && material.is_some()
        && frozen.is_some()
        && staged.replacements.iter().all(|replacement| {
            scene
                .owners
                .get(replacement.owner)
                .is_ok_and(|(_, mesh, material)| {
                    mesh.0.id() == replacement.old_mesh
                        && material.0.id().untyped() == replacement.old_material
                })
                && gpu.replacement_ready(replacement)
        })
        && staged.bank.as_ref().is_none_or(|handle| {
            meshes
                .get(handle)
                .is_some_and(|mesh| mesh.count_vertices() > 0)
        })
        && gpu.ready(
            &mesh_ids,
            &[staged.material.id().untyped(), staged.frozen.id().untyped()],
            &images,
        );
    if !valid {
        staged.settled_frames = 0;
    } else if next_report {
        staged.settled_frames = staged.settled_frames.saturating_add(1);
    }
}

#[cfg(not(target_arch = "wasm32"))]
fn work(
    map: Arc<MapData>,
    regions: Vec<Region>,
    known: Vec<Region>,
    fields: Vec<TerrainField>,
    cancel: Arc<AtomicBool>,
    baseline: Option<Arc<TerrainBuild>>,
) -> Work {
    bevy::tasks::AsyncComputeTaskPool::get().spawn(async move {
        let mut builder = if let Some(baseline) = baseline {
            SurfaceBuilder::from_baseline(map, &regions, known, fields, baseline)
        } else {
            SurfaceBuilder::new(map, &regions, known, fields)
        };
        loop {
            if cancel.load(Ordering::Relaxed) {
                return None;
            }
            if builder.step() {
                return Some(builder.finish());
            }
        }
    })
}
#[cfg(not(target_arch = "wasm32"))]
fn poll(work: &mut Work, _: &AtomicBool) -> Option<Option<PreparedSurface>> {
    bevy::tasks::block_on(bevy::tasks::poll_once(work))
}
#[cfg(target_arch = "wasm32")]
fn work(
    map: Arc<MapData>,
    regions: Vec<Region>,
    known: Vec<Region>,
    fields: Vec<TerrainField>,
    _: Arc<AtomicBool>,
    baseline: Option<Arc<TerrainBuild>>,
) -> Work {
    Some(if let Some(baseline) = baseline {
        SurfaceBuilder::from_baseline(map, &regions, known, fields, baseline)
    } else {
        SurfaceBuilder::new(map, &regions, known, fields)
    })
}
#[cfg(target_arch = "wasm32")]
fn poll(work: &mut Work, cancel: &AtomicBool) -> Option<Option<PreparedSurface>> {
    if cancel.load(Ordering::Relaxed) {
        work.take();
        return Some(None);
    }
    let start = bevy::platform::time::Instant::now();
    let builder = work.as_mut()?;
    while start.elapsed().as_secs_f64() < 0.004 {
        if builder.step() {
            return Some(work.take().map(SurfaceBuilder::finish));
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Replay, SAMPLE_REPLAY};

    fn sample() -> ReplayRes {
        ReplayRes(Replay::from_json(SAMPLE_REPLAY).unwrap())
    }
    fn surface_key(replay: &ReplayRes) -> SurfaceKey {
        SurfaceKey::new(
            replay,
            &regions::regions(replay),
            &TerrainView {
                regions: vec![],
                key: vec![],
                fields: vec![],
            },
            &FogView::default(),
        )
    }
    fn built(replay: &ReplayRes) -> PreparedSurface {
        let mut builder = SurfaceBuilder::new(
            Arc::new(replay.map.clone()),
            &regions::regions(replay),
            vec![],
            vec![],
        );
        let mut steps = 0;
        while !builder.step() {
            steps += 1;
        }
        assert!(steps > 100, "surface construction spans bounded slices");
        builder.finish()
    }
    #[test]
    fn prepared_primary_and_horizon_match_independent_original_meshes() {
        let mut replay = sample();
        for thermal in [true, false] {
            if !thermal {
                replay.map.resources.retain(|node| {
                    ![1, 2].contains(&node.zone_id) || node.resource_type != "geothermal_ore"
                });
            }
            let result = built(&replay);
            let (lo, hi) = super::super::iso_world::terrain_bounds(&replay.map);
            assert_eq!(
                super::super::geometry::mesh_bytes(&result.primary.mesh),
                super::super::geometry::mesh_bytes(&super::super::iso_world::public_baseline(
                    &replay.map
                ))
            );
            assert_eq!(
                super::super::geometry::mesh_bytes(result.horizon.as_ref().unwrap()),
                super::super::geometry::mesh_bytes(&super::super::iso_horizon::ring_mesh(
                    lo, hi, &replay
                ))
            );
            let distance = result
                .route_distance
                .as_ref()
                .expect("complete route texture");
            let original = super::super::iso_corridor::material_distance_image(&replay.map, lo, hi);
            assert_eq!(
                distance.texture_descriptor.size,
                original.texture_descriptor.size
            );
            assert_eq!(
                distance.texture_descriptor.format,
                original.texture_descriptor.format
            );
            assert_eq!(distance.data, original.data);
        }
    }
    fn pending_visibility_fixture(zone_one_known: bool) -> App {
        use crate::overlay_fog::{FogState, NodeFog};
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<crate::focus::Focus>()
            .init_resource::<super::super::beasts::FaunaHistory>()
            .init_resource::<super::super::fauna_footprint::Footprints>()
            .init_resource::<SurfacePreparation>();
        app.world_mut()
            .run_system_once(super::super::installed_terrain::register)
            .unwrap();
        let zones: Vec<_> = app
            .world()
            .resource::<ReplayRes>()
            .map
            .zones
            .iter()
            .map(|z| z.id)
            .collect();
        {
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.on = true;
            for zone in zones {
                fog.zones.insert(zone, FogState::Never);
            }
            for zone in [0, 3, 4] {
                fog.zones.insert(zone, FogState::InView);
            }
            if zone_one_known {
                fog.zones.insert(1, FogState::InView);
            }
            for id in [9001, 9002] {
                fog.nodes.insert(
                    id,
                    NodeFog {
                        state: FogState::InView,
                        remembered: None,
                        seen: Some(0),
                    },
                );
            }
        }
        app.update();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert!(
            super::super::installed_terrain::inputs(app.world().resource::<ReplayRes>()).is_some()
        );
        app.add_systems(
            Update,
            prepare
                .before(super::super::iso_dressing::update_dressing)
                .before(super::super::iso_richness::update_richness)
                .before(super::super::iso_geothermal_site::update_sites),
        );
        app
    }
    fn discover_thermal_one(app: &mut App) {
        let mut replay = app.world_mut().resource_mut::<ReplayRes>();
        let mut node = replay.map.resources[0].clone();
        node.id = 77777;
        node.zone_id = 1;
        node.resource_type = "geothermal_ore".into();
        replay.map.resources.push(node);
        replay.generation += 1;
    }
    fn dressing_roots(app: &mut App, zone: u32) -> Vec<(Entity, Visibility)> {
        app.world_mut()
            .query::<(
                Entity,
                &super::super::iso_dressing::DressingZone,
                &Visibility,
            )>()
            .iter(app.world())
            .filter(|(_, z, _)| z.zone() == zone)
            .map(|(entity, _, visible)| (entity, *visible))
            .collect()
    }
    fn assert_compatible_layers_visible(app: &mut App) {
        let dressing = dressing_roots(app, 4);
        assert!(!dressing.is_empty());
        assert!(dressing.iter().all(|(_, v)| *v != Visibility::Hidden));
        let colonies: Vec<_> = app
            .world_mut()
            .query::<(&super::super::iso_richness::ColonyZone, &Visibility)>()
            .iter(app.world())
            .filter(|(z, _)| z.zone() == 4)
            .map(|(_, v)| *v)
            .collect();
        assert!(!colonies.is_empty());
        assert!(colonies.iter().all(|v| *v != Visibility::Hidden));
        let sites: Vec<_> = app
            .world_mut()
            .query::<(
                &super::super::iso_geothermal_site::GeothermalSite,
                &Visibility,
            )>()
            .iter(app.world())
            .filter(|(z, _)| z.zone() == 3)
            .map(|(_, v)| *v)
            .collect();
        assert!(!sites.is_empty());
        assert!(sites.iter().all(|v| *v != Visibility::Hidden));
    }
    #[test]
    fn pending_public_reveal_keeps_compatible_roots_and_hides_obsolete_kit() {
        use crate::overlay_fog::FogState;
        let mut app = pending_visibility_fixture(false);
        let original = dressing_roots(&mut app, 1);
        assert_eq!(original.len(), 1);
        assert_eq!(original[0].1, Visibility::Hidden);
        assert_compatible_layers_visible(&mut app);
        discover_thermal_one(&mut app);
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(1, FogState::InView);
        for _ in 0..5 {
            app.update();
            assert!(app.world().resource::<SurfacePreparation>().pending());
            let current = dressing_roots(&mut app, 1);
            assert_eq!(current[0].0, original[0].0);
            assert_eq!(
                current[0].1,
                Visibility::Hidden,
                "actual pending discovery updater must not reveal the retained IceSheet kit"
            );
            assert_compatible_layers_visible(&mut app);
            assert!(
                dressing_roots(&mut app, 5)
                    .iter()
                    .all(|(_, v)| *v == Visibility::Hidden)
            );
        }
    }
    #[test]
    fn pending_descriptor_change_hides_a_previously_visible_kit_without_fog_change() {
        let mut app = pending_visibility_fixture(true);
        let original = dressing_roots(&mut app, 1);
        assert_eq!(original.len(), 1);
        assert_ne!(original[0].1, Visibility::Hidden);
        discover_thermal_one(&mut app);
        for _ in 0..3 {
            app.update();
            assert_eq!(
                dressing_roots(&mut app, 1),
                vec![(original[0].0, Visibility::Hidden)]
            );
            assert_compatible_layers_visible(&mut app);
        }
    }
    #[test]
    fn pending_membership_and_remembered_visibility_use_the_applied_installed_stamp() {
        use crate::overlay_fog::FogState;
        use bevy::ecs::system::RunSystemOnce;
        let mut app = pending_visibility_fixture(false);
        discover_thermal_one(&mut app);
        {
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.zones.insert(1, FogState::InView);
            fog.zones.insert(4, FogState::Remembered);
            // Zone5 retains the same authored descriptor, but no actual
            // height application has admitted it to installed membership.
            fog.zones.insert(5, FogState::InView);
        }
        app.update();
        assert!(
            dressing_roots(&mut app, 5)
                .iter()
                .all(|(_, v)| *v == Visibility::Hidden)
        );
        assert_compatible_layers_visible(&mut app);
        // Apply the actual known-height update, without relabeling its old
        // map. Compatible zone5 is now eligible, obsolete zone1 remains not.
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        app.update();
        assert!(
            dressing_roots(&mut app, 5)
                .iter()
                .all(|(_, v)| *v != Visibility::Hidden)
        );
        assert!(
            dressing_roots(&mut app, 1)
                .iter()
                .all(|(_, v)| *v == Visibility::Hidden)
        );
        assert_compatible_layers_visible(&mut app);
    }
    #[test]
    fn pending_changed_descriptors_hide_retained_colonies_sites_and_region_props() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = pending_visibility_fixture(false);
        let colonies: Vec<_> = app
            .world_mut()
            .query::<(Entity, &super::super::iso_richness::ColonyZone, &Visibility)>()
            .iter(app.world())
            .filter(|(_, zone, _)| zone.zone() == 4)
            .map(|(entity, _, v)| (entity, *v))
            .collect();
        let sites: Vec<_> = app
            .world_mut()
            .query::<(
                Entity,
                &super::super::iso_geothermal_site::GeothermalSite,
                &Visibility,
            )>()
            .iter(app.world())
            .filter(|(_, zone, _)| zone.zone() == 3)
            .map(|(entity, _, v)| (entity, *v))
            .collect();
        let props: Vec<_> = app
            .world_mut()
            .query::<(
                Entity,
                &super::super::iso_world::PublicRegionScenery,
                &Visibility,
            )>()
            .iter(app.world())
            .filter(|(_, zone, _)| zone.zone() == 4)
            .map(|(entity, _, v)| (entity, *v))
            .collect();
        for roots in [&colonies, &sites, &props] {
            assert!(!roots.is_empty());
            assert!(roots.iter().all(|(_, v)| *v != Visibility::Hidden));
        }
        discover_thermal_one(&mut app);
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            let original = replay.map.resources[0].clone();
            for (id, zone, kind) in [
                (77801, 3, "xenoflora_sample"),
                (77802, 3, "xenoflora_sample"),
                (77803, 4, "geothermal_ore"),
                (77804, 4, "geothermal_ore"),
            ] {
                let mut node = original.clone();
                node.id = id;
                node.zone_id = zone;
                node.resource_type = kind.into();
                replay.map.resources.push(node);
            }
        }
        app.update();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        for roots in [&colonies, &sites, &props] {
            for (entity, _) in roots {
                assert_eq!(
                    app.world().get::<Visibility>(*entity),
                    Some(&Visibility::Hidden),
                    "a previously visible root now describes an obsolete public region"
                );
            }
        }
        assert!(app.world().resource::<SurfacePreparation>().pending());
    }

    #[test]
    fn queued_future_kit_is_eligible_under_its_hidden_stage_and_after_handoff() {
        use super::super::{
            discovery,
            surface_layers::{Construction, StagedLayer},
        };
        use bevy::ecs::system::RunSystemOnce;
        let (mut app, author) =
            super::super::surface_layers::tests::future_terrain_fixture_with_visibility(false);
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            replay.map = author.map.clone();
            replay.generation += 1;
        }
        app.init_resource::<SurfacePreparation>();
        app.world_mut().run_system_once(prepare).unwrap();
        assert!(app.world().resource::<SurfacePreparation>().pending());
        let root = app.world().resource::<Construction>().root;
        for _ in 0..author.map.zones.len() + 1 {
            app.world_mut().run_system_once(discovery::begin).unwrap();
            if !app.world_mut().run_system_once(discovery::active).unwrap() {
                break;
            }
            app.world_mut()
                .run_system_once(super::super::iso_dressing::spawn_dressing)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_geothermal_site::spawn_sites)
                .unwrap();
            app.world_mut().run_system_once(discovery::finish).unwrap();
        }
        app.world_mut()
            .run_system_once(super::super::iso_dressing::update_dressing)
            .unwrap();
        let staged: Vec<_> = app
            .world_mut()
            .query_filtered::<(
                Entity,
                &super::super::iso_dressing::DressingZone,
                &StagedLayer,
                &Visibility,
            ), (
                With<Mesh3d>,
                Without<super::super::ground_swatch::GroundSwatch>,
            )>()
            .iter(app.world())
            .filter(|(_, zone, stage, _)| zone.zone() == 4 && stage.0 == root)
            .map(|(entity, _, _, v)| (entity, *v))
            .collect();
        app.world_mut()
            .run_system_once(super::super::iso_geothermal_site::update_sites)
            .unwrap();
        let sites: Vec<_> = app
            .world_mut()
            .query::<(
                Entity,
                &super::super::iso_geothermal_site::GeothermalSite,
                &StagedLayer,
                &Visibility,
            )>()
            .iter(app.world())
            .filter(|(_, zone, stage, _)| zone.zone() == 1 && stage.0 == root)
            .map(|(entity, _, _, v)| (entity, *v))
            .collect();
        assert_eq!(sites.len(), 1);
        assert_ne!(sites[0].1, Visibility::Hidden);
        assert_eq!(staged.len(), 1);
        assert_ne!(staged[0].1, Visibility::Hidden);
        assert_eq!(
            app.world().get::<Visibility>(root),
            Some(&Visibility::Hidden)
        );
        // Exercise the visibility consumer after the publisher's exact
        // detach/remove interface. This CPU fixture does not emulate GPU
        // readiness or authorize the real atomic publication gate.
        app.world_mut().run_schedule(PostUpdate);
        assert!(
            !app.world()
                .get::<InheritedVisibility>(staged[0].0)
                .unwrap()
                .get()
        );
        assert!(
            !app.world()
                .get::<InheritedVisibility>(sites[0].0)
                .unwrap()
                .get()
        );
        let roots: Vec<_> = app
            .world_mut()
            .query::<(Entity, &StagedLayer)>()
            .iter(app.world())
            .filter(|(_, stage)| stage.0 == root)
            .map(|(entity, _)| entity)
            .collect();
        for entity in roots {
            app.world_mut()
                .entity_mut(entity)
                .remove::<StagedLayer>()
                .remove::<ChildOf>();
        }
        app.world_mut().despawn(root);
        app.world_mut().remove_resource::<Construction>();
        app.world_mut()
            .resource_mut::<SurfacePreparation>()
            .observe(None);
        app.world_mut()
            .run_system_once(super::super::iso_dressing::update_dressing)
            .unwrap();
        assert_ne!(
            app.world().get::<Visibility>(staged[0].0),
            Some(&Visibility::Hidden)
        );
        app.world_mut()
            .run_system_once(super::super::iso_geothermal_site::update_sites)
            .unwrap();
        app.world_mut().run_schedule(PostUpdate);
        assert!(
            app.world()
                .get::<InheritedVisibility>(staged[0].0)
                .unwrap()
                .get()
        );
        assert!(
            app.world()
                .get::<InheritedVisibility>(sites[0].0)
                .unwrap()
                .get()
        );
    }

    #[test]
    fn production_preparation_retains_installed_mesh_and_reset_cancels_work() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<SurfacePreparation>();
        let old = app.world().resource::<IsoTerrain>().surface();
        let assets = app.world().resource::<Assets<Mesh>>().len();
        app.world_mut().run_system_once(prepare).unwrap();
        assert!(app.world().resource::<SurfacePreparation>().job.is_none());
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            let mut node = replay.map.resources[0].clone();
            node.id = 77777;
            node.zone_id = 1;
            node.resource_type = "geothermal_ore".into();
            replay.map.resources.push(node);
            replay.generation += 1;
        }
        app.world_mut().run_system_once(prepare).unwrap();
        assert!(app.world().resource::<SurfacePreparation>().pending());
        assert!(app.world().resource::<SurfacePreparation>().job.is_some());
        let cancel = app
            .world()
            .resource::<SurfacePreparation>()
            .job
            .as_ref()
            .unwrap()
            .cancel
            .clone();
        app.world_mut().run_system_once(clear).unwrap();
        assert!(cancel.load(Ordering::Relaxed));
        assert!(
            app.world()
                .resource::<SurfacePreparation>()
                .prepared
                .is_none()
        );
        // The cancellation does not mutate the actual installed scene or
        // allocate a mesh asset. Only a later atomic install may do that.
        assert_eq!(app.world().resource::<IsoTerrain>().surface(), old);
        assert!(app.world().resource::<Assets<Mesh>>().contains(&old));
        assert_eq!(app.world().resource::<Assets<Mesh>>().len(), assets);
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(20);
        while app
            .world()
            .resource::<SurfacePreparation>()
            .prepared
            .is_none()
        {
            app.world_mut().run_system_once(prepare).unwrap();
            assert!(
                std::time::Instant::now() < deadline,
                "bounded CPU constructor failed to drain"
            );
            std::thread::yield_now();
        }
        let preparation = app.world().resource::<SurfacePreparation>();
        let (key, surface) = preparation.prepared.as_ref().unwrap();
        assert_eq!(
            &key.layout,
            &LayoutKey::new(app.world().resource::<ReplayRes>())
        );
        assert!(surface.map.resources.iter().any(|node| node.id == 77777));
        assert_eq!(app.world().resource::<IsoTerrain>().surface(), old);
        assert_eq!(app.world().resource::<Assets<Mesh>>().len(), assets + 1);
    }

    #[test]
    fn prepared_known_attributes_match_the_actual_installed_constructor() {
        use crate::overlay_fog::FogState;
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<crate::focus::Focus>()
            .init_resource::<super::super::beasts::FaunaHistory>()
            .init_resource::<super::super::fauna_footprint::Footprints>();
        app.world_mut()
            .run_system_once(super::super::installed_terrain::register)
            .unwrap();
        for restricted in [false, true] {
            {
                let zones: Vec<_> = app
                    .world()
                    .resource::<ReplayRes>()
                    .map
                    .zones
                    .iter()
                    .map(|z| z.id)
                    .collect();
                let mut fog = app.world_mut().resource_mut::<FogView>();
                fog.on = restricted;
                for zone in zones {
                    fog.zones.insert(
                        zone,
                        if zone == 3 {
                            FogState::InView
                        } else {
                            FogState::Never
                        },
                    );
                }
            }
            app.world_mut()
                .run_system_once(super::super::iso_world::update_world)
                .unwrap();
            let replay = app.world().resource::<ReplayRes>();
            let view = terrain_view(
                replay,
                app.world().resource::<Playback>(),
                app.world().resource::<FogView>(),
                None,
            );
            let mut builder = SurfaceBuilder::new(
                Arc::new(replay.map.clone()),
                &regions::regions(replay),
                view.regions,
                view.fields,
            );
            while !builder.step() {}
            let prepared = builder.finish();
            assert!(prepared.nonempty());
            let bank = prepared.bank.as_ref().expect("reference Rime bank");
            assert!(
                bank.mesh
                    .as_ref()
                    .is_some_and(|mesh| mesh.count_vertices() > 0)
            );
            assert_eq!(
                bank.active, restricted,
                "the baked field hides the bank only when both sites are known"
            );
            app.world()
                .resource::<IsoTerrain>()
                .assert_prepared_inputs(&prepared.inputs);
            app.world().resource::<IsoTerrain>().assert_prepared_bank(
                prepared.bank.as_ref(),
                app.world().resource::<Assets<Mesh>>(),
            );
            let handle = app.world().resource::<IsoTerrain>().surface();
            let actual = app
                .world()
                .resource::<Assets<Mesh>>()
                .get(&handle)
                .unwrap()
                .clone();
            // The independent constructor supplies both the vertex bytes and
            // the actual known-region rock partition; no index normalization.
            assert_eq!(
                super::super::geometry::mesh_bytes(&actual),
                super::super::geometry::mesh_bytes(&prepared.primary.mesh)
            );
            let applied = prepared.inputs.known.clone();
            let key = LayoutKey::new(replay);
            let known_key =
                terrain_view(replay, app.world().resource(), app.world().resource(), None).key;
            let original = app.world().resource::<IsoTerrain>();
            let bank = original.bank();
            let (moved, stamp) = IsoTerrain::prepared(
                prepared,
                key.clone(),
                known_key,
                original.surface(),
                original.material(),
                bank,
            );
            assert_eq!(moved.layout(), &key);
            assert!(super::super::installed_terrain::same_regions(
                &stamp.applied,
                &applied
            ));
            assert_eq!(moved.surface(), original.surface());
            assert_eq!(moved.material(), original.material());
        }
    }

    #[test]
    fn public_view_changes_reuse_raw_geometry_and_do_not_cancel_its_worker() {
        use crate::overlay_fog::FogState;
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<SurfacePreparation>();
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            let mut node = replay.map.resources[0].clone();
            node.id = 654321;
            node.zone_id = 1;
            node.resource_type = "geothermal_ore".into();
            replay.map.resources.push(node);
            replay.generation += 1;
        }
        app.world_mut().run_system_once(prepare).unwrap();
        let cancel = app
            .world()
            .resource::<SurfacePreparation>()
            .job
            .as_ref()
            .unwrap()
            .cancel
            .clone();
        {
            let ids: Vec<_> = app
                .world()
                .resource::<ReplayRes>()
                .map
                .zones
                .iter()
                .map(|z| z.id)
                .collect();
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.on = true;
            for id in ids {
                fog.zones.insert(
                    id,
                    if id == 3 {
                        FogState::InView
                    } else {
                        FogState::Never
                    },
                );
            }
        }
        app.world_mut().run_system_once(prepare).unwrap();
        assert!(
            !cancel.load(Ordering::Relaxed),
            "a fog/field change cannot discard the expensive raw shape"
        );
        let drain = |app: &mut App| {
            let deadline = std::time::Instant::now() + std::time::Duration::from_secs(20);
            while app
                .world()
                .resource::<SurfacePreparation>()
                .prepared
                .is_none()
            {
                app.world_mut().run_system_once(prepare).unwrap();
                assert!(
                    std::time::Instant::now() < deadline,
                    "bounded CPU attribute work failed to complete"
                );
                std::thread::yield_now();
            }
        };
        drain(&mut app);
        let preparation = app.world().resource::<SurfacePreparation>();
        let cached = preparation.cached.as_ref().unwrap();
        let horizon = cached.horizon.clone();
        let baseline = cached.baseline.clone();
        let bytes = super::super::geometry::mesh_bytes(&baseline.mesh);
        let (restricted_key, restricted) = preparation.prepared.as_ref().unwrap();
        assert_eq!(restricted_key.known.len(), 1);
        assert!(
            restricted.horizon.is_none(),
            "the raw horizon is already cached"
        );
        let restricted_bytes = super::super::geometry::mesh_bytes(&restricted.primary.mesh);
        app.world_mut().resource_mut::<FogView>().on = false;
        app.world_mut().run_system_once(prepare).unwrap();
        drain(&mut app);
        let preparation = app.world().resource::<SurfacePreparation>();
        let cached = preparation.cached.as_ref().unwrap();
        assert_eq!(
            cached.horizon, horizon,
            "live attributes cannot reallocate the horizon"
        );
        assert_eq!(
            super::super::geometry::mesh_bytes(&cached.baseline.mesh),
            bytes
        );
        let (full_key, full) = preparation.prepared.as_ref().unwrap();
        assert!(full_key.known.len() > 1);
        assert!(full.horizon.is_none());
        assert_ne!(
            super::super::geometry::mesh_bytes(&full.primary.mesh),
            restricted_bytes
        );
        app.world_mut().run_system_once(clear).unwrap();
        assert!(
            app.world()
                .resource::<SurfacePreparation>()
                .cached
                .is_none()
        );
        assert!(
            app.world()
                .resource::<SurfacePreparation>()
                .prepared
                .is_none()
        );
    }

    #[test]
    fn production_gpu_staging_keeps_old_drawables_and_requires_a_render_report() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<SurfacePreparation>()
            .init_resource::<GpuAssets>();
        let old = app.world().resource::<IsoTerrain>().surface();
        let count = app.world().resource::<Assets<Mesh>>().len();
        let replay = app.world().resource::<ReplayRes>();
        let key = surface_key(replay);
        let surface = built(replay);
        {
            let mut preparation = app.world_mut().resource_mut::<SurfacePreparation>();
            preparation.observe(Some(key.clone()));
            preparation.accept(key, 0, Some(surface));
        }
        app.world_mut().run_system_once(stage).unwrap();
        let preparation = app.world().resource::<SurfacePreparation>();
        assert!(preparation.prepared.is_none());
        let staged = preparation.staged.as_ref().unwrap();
        assert_ne!(old, staged.primary);
        assert_ne!(old, staged.horizon);
        assert_eq!(staged.settled_frames, 0);
        assert!(
            preparation.pending(),
            "CPU assets cannot establish upload completion"
        );
        assert_eq!(app.world().resource::<Assets<Mesh>>().len(), count + 3);
        assert_eq!(app.world().resource::<IsoTerrain>().surface(), old);
        for _ in 0..4 {
            app.world_mut().run_system_once(stage).unwrap();
        }
        assert_eq!(
            app.world()
                .resource::<SurfacePreparation>()
                .staged
                .as_ref()
                .unwrap()
                .settled_frames,
            0
        );
        app.world_mut().run_system_once(clear).unwrap();
        assert!(
            app.world()
                .resource::<SurfacePreparation>()
                .staged
                .is_none()
        );
        assert_eq!(app.world().resource::<IsoTerrain>().surface(), old);
    }

    #[test]
    fn replacement_material_keeps_installed_uniforms_and_texture_unchanged() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<SurfacePreparation>()
            .init_resource::<GpuAssets>();
        let old = app.world().resource::<IsoTerrain>().material();
        let old_material = app
            .world()
            .resource::<Assets<super::super::iso_thermal_material::ThermalTerrainMaterial>>()
            .get(&old)
            .unwrap()
            .clone();
        assert_eq!(old_material.extension.uniform.site.coastal_side.w, 0.0);
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            for zone in [1, 2] {
                let mut node = replay.map.resources[0].clone();
                node.id = 32100 + zone as u64;
                node.zone_id = zone;
                node.resource_type = "geothermal_ore".into();
                replay.map.resources.push(node);
            }
        }
        let replay = app.world().resource::<ReplayRes>();
        let key = surface_key(replay);
        let source = built(replay);
        let distance_bytes = source.route_distance.as_ref().unwrap().data.clone();
        {
            let mut preparation = app.world_mut().resource_mut::<SurfacePreparation>();
            preparation.observe(Some(key.clone()));
            preparation.accept(key, 0, Some(source));
        }
        app.world_mut().run_system_once(stage).unwrap();
        let preparation = app.world().resource::<SurfacePreparation>();
        let staged = preparation.staged.as_ref().unwrap();
        let materials = app
            .world()
            .resource::<Assets<super::super::iso_thermal_material::ThermalTerrainMaterial>>();
        let new = materials.get(&staged.material).unwrap();
        let frozen = materials.get(&staged.frozen).unwrap();
        assert_ne!(staged.material, old);
        assert_eq!(new.extension.uniform.site.coastal_side.w, 1.0);
        assert_eq!(frozen.extension.uniform.site.coastal_side.w, 0.0);
        assert_eq!(
            frozen.extension.uniform.site.vent_mouths,
            [Vec4::ZERO; super::super::iso_thermal_material::VENT_MOUTHS]
        );
        assert_ne!(
            new.extension.route_distance,
            old_material.extension.route_distance
        );
        assert_eq!(
            app.world()
                .resource::<Assets<Image>>()
                .get(&new.extension.route_distance)
                .unwrap()
                .data,
            distance_bytes
        );
        let retained = materials.get(&old).unwrap();
        assert_eq!(
            retained.extension.uniform.site.coastal_axis,
            old_material.extension.uniform.site.coastal_axis
        );
        assert_eq!(
            retained.extension.uniform.site.coastal_side,
            old_material.extension.uniform.site.coastal_side
        );
        assert_eq!(
            retained.extension.route_distance,
            old_material.extension.route_distance
        );
        assert_eq!(app.world().resource::<IsoTerrain>().material(), old);
        assert!(
            preparation.pending(),
            "CPU material allocation is not GPU or shader readiness"
        );
    }

    #[test]
    fn known_permission_and_vent_changes_reject_stale_preparation() {
        let mut replay = sample();
        let all = regions::regions(&replay);
        let view = TerrainView {
            regions: all.clone(),
            key: all.iter().map(|r| (r.zone, r.biome, 0, 0, 0)).collect(),
            fields: vec![],
        };
        let original = SurfaceKey::new(&replay, &all, &view, &FogView::default());
        let fog = FogView {
            on: true,
            ..default()
        };
        assert_ne!(
            original,
            SurfaceKey::new(&replay, &all, &view, &fog),
            "current mouth visibility is a material input even when region fields match"
        );
        let mut reduced = view;
        reduced.key.pop();
        reduced.regions.pop();
        assert_ne!(
            original,
            SurfaceKey::new(&replay, &all, &reduced, &FogView::default())
        );
        let mut node = replay
            .map
            .resources
            .iter()
            .find(|n| n.resource_type == "geothermal_ore")
            .unwrap()
            .clone();
        node.id += 100000;
        replay.map.resources.push(node);
        assert_ne!(
            original,
            SurfaceKey::new(
                &replay,
                &all,
                &TerrainView {
                    regions: all.clone(),
                    key: original.known.clone(),
                    fields: vec![]
                },
                &FogView::default(),
            )
        );
        let mut preparation = SurfacePreparation::default();
        let changed = SurfaceKey::new(&replay, &all, &reduced, &FogView::default());
        preparation.observe(Some(original.clone()));
        preparation.observe(Some(changed));
        preparation.accept(original, 0, Some(built(&sample())));
        assert!(preparation.pending());
        assert!(preparation.prepared.is_none());
    }

    #[test]
    fn changed_target_and_reset_reject_complete_old_worker_results() {
        let replay = sample();
        let key = surface_key(&replay);
        let mut next = sample();
        next.map.zones[0].x += 1.0;
        let next_key = surface_key(&next);
        let mut preparation = SurfacePreparation::default();
        preparation.observe(Some(key.clone()));
        let result = built(&replay);
        preparation.observe(Some(next_key));
        preparation.accept(key.clone(), 0, Some(result));
        assert!(preparation.pending());
        assert!(preparation.prepared.is_none());
        preparation.observe(Some(key.clone()));
        preparation.epoch += 1;
        preparation.accept(key.clone(), 0, Some(built(&replay)));
        assert!(
            preparation.pending(),
            "a previous scene result cannot replace the new scene"
        );
        preparation.accept(key, 1, Some(built(&replay)));
        assert!(preparation.prepared.is_some());
        assert!(
            preparation.pending(),
            "a complete detached result is not an installed scene"
        );
        preparation.observe(None);
        assert!(preparation.prepared.is_none());
    }
}
