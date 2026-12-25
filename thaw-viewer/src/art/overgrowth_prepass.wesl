// Depth and normals of the draped cover. Bevy's own prepass cuts a masked
// surface by its texture alone; this one also reads the cover in the vertex
// color's alpha, so the bare border leaves no depth behind. The main pass
// makes the same cut from the same product. See overgrowth.rs.

import bevy_pbr::{
    prepass::io::{VertexOutput, FragmentOutput},
    render::{mesh_view_bindings::view, pbr_bindings},
};

fn cut(in: VertexOutput) {
    let leaf = textureSampleBias(
        pbr_bindings::base_color_texture,
        pbr_bindings::base_color_sampler,
        in.uv,
        view.mip_bias,
    ).a;
    if leaf * in.color.a < pbr_bindings::material.alpha_cutoff {
        discard;
    }
}

@if(PREPASS_FRAGMENT)
@fragment
fn fragment(in: VertexOutput) -> FragmentOutput {
    cut(in);
    var out: FragmentOutput;
@if(UNCLIPPED_DEPTH_ORTHO_EMULATION)
    out.frag_depth = in.unclipped_depth;
@if(NORMAL_PREPASS)
    out.normal = vec4(normalize(in.world_normal) * 0.5 + vec3(0.5), 1.0);
    return out;
}
@else
@fragment
fn fragment(in: VertexOutput) {
    cut(in);
}
