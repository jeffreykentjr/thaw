//! Explicit local support diagnostic for the first admitted motion sample.
//! Read actual drawable CPU mesh buffers after transform propagation. This
//! does not measure device memory, rasterized depth or foot contact.

use bevy::{
    ecs::system::SystemParam,
    mesh::{
        PrimitiveTopology, VertexAttributeValues,
        skinning::{SkinnedMesh, SkinnedMeshInverseBindposes},
    },
    prelude::*,
};
use serde_json::{Value, json};
use std::{fs::OpenOptions, io::Write, path::Path};

#[derive(SystemParam)]
#[allow(clippy::type_complexity)]
pub(crate) struct InstalledGeometry<'w, 's> {
    replay: Option<Res<'w, crate::replay::ReplayRes>>,
    meshes: Option<Res<'w, Assets<Mesh>>>,
    bindposes: Option<Res<'w, Assets<SkinnedMeshInverseBindposes>>>,
    skins: Query<'w, 's, &'static SkinnedMesh>,
    joints: Query<'w, 's, (&'static GlobalTransform, Option<&'static Name>)>,
    actors: Query<
        'w,
        's,
        (
            Entity,
            &'static crate::art::iso_world::IsoAgent,
            &'static InheritedVisibility,
        ),
    >,
    parts: Query<
        'w,
        's,
        (
            Entity,
            &'static Mesh3d,
            &'static GlobalTransform,
            &'static InheritedVisibility,
            Option<&'static Name>,
            Option<&'static crate::art::iso_world::PrimaryTerrain>,
        ),
    >,
    parents: Query<'w, 's, &'static ChildOf>,
}

impl InstalledGeometry<'_, '_> {
    pub(crate) fn snapshot(&self, tick: f32) -> Result<Value, String> {
        let replay = self.replay.as_ref().ok_or("No replay for support dump")?;
        let meshes = self
            .meshes
            .as_ref()
            .ok_or("No actual CPU mesh assets for support dump")?;
        let layout = crate::art::station_layout::inputs(replay)
            .ok_or("No current consumed optional station layout")?;
        let mut primary = Vec::new();
        let mut station = Vec::new();
        let mut crew = Vec::new();
        let mut crew_skins = std::collections::HashSet::new();
        let mut owners = std::collections::HashSet::new();
        for (entity, handle, transform, visible, name, terrain) in &self.parts {
            let owned = belongs_to(entity, layout.root, &self.parents);
            let actor = std::iter::once(entity)
                .chain(self.parents.iter_ancestors(entity))
                .find_map(|parent| {
                    self.actors
                        .get(parent)
                        .ok()
                        .map(|(_, actor, visible)| (actor.index(), visible.get()))
                });
            if terrain.is_none() && !owned && actor.is_none_or(|(_, visible)| !visible) {
                continue;
            }
            if !visible.get() {
                if actor.is_some() && terrain.is_none() && !owned {
                    continue;
                }
                return Err(format!("Selected support mesh {entity:?} is hidden"));
            }
            let mesh = meshes
                .get(&handle.0)
                .ok_or_else(|| format!("Selected support mesh {entity:?} has no CPU buffer"))?;
            let mut record = mesh_record(mesh, transform)?;
            record["entity"] = json!(entity.to_bits().to_string());
            record["mesh_handle"] = json!(format!("{:?}", handle.0.id()));
            record["name"] = json!(name.map(Name::as_str));
            if terrain.is_some() {
                primary.push(record);
            } else if owned {
                owners.insert((entity, handle.0.id()));
                record["parents"] = json!(
                    self.parents
                        .iter_ancestors(entity)
                        .take_while(|parent| *parent != layout.root)
                        .map(|parent| parent.to_bits().to_string())
                        .collect::<Vec<_>>()
                );
                station.push(record);
            } else if let Some((owner, _)) = actor {
                record["owner"] = json!(owner);
                if let Ok(skin) = self.skins.get(entity) {
                    record["skin"] = self.skin_record(mesh, skin)?;
                    crew_skins.insert(owner);
                }
                crew.push(record);
            }
        }
        if self
            .actors
            .iter()
            .any(|(_, actor, visible)| visible.get() && !crew_skins.contains(&actor.index()))
        {
            return Err("A visible crew owner lacks its actual skinned mesh buffers".into());
        }
        if primary.len() != 1
            || station.is_empty()
            || !layout
                .draw_meshes
                .iter()
                .all(|owner| owners.contains(owner))
        {
            return Err(
                "Support dump lacks one actual primary or current station draw owners".into(),
            );
        }
        let data = json!({
            "tick": tick,
            "sample": "first admitted motion frame, after transform propagation",
            "station_root": layout.root.to_bits().to_string(),
            "station_zone": layout.zone,
            "station_revision": crate::art::station_layout::revision(replay),
            "bays": layout.bays.iter().enumerate().map(|(slot, bay)| json!({
                "slot": slot, "draw_owner": bay.owner.to_bits().to_string(),
                "contact": bay.contact.to_array(), "approach": bay.approach.to_array(),
                "task_focus": bay.task_focus.to_array()
            })).collect::<Vec<_>>(),
            "primary": primary,
            "station": station,
            "crew": crew,
            "limits": "Actual visible Mesh3d CPU positions, indices, world transforms and current skin joint/weight/inverse-bind inputs; CPU skinning can reconstruct this prepared pose. Uploaded device vertices and rasterized depth are not measured. Support/contact verdicts are separate."
        });
        Ok(data)
    }

    pub(crate) fn write(&self, path: &Path, tick: f32) -> Result<(), String> {
        let data = self.snapshot(tick)?;
        // Count the complete immutable sample before creating a file. A cap
        // failure must report the whole requirement, not silently omit a mesh.
        let mut count = CountingWriter(0);
        serde_json::to_writer(&mut count, &data).map_err(|error| error.to_string())?;
        let needed = count
            .0
            .checked_add(1)
            .ok_or("Geometry byte count overflow")?;
        let limit = match std::env::var("THAW_CAPTURE_GEOMETRY_MAX_MIB").as_deref() {
            Err(std::env::VarError::NotPresent) | Ok("32") => 32 * 1024 * 1024,
            Ok("64") => 64 * 1024 * 1024,
            _ => return Err("Geometry limit must be exactly 32 or 64 MiB".into()),
        };
        if needed > limit as u64 {
            return Err(format!(
                "Support geometry requires {needed} bytes, exceeds {limit}; no output created"
            ));
        }
        println!("capture geometry complete bytes: {needed}, limit: {limit}");
        let file = OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(path)
            .map_err(|error| error.to_string())?;
        let mut output = BoundedWriter { file, left: limit };
        serde_json::to_writer(&mut output, &data).map_err(|error| error.to_string())?;
        output.write_all(b"\n").map_err(|error| error.to_string())
    }

    fn skin_record(&self, mesh: &Mesh, skin: &SkinnedMesh) -> Result<Value, String> {
        if mesh.has_morph_targets() {
            return Err("Morph geometry requires a separate complete decoder".into());
        }
        let Some(VertexAttributeValues::Uint16x4(indices)) =
            mesh.attribute(Mesh::ATTRIBUTE_JOINT_INDEX)
        else {
            return Err("Missing actual uint16x4 joint indices".into());
        };
        let Some(VertexAttributeValues::Float32x4(weights)) =
            mesh.attribute(Mesh::ATTRIBUTE_JOINT_WEIGHT)
        else {
            return Err("Missing actual float32x4 skin weights".into());
        };
        let binds = self
            .bindposes
            .as_ref()
            .and_then(|assets| assets.get(&skin.inverse_bindposes))
            .ok_or("Missing actual inverse bind matrices")?;
        if binds.len() != skin.joints.len()
            || binds.is_empty()
            || indices.len() != mesh.count_vertices()
            || weights.len() != mesh.count_vertices()
            || indices
                .iter()
                .flatten()
                .any(|index| usize::from(*index) >= binds.len())
            || weights.iter().flatten().any(|value| !value.is_finite())
            || binds.iter().any(|matrix| !matrix.is_finite())
        {
            return Err("Incomplete or invalid actual skin buffers".into());
        }
        let joints = skin
            .joints
            .iter()
            .map(|entity| {
                let (transform, name) = self
                    .joints
                    .get(*entity)
                    .map_err(|_| "Missing propagated skin joint")?;
                if !transform.to_matrix().is_finite() {
                    return Err("Nonfinite propagated skin joint");
                }
                Ok(
                    json!({"entity": entity.to_bits().to_string(), "name": name.map(Name::as_str),
                "world_transform": transform.to_matrix().to_cols_array()}),
                )
            })
            .collect::<Result<Vec<_>, &str>>()?;
        Ok(json!({"joint_indices": indices, "joint_weights": weights,
            "inverse_bindposes": binds.iter().map(Mat4::to_cols_array).collect::<Vec<_>>(),
            "joints": joints}))
    }
}

fn belongs_to(entity: Entity, root: Entity, parents: &Query<&ChildOf>) -> bool {
    entity == root
        || parents
            .iter_ancestors(entity)
            .any(|ancestor| ancestor == root)
}

fn mesh_record(mesh: &Mesh, transform: &GlobalTransform) -> Result<Value, String> {
    if mesh.primitive_topology() != PrimitiveTopology::TriangleList {
        return Err("Support mesh is not a triangle list".into());
    }
    let positions = mesh
        .attribute(Mesh::ATTRIBUTE_POSITION)
        .and_then(|attribute| attribute.as_float3())
        .ok_or("Missing float3 support positions")?;
    let indices: Vec<usize> = mesh.indices().map_or_else(
        || (0..positions.len()).collect(),
        |indices| indices.iter().collect(),
    );
    if positions.is_empty()
        || indices.is_empty()
        || !indices.len().is_multiple_of(3)
        || indices.iter().any(|index| *index >= positions.len())
        || positions.iter().flatten().any(|value| !value.is_finite())
        || !transform.to_matrix().is_finite()
    {
        return Err("Invalid or incomplete support triangles".into());
    }
    Ok(json!({"positions": positions, "indices": indices,
        "world_transform": transform.to_matrix().to_cols_array()}))
}

struct BoundedWriter {
    file: std::fs::File,
    left: usize,
}
impl Write for BoundedWriter {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<usize> {
        if bytes.len() > self.left {
            return Err(std::io::Error::other(
                "Support geometry exceeds its declared limit; partial output retained",
            ));
        }
        let written = self.file.write(bytes)?;
        self.left -= written;
        Ok(written)
    }
    fn flush(&mut self) -> std::io::Result<()> {
        self.file.flush()
    }
}

struct CountingWriter(u64);
impl Write for CountingWriter {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<usize> {
        self.0 = self
            .0
            .checked_add(bytes.len() as u64)
            .ok_or_else(|| std::io::Error::other("Geometry byte count overflow"))?;
        Ok(bytes.len())
    }
    fn flush(&mut self) -> std::io::Result<()> {
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::{asset::RenderAssetUsages, ecs::system::RunSystemOnce, mesh::Indices};

    #[test]
    fn complete_byte_counter_matches_actual_serialization() {
        let sample = json!({"name":"station\n\"Unicode λ", "points":[[0.125, f32::MIN_POSITIVE, -16384.75]]});
        let mut count = CountingWriter(0);
        serde_json::to_writer(&mut count, &sample).unwrap();
        assert_eq!(count.0, serde_json::to_vec(&sample).unwrap().len() as u64);
    }

    #[test]
    fn actual_indexed_support_keeps_full_buffers_and_world_transform() {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD,
        );
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_POSITION,
            vec![[0., 0., 0.], [1., 0., 0.], [0., 0., 1.], [1., 0., 1.]],
        );
        mesh.insert_indices(Indices::U16(vec![0, 2, 1, 1, 2, 3]));
        let transform = GlobalTransform::from(Transform {
            translation: Vec3::new(5., 6., 7.),
            scale: Vec3::new(2., 3., 4.),
            ..default()
        });
        let data = mesh_record(&mesh, &transform).unwrap();
        assert_eq!(
            data["positions"],
            json!([[0., 0., 0.], [1., 0., 0.], [0., 0., 1.], [1., 0., 1.]])
        );
        assert_eq!(data["indices"], json!([0, 2, 1, 1, 2, 3]));
        assert_eq!(
            data["world_transform"],
            json!(transform.to_matrix().to_cols_array())
        );
        mesh.insert_indices(Indices::U32(vec![0, 1, 2, 0]));
        assert!(mesh_record(&mesh, &transform).is_err());
        mesh.insert_indices(Indices::U32(vec![0, 1, 99]));
        assert!(mesh_record(&mesh, &transform).is_err());
    }

    #[test]
    fn support_ownership_excludes_foreign_shared_mesh_instances() {
        let mut world = World::new();
        world.init_resource::<Assets<Mesh>>();
        let shared = world.resource_mut::<Assets<Mesh>>().add(Cuboid::default());
        let root = world.spawn_empty().id();
        let parent = world.spawn(ChildOf(root)).id();
        let own = world.spawn((ChildOf(parent), Mesh3d(shared.clone()))).id();
        let foreign = world.spawn(Mesh3d(shared)).id();
        assert_eq!(
            world.get::<Mesh3d>(own).unwrap().0,
            world.get::<Mesh3d>(foreign).unwrap().0
        );
        world
            .run_system_once(move |parents: Query<&ChildOf>| {
                assert!(belongs_to(root, root, &parents));
                assert!(belongs_to(own, root, &parents));
                assert!(!belongs_to(foreign, root, &parents));
            })
            .unwrap();
    }
}
