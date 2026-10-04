//! Public model geometry supplies the space needed by feeding animals.

use std::collections::{HashMap, HashSet};

use bevy::camera::primitives::MeshAabb;
use bevy::gltf::{Gltf, GltfMesh, GltfNode};
use bevy::prelude::*;

#[derive(Component)]
pub(super) struct ModelBounds {
    source: Handle<Gltf>,
    kind: String,
    scale: f32,
}

impl ModelBounds {
    pub(super) fn new(server: &AssetServer, scene: &str, kind: &str, scale: f32) -> Self {
        Self {
            source: server.load(scene.split('#').next().unwrap_or(scene).to_owned()),
            kind: kind.into(),
            scale,
        }
    }
}

#[derive(Resource, Default)]
pub struct Footprints(HashMap<String, f32>);

impl Footprints {
    /// Radius in the model's horizontal plane, including pack scale. The
    /// caller applies the same pose scale as the drawn feeding model.
    pub(super) fn radius(&self, kind: &str) -> f32 {
        self.0.get(kind).copied().unwrap_or(18.0)
    }
}

fn mesh_radius(mesh: &Mesh, transform: Mat4) -> Option<f32> {
    let bound = mesh.compute_aabb()?;
    let center = Vec3::from(bound.center);
    let half = Vec3::from(bound.half_extents);
    let mut radius: f32 = 0.0;
    for x in [-1.0, 1.0] {
        for y in [-1.0, 1.0] {
            for z in [-1.0, 1.0] {
                let corner = transform.transform_point3(center + half * Vec3::new(x, y, z));
                radius = radius.max(Vec2::new(corner.x, corner.z).length());
            }
        }
    }
    (radius.is_finite() && radius > 0.0).then_some(radius)
}

fn scene_radius(
    handles: &[Handle<GltfNode>],
    nodes: &Assets<GltfNode>,
    gltf_meshes: &Assets<GltfMesh>,
    meshes: &Assets<Mesh>,
) -> Option<f32> {
    // Gltf.nodes includes descendants. Start only at roots so every mesh's
    // original translation, rotation, and scale contribute exactly once.
    let mut children = HashSet::new();
    for handle in handles {
        children.extend(nodes.get(handle)?.children.iter().map(Handle::id));
    }
    let mut pending: Vec<_> = handles
        .iter()
        .filter(|handle| !children.contains(&handle.id()))
        .map(|handle| (handle.clone(), Mat4::IDENTITY))
        .collect();
    let mut radius: f32 = 0.0;
    while let Some((handle, parent)) = pending.pop() {
        let node = nodes.get(&handle)?;
        let transform = parent * node.transform.to_matrix();
        if let Some(mesh) = &node.mesh {
            for primitive in &gltf_meshes.get(mesh)?.primitives {
                radius = radius.max(mesh_radius(meshes.get(&primitive.mesh)?, transform)?);
            }
        }
        pending.extend(node.children.iter().map(|child| (child.clone(), transform)));
    }
    (radius > 0.0).then_some(radius)
}

pub(super) fn update_footprints(
    models: Query<&ModelBounds>,
    gltfs: Res<Assets<Gltf>>,
    nodes: Res<Assets<GltfNode>>,
    gltf_meshes: Res<Assets<GltfMesh>>,
    meshes: Res<Assets<Mesh>>,
    mut footprints: ResMut<Footprints>,
) {
    for model in &models {
        if footprints.0.contains_key(&model.kind) {
            continue;
        }
        let Some(gltf) = gltfs.get(&model.source) else {
            continue;
        };
        if let Some(radius) = scene_radius(&gltf.nodes, &nodes, &gltf_meshes, &meshes) {
            footprints
                .0
                .insert(model.kind.clone(), radius * model.scale);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::gltf::GltfPrimitive;

    #[test]
    fn off_center_geometry_and_node_transform_expand_the_envelope() {
        let mesh = Mesh::from(Cuboid::new(2.0, 4.0, 6.0));
        let original = mesh_radius(&mesh, Mat4::IDENTITY).unwrap();
        assert!((original - 10.0_f32.sqrt()).abs() < 1e-5);
        let transform = Transform::from_xyz(5.0, 7.0, 0.0)
            .with_scale(Vec3::new(2.0, 3.0, 0.5))
            .to_matrix();
        let changed = mesh_radius(&mesh, transform).unwrap();
        assert!((changed - (49.0_f32 + 2.25).sqrt()).abs() < 1e-5);
        // Height alone cannot spread animals along the ground.
        assert_eq!(
            mesh_radius(&mesh, Mat4::from_translation(Vec3::Y * 100.0)),
            Some(original)
        );
    }

    #[test]
    fn parent_rotation_and_translation_are_applied_without_counting_a_child_as_a_root() {
        let mut meshes = Assets::<Mesh>::default();
        let mesh = meshes.add(Mesh::from(Cuboid::new(2.0, 2.0, 2.0)));
        let mut gltf_meshes = Assets::<GltfMesh>::default();
        let primitive = GltfPrimitive {
            index: 0,
            parent_mesh_index: 0,
            name: "body".into(),
            mesh,
            material: None,
            extras: None,
            material_extras: None,
        };
        let mesh = gltf_meshes.add(GltfMesh {
            index: 0,
            name: "body".into(),
            primitives: vec![primitive],
            extras: None,
        });
        let mut nodes = Assets::<GltfNode>::default();
        let child = nodes.add(GltfNode {
            index: 1,
            name: "body".into(),
            children: vec![],
            mesh: Some(mesh),
            skin: None,
            transform: Transform::from_xyz(0.0, 0.0, 20.0),
            is_animation_root: false,
            extras: None,
        });
        let parent = nodes.add(GltfNode {
            index: 0,
            name: "root".into(),
            children: vec![child.clone()],
            mesh: None,
            skin: None,
            transform: Transform::from_xyz(-20.0, 0.0, 0.0)
                .with_rotation(Quat::from_rotation_y(std::f32::consts::FRAC_PI_2)),
            is_animation_root: false,
            extras: None,
        });
        let radius = scene_radius(&[parent, child], &nodes, &gltf_meshes, &meshes).unwrap();
        assert!((radius - 2.0_f32.sqrt()).abs() < 1e-4);
    }
}
