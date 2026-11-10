// Flood water: a sheet at the water level, draped where the ground falls
// away. The mesh carries the ground height under each vertex (color.r) and
// the distance to the sheet's rim (color.g), and how thin the draped sheet
// runs (color.b), so depth, the shoreline foam and the edge fade need no
// texture and no depth prepass. The normal pattern moves with the replay
// clock (water.level_time.y), never with wall time. See water.rs.

import bevy_pbr::render::{
    forward_io::{VertexOutput, FragmentOutput},
    mesh_view_bindings::{lights, view},
    pbr_fragment::pbr_input_from_standard_material,
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

struct WaterParams {
    // x: water level (world height), y: replay seconds, z: wave strength,
    // w: overall opacity.
    level_time: vec4<f32>,
    shallow: vec4<f32>,
    deep: vec4<f32>,
    foam: vec4<f32>,
}

@group(constants::MATERIAL_BIND_GROUP) @binding(100) var<uniform> water: WaterParams;

fn hash21(p: vec2<f32>) -> f32 {
    var p3 = fract(vec3<f32>(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

fn vnoise(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = fract(p);
    let u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2<f32>(1.0, 0.0)), u.x),
        mix(hash21(i + vec2<f32>(0.0, 1.0)), hash21(i + vec2<f32>(1.0, 1.0)), u.x),
        u.y,
    );
}

// Two crossing swells and a fine chop, all drifting with the clock.
fn swell(p: vec2<f32>, t: f32) -> f32 {
    return vnoise(p * 0.21 + vec2<f32>(t * 0.33, t * 0.14)) * 0.55
        + vnoise(p * 0.47 - vec2<f32>(t * 0.27, -t * 0.22)) * 0.30
        + vnoise(p * 1.3 + vec2<f32>(-t * 0.5, t * 0.41)) * 0.15;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    var ground = water.level_time.x - 2.0;
    var rim = 0.0;
    var drape = 0.0;
@if(VERTEX_COLORS) {
    ground = in.color.r;
    rim = in.color.g;
    drape = saturate(in.color.b);
}
    var vo = in;
@if(VERTEX_COLORS) {
    vo.color = vec4<f32>(1.0);
}
    var pbr_input = pbr_input_from_standard_material(vo, is_front);

    let p = in.world_position.xz;
    let t = water.level_time.y;
    // The ground under the sheet is sampled on a coarse grid, so the raw
    // waterline would be a polygon. A slow noise bends it into a shore.
    let shore_bend = vnoise(p * 0.16 + vec2<f32>(11.3, 4.9)) - 0.5
        + 0.5 * (vnoise(p * 0.43 + vec2<f32>(2.1, 17.7)) - 0.5);
    let depth = in.world_position.y - ground + shore_bend * 0.3;

    let e = 0.6;
    let h0 = swell(p, t);
    let hx = swell(p + vec2<f32>(e, 0.0), t);
    let hz = swell(p + vec2<f32>(0.0, e), t);
    let k = water.level_time.z;
    let n = normalize(vec3<f32>(-(hx - h0) / e * k, 1.0, -(hz - h0) / e * k));

    // The sheet's own edge wanders, so open water never ends on the
    // mesh's outline.
    let lap = vnoise(p * 0.55 + vec2<f32>(t * 0.2, -t * 0.16));
    let coast = vnoise(p * 0.12 + vec2<f32>(3.7, 9.1)) - 0.5
        + 0.45 * (vnoise(p * 0.37 + vec2<f32>(8.2, 1.4)) - 0.5);
    let edge = rim + coast * 0.5;

    // One soft line of foam where the water meets the ground or its own
    // edge. It breathes a little with the lap but is never broken into
    // patches: broken foam read as dotted white blobs.
    let reach = 0.2 + 0.06 * lap;
    let shore = 1.0 - smoothstep(0.03, reach, depth);
    let lip = smoothstep(0.64, 0.8, edge) * (1.0 - smoothstep(0.84, 0.94, edge));
    let band = max(shore, lip * 0.7);
    let foam = band * (0.5 + 0.2 * lap) * water.foam.a * (1.0 - drape) * water.level_time.w;

    // Shallows are pale and clear; the water darkens with depth toward
    // the meltwater token (#137B6E).
    let deepness = 1.0 - exp(-max(depth, 0.0) * 2.6);
    var color = mix(water.shallow.rgb, water.deep.rgb, deepness);
    // The swell itself shows as slow bands of lighter and darker water, so
    // the surface moves at any zoom.
    color *= 0.85 + 0.3 * h0;
    color = mix(color, water.foam.rgb, foam);

    var alpha = mix(water.shallow.a, water.deep.a, deepness);
    alpha = max(alpha, foam);
    alpha *= smoothstep(0.0, 0.14, depth);
    // Water running thin over ground below the level is a wet sheen.
    alpha *= mix(1.0, 0.3, drape);
    alpha *= 1.0 - smoothstep(0.72, 0.96, edge);
    alpha *= water.level_time.w;

    pbr_input.material.base_color = vec4<f32>(color, alpha);
    pbr_input.material.perceptual_roughness = mix(0.2, 0.85, foam);
    pbr_input.N = n;
    pbr_input.world_normal = n;

    var out: FragmentOutput;
    out.color = apply_pbr_lighting(pbr_input);

    // Sun glint: sparse crests that catch the key light, on a steeper copy
    // of the same moving pattern, so they travel with the swell.
    var key = 0u;
    var key_luma = -1.0;
    for (var i = 0u; i < lights.n_directional_lights; i++) {
        let l = dot(lights.directional_lights[i].color.rgb, vec3<f32>(0.2126, 0.7152, 0.0722));
        if l > key_luma {
            key_luma = l;
            key = i;
        }
    }
    if key_luma > 0.0 {
        let light = lights.directional_lights[key];
        let steep = normalize(vec3<f32>(n.x * 5.0, n.y, n.z * 5.0));
        let h = normalize(light.direction_to_light + pbr_input.V);
        // Broad crests of the slow swell catch the light as short bright
        // dashes; a fine sparkle would only read as speckle.
        let crest = pow(saturate(dot(steep, h)), 60.0);
        let sparkle = smoothstep(0.45, 0.75, vnoise(p * 0.3 + vec2<f32>(t * 0.35, -t * 0.25)));
        let glint = crest * sparkle * (1.0 - foam) * deepness * water.shallow.a;
        out.color = vec4<f32>(
            out.color.rgb + light.color.rgb * view.exposure * glint * 0.9,
            max(out.color.a, glint * alpha),
        );
    }
    out.color = main_pass_post_lighting_processing(pbr_input, out.color);
    return out;
}
