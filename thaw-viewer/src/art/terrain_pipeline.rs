//! Conservative specialization reuse for an immutable terrain replacement.
//! A different shader, layout or material key requires a separate prewarm;
//! uploading a hidden Mesh is never itself evidence of compiled pipelines.

use bevy::{
    asset::UntypedAssetId,
    material::MaterialProperties,
    prelude::*,
    render::{mesh::RenderMesh, render_resource::PipelineCache},
};

#[derive(Clone, Copy, Debug, Hash, PartialEq, Eq)]
pub(crate) struct Replacement {
    pub(crate) owner: Entity,
    pub(crate) old_mesh: AssetId<Mesh>,
    pub(crate) new_mesh: AssetId<Mesh>,
    pub(crate) old_material: UntypedAssetId,
    pub(crate) new_material: UntypedAssetId,
}

fn same_material(a: &MaterialProperties, b: &MaterialProperties) -> bool {
    let base = match (a.base_specialize, b.base_specialize) {
        (Some(a), Some(b)) => std::ptr::fn_addr_eq(a, b),
        _ => false,
    };
    let prepass = match (a.prepass_specialize, b.prepass_specialize) {
        (Some(a), Some(b)) => std::ptr::fn_addr_eq(a, b),
        (None, None) => true,
        _ => false,
    };
    let user = match (a.user_specialize, b.user_specialize) {
        (Some(a), Some(b)) => std::ptr::fn_addr_eq(a, b),
        (None, None) => true,
        _ => false,
    };
    base && prepass
        && user
        && a.material_key == b.material_key
        && a.mesh_pipeline_key_bits == b.mesh_pipeline_key_bits
        && a.shaders == b.shaders
        && a.material_layout == b.material_layout
        && a.bindless == b.bindless
        && a.draw_functions == b.draw_functions
        && a.alpha_mode == b.alpha_mode
        && a.render_method == b.render_method
        && std::mem::discriminant(&a.render_phase_type)
            == std::mem::discriminant(&b.render_phase_type)
        && a.reads_view_transmission_texture == b.reads_view_transmission_texture
        && a.shadows_enabled == b.shadows_enabled
        && a.prepass_enabled == b.prepass_enabled
        && a.depth_bias.to_bits() == b.depth_bias.to_bits()
}

pub(super) fn same_specialization(
    old: &RenderMesh,
    new: &RenderMesh,
    old_material: &MaterialProperties,
    new_material: &MaterialProperties,
) -> bool {
    old.layout == new.layout
        && old.key_bits.bits() == new.key_bits.bits()
        && old.indexed() == new.indexed()
        && old.index_format() == new.index_format()
        && same_material(old_material, new_material)
}

/// The owner is retained, so its view, lightmap, visibility-range, skin and
/// morph flags do not change during replacement. Every cached pass must be
/// compiled, and a real base specialization must exist for that owner.
pub(super) fn owner_compiled(
    owner: Entity,
    cache: &PipelineCache,
    base: Option<&bevy::pbr::SpecializedMaterialPipelineCache>,
    prepass: Option<&bevy::pbr::SpecializedPrepassMaterialPipelineCache>,
    shadow: Option<&bevy::pbr::SpecializedShadowMaterialPipelineCache>,
) -> bool {
    let owner = bevy::render::sync_world::MainEntity::from(owner);
    let mut found = false;
    let base_ready = base.is_some_and(|base| {
        base.values()
            .filter_map(|view| view.get(&owner))
            .all(|&id| {
                found = true;
                cache.get_render_pipeline(id).is_some()
            })
    });
    found
        && base_ready
        && prepass.is_none_or(|passes| {
            passes
                .values()
                .filter_map(|view| view.get(&owner))
                .all(|(_, id, _)| cache.get_render_pipeline(*id).is_some())
        })
        && shadow.is_none_or(|passes| {
            passes
                .values()
                .filter_map(|view| view.get(&owner))
                .all(|(id, _, _)| cache.get_render_pipeline(*id).is_some())
        })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn material_specialization_rejects_uncompiled_or_different_shader_inputs() {
        let material = || MaterialProperties {
            base_specialize: Some(bevy::pbr::base_specialize),
            ..default()
        };
        let a = material();
        let mut b = material();
        assert!(same_material(&a, &b));
        b.base_specialize = None;
        assert!(!same_material(&a, &b));
        b = material();
        b.shadows_enabled = !a.shadows_enabled;
        assert!(!same_material(&a, &b));
        b = material();
        b.prepass_enabled = !a.prepass_enabled;
        assert!(!same_material(&a, &b));
        b = material();
        b.bindless = !a.bindless;
        assert!(!same_material(&a, &b));
        b = material();
        b.alpha_mode = bevy::material::AlphaMode::Blend;
        assert!(!same_material(&a, &b));
        b = material();
        b.depth_bias = 1.0;
        assert!(!same_material(&a, &b));
        b = material();
        b.material_key = bevy::material::key::ErasedMaterialKey::new(42_u64);
        assert!(!same_material(&a, &b));
        b = material();
        b.add_shader(bevy::pbr::MaterialFragmentShader, Handle::default());
        assert!(!same_material(&a, &b));
        b = material();
        b.render_phase_type = bevy::material::RenderPhaseType::Transparent;
        assert!(!same_material(&a, &b));
    }

    #[test]
    fn mesh_specialization_requires_actual_layout_topology_and_index_format() {
        use bevy::mesh::{BaseMeshPipelineKey, MeshVertexBufferLayouts, PrimitiveTopology};
        use bevy::render::mesh::RenderMeshBufferInfo;
        use bevy::render::render_resource::IndexFormat;
        let mut layouts = MeshVertexBufferLayouts::default();
        let mut mesh = Mesh::new(PrimitiveTopology::TriangleList, default());
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0.0; 3]; 3]);
        let old = RenderMesh {
            vertex_count: 3,
            aabb_center: Vec3::ZERO,
            buffer_info: RenderMeshBufferInfo::Indexed {
                count: 3,
                index_format: IndexFormat::Uint32,
            },
            key_bits: BaseMeshPipelineKey::empty(),
            layout: mesh.get_mesh_vertex_buffer_layout(&mut layouts),
        };
        let mut new = old.clone();
        let a = MaterialProperties {
            base_specialize: Some(bevy::pbr::base_specialize),
            ..default()
        };
        assert!(same_specialization(&old, &new, &a, &a));
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; 3]);
        new.layout = mesh.get_mesh_vertex_buffer_layout(&mut layouts);
        assert!(!same_specialization(&old, &new, &a, &a));
        new = old.clone();
        new.key_bits.insert(BaseMeshPipelineKey::MORPH_TARGETS);
        assert!(!same_specialization(&old, &new, &a, &a));
        new = old.clone();
        new.buffer_info = RenderMeshBufferInfo::Indexed {
            count: 3,
            index_format: IndexFormat::Uint16,
        };
        assert!(!same_specialization(&old, &new, &a, &a));
        new.buffer_info = RenderMeshBufferInfo::NonIndexed;
        assert!(!same_specialization(&old, &new, &a, &a));
    }
}
