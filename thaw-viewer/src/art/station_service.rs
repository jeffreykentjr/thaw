//! Optional service hardware on the existing station's loaded airlock anchor.
//! Scene coordinates and attachment offsets are exported meters. The pack's
//! scale converts those meters to world units once, including contact points.

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::{WorldAsset, WorldAssetRoot, WorldInstanceReady};
use serde::Deserialize;

use crate::fx::station::StationAnchors;
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::replay::ReplayRes;

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Appearance {
    pub scene: String,
    /// World units per exported meter, independent of camera zoom.
    pub scale: f32,
    /// Right, up and outward offsets from the airlock sill, in meters.
    pub offset: [f32; 3],
    pub input_port: [f32; 3],
    pub output_port: [f32; 3],
    /// Actual triangle centers on the visible entrance liner and work bar.
    pub deposit_contact: [f32; 3],
    pub process_contact: [f32; 3],
}

impl Appearance {
    pub(super) fn validate(&self) -> Result<(), String> {
        if !self.scene.ends_with(".glb#Scene0")
            || self.scene.starts_with('/')
            || self.scene.contains([':', '\\'])
            || self.scene.contains("..")
        {
            return Err(
                "station service scene must be a relative GLB path ending in #Scene0".into(),
            );
        }
        if !self.scale.is_finite() || !(0.001..=100.0).contains(&self.scale) {
            return Err("station service scale must be between 0.001 and 100".into());
        }
        if [
            self.offset,
            self.input_port,
            self.output_port,
            self.deposit_contact,
            self.process_contact,
        ]
        .iter()
        .flatten()
        .any(|v| !v.is_finite() || v.abs() > 10.0)
            || self.offset[2] <= 0.0
            || Vec3::from_array(self.input_port).distance(Vec3::from_array(self.output_port)) < 0.01
        {
            return Err("station service requires finite meter points, distinct ports and an outward offset".into());
        }
        Ok(())
    }
}

/// Published only for a loaded, surface-validated scene visible to this view.
#[derive(Clone, Copy, Debug)]
pub struct Targets {
    pub input_port: Vec3,
    pub output_port: Vec3,
    pub deposit: Vec3,
    pub process: Vec3,
    pub outward: Vec3,
}

impl Targets {
    pub(crate) fn contact(self, kind: crate::fx::beats::BeatKind) -> Option<Vec3> {
        use crate::fx::beats::BeatKind;
        if !self.input_port.is_finite() || !self.output_port.is_finite() {
            return None;
        }
        match kind {
            BeatKind::Deposit => Some(self.deposit),
            BeatKind::Process => Some(self.process),
            _ => None,
        }
    }
}

#[derive(Component)]
pub(super) struct ServiceRoot {
    appearance: Appearance,
    validated: bool,
    warned: bool,
}

#[derive(Component)]
pub(super) struct Loaded(bevy::asset::AssetId<WorldAsset>);

fn loaded(
    event: On<WorldInstanceReady>,
    mut commands: Commands,
    mut roots: Query<(&mut ServiceRoot, &WorldAssetRoot)>,
) {
    if let Ok((mut root, scene)) = roots.get_mut(event.entity) {
        root.validated = false;
        root.warned = false;
        commands.entity(event.entity).insert(Loaded(scene.0.id()));
    }
}

/// The loaded station root can be translated, but the public authored camp
/// footprint is unrotated. Face away from its center through the loaded door.
fn placement(appearance: &Appearance, door: Vec3, center: Vec2) -> Option<Transform> {
    let outward = Vec3::new(door.x - center.x, 0.0, door.z - center.y).try_normalize()?;
    let rotation = Quat::from_rotation_y(outward.x.atan2(outward.z));
    Some(
        Transform::from_translation(
            door + rotation * Vec3::from_array(appearance.offset) * appearance.scale,
        )
        .with_rotation(rotation)
        .with_scale(Vec3::splat(appearance.scale)),
    )
}

fn targets(appearance: &Appearance, placement: Transform) -> Targets {
    let point = |p| placement.transform_point(Vec3::from_array(p));
    Targets {
        input_port: point(appearance.input_port),
        output_port: point(appearance.output_port),
        deposit: point(appearance.deposit_contact),
        process: point(appearance.process_contact),
        outward: placement.rotation * Vec3::Z,
    }
}

/// Contacts must coincide with actual loaded triangle centers. The creator
/// helper emits those centers in scene space, including the GLB meter root.
/// Requiring outward-facing surfaces keeps a back plate from becoming work.
fn geometry_matches(appearance: &Appearance, triangles: &[[Vec3; 3]]) -> bool {
    let contact = |point: [f32; 3]| {
        let point = Vec3::from_array(point);
        triangles.iter().any(|&[a, b, c]| {
            ((a + b + c) / 3.0).distance(point) < 0.002
                && (b - a)
                    .cross(c - a)
                    .try_normalize()
                    .is_some_and(|n| n.z > 0.5)
        })
    };
    !triangles.is_empty()
        && triangles
            .iter()
            .flatten()
            .all(|p| p.is_finite() && p.z + appearance.offset[2] > 0.005)
        && contact(appearance.deposit_contact)
        && contact(appearance.process_contact)
}

/// Inspect current scene visibility rather than last frame's propagated
/// value. The consumer controls its own root and proposes Inherited only
/// after readiness succeeds; that temporary hiding must not deadlock recovery.
/// Every loaded contact ancestor, and any parent above our root, must remain
/// available and unhidden. Hidden decoration does not become a work surface.
fn contact_visible(
    mut entity: Entity,
    root: Entity,
    visibility: &Query<&Visibility, Without<ServiceRoot>>,
    parents: &Query<&ChildOf>,
) -> bool {
    let mut reached_root = false;
    loop {
        reached_root |= entity == root;
        if entity != root
            && !visibility
                .get(entity)
                .is_ok_and(|v| *v != Visibility::Hidden)
        {
            return false;
        }
        let Ok(parent) = parents.get(entity) else {
            return reached_root;
        };
        entity = parent.parent();
    }
}

/// Compose current local transforms before Bevy's later propagation. A mesh
/// whose current hierarchy disagrees with its propagated world transform is
/// not a stable contact for effects emitted in this frame.
fn current_affine(
    mut entity: Entity,
    stop: Option<Entity>,
    transforms: &Query<&Transform, Without<ServiceRoot>>,
    parents: &Query<&ChildOf>,
) -> Option<bevy::math::Affine3A> {
    let mut affine = bevy::math::Affine3A::IDENTITY;
    loop {
        if Some(entity) == stop {
            return Some(affine);
        }
        affine = transforms.get(entity).ok()?.compute_affine() * affine;
        let Ok(parent) = parents.get(entity) else {
            return stop.is_none().then_some(affine);
        };
        entity = parent.parent();
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn update_service(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    server: Res<AssetServer>,
    meshes: Res<Assets<Mesh>>,
    scenes: Res<Assets<WorldAsset>>,
    mut scene_events: MessageReader<AssetEvent<WorldAsset>>,
    mut anchors: ResMut<StationAnchors>,
    mut roots: Query<(
        Entity,
        &mut ServiceRoot,
        Option<&Loaded>,
        Option<Ref<WorldAssetRoot>>,
        &GlobalTransform,
        &mut Transform,
        &mut Visibility,
    )>,
    parts: Query<(&Mesh3d, &GlobalTransform)>,
    children: Query<&Children>,
    visibility: Query<&Visibility, Without<ServiceRoot>>,
    parents: Query<&ChildOf>,
    transforms: Query<&Transform, Without<ServiceRoot>>,
) {
    // SpawnScene consumes these same events after Update and may replace the
    // descendants under an unchanged handle. Veto their old contacts during
    // that effects frame, then validate the actual current geometry again.
    // Do not clear Loaded: the spawner can debounce repeated modifications
    // without emitting another ready event, which would deadlock recovery.
    let modified: Vec<_> = scene_events
        .read()
        .filter_map(|event| match event {
            AssetEvent::Modified { id } => Some(*id),
            _ => None,
        })
        .collect();
    anchors.service = None;
    let Some(zone) = replay.map.zones.iter().find(|z| z.is_outpost) else {
        for (_, _, _, _, _, _, mut visible) in &mut roots {
            *visible = Visibility::Hidden;
        }
        return;
    };
    // Absent entries retain the world view's compatibility visibility. A
    // remembered station may still draw, but cannot publish actionable work.
    let known = !fog.on
        || !matches!(
            fog.zones.get(&zone.id),
            Some(crate::overlay_fog::FogState::Never | crate::overlay_fog::FogState::Remembered)
        );
    let center = Vec2::new(zone.x, zone.y);
    let Some(door) = anchors.door else {
        for (_, _, _, _, _, _, mut visible) in &mut roots {
            *visible = Visibility::Hidden;
        }
        return;
    };
    if roots.is_empty() {
        if let Some(appearance) = super::presentation::station_service()
            && let Some(placement) = placement(appearance, door, center)
        {
            commands
                .spawn((
                    ServiceRoot {
                        appearance: appearance.clone(),
                        validated: false,
                        warned: false,
                    },
                    WorldAssetRoot(server.load(format!("pack://{}", appearance.scene))),
                    RenderLayers::layer(0),
                    placement,
                    Visibility::Hidden,
                    DespawnOnExit(ViewState::Ready),
                ))
                .observe(loaded);
        }
        return;
    }
    for (entity, mut root, loaded, scene, global, mut transform, mut visible) in &mut roots {
        *visible = Visibility::Hidden;
        let Some(placement) = placement(&root.appearance, door, center) else {
            continue;
        };
        *transform = placement;
        // A changed handle is consumed by SpawnScene after Update. Its old
        // descendants and readiness marker cannot authorize this frame's FX.
        let scene_ready = scene.as_ref().is_some_and(|scene| {
            !scene.is_changed()
                && !modified.contains(&scene.0.id())
                && scenes.contains(scene.0.id())
                && loaded.is_some_and(|loaded| loaded.0 == scene.0.id())
        });
        let has_mesh = children.iter_descendants(entity).any(|e| {
            parts
                .get(e)
                .is_ok_and(|(handle, _)| meshes.contains(&handle.0))
        });
        // The optional panel is small. Recheck its current meshes so a hot
        // reload or partial scene removal cannot retain an absent surface.
        root.validated = false;
        if scene_ready && has_mesh {
            // A spawn event may precede transform propagation. Wait until the
            // scene root has the placement its loaded descendants inherit.
            if !global
                .affine()
                .abs_diff_eq(placement.compute_affine(), 1e-4)
            {
                continue;
            }
            if let Ok(parent) = parents.get(entity) {
                let Some(current) = current_affine(parent.parent(), None, &transforms, &parents)
                else {
                    continue;
                };
                if !global
                    .affine()
                    .abs_diff_eq(current * placement.compute_affine(), 1e-4)
                {
                    continue;
                }
            }
            let mut triangles = Vec::new();
            let mut visible_triangles = Vec::new();
            let mut complete = true;
            for part in children.iter_descendants(entity) {
                let Ok((handle, world)) = parts.get(part) else {
                    continue;
                };
                let Some(mesh) = meshes.get(&handle.0) else {
                    complete = false;
                    break;
                };
                let Ok(surface) = mesh.triangles() else {
                    complete = false;
                    break;
                };
                let Some(local) = current_affine(part, Some(entity), &transforms, &parents) else {
                    complete = false;
                    break;
                };
                if !world.affine().abs_diff_eq(global.affine() * local, 1e-4) {
                    complete = false;
                    break;
                }
                let drawable = contact_visible(part, entity, &visibility, &parents);
                for triangle in surface {
                    let triangle = triangle.vertices.map(|p| local.transform_point3(p));
                    triangles.push(triangle);
                    if drawable {
                        visible_triangles.push(triangle);
                    }
                }
            }
            if complete
                && geometry_matches(&root.appearance, &triangles)
                && geometry_matches(&root.appearance, &visible_triangles)
            {
                root.validated = true;
            } else if complete && !triangles.is_empty() && !root.warned {
                warn!(
                    "Station service contacts, visibility or wall clearance do not match the loaded mesh; keeping the default station targets"
                );
                root.warned = true;
            }
        }
        let shown = known && scene_ready && has_mesh && root.validated;
        *visible = if shown {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if shown {
            anchors.service = Some(targets(&root.appearance, placement));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn appearance() -> Appearance {
        serde_json::from_str(r#"{"scene":"mesh/panel.glb#Scene0","scale":7.3,"offset":[0,0.8219178,0.20],"input_port":[-0.22,0,0],"output_port":[0.22,0,0],"deposit_contact":[-0.22,0.17,0],"process_contact":[-0.22,0.20,-0.12]}"#).unwrap()
    }

    fn contact_triangles(a: &Appearance) -> Vec<[Vec3; 3]> {
        [a.deposit_contact, a.process_contact]
            .map(|p| {
                let p = Vec3::from_array(p);
                [
                    p + Vec3::new(-0.01, -0.01, 0.0),
                    p + Vec3::new(0.01, -0.01, 0.0),
                    p + Vec3::new(0.0, 0.02, 0.0),
                ]
            })
            .to_vec()
    }

    #[test]
    fn old_packs_and_invalid_service_configs() {
        assert!(
            super::super::presentation::parse(r#"{"version":1}"#)
                .unwrap()
                .station_service
                .is_none()
        );
        let mut a = appearance();
        assert!(a.validate().is_ok());
        for scene in [
            "../panel.glb#Scene0",
            "https://x/panel.glb#Scene0",
            "embedded://mesh/thaw_station.glb#Scene0",
            "/panel.glb#Scene0",
        ] {
            a.scene = scene.into();
            assert!(a.validate().is_err());
        }
        a = appearance();
        a.scale = f32::NAN;
        assert!(a.validate().is_err());
        a = appearance();
        a.offset[2] = 0.0;
        assert!(a.validate().is_err());
        a = appearance();
        a.output_port = a.input_port;
        assert!(a.validate().is_err());
    }

    #[test]
    fn scene_meter_root_is_applied_once_to_ports_and_surface_contacts() {
        let a = appearance();
        let door = Vec3::new(-13.505739, 3.5, 13.505739);
        let placement = placement(&a, door, Vec2::ZERO).unwrap();
        let t = targets(&a, placement);
        assert!((t.input_port.distance(t.output_port) - 0.44 * 7.3).abs() < 1e-5);
        assert!((t.input_port.y - door.y - 6.0).abs() < 1e-5);
        assert!(
            (t.deposit - placement.transform_point(Vec3::from_array(a.deposit_contact))).length()
                < 1e-5
        );
        assert!(t.outward.dot((door * Vec3::new(1.0, 0.0, 1.0)).normalize()) > 0.999);
        let triangles = contact_triangles(&a);
        assert!(geometry_matches(&a, &triangles));
        assert!(!geometry_matches(&a, &[]));
        let mut back = triangles.clone();
        back[0].swap(0, 1);
        assert!(!geometry_matches(&a, &back));
        let mut old_target = a.clone();
        old_target.deposit_contact = [0.0, 0.0, 0.0];
        assert!(!geometry_matches(&old_target, &triangles));
        let mut in_wall = triangles;
        in_wall.push([Vec3::new(0.0, 0.0, -0.3); 3]);
        assert!(!geometry_matches(&a, &in_wall));
    }

    #[test]
    fn consumer_requires_loaded_geometry_and_hides_targets_with_the_station() {
        use crate::overlay_fog::FogState;
        use crate::replay::Replay;
        use bevy::asset::RenderAssetUsages;
        use bevy::mesh::PrimitiveTopology;
        let mut replay = ReplayRes(Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let zone = replay.map.zones.iter_mut().find(|z| z.is_outpost).unwrap();
        zone.x = 0.0;
        zone.y = 0.0;
        let zone_id = zone.id;
        let a = appearance();
        let door = Vec3::new(-13.505739, 3.5, 13.505739);
        let place = placement(&a, door, Vec2::ZERO).unwrap();
        let mut app = App::new();
        let mut station = StationAnchors::default();
        station.door = Some(door);
        app.add_plugins((MinimalPlugins, AssetPlugin::default()))
            .insert_resource(replay)
            .insert_resource(FogView::default())
            .insert_resource(station)
            .insert_resource(Assets::<Mesh>::default())
            .insert_resource(Assets::<WorldAsset>::default())
            .add_message::<AssetEvent<WorldAsset>>()
            .add_systems(Update, update_service);
        let scene_handle = app
            .world_mut()
            .resource_mut::<Assets<WorldAsset>>()
            .add(WorldAsset::new(World::new()));
        let root = app
            .world_mut()
            .spawn((
                ServiceRoot {
                    appearance: a.clone(),
                    validated: false,
                    warned: false,
                },
                WorldAssetRoot(scene_handle.clone()),
                place,
                GlobalTransform::from(place),
                Visibility::Hidden,
            ))
            .id();
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        let positions: Vec<[f32; 3]> = contact_triangles(&a)
            .iter()
            .flatten()
            .map(|p| (*p * 10.0).to_array())
            .collect();
        let mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_indices(bevy::mesh::Indices::U32(
            (0..positions.len() as u32).collect(),
        ))
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions.clone());
        let mesh = app.world_mut().resource_mut::<Assets<Mesh>>().add(mesh);
        let child = app
            .world_mut()
            .spawn((
                Mesh3d(mesh),
                Transform::from_scale(Vec3::splat(0.1)),
                GlobalTransform::from(place * Transform::from_scale(Vec3::splat(0.1))),
                Visibility::Inherited,
                ChildOf(root),
            ))
            .id();
        app.update();
        assert!(
            app.world().resource::<StationAnchors>().service.is_none(),
            "an unfinished scene is not ready just because one mesh arrived"
        );
        app.world_mut()
            .entity_mut(root)
            .insert(Loaded(scene_handle.id()));
        app.update();
        let contact = app
            .world()
            .resource::<StationAnchors>()
            .service
            .expect("loaded scene with matching indexed surfaces publishes contacts")
            .deposit;
        assert!(
            contact.distance(place.transform_point(Vec3::from_array(a.deposit_contact))) < 1e-5
        );
        assert_eq!(
            *app.world().get::<Visibility>(root).unwrap(),
            Visibility::Inherited
        );
        // A different asset's event must leave this loaded panel available.
        app.world_mut()
            .write_message(AssetEvent::<WorldAsset>::Modified {
                id: Handle::<WorldAsset>::default().id(),
            });
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_some());
        // Only the pending modification frame is unready. A debounced event
        // need not trigger WorldInstanceReady for unchanged loaded geometry
        // to recover; no cached readiness marker should be removed.
        for _ in 0..2 {
            app.world_mut()
                .write_message(AssetEvent::<WorldAsset>::Modified {
                    id: scene_handle.id(),
                });
            app.update();
            assert!(app.world().resource::<StationAnchors>().service.is_none());
            app.update();
            assert!(app.world().resource::<StationAnchors>().service.is_some());
        }
        let group = app
            .world_mut()
            .spawn((Visibility::Inherited, Transform::IDENTITY, ChildOf(root)))
            .id();
        app.world_mut().entity_mut(child).insert(ChildOf(group));
        let above_root = app
            .world_mut()
            .spawn((Visibility::Inherited, Transform::IDENTITY))
            .id();
        app.world_mut().entity_mut(root).insert(ChildOf(above_root));
        app.update();
        assert_eq!(
            app.world()
                .resource::<StationAnchors>()
                .service
                .unwrap()
                .deposit,
            contact
        );
        for hidden in [child, group, above_root] {
            app.world_mut()
                .entity_mut(hidden)
                .insert(Visibility::Hidden);
            app.update();
            assert!(
                app.world().resource::<StationAnchors>().service.is_none(),
                "hidden contact mesh or ancestor cannot publish a target"
            );
            assert_eq!(
                *app.world().get::<Visibility>(root).unwrap(),
                Visibility::Hidden
            );
            app.world_mut()
                .entity_mut(hidden)
                .insert(Visibility::Inherited);
            app.update();
            assert_eq!(
                app.world()
                    .resource::<StationAnchors>()
                    .service
                    .unwrap()
                    .deposit,
                contact,
                "restoring visibility must recover from the consumer's own hidden root"
            );
            app.world_mut().entity_mut(hidden).remove::<Visibility>();
            app.update();
            assert!(
                app.world().resource::<StationAnchors>().service.is_none(),
                "an unavailable visibility path is unready"
            );
            app.world_mut()
                .entity_mut(hidden)
                .insert(Visibility::Inherited);
            app.update();
            assert_eq!(
                app.world()
                    .resource::<StationAnchors>()
                    .service
                    .unwrap()
                    .deposit,
                contact
            );
        }
        for zone in &mut app.world_mut().resource_mut::<ReplayRes>().map.zones {
            zone.is_outpost = false;
        }
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        assert_eq!(
            *app.world().get::<Visibility>(root).unwrap(),
            Visibility::Hidden,
            "missing public station must hide old hardware"
        );
        app.world_mut()
            .resource_mut::<ReplayRes>()
            .map
            .zones
            .iter_mut()
            .find(|z| z.id == zone_id)
            .unwrap()
            .is_outpost = true;
        app.update();
        assert_eq!(
            app.world()
                .resource::<StationAnchors>()
                .service
                .unwrap()
                .deposit,
            contact
        );
        {
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.on = true;
            fog.zones.insert(zone_id, FogState::Never);
        }
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        assert_eq!(
            *app.world().get::<Visibility>(root).unwrap(),
            Visibility::Hidden
        );
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(zone_id, FogState::InView);
        app.update();
        assert_eq!(
            app.world()
                .resource::<StationAnchors>()
                .service
                .unwrap()
                .deposit,
            contact
        );
        let handle = app.world().get::<Mesh3d>(child).unwrap().0.clone();
        let shifted: Vec<_> = positions.iter().map(|p| [p[0] + 1.0, p[1], p[2]]).collect();
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .get_mut(&handle)
            .unwrap()
            .insert_attribute(Mesh::ATTRIBUTE_POSITION, shifted);
        app.update();
        assert!(
            app.world().resource::<StationAnchors>().service.is_none(),
            "a changed mesh cannot retain contacts on its old geometry"
        );
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .get_mut(&handle)
            .unwrap()
            .insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
        app.update();
        assert_eq!(
            app.world()
                .resource::<StationAnchors>()
                .service
                .unwrap()
                .deposit,
            contact
        );
        app.world_mut().despawn(child);
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        assert_eq!(
            *app.world().get::<Visibility>(root).unwrap(),
            Visibility::Hidden
        );
        assert_eq!(app.world().resource::<StationAnchors>().door, Some(door));
    }

    // Offline source oracle for the original external candidate. This reads
    // the same Scene0 hierarchy, accessor strides and meter root as the loader.
    fn source_scene(path: &std::path::Path) -> (Vec<[Vec3; 3]>, Vec<(String, Vec3)>) {
        let glb = std::fs::read(path).unwrap();
        assert_eq!(&glb[..4], b"glTF");
        let length = u32::from_le_bytes(glb[12..16].try_into().unwrap()) as usize;
        let doc: serde_json::Value = serde_json::from_slice(&glb[20..20 + length]).unwrap();
        let binary = &glb[28 + length..];
        let accessor = |index: usize| {
            let a = &doc["accessors"][index];
            let view = &doc["bufferViews"][a["bufferView"].as_u64().unwrap() as usize];
            let offset = view["byteOffset"].as_u64().unwrap_or(0) as usize
                + a["byteOffset"].as_u64().unwrap_or(0) as usize;
            (a, view, offset)
        };
        let mut triangles = Vec::new();
        let mut named = Vec::new();
        let mut pending: Vec<_> = doc["scenes"][0]["nodes"]
            .as_array()
            .unwrap()
            .iter()
            .map(|i| (i.as_u64().unwrap() as usize, Mat4::IDENTITY))
            .collect();
        while let Some((index, parent)) = pending.pop() {
            let node = &doc["nodes"][index];
            let vector = |key: &str, fallback: Vec3| {
                node[key].as_array().map_or(fallback, |a| {
                    Vec3::new(
                        a[0].as_f64().unwrap() as f32,
                        a[1].as_f64().unwrap() as f32,
                        a[2].as_f64().unwrap() as f32,
                    )
                })
            };
            let rotation = node["rotation"].as_array().map_or(Quat::IDENTITY, |a| {
                Quat::from_xyzw(
                    a[0].as_f64().unwrap() as f32,
                    a[1].as_f64().unwrap() as f32,
                    a[2].as_f64().unwrap() as f32,
                    a[3].as_f64().unwrap() as f32,
                )
            });
            let local = node["matrix"].as_array().map_or_else(
                || {
                    Mat4::from_scale_rotation_translation(
                        vector("scale", Vec3::ONE),
                        rotation,
                        vector("translation", Vec3::ZERO),
                    )
                },
                |a| Mat4::from_cols_array(&std::array::from_fn(|i| a[i].as_f64().unwrap() as f32)),
            );
            let transform = parent * local;
            if let Some(name) = node["name"].as_str() {
                named.push((name.into(), transform.transform_point3(Vec3::ZERO)));
            }
            if let Some(mesh) = node["mesh"].as_u64() {
                for primitive in doc["meshes"][mesh as usize]["primitives"]
                    .as_array()
                    .unwrap()
                {
                    assert_eq!(primitive["mode"].as_u64().unwrap_or(4), 4);
                    let (positions, view, offset) =
                        accessor(primitive["attributes"]["POSITION"].as_u64().unwrap() as usize);
                    assert_eq!(positions["componentType"].as_u64(), Some(5126));
                    let stride = view["byteStride"].as_u64().unwrap_or(12) as usize;
                    let point = |i: usize| {
                        Vec3::from_array(std::array::from_fn(|k| {
                            let at = offset + i * stride + k * 4;
                            f32::from_le_bytes(binary[at..at + 4].try_into().unwrap())
                        }))
                    };
                    let indices: Vec<usize> = if let Some(indices) = primitive["indices"].as_u64() {
                        let (a, view, offset) = accessor(indices as usize);
                        let wide = a["componentType"].as_u64().unwrap();
                        let size = match wide {
                            5121 => 1,
                            5123 => 2,
                            5125 => 4,
                            _ => panic!("bad index type"),
                        };
                        let stride = view["byteStride"].as_u64().unwrap_or(size) as usize;
                        (0..a["count"].as_u64().unwrap() as usize)
                            .map(|i| {
                                let at = offset + i * stride;
                                match size {
                                    1 => binary[at] as usize,
                                    2 => u16::from_le_bytes(binary[at..at + 2].try_into().unwrap())
                                        as usize,
                                    _ => u32::from_le_bytes(binary[at..at + 4].try_into().unwrap())
                                        as usize,
                                }
                            })
                            .collect()
                    } else {
                        (0..positions["count"].as_u64().unwrap() as usize).collect()
                    };
                    triangles.extend(
                        indices.as_chunks::<3>().0.iter().map(|i| {
                            std::array::from_fn(|k| transform.transform_point3(point(i[k])))
                        }),
                    );
                }
            }
            if let Some(children) = node["children"].as_array() {
                pending.extend(
                    children
                        .iter()
                        .map(|i| (i.as_u64().unwrap() as usize, transform)),
                );
            }
        }
        (triangles, named)
    }

    fn intersects(a: Vec3, b: Vec3, [v0, v1, v2]: [Vec3; 3]) -> bool {
        let direction = b - a;
        let (e1, e2) = (v1 - v0, v2 - v0);
        let p = direction.cross(e2);
        let determinant = e1.dot(p);
        if determinant.abs() < 1e-6 {
            return false;
        }
        let inverse = determinant.recip();
        let s = a - v0;
        let u = s.dot(p) * inverse;
        let q = s.cross(e1);
        let v = direction.dot(q) * inverse;
        let t = e2.dot(q) * inverse;
        (0.0..=1.0).contains(&u) && v >= 0.0 && u + v <= 1.0 && (0.001..0.999).contains(&t)
    }

    #[test]
    #[ignore = "requires the preserved external panel via THAW_STATION_SERVICE_GLB"]
    fn original_external_service_geometry_and_reach() {
        let path = std::env::var_os("THAW_STATION_SERVICE_GLB")
            .expect("set path to original external panel");
        let (panel, _) = source_scene(std::path::Path::new(&path));
        let pack = super::super::presentation::parse(include_str!(
            "../../tests/art_fixtures/station_service_pack.json"
        ))
        .unwrap();
        let a = pack.station_service.as_ref().unwrap().clone();
        assert!(
            geometry_matches(&a, &panel),
            "authored targets must belong to the actual original GLB"
        );
        for port in [a.input_port, a.output_port] {
            let center = Vec3::from_array(port);
            let rim: Vec<_> = panel
                .iter()
                .flatten()
                .copied()
                .filter(|p| p.z.abs() < 0.007 && p.x.signum() == center.x.signum())
                .collect();
            assert!(!rim.is_empty());
            let lo = rim
                .iter()
                .copied()
                .fold(Vec3::splat(f32::INFINITY), Vec3::min);
            let hi = rim
                .iter()
                .copied()
                .fold(Vec3::splat(f32::NEG_INFINITY), Vec3::max);
            assert!(
                ((lo + hi) * 0.5 - center).length() < 1e-4,
                "configured port center must match actual open rim bounds"
            );
            let bore = rim
                .iter()
                .map(|p| Vec2::new(p.x - center.x, p.y - center.y).length())
                .fold(f32::INFINITY, f32::min);
            assert!((bore - 0.160).abs() < 1e-4, "original bore radius changed");
        }
        let mut wrong = a.clone();
        wrong.deposit_contact = [0.0, 0.0, 0.0];
        assert!(!geometry_matches(&wrong, &panel));
        wrong = a.clone();
        wrong.offset[2] = 0.1;
        assert!(
            !geometry_matches(&wrong, &panel),
            "a panel behind the door plane must be refused"
        );
        let (station, named) = source_scene(std::path::Path::new(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/assets/mesh/thaw_station.glb"
        )));
        let door = named.iter().find(|(n, _)| n == "fx_door").unwrap().1;
        let place = placement(&a, door, Vec2::ZERO).unwrap();
        let targets = targets(&a, place);
        // Exercise Bevy's actual GLB loader and the production consumer with
        // no RenderPlugin, window, adapter or device.
        let mut replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let zone = replay.map.zones.iter_mut().find(|z| z.is_outpost).unwrap();
        zone.x = 0.0;
        zone.y = 0.0;
        let mut anchors = StationAnchors::default();
        anchors.door = Some(door);
        let root = std::path::Path::new(&path)
            .parent()
            .unwrap()
            .parent()
            .unwrap()
            .to_string_lossy()
            .into_owned();
        let mut app = App::new();
        app.register_asset_source(
            "pack",
            bevy::asset::io::AssetSourceBuilder::platform_default(&root, None),
        );
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin::default(),
            bevy::world_serialization::WorldSerializationPlugin,
            bevy::transform::TransformPlugin,
            bevy::image::ImagePlugin::default(),
            bevy::mesh::MeshPlugin,
            bevy::gltf::GltfPlugin::default(),
            bevy::camera::visibility::VisibilityPlugin,
        ))
        .init_asset::<StandardMaterial>()
        .init_asset::<AnimationClip>()
        .insert_resource(replay)
        .insert_resource(FogView::default())
        .insert_resource(anchors)
        .add_systems(Update, update_service);
        super::super::presentation::install(pack);
        app.finish();
        app.cleanup();
        for _ in 0..500 {
            app.update();
            if app.world().resource::<StationAnchors>().service.is_some() {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        let loaded = app
            .world()
            .resource::<StationAnchors>()
            .service
            .expect("actual external GLB must load, validate and publish service contacts");
        assert!(loaded.deposit.distance(targets.deposit) < 1e-5);
        assert!(loaded.process.distance(targets.process) < 1e-5);
        let mut roots = app.world_mut().query::<(&ServiceRoot, &Visibility)>();
        assert_eq!(*roots.single(app.world()).unwrap().1, Visibility::Inherited);
        for site in [
            targets.deposit,
            targets.process,
            targets.input_port,
            targets.output_port,
        ] {
            let eye_at = site + targets.outward * 5.5 + Vec3::Y * 3.0;
            assert!(
                !station
                    .iter()
                    .any(|&triangle| intersects(eye_at, site, triangle)),
                "station wall blocks service work"
            );
            let eye = Transform::from_translation(eye_at).looking_at(site, Vec3::Y);
            for kind in [
                crate::fx::beats::BeatKind::Deposit,
                crate::fx::beats::BeatKind::Process,
            ] {
                let pose = crate::ego::view_model_reach(
                    kind,
                    crate::fx::beats::IMPACT,
                    1.0,
                    1.0,
                    crate::ego::vertical_fov(16.0 / 9.0),
                    16.0 / 9.0,
                    eye,
                    Some(site),
                );
                let hand =
                    eye.transform_point(pose.transform_point(crate::ego::contact_point(kind)));
                assert!(
                    hand.distance(site) < 0.01,
                    "hand misses visible surface: {}",
                    hand.distance(site)
                );
            }
        }
        let opposite = -targets.outward * 33.0 + Vec3::Y * targets.deposit.y;
        assert!(
            station
                .iter()
                .any(|&triangle| intersects(opposite, targets.deposit, triangle)),
            "negative approach must cross real station geometry"
        );
    }

    fn scene_descendants(app: &App, root: Entity) -> Vec<Entity> {
        let mut pending = vec![root];
        let mut found = Vec::new();
        while let Some(entity) = pending.pop() {
            if let Some(children) = app.world().get::<Children>(entity) {
                for child in children.iter() {
                    found.push(child);
                    pending.push(child);
                }
            }
        }
        found
    }

    fn wait_for_service(app: &mut App) -> Targets {
        if let Some(mut expected) = app.world_mut().get_resource_mut::<ExpectedService>() {
            expected.0 = None;
        }
        for _ in 0..500 {
            app.update();
            if let Some(targets) = app.world().resource::<StationAnchors>().service {
                return targets;
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        panic!("actual original station and panel must load visible contacts");
    }

    #[derive(Resource, Default)]
    struct ExpectedService(Option<bool>);

    fn service_at_effects(expected: Res<ExpectedService>, anchors: Res<StationAnchors>) {
        if let Some(expected) = expected.0 {
            assert_eq!(
                anchors.service.is_some(),
                expected,
                "current surface readiness at effects boundary"
            );
        }
    }

    fn update_expect(app: &mut App, expected: bool) {
        app.world_mut().resource_mut::<ExpectedService>().0 = Some(expected);
        app.update();
        app.world_mut().resource_mut::<ExpectedService>().0 = None;
    }

    #[derive(Resource, Default)]
    struct PublishedService(Option<Targets>);

    fn sample_service(anchors: Res<StationAnchors>, mut published: ResMut<PublishedService>) {
        published.0 = anchors.service;
    }

    fn physical_contacts(app: &App, root: Entity, point: Vec3) -> Vec<Entity> {
        let meshes = app.world().resource::<Assets<Mesh>>();
        scene_descendants(app, root)
            .into_iter()
            .filter(|&entity| {
                let Some(mesh) = app
                    .world()
                    .get::<Mesh3d>(entity)
                    .and_then(|m| meshes.get(&m.0))
                else {
                    return false;
                };
                let Some(global) = app.world().get::<GlobalTransform>(entity) else {
                    return false;
                };
                mesh.triangles().unwrap().any(|triangle| {
                    let center = triangle.vertices.iter().copied().sum::<Vec3>() / 3.0;
                    global.transform_point(center).distance(point) < 0.0005
                })
            })
            .collect()
    }

    #[test]
    #[ignore = "requires the preserved external panel via THAW_STATION_SERVICE_GLB"]
    fn original_station_service_same_handle_asset_reload() {
        let mut app = original_service_app();
        app.init_resource::<PublishedService>()
            .add_systems(Update, sample_service.in_set(crate::fx::FxEmit));
        let original = wait_for_service(&mut app);
        let mut query = app
            .world_mut()
            .query_filtered::<Entity, With<ServiceRoot>>();
        let root = query.single(app.world()).unwrap();
        assert_eq!(physical_contacts(&app, root, original.deposit).len(), 1);
        assert_eq!(physical_contacts(&app, root, original.process).len(), 1);
        eprintln!("RELOAD_POSITIVE: original loaded contacts verified");
        // Let the real spawner finish its startup event debounce. Publication
        // must stay positive throughout this stable loaded interval.
        for _ in 0..6 {
            app.update();
            assert!(app.world().resource::<PublishedService>().0.is_some());
        }
        let handle = app.world().get::<WorldAssetRoot>(root).unwrap().0.clone();
        let saved = {
            let mut assets = app.world_mut().resource_mut::<Assets<WorldAsset>>();
            let mut asset = assets.get_mut(&handle).unwrap();
            let mut query = asset
                .world
                .query_filtered::<(Entity, &mut Transform), Without<ChildOf>>();
            let mut saved = Vec::new();
            for (entity, mut transform) in query.iter_mut(&mut asset.world) {
                saved.push((entity, *transform));
                transform.translation += Vec3::new(100.0, 20.0, 50.0);
            }
            assert!(!saved.is_empty());
            saved
        };
        assert_eq!(app.world().get::<WorldAssetRoot>(root).unwrap().0, handle);
        let mut first_replacement = None;
        let mut stale = false;
        for frame in 1..=6 {
            app.update();
            let published = app.world().resource::<PublishedService>().0.is_some();
            let deposit = physical_contacts(&app, root, original.deposit);
            let process = physical_contacts(&app, root, original.process);
            eprintln!(
                "RELOAD_FRAME {frame}: published={published}, deposit={deposit:?}, process={process:?}"
            );
            if deposit.is_empty() && process.is_empty() {
                first_replacement.get_or_insert(frame);
                stale |= published;
            } else {
                assert!(
                    published,
                    "unchanged physical contacts remain usable before the real replacement"
                );
            }
        }
        assert!(
            first_replacement.is_some(),
            "actual Modified event must replace both original contacts"
        );
        {
            let mut assets = app.world_mut().resource_mut::<Assets<WorldAsset>>();
            let mut asset = assets.get_mut(&handle).unwrap();
            for (entity, transform) in saved {
                asset.world.entity_mut(entity).insert(transform);
            }
        }
        let restored = wait_for_service(&mut app);
        assert!(restored.deposit.distance(original.deposit) < 1e-5);
        assert!(restored.process.distance(original.process) < 1e-5);
        assert_eq!(physical_contacts(&app, root, restored.deposit).len(), 1);
        assert_eq!(physical_contacts(&app, root, restored.process).len(), 1);
        assert!(app.world().resource::<PublishedService>().0.is_some());
        eprintln!("RELOAD_RESTORED: original contacts and effects publication recovered");
        assert!(
            !stale,
            "RELOAD_REJECTION: effects published obsolete contacts in the actual replacement frame"
        );
    }

    fn original_service_app() -> App {
        let path =
            std::env::var_os("THAW_STATION_SERVICE_GLB").expect("original external panel path");
        let pack = super::super::presentation::parse(include_str!(
            "../../tests/art_fixtures/station_service_pack.json"
        ))
        .unwrap();
        let asset_root = std::path::Path::new(&path)
            .parent()
            .unwrap()
            .parent()
            .unwrap()
            .to_string_lossy()
            .into_owned();
        let mut replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let zone = replay.map.zones.iter_mut().find(|z| z.is_outpost).unwrap();
        zone.x = 0.0;
        zone.y = 0.0;
        let mut app = App::new();
        app.register_asset_source(
            "pack",
            bevy::asset::io::AssetSourceBuilder::platform_default(&asset_root, None),
        );
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin::default(),
            bevy::world_serialization::WorldSerializationPlugin,
            bevy::transform::TransformPlugin,
            bevy::image::ImagePlugin::default(),
            bevy::mesh::MeshPlugin,
            bevy::gltf::GltfPlugin::default(),
            bevy::camera::visibility::VisibilityPlugin,
        ))
        .init_asset::<StandardMaterial>()
        .init_asset::<AnimationClip>()
        .insert_resource(replay)
        .insert_resource(FogView::default())
        .insert_resource(StationAnchors::default())
        .init_resource::<ExpectedService>()
        .add_systems(
            Update,
            (crate::fx::station::find_anchors, update_service)
                .chain()
                .before(crate::fx::FxEmit),
        )
        .add_systems(Update, service_at_effects.in_set(crate::fx::FxEmit));
        super::super::presentation::install(pack);
        app.finish();
        app.cleanup();
        let station = app
            .world()
            .resource::<AssetServer>()
            .load("mesh/thaw_station.glb#Scene0");
        app.world_mut().spawn((
            WorldAssetRoot(station),
            Transform::IDENTITY,
            Visibility::Inherited,
        ));
        app
    }

    #[test]
    #[ignore = "requires the preserved external panel via THAW_STATION_SERVICE_GLB"]
    fn original_station_service_visibility_recovery() {
        use crate::overlay_fog::FogState;
        let mut app = original_service_app();
        let zone_id = app
            .world()
            .resource::<ReplayRes>()
            .map
            .zones
            .iter()
            .find(|z| z.is_outpost)
            .unwrap()
            .id;
        let original = wait_for_service(&mut app);
        let door = app
            .world()
            .resource::<StationAnchors>()
            .door
            .expect("bundled station supplies loaded door");
        assert!(door.distance(Vec3::new(-13.505739, 3.0, 13.505739)) < 1e-4);
        let mut roots = app
            .world_mut()
            .query_filtered::<Entity, With<ServiceRoot>>();
        let root = roots.single(app.world()).unwrap();
        let scene = app.world().get::<Children>(root).unwrap()[0];
        let mesh = scene_descendants(&app, root)
            .into_iter()
            .find(|&entity| {
                let Some(handle) = app.world().get::<Mesh3d>(entity) else {
                    return false;
                };
                let Some(transform) = app.world().get::<GlobalTransform>(entity) else {
                    return false;
                };
                let meshes = app.world().resource::<Assets<Mesh>>();
                let surface = meshes.get(&handle.0).unwrap();
                surface.triangles().unwrap().any(|triangle| {
                    let center = triangle.vertices.iter().copied().sum::<Vec3>() / 3.0;
                    transform.transform_point(center).distance(original.deposit) < 0.001
                })
            })
            .expect("actual loaded primitive containing the original deposit surface");
        let group = app.world().get::<ChildOf>(mesh).unwrap().parent();
        assert_ne!(group, root);
        let assert_visible = |app: &App| {
            let targets = app
                .world()
                .resource::<StationAnchors>()
                .service
                .expect("restored contact surface must publish");
            assert!(targets.deposit.distance(original.deposit) < 1e-5);
            assert!(targets.process.distance(original.process) < 1e-5);
            assert!(app.world().get::<InheritedVisibility>(mesh).unwrap().get());
        };
        assert_visible(&app);
        for hidden in [mesh, group, scene] {
            let handle = app.world().get::<Mesh3d>(mesh).unwrap().0.clone();
            let transform = *app.world().get::<GlobalTransform>(mesh).unwrap();
            app.world_mut()
                .entity_mut(hidden)
                .insert(Visibility::Hidden);
            // The cached propagation still says visible until this update.
            assert!(app.world().get::<InheritedVisibility>(mesh).unwrap().get());
            app.update();
            assert!(
                app.world().resource::<StationAnchors>().service.is_none(),
                "actual loaded hidden contact or ancestor must select fallback"
            );
            assert!(
                !app.world().get::<InheritedVisibility>(mesh).unwrap().get(),
                "actual visibility propagation confirms the contact is hidden"
            );
            assert_eq!(app.world().get::<Mesh3d>(mesh).unwrap().0, handle);
            assert_eq!(
                *app.world().get::<GlobalTransform>(mesh).unwrap(),
                transform
            );
            app.world_mut()
                .entity_mut(hidden)
                .insert(Visibility::Inherited);
            app.update();
            assert_visible(&app);
            app.world_mut().entity_mut(hidden).remove::<Visibility>();
            app.update();
            assert!(
                app.world().resource::<StationAnchors>().service.is_none(),
                "unavailable loaded visibility cannot publish contact"
            );
            app.world_mut()
                .entity_mut(hidden)
                .insert(Visibility::Inherited);
            app.update();
            assert_visible(&app);
        }
        let above = app
            .world_mut()
            .spawn((Visibility::Inherited, Transform::IDENTITY))
            .id();
        app.world_mut().entity_mut(root).insert(ChildOf(above));
        wait_for_service(&mut app);
        app.world_mut().entity_mut(above).insert(Visibility::Hidden);
        app.update();
        assert!(
            app.world().resource::<StationAnchors>().service.is_none(),
            "external hidden ancestor cannot leave targets on hidden hardware"
        );
        assert!(!app.world().get::<InheritedVisibility>(mesh).unwrap().get());
        app.world_mut()
            .entity_mut(above)
            .insert(Visibility::Inherited);
        app.update();
        assert_visible(&app);
        // Each current local mutation precedes Update; GlobalTransform still
        // contains the previous drawable contact until PostUpdate propagates.
        for changed in [mesh, group, scene, above] {
            let saved = *app.world().get::<Transform>(changed).unwrap();
            app.world_mut()
                .get_mut::<Transform>(changed)
                .unwrap()
                .translation += Vec3::X * 100.0;
            update_expect(&mut app, false);
            assert!(app.world().resource::<StationAnchors>().service.is_none());
            let world = app.world().get::<GlobalTransform>(mesh).unwrap();
            let handle = app.world().get::<Mesh3d>(mesh).unwrap();
            assert!(
                !app.world()
                    .resource::<Assets<Mesh>>()
                    .get(&handle.0)
                    .unwrap()
                    .triangles()
                    .unwrap()
                    .any(|triangle| {
                        let center = triangle.vertices.iter().copied().sum::<Vec3>() / 3.0;
                        world.transform_point(center).distance(original.deposit) < 0.001
                    }),
                "the actual rendered contact moved after propagation"
            );
            for _ in 0..3 {
                update_expect(&mut app, false);
            }
            app.world_mut().entity_mut(changed).insert(saved);
            let restored = wait_for_service(&mut app);
            assert!(restored.deposit.distance(original.deposit) < 1e-5);
            assert_visible(&app);
        }
        {
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.on = true;
            fog.zones.insert(zone_id, FogState::Never);
        }
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        assert!(!app.world().get::<InheritedVisibility>(mesh).unwrap().get());
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(zone_id, FogState::Remembered);
        update_expect(&mut app, false);
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .remove(&zone_id);
        update_expect(&mut app, true);
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(zone_id, FogState::InView);
        app.update();
        assert_visible(&app);
        let handle = app.world().get::<Mesh3d>(mesh).unwrap().0.clone();
        let removed = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(handle.id())
            .unwrap();
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .insert(handle.id(), removed)
            .unwrap();
        app.update();
        assert_visible(&app);
        let positions = app
            .world()
            .resource::<Assets<Mesh>>()
            .get(&handle)
            .unwrap()
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .clone();
        let shifted: Vec<_> = positions
            .as_float3()
            .unwrap()
            .iter()
            .map(|p| [p[0] + 1.0, p[1], p[2]])
            .collect();
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .get_mut(&handle)
            .unwrap()
            .insert_attribute(Mesh::ATTRIBUTE_POSITION, shifted);
        app.update();
        assert!(
            app.world().resource::<StationAnchors>().service.is_none(),
            "visible original mesh with changed contact geometry is unready"
        );
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .get_mut(&handle)
            .unwrap()
            .insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
        app.update();
        assert_visible(&app);
        for zone in &mut app.world_mut().resource_mut::<ReplayRes>().map.zones {
            zone.is_outpost = false;
        }
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        assert!(!app.world().get::<InheritedVisibility>(mesh).unwrap().get());
        app.world_mut()
            .resource_mut::<ReplayRes>()
            .map
            .zones
            .iter_mut()
            .find(|z| z.id == zone_id)
            .unwrap()
            .is_outpost = true;
        app.update();
        assert_visible(&app);
        // Replacing a still-present handle schedules real scene replacement
        // after Update. No old target may escape at the effects boundary.
        let original_scene = app.world().get::<WorldAssetRoot>(root).unwrap().0.clone();
        app.world_mut()
            .entity_mut(root)
            .insert(WorldAssetRoot(Handle::default()));
        update_expect(&mut app, false);
        assert!(
            !scene_descendants(&app, root)
                .iter()
                .any(|&e| app.world().get::<Mesh3d>(e).is_some()),
            "real scene replacement removes the original loaded geometry in the same frame"
        );
        for _ in 0..3 {
            update_expect(&mut app, false);
        }
        app.world_mut()
            .entity_mut(root)
            .insert(WorldAssetRoot(original_scene));
        let restored = wait_for_service(&mut app);
        assert!(restored.deposit.distance(original.deposit) < 1e-5);
        assert!(restored.process.distance(original.process) < 1e-5);
        assert!(
            scene_descendants(&app, root)
                .iter()
                .any(|&e| app.world().get::<Mesh3d>(e).is_some()
                    && app.world().get::<InheritedVisibility>(e).unwrap().get())
        );
        let scene_handle = app.world().get::<WorldAssetRoot>(root).unwrap().0.clone();
        app.world_mut().entity_mut(root).remove::<WorldAssetRoot>();
        app.update();
        assert!(app.world().resource::<StationAnchors>().service.is_none());
        app.world_mut()
            .entity_mut(root)
            .insert(WorldAssetRoot(scene_handle));
        let restored = wait_for_service(&mut app);
        assert!(restored.deposit.distance(original.deposit) < 1e-5);
        assert!(restored.process.distance(original.process) < 1e-5);
        let current = scene_descendants(&app, root);
        assert!(current.iter().any(|&e| {
            app.world().get::<Mesh3d>(e).is_some()
                && app
                    .world()
                    .get::<InheritedVisibility>(e)
                    .is_some_and(|v| v.get())
        }));
    }
}
