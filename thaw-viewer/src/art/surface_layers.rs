//! Build replacement public scenery with the terrain constructor's inputs.
//! Staging never changes the live replay, its fog, or the installed sampler.
use std::sync::Arc;

use bevy::ecs::system::EntityCommands;
use bevy::prelude::*;

use super::regions::Region;
use crate::replay::{MapData, Replay, ReplayRes};

#[derive(Resource)]
pub(crate) struct Construction {
    pub(super) root: Entity,
    pub(super) primary: Handle<Mesh>,
    pub(super) material: Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
    pub(super) replay: ReplayRes,
    pub(super) known: Arc<[Region]>,
    pub(super) generation: u64,
}
impl Construction {
    pub(super) fn new(
        root: Entity,
        source: &ReplayRes,
        map: &Arc<MapData>,
        known: Arc<[Region]>,
        primary: Handle<Mesh>,
        material: Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
    ) -> Self {
        Self {
            root,
            primary,
            material,
            known,
            generation: source.generation,
            // Static authors read episode/map data only. Do not clone the
            // live timeline or borrow its installed-height derived table.
            replay: ReplayRes(Replay {
                episode: source.episode.clone(),
                map: (**map).clone(),
                ..default()
            }),
        }
    }
}

#[derive(Component)]
pub(crate) struct StagedLayer(pub(super) Entity);

pub(super) fn belongs(staged: Option<&StagedLayer>, construction: Option<&Construction>) -> bool {
    match (staged, construction) {
        (None, None) => true,
        (Some(staged), Some(construction)) => staged.0 == construction.root,
        _ => false,
    }
}

/// Retained region kits may describe an older public map while replacement
/// geometry prepares. Keep compatible installed scenery, but never reveal
/// a kit whose authored descriptor or applied membership is obsolete.
pub(super) struct SceneryVisibility {
    pending: bool,
    current: Vec<Region>,
    retained: Vec<Region>,
    future: Option<(Entity, Vec<Region>)>,
}
impl SceneryVisibility {
    pub(super) fn new(
        replay: &Replay,
        preparation: Option<&super::surface_prepare::SurfacePreparation>,
        construction: Option<&Construction>,
    ) -> Self {
        let pending = preparation.is_some_and(|preparation| preparation.pending());
        if !pending {
            return Self {
                pending,
                current: vec![],
                retained: vec![],
                future: None,
            };
        }
        let current = super::regions::regions(replay);
        let retained = super::installed_terrain::inputs(replay).map_or_else(Vec::new, |inputs| {
            super::regions::on_map(&inputs.map)
                .into_iter()
                .filter(|region| {
                    inputs
                        .known
                        .iter()
                        .any(|applied| same_descriptor(region, applied))
                })
                .collect()
        });
        let future = construction.map(|construction| {
            (
                construction.root,
                super::regions::regions(&construction.replay)
                    .into_iter()
                    .filter(|region| {
                        construction
                            .known
                            .iter()
                            .any(|applied| same_descriptor(region, applied))
                    })
                    .collect(),
            )
        });
        Self {
            pending,
            current,
            retained,
            future,
        }
    }
    pub(super) fn allows(&self, zone: u32, staged: Option<&StagedLayer>) -> bool {
        if !self.pending {
            return true;
        }
        let source = match staged {
            None => &self.retained,
            Some(staged) => match &self.future {
                Some((root, regions)) if *root == staged.0 => regions,
                _ => return false,
            },
        };
        self.current
            .iter()
            .find(|region| region.zone == zone)
            .is_some_and(|current| {
                source
                    .iter()
                    .any(|authored| same_descriptor(current, authored))
            })
    }
    pub(super) fn allows_node(&self, map: &MapData, id: u64, staged: Option<&StagedLayer>) -> bool {
        !self.pending
            || map
                .resources
                .iter()
                .find(|node| node.id == id)
                .is_some_and(|node| self.allows(node.zone_id, staged))
    }
}
fn same_descriptor(a: &Region, b: &Region) -> bool {
    a.zone == b.zone
        && a.biome == b.biome
        && a.center.to_array().map(f32::to_bits) == b.center.to_array().map(f32::to_bits)
        && a.radius.to_bits() == b.radius.to_bits()
}
/// Per-system change detection, not an expected-root or provenance registry.
#[derive(Default)]
pub(crate) struct SceneryVisibilityState(Option<(bool, u64, u64, Option<Entity>)>);
impl SceneryVisibilityState {
    pub(super) fn refresh(
        &mut self,
        replay: &Replay,
        preparation: Option<&super::surface_prepare::SurfacePreparation>,
        construction: Option<&Construction>,
    ) -> bool {
        let pending = preparation.is_some_and(|preparation| preparation.pending());
        let key = (
            pending,
            replay.generation,
            if pending {
                super::installed_terrain::revision(replay)
            } else {
                0
            },
            construction.map(|construction| construction.root),
        );
        let changed = self.0 != Some(key);
        self.0 = Some(key);
        changed
    }
}

pub(super) fn spawn<'a, B: Bundle>(
    commands: &'a mut Commands<'_, '_>,
    construction: Option<&Construction>,
    bundle: B,
) -> EntityCommands<'a> {
    let mut entity = commands.spawn(bundle);
    if let Some(construction) = construction {
        entity.insert((StagedLayer(construction.root), ChildOf(construction.root)));
    }
    entity
}

pub(super) fn height(
    p: Vec2,
    allowed: &[Region],
    replay: &ReplayRes,
    construction: Option<&Construction>,
) -> f32 {
    if let Some(construction) = construction {
        let known: Vec<_> = construction
            .known
            .iter()
            .filter(|region| allowed.iter().any(|allowed| allowed.zone == region.zone))
            .cloned()
            .collect();
        super::iso_surface::ground_height_on_map(p, &known, &construction.replay.map)
    } else {
        super::iso_surface::visible_ground_height(p, allowed, replay)
    }
}

pub(super) fn clear(mut commands: Commands) {
    commands.remove_resource::<Construction>();
}

/// One immutable future drawable. Flags are matched against an actually
/// compiled retained owner; unsupported per-instance pipeline inputs remain
/// pending rather than borrowing an unrelated cached pipeline.
pub(super) struct Draw {
    pub(super) mesh: Handle<Mesh>,
    pub(super) material: bevy::asset::UntypedAssetId,
    pub(super) images: Vec<AssetId<Image>>,
    pub(super) layers: bevy::camera::visibility::RenderLayers,
    pub(super) no_cast: bool,
    pub(super) no_receive: bool,
}

impl Draw {
    pub(super) fn standard(
        mesh: Handle<Mesh>,
        material: &Handle<StandardMaterial>,
        assets: &Assets<StandardMaterial>,
        no_cast: bool,
        no_receive: bool,
    ) -> Option<Self> {
        Self::with_material(
            mesh,
            material.id().untyped(),
            assets.get(material)?,
            no_cast,
            no_receive,
        )
    }
    pub(super) fn thermal(
        mesh: Handle<Mesh>,
        material: &Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
        assets: &Assets<super::iso_thermal_material::ThermalTerrainMaterial>,
    ) -> Option<Self> {
        Self::with_material(
            mesh,
            material.id().untyped(),
            assets.get(material)?,
            false,
            false,
        )
    }
    fn with_material(
        mesh: Handle<Mesh>,
        material: bevy::asset::UntypedAssetId,
        value: &impl bevy::asset::VisitAssetDependencies,
        no_cast: bool,
        no_receive: bool,
    ) -> Option<Self> {
        let mut images = vec![];
        value.visit_dependencies(&mut |id| {
            if let Ok(id) = id.try_typed::<Image>() {
                images.push(id);
            }
        });
        Some(Self {
            mesh,
            material,
            images,
            layers: bevy::camera::visibility::RenderLayers::layer(0),
            no_cast,
            no_receive,
        })
    }
}

/// Actual staged descendants and current fog policy supply this list. There
/// is no expected-root count registry or metadata-only completion shortcut.
pub(super) fn draws(world: &mut World, root: Entity) -> Option<(Vec<Draw>, Vec<Entity>)> {
    use super::{
        iso_dressing::DressingZone, iso_geothermal_site::GeothermalSite, iso_richness::ColonyZone,
    };
    use bevy::light::{NotShadowCaster, NotShadowReceiver};
    let replay = world.resource::<ReplayRes>();
    let fog = world.resource::<crate::overlay_fog::FogView>();
    let children = world.get::<Children>(root)?;
    let mut all = vec![root];
    let mut draws = vec![];
    for entity in children.iter() {
        let entity = world.get_entity(entity).ok()?;
        let required = if let Some(zone) = entity.get::<DressingZone>() {
            super::regions::region_known(fog, zone.zone())
        } else if let Some(zone) = entity.get::<ColonyZone>() {
            super::regions::region_known(fog, zone.zone())
        } else if let Some(region) = entity.get::<super::iso_world::PublicRegionScenery>() {
            super::regions::region_known(fog, region.zone())
        } else if let Some(site) = entity.get::<GeothermalSite>() {
            super::iso_geothermal_site::site_visible(&replay.map, fog, site.zone())
        } else if let Some(site) = entity.get::<super::iso_resource_site::CryoOutcrop>() {
            site.visible(
                replay,
                fog,
                world.resource::<crate::playback::Playback>().tick,
                world.get_resource::<crate::seat::SeatFrames>(),
            )
        } else if let Some(site) = entity.get::<super::iso_geothermal_site::WarmCrevice>() {
            site.visible(
                replay,
                fog,
                world.resource::<crate::playback::Playback>().tick,
            )
        } else {
            // Unmarked lights use the current local visibility policy.
            entity
                .get::<Visibility>()
                .is_none_or(|v| *v != Visibility::Hidden)
        };
        let mut descendants = vec![entity.id()];
        let mut i = 0;
        while i < descendants.len() {
            if let Some(children) = world.get::<Children>(descendants[i]) {
                descendants.extend(children.iter());
            }
            i += 1;
        }
        all.extend(&descendants);
        if !required {
            continue;
        }
        if entity
            .get::<Visibility>()
            .is_some_and(|v| *v == Visibility::Hidden)
        {
            return None;
        }
        if !world_instance_ready(world, entity.id()) {
            return None;
        }
        let mut mesh_count = 0;
        for child in descendants {
            let child = world.get_entity(child).ok()?;
            // Every ancestor below the intentionally hidden staging parent
            // must survive the handoff as visible required content. Check
            // non-mesh parents and nested asset roots before skipping them.
            if child
                .get::<Visibility>()
                .is_some_and(|v| *v == Visibility::Hidden)
                || !world_instance_ready(world, child.id())
            {
                return None;
            }
            let Some(mesh) = child.get::<Mesh3d>() else {
                continue;
            };
            if world
                .resource::<Assets<Mesh>>()
                .get(&mesh.0)
                .is_none_or(|mesh| mesh.count_vertices() == 0)
            {
                return None;
            }
            // The imported decoration is static. Neither lightmaps nor
            // skinning may use this retained static-owner specialization.
            if child.contains::<bevy::mesh::skinning::SkinnedMesh>()
                || child.contains::<bevy::pbr::Lightmap>()
                || child.contains::<bevy::mesh::MeshTag>()
                || child
                    .get::<Visibility>()
                    .is_some_and(|v| *v == Visibility::Hidden)
            {
                return None;
            }
            let no_cast = child.contains::<NotShadowCaster>();
            let no_receive = child.contains::<NotShadowReceiver>();
            let mut draw = if let Some(material) = child.get::<MeshMaterial3d<StandardMaterial>>() {
                Draw::standard(
                    mesh.0.clone(),
                    &material.0,
                    world.resource(),
                    no_cast,
                    no_receive,
                )?
            } else {
                let material = child
                    .get::<MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>>()?;
                let mut draw = Draw::thermal(mesh.0.clone(), &material.0, world.resource())?;
                draw.no_cast = no_cast;
                draw.no_receive = no_receive;
                draw
            };
            draw.layers = child
                .get::<bevy::camera::visibility::RenderLayers>()
                .cloned()
                .unwrap_or_default();
            draws.push(draw);
            mesh_count += 1;
        }
        if (entity.contains::<WorldAssetRoot>()
            || entity.contains::<DressingZone>()
            || entity.contains::<ColonyZone>()
            || entity.contains::<GeothermalSite>()
            || entity.contains::<super::iso_resource_site::CryoOutcrop>()
            || entity.contains::<super::iso_geothermal_site::WarmCrevice>())
            && mesh_count == 0
        {
            return None;
        }
    }
    Some((draws, all))
}

fn world_instance_ready(world: &World, entity: Entity) -> bool {
    use bevy::world_serialization::{WorldAssetRoot, WorldInstance, WorldInstanceSpawner};
    if world.get::<WorldAssetRoot>(entity).is_none() {
        return true;
    }
    // Bevy installs WorldInstance when it queues the spawn. Descendants
    // become available only when the spawner reports that instance ready.
    world.get::<WorldInstance>(entity).is_some_and(|instance| {
        world
            .get_resource::<WorldInstanceSpawner>()
            .is_some_and(|spawner| spawner.instance_is_ready(**instance))
    })
}

pub(super) fn uploaded(world: &mut World, draws: &[Draw], excluded: &[Entity]) -> bool {
    use bevy::camera::visibility::RenderLayers;
    use bevy::light::{NotShadowCaster, NotShadowReceiver};
    // A renderer report can precede a current asset removal. The collector's
    // current presence contract also applies to cached first-person meshes.
    if draws.iter().any(|draw| {
        world
            .resource::<Assets<Mesh>>()
            .get(&draw.mesh)
            .is_none_or(|mesh| mesh.count_vertices() == 0)
    }) {
        return false;
    }
    let candidates: Vec<_> = world
        .query::<(
            Entity,
            &Mesh3d,
            Option<&MeshMaterial3d<StandardMaterial>>,
            Option<&MeshMaterial3d<super::iso_thermal_material::ThermalTerrainMaterial>>,
            Option<&RenderLayers>,
            Has<NotShadowCaster>,
            Has<NotShadowReceiver>,
            Has<bevy::mesh::skinning::SkinnedMesh>,
            Has<bevy::pbr::Lightmap>,
            Has<bevy::mesh::MeshTag>,
        )>()
        .iter(world)
        .filter(|(owner, _, _, _, _, _, _, skinned, lightmap, tag)| {
            !excluded.contains(owner) && !skinned && !lightmap && !tag
        })
        .filter_map(
            |(owner, mesh, standard, thermal, layers, no_cast, no_receive, _, _, _)| {
                let material = match (standard, thermal) {
                    (Some(material), None) => material.0.id().untyped(),
                    (None, Some(material)) => material.0.id().untyped(),
                    _ => return None,
                };
                Some((
                    owner,
                    mesh.0.id(),
                    material,
                    layers.cloned().unwrap_or_default(),
                    no_cast,
                    no_receive,
                ))
            },
        )
        .collect();
    let Some(mut gpu) = world.get_resource_mut::<super::geometry::GpuAssets>() else {
        return false;
    };
    let mut ready = true;
    for draw in draws {
        if !gpu.ready(&[draw.mesh.id()], &[draw.material], &draw.images) {
            ready = false;
        }
        let mut specialized = false;
        for (owner, mesh, material, layers, no_cast, no_receive) in &candidates {
            if *layers != draw.layers
                || *no_cast != draw.no_cast
                || *no_receive != draw.no_receive
                || material.type_id() != draw.material.type_id()
            {
                continue;
            }
            let request = super::terrain_pipeline::Replacement {
                owner: *owner,
                old_mesh: *mesh,
                new_mesh: draw.mesh.id(),
                old_material: *material,
                new_material: draw.material,
            };
            gpu.request_replacement(request);
            specialized |= gpu.replacement_ready(&request);
        }
        ready &= specialized;
    }
    ready
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;
    use bevy::ecs::system::RunSystemOnce;

    fn required_subtree_fixture() -> (App, Entity, Entity, Handle<Mesh>) {
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        let root = app
            .world_mut()
            .spawn((Transform::default(), Visibility::Hidden))
            .id();
        let child = app.world_mut().query_filtered::<Entity, (With<super::super::iso_dressing::DressingZone>, With<Mesh3d>)>().iter(app.world()).next().unwrap();
        let mesh = app.world().get::<Mesh3d>(child).unwrap().0.clone();
        app.world_mut()
            .entity_mut(child)
            .insert((ChildOf(root), Visibility::Inherited));
        assert_eq!(draws(app.world_mut(), root).unwrap().0.len(), 1);
        (app, root, child, mesh)
    }

    #[test]
    fn hidden_nonmesh_ancestor_cannot_authorize_publication() {
        let (mut app, root, child, _) = required_subtree_fixture();
        let parent = app
            .world_mut()
            .spawn((Transform::default(), Visibility::Hidden, ChildOf(child)))
            .id();
        let mesh = app.world_mut().entity_mut(child).take::<Mesh3d>().unwrap();
        let material = app
            .world_mut()
            .entity_mut(child)
            .take::<MeshMaterial3d<StandardMaterial>>()
            .unwrap();
        app.world_mut().spawn((
            mesh,
            material,
            Transform::default(),
            Visibility::Inherited,
            ChildOf(parent),
        ));
        assert!(
            draws(app.world_mut(), root).is_none(),
            "hidden intermediate parent conceals the required mesh"
        );
        app.world_mut()
            .entity_mut(parent)
            .insert(Visibility::Inherited);
        assert!(draws(app.world_mut(), root).is_some());
    }

    #[test]
    fn unloaded_nested_worldasset_cannot_authorize_publication() {
        let (mut app, root, child, _) = required_subtree_fixture();
        let handle = app
            .world()
            .resource::<AssetServer>()
            .load("embedded://mesh/thaw_geothermal_site.glb#Scene0");
        let nested = app
            .world_mut()
            .spawn((
                bevy::world_serialization::WorldAssetRoot(handle),
                Transform::default(),
                Visibility::Inherited,
                ChildOf(child),
            ))
            .id();
        assert!(
            draws(app.world_mut(), root).is_none(),
            "an unloaded nested world asset is required scene content"
        );
        app.world_mut().despawn(nested);
        assert!(draws(app.world_mut(), root).is_some());
    }

    #[test]
    fn queued_world_instances_require_actual_spawn_completion() {
        use bevy::world_serialization::{
            WorldAsset, WorldAssetRoot, WorldInstance, WorldInstanceSpawner, world_instance_spawner,
        };
        for nested in [false, true] {
            let (mut app, root, child, mesh) = required_subtree_fixture();
            app.init_resource::<WorldInstanceSpawner>()
                .register_type::<Mesh3d>()
                .register_type::<MeshMaterial3d<StandardMaterial>>()
                .register_type::<Transform>()
                .register_type::<GlobalTransform>()
                .register_type::<Visibility>()
                .register_type::<InheritedVisibility>()
                .register_type::<ViewVisibility>();
            let handle = app
                .world_mut()
                .resource_mut::<Assets<WorldAsset>>()
                .reserve_handle();
            let asset_root = if nested {
                app.world_mut()
                    .spawn((Transform::default(), Visibility::Inherited, ChildOf(child)))
                    .id()
            } else {
                child
            };
            app.world_mut()
                .entity_mut(asset_root)
                .insert(WorldAssetRoot(handle.clone()));
            app.world_mut()
                .run_system_once(world_instance_spawner)
                .unwrap();
            let instance = **app.world().get::<WorldInstance>(asset_root).unwrap();
            assert!(
                !app.world()
                    .resource::<WorldInstanceSpawner>()
                    .instance_is_ready(instance)
            );
            assert!(
                app.world()
                    .resource::<Assets<WorldAsset>>()
                    .get(&handle)
                    .is_none()
            );
            assert!(
                draws(app.world_mut(), root).is_none(),
                "queue marker is not completion, nested={nested}"
            );
            let material = app
                .world()
                .get::<MeshMaterial3d<StandardMaterial>>(child)
                .unwrap()
                .clone();
            let mut scene = World::new();
            scene.spawn((Mesh3d(mesh), material, Visibility::Inherited));
            app.world_mut()
                .resource_mut::<Assets<WorldAsset>>()
                .insert(handle.id(), WorldAsset::new(scene))
                .unwrap();
            app.world_mut()
                .resource_scope(|world, mut spawner: Mut<WorldInstanceSpawner>| {
                    spawner.spawn_queued_instances(world).unwrap();
                });
            assert!(
                app.world()
                    .resource::<WorldInstanceSpawner>()
                    .instance_is_ready(instance)
            );
            assert_eq!(draws(app.world_mut(), root).unwrap().0.len(), 2);
            app.world_mut()
                .resource_mut::<WorldInstanceSpawner>()
                .unregister_instance(instance);
            assert!(
                draws(app.world_mut(), root).is_none(),
                "stale spawned descendants cannot replace loader completion"
            );
        }
    }

    #[test]
    fn removed_cpu_mesh_cannot_authorize_publication() {
        let (mut app, root, _, mesh) = required_subtree_fixture();
        let removed = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(mesh.id())
            .unwrap();
        assert!(
            draws(app.world_mut(), root).is_none(),
            "a previous render report cannot prove a currently absent mesh"
        );
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .insert(mesh.id(), removed)
            .unwrap();
        assert!(draws(app.world_mut(), root).is_some());
    }

    pub(crate) fn future_terrain_fixture(relocate_moss: bool) -> (App, ReplayRes) {
        future_terrain_fixture_inner(relocate_moss, false)
    }
    pub(crate) fn future_terrain_fixture_with_visibility(relocate_moss: bool) -> (App, ReplayRes) {
        future_terrain_fixture_inner(relocate_moss, true)
    }
    fn future_terrain_fixture_inner(relocate_moss: bool, propagate: bool) -> (App, ReplayRes) {
        let mut app = if propagate {
            super::super::iso_dressing::tests::visibility_app_with_propagation(false)
        } else {
            super::super::iso_dressing::tests::visibility_app(false)
        };
        let source = app.world().resource::<ReplayRes>();
        let mut map = source.map.clone();
        if relocate_moss {
            let zone = map.zones.iter_mut().find(|zone| zone.id == 4).unwrap();
            zone.x = -132.0;
            zone.y = -11.0;
        } else {
            // The bundled sample has no station-to-Moss route. Add that
            // public corridor to exercise the production transect author.
            let camp = map.zones.iter().find(|zone| zone.is_outpost).unwrap();
            let moss = map.zones.iter().find(|zone| zone.id == 4).unwrap();
            let a = [camp.x, camp.y];
            let b = [moss.x, moss.y];
            map.routes.push(crate::replay::Route {
                id: Some(77777),
                a,
                b,
                length: Some(Vec2::from(a).distance(Vec2::from(b))),
            });
        }
        for zone in [1, 2] {
            let mut node = map.resources[0].clone();
            node.id = 77800 + zone as u64;
            node.zone_id = zone;
            map.resources.push(node);
        }
        let author = ReplayRes(Replay {
            episode: source.episode.clone(),
            map: map.clone(),
            ..default()
        });
        let known = super::super::regions::regions(&author).into();
        let root = app
            .world_mut()
            .spawn((Transform::default(), Visibility::Hidden))
            .id();
        let construction = Construction::new(
            root,
            app.world().resource(),
            &Arc::new(map),
            known,
            app.world()
                .resource::<super::super::iso_world::IsoTerrain>()
                .surface(),
            app.world()
                .resource::<super::super::iso_world::IsoTerrain>()
                .material(),
        );
        app.world_mut().insert_resource(construction);
        app.world_mut()
            .resource_mut::<super::super::discovery::DiscoveryRefresh>()
            .prepare_surface_layers(&author);
        (app, author)
    }

    #[test]
    fn staged_scree_uses_future_constructor_height() {
        let (mut app, author) = future_terrain_fixture(true);
        for _ in 0..author.map.zones.len() {
            app.world_mut()
                .run_system_once(super::super::discovery::begin)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_world::refresh_region_scenery)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::discovery::finish)
                .unwrap();
        }
        let candidates: Vec<_> = app
            .world_mut()
            .query::<(
                &bevy::world_serialization::WorldAssetRoot,
                &super::super::iso_world::PublicRegionScenery,
                &StagedLayer,
                &Transform,
            )>()
            .iter(app.world())
            .filter(|(_, region, _, _)| region.zone() == 4)
            .map(|(asset, _, _, transform)| (asset.0.clone(), *transform))
            .collect();
        assert!(!candidates.is_empty());
        let construction = app.world().resource::<Construction>();
        let mut worst = 0.0_f32;
        for (_, transform) in candidates {
            let p = transform.translation.xz();
            let expected = height(
                p,
                &construction.known,
                &construction.replay,
                Some(construction),
            ) + transform.scale.x * 0.65;
            let error = (transform.translation.y - expected).abs();
            println!(
                "staged scree {p:?}: actual={} future={expected} error={error}",
                transform.translation.y
            );
            worst = worst.max(error);
        }
        assert!(
            worst < 0.0001,
            "staged scree still uses the legacy height_at function; worst error={worst}"
        );
    }

    #[test]
    fn staged_transect_lights_moss_rocks_and_conduits_follow_future_ground() {
        use bevy::mesh::VertexAttributeValues;
        let (mut app, author) = future_terrain_fixture(false);
        assert!(
            super::super::iso_transect::public_transect(
                &author,
                &super::super::regions::regions(&author)
            )
            .is_some()
        );
        for _ in 0..author.map.zones.len() {
            app.world_mut()
                .run_system_once(super::super::discovery::begin)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_world::refresh_region_scenery)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_dressing::spawn_dressing)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::discovery::finish)
                .unwrap();
        }
        let roots: Vec<_> = app
            .world_mut()
            .query::<(Entity, &StagedLayer, &Transform)>()
            .iter(app.world())
            .map(|(entity, _, transform)| (entity, *transform))
            .collect();
        let construction = app.world().resource::<Construction>();
        let expected_height = |p| {
            height(
                p,
                &construction.known,
                &construction.replay,
                Some(construction),
            )
        };
        let mut moss_rocks = 0;
        let mut transect_props = 0;
        let mut lights = 0;
        let mut strips = 0;
        for (entity, transform) in roots {
            let p = transform.translation.xz();
            if let Some(asset) = app
                .world()
                .get::<bevy::world_serialization::WorldAssetRoot>(entity)
            {
                let path = app
                    .world()
                    .resource::<AssetServer>()
                    .get_path(asset.0.id())
                    .unwrap();
                let name = path.path().to_string_lossy();
                let offset = if name.contains("thaw_moss_rocks") {
                    moss_rocks += 1;
                    Some(transform.scale.x * 0.55)
                } else if name.contains("thaw_transect_") && !name.contains("crawler") {
                    transect_props += 1;
                    Some(0.23)
                } else {
                    None
                };
                if let Some(offset) = offset {
                    assert!(
                        (transform.translation.y - expected_height(p) - offset).abs() < 0.00001,
                        "{name}"
                    );
                }
            }
            if let Some(light) = app.world().get::<crate::look::LookPointLight>(entity) {
                let offset = match light {
                    crate::look::LookPointLight::Moss => {
                        app.world()
                            .resource::<crate::look::LookConfig>()
                            .look
                            .point_lights
                            .moss
                            .height
                    }
                    crate::look::LookPointLight::Transect(..) => 6.5,
                    _ => continue,
                };
                assert!((transform.translation.y - expected_height(p) - offset).abs() < 0.00001);
                lights += 1;
            }
            if app
                .world()
                .get::<super::super::iso_world::PublicRegionScenery>(entity)
                .is_some()
                && let Some(handle) = app.world().get::<Mesh3d>(entity)
            {
                let mesh = app
                    .world()
                    .resource::<Assets<Mesh>>()
                    .get(&handle.0)
                    .unwrap();
                assert!(
                    mesh.asset_usage
                        .contains(bevy::asset::RenderAssetUsages::MAIN_WORLD)
                );
                let Some(VertexAttributeValues::Float32x3(positions)) =
                    mesh.attribute(Mesh::ATTRIBUTE_POSITION)
                else {
                    panic!("production strip positions missing");
                };
                for p in positions {
                    let offset = p[1] - expected_height(Vec2::new(p[0], p[2]));
                    assert!(
                        [0.065, 0.34, 0.37]
                            .iter()
                            .any(|lift| (offset - lift).abs() < 0.00001),
                        "strip offset {offset}"
                    );
                }
                strips += 1;
            }
        }
        assert!(
            moss_rocks > 0 && transect_props == 3 && lights == 3 && strips == 3,
            "moss={moss_rocks} transect={transect_props} lights={lights} strips={strips}"
        );
    }

    #[test]
    fn staged_production_builders_keep_the_visible_scene_and_current_height_inputs() {
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        app.init_resource::<super::super::surface_prepare::SurfacePreparation>();
        let old_surface = app
            .world()
            .resource::<super::super::iso_world::IsoTerrain>()
            .surface();
        let old_roots: Vec<_> = app
            .world_mut()
            .query_filtered::<Entity, Or<(
                With<super::super::iso_dressing::DressingZone>,
                With<super::super::iso_richness::ColonyZone>,
                With<super::super::iso_geothermal_site::GeothermalSite>,
            )>>()
            .iter(app.world())
            .collect();
        let source = app.world().resource::<ReplayRes>();
        let known: Arc<[Region]> = super::super::regions::regions(source).into();
        let mut map = source.map.clone();
        let mut node = map.resources[0].clone();
        node.id = 77777;
        node.zone_id = 1;
        node.resource_type = "geothermal_ore".into();
        map.resources.push(node);
        let source = ReplayRes(Replay {
            episode: source.episode.clone(),
            map: source.map.clone(),
            generation: source.generation,
            ..default()
        });
        let root = app
            .world_mut()
            .spawn((Transform::default(), Visibility::Hidden))
            .id();
        let construction = Construction::new(
            root,
            &source,
            &Arc::new(map),
            known,
            old_surface.clone(),
            app.world()
                .resource::<super::super::iso_world::IsoTerrain>()
                .material(),
        );
        app.world_mut().insert_resource(construction);
        app.world_mut().resource_scope(
            |world, mut refresh: Mut<super::super::discovery::DiscoveryRefresh>| {
                refresh.prepare_surface_layers(&world.resource::<Construction>().replay);
            },
        );
        // These are the production selected-zone authors and current-fog
        // visibility readers, with fog stable throughout the whole queue.
        for _ in 0..app.world().resource::<ReplayRes>().map.zones.len() {
            app.world_mut()
                .run_system_once(super::super::discovery::begin)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_world::refresh_region_scenery)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_dressing::spawn_dressing)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_richness::spawn_richness)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_resource_site::spawn_sites)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_geothermal_site::spawn_sites)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_dressing::update_dressing)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_richness::update_richness)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::iso_geothermal_site::update_sites)
                .unwrap();
            app.world_mut()
                .run_system_once(super::super::discovery::finish)
                .unwrap();
        }
        assert!(
            app.world()
                .resource::<super::super::discovery::DiscoveryRefresh>()
                .layers_finished()
        );
        assert!(
            app.world()
                .resource::<super::super::discovery::DiscoveryRefresh>()
                .pending(),
            "CPU layer completion is not publication"
        );
        assert_eq!(
            app.world()
                .resource::<super::super::iso_world::IsoTerrain>()
                .surface(),
            old_surface
        );
        assert!(
            !app.world()
                .resource::<ReplayRes>()
                .map
                .resources
                .iter()
                .any(|node| node.id == 77777)
        );
        for entity in old_roots {
            assert!(app.world().get_entity(entity).is_ok());
            assert!(app.world().get::<StagedLayer>(entity).is_none());
        }
        let staged: Vec<_> = app
            .world_mut()
            .query::<(Entity, &StagedLayer, &ChildOf)>()
            .iter(app.world())
            .map(|(entity, staged, parent)| (entity, staged.0, parent.parent()))
            .collect();
        assert!(!staged.is_empty());
        assert!(
            staged
                .iter()
                .all(|(_, staged, parent)| *staged == root && *parent == root)
        );
        assert_eq!(
            *app.world().get::<Visibility>(root).unwrap(),
            Visibility::Hidden
        );
        // Actual authored GLB roots have not spawned their descendants in
        // this CPU fixture. They must reject completion, not count a root.
        assert!(draws(app.world_mut(), root).is_none());
        let construction = app.world().resource::<Construction>();
        let p = Vec2::new(-132.0, -11.0);
        let expected = super::super::iso_surface::ground_height_on_map(
            p,
            &construction.known,
            &construction.replay.map,
        );
        assert_eq!(
            height(
                p,
                &construction.known,
                &construction.replay,
                Some(construction)
            ),
            expected
        );
    }

    #[test]
    fn required_staged_drawables_reject_empty_missing_and_hidden_descendants() {
        let mut app = super::super::iso_dressing::tests::visibility_app(false);
        let root = app
            .world_mut()
            .spawn((Transform::default(), Visibility::Hidden))
            .id();
        let child = app.world_mut().query_filtered::<Entity, (With<super::super::iso_dressing::DressingZone>, With<Mesh3d>)>().iter(app.world()).next().unwrap();
        let mesh = app.world().get::<Mesh3d>(child).unwrap().0.clone();
        app.world_mut()
            .entity_mut(child)
            .insert((ChildOf(root), Visibility::Inherited));
        assert_eq!(draws(app.world_mut(), root).unwrap().0.len(), 1);
        app.world_mut().entity_mut(child).insert(Visibility::Hidden);
        assert!(draws(app.world_mut(), root).is_none());
        app.world_mut()
            .entity_mut(child)
            .insert(Visibility::Inherited);
        *app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .get_mut(&mesh)
            .unwrap() = Mesh::new(
            bevy::mesh::PrimitiveTopology::TriangleList,
            bevy::asset::RenderAssetUsages::default(),
        );
        assert!(draws(app.world_mut(), root).is_none());
        app.world_mut().entity_mut(child).remove::<Mesh3d>();
        assert!(draws(app.world_mut(), root).is_none());
        let handle = app
            .world()
            .resource::<AssetServer>()
            .load("embedded://mesh/thaw_geothermal_site.glb#Scene0");
        app.world_mut()
            .entity_mut(child)
            .insert(bevy::world_serialization::WorldAssetRoot(handle));
        assert!(draws(app.world_mut(), root).is_none());
    }
}
