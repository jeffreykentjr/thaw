// Layered terrain: height-blended splat layers from two texture arrays,
// triplanar on steep faces, with snow and ice shading. See
// iso_thermal_material.rs for the parameter meanings.

import bevy_pbr::render::{
    mesh_functions,
    mesh_types::MESH_FLAGS_SHADOW_RECEIVER_BIT,
    mesh_view_bindings::{lights, view},
    mesh_view_types::DIRECTIONAL_LIGHT_FLAGS_SHADOWS_ENABLED_BIT,
    view_transformations::position_world_to_clip,
    forward_io::{VertexOutput, FragmentOutput},
    pbr_fragment::pbr_input_from_standard_material,
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
    shadows,
};

const LAYERS: u32 = 7u;
const ROCK: u32 = 0u;
const GRAVEL: u32 = 1u;
const SNOW: u32 = 2u;
const ICE: u32 = 3u;
const VENT: u32 = 6u;
const ALBEDO_SCALE: f32 = 0.4;
const PI: f32 = 3.14159265;
const luma: vec3<f32> = vec3<f32>(0.2126, 0.7152, 0.0722);

struct TerrainParams {
    tint: array<vec4<f32>, 7>,
    surface: array<vec4<f32>, 7>,
    blend: vec4<f32>,
    snow: vec4<f32>,
    snow_shadow: vec4<f32>,
    sparkle: vec4<f32>,
    ice: vec4<f32>,
    ice_deep: vec4<f32>,
    route: vec4<f32>,
    rock_cold: vec4<f32>,
    vent_glow: vec4<f32>,
    vent_crack: vec4<f32>,
    ambient_a: vec4<f32>,
    ambient_b: vec4<f32>,
    basin: vec4<f32>,
    rock_shadow: vec4<f32>,
    drift: vec4<f32>,
    rock_lit: vec4<f32>,
    snow_detail: vec4<f32>,
    snow_fill: vec4<f32>,
    ice_shadow: vec4<f32>,
    ice_neutral: vec4<f32>,
    slope_edge: vec4<f32>,
    snow_fill_falloff: vec4<f32>,
    rock_shadow_warm: vec4<f32>,
    rock_strata: vec4<f32>,
    facet: vec4<f32>,
    crisp: vec4<f32>,
    strata: vec4<f32>,
    ground_var: vec4<f32>,
    ice_facet: vec4<f32>,
    ice_flat: vec4<f32>,
    ice_flat_tint: vec4<f32>,
    snow_rim: vec4<f32>,
}

@group(constants::MATERIAL_BIND_GROUP) @binding(100) var layers_albedo: texture_2d_array<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(101) var layers_albedo_sampler: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(102) var layers_normal: texture_2d_array<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(103) var layers_normal_sampler: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(104) var macro_noise: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(105) var macro_noise_sampler: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(106) var route_distance: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(107) var route_distance_sampler: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(108) var coastal_face: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(109) var coastal_face_sampler: sampler;
const VENT_MOUTHS: u32 = 8u;
const CRACK_RAYS: u32 = 4u;

struct TerrainSite {
    coastal_axis: vec4<f32>,
    coastal_side: vec4<f32>,
    route_rect: vec4<f32>,
    field_enabled: vec4<f32>,
    vent_mouths: array<vec4<f32>, 8>,
}

struct TerrainUniform {
    look: TerrainParams,
    site: TerrainSite,
}

@group(constants::MATERIAL_BIND_GROUP) @binding(110) var<uniform> terrain: TerrainUniform;

// Distance from p to the segment a..b, and the share of the way along it.
fn segment(p: vec2<f32>, a: vec2<f32>, b: vec2<f32>) -> vec2<f32> {
    let ab = b - a;
    let t = saturate(dot(p - a, ab) / max(dot(ab, ab), 1e-6));
    return vec2<f32>(length(p - a - ab * t), t);
}

fn hash11(x: f32) -> f32 {
    return fract(sin(x * 127.1 + 311.7) * 43758.5453);
}

// One vent mouth's fracture at offset p from the mouth, as (glow, halo,
// edge):
// rays out to vent_crack.x meters, each three straight pieces with two
// kinks and a branch off each kink, so the lines never close into loops.
// Width (vent_crack.y at the mouth) and brightness fall toward the tips
// (vent_crack.z is the tip brightness); fw is the pixel footprint in
// meters, so a line under a pixel fades rather than aliasing. The halo is
// a wider, dimmer red band round each line, and the edge a dark band
// beyond it.
fn fracture(p: vec2<f32>, seed: f32, fw: f32) -> vec3<f32> {
    let reach = terrain.look.vent_crack.x;
    let width = terrain.look.vent_crack.y;
    let tip = terrain.look.vent_crack.z;
    var glow = 0.0;
    var halo = 0.0;
    var edge = 0.0;
    let turn = hash11(seed) * 6.2832;
    for (var r = 0u; r < CRACK_RAYS; r++) {
        let k = seed + f32(r) * 7.13;
        let angle = turn + f32(r) * 6.2832 / f32(CRACK_RAYS) + (hash11(k) - 0.5) * 0.8;
        let length_m = reach * mix(0.55, 1.0, hash11(k + 1.0));
        let bend_a = (hash11(k + 2.0) - 0.5) * 0.8;
        let bend_b = bend_a + (hash11(k + 6.0) - 0.5) * 0.8;
        let d0 = vec2<f32>(cos(angle), sin(angle));
        let d1 = vec2<f32>(cos(angle + bend_a), sin(angle + bend_a));
        let d2 = vec2<f32>(cos(angle + bend_b), sin(angle + bend_b));
        let kink_a = d0 * length_m * 0.35;
        let kink_b = kink_a + d1 * length_m * 0.35;
        let end = kink_b + d2 * length_m * 0.3;
        let side = select(-1.0, 1.0, hash11(k + 3.0) > 0.5);
        let branch_a = angle + bend_a + side * mix(0.5, 0.9, hash11(k + 4.0));
        let branch_b = angle + bend_b - side * mix(0.5, 0.9, hash11(k + 5.0));
        let end_a = kink_a + vec2<f32>(cos(branch_a), sin(branch_a)) * length_m * 0.3;
        let end_b = kink_b + vec2<f32>(cos(branch_b), sin(branch_b)) * length_m * 0.22;
        let s0 = segment(p, vec2<f32>(0.0), kink_a);
        let s1 = segment(p, kink_a, kink_b);
        let s2 = segment(p, kink_b, end);
        let s3 = segment(p, kink_a, end_a);
        let s4 = segment(p, kink_b, end_b);
        // Distance to each piece and the share of the way to a tip.
        let pieces = array<vec2<f32>, 5>(
            vec2<f32>(s0.x, s0.y * 0.35),
            vec2<f32>(s1.x, 0.35 + s1.y * 0.35),
            vec2<f32>(s2.x, 0.7 + s2.y * 0.3),
            vec2<f32>(s3.x, 0.45 + s3.y * 0.55),
            vec2<f32>(s4.x, 0.75 + s4.y * 0.25),
        );
        for (var j = 0u; j < 5u; j++) {
            let along = pieces[j].y;
            let w = width * mix(1.0, 0.25, along);
            let half_w = max(w, fw) * 0.5;
            let line = (1.0 - smoothstep(half_w * 0.5, half_w, pieces[j].x)) * min(1.0, w / fw);
            glow = max(glow, line * mix(1.0, tip, along));
            halo = max(halo, (1.0 - smoothstep(half_w * 0.5, half_w * 3.0 + fw, pieces[j].x))
                * mix(1.0, tip, along));
            edge = max(edge, 1.0 - smoothstep(half_w, half_w * 9.0 + fw, pieces[j].x));
        }
    }
    return vec3<f32>(glow, halo, edge);
}

struct TerrainVertex {
    @builtin(instance_index) instance_index: u32,
    @location(0) position: vec3<f32>,
    @location(1) normal: vec3<f32>,
    @location(5) color: vec4<f32>,
    @location(8) splat_a: vec4<f32>,
    @location(9) splat_b: vec4<f32>,
}

struct TerrainVarying {
    @builtin(position) position: vec4<f32>,
    @location(0) world_position: vec4<f32>,
    @location(1) world_normal: vec3<f32>,
    @location(5) color: vec4<f32>,
@if(VERTEX_OUTPUT_INSTANCE_INDEX)
    @location(6) @interpolate(flat) instance_index: u32,
@if(VISIBILITY_RANGE_DITHER)
    @location(7) @interpolate(flat) visibility_range_dither: i32,
    @location(8) splat_a: vec4<f32>,
    @location(9) splat_b: vec4<f32>,
    @location(10) ridge: vec2<f32>,
}

// The slope of the regular ridges in the ground's height, with the numbers
// and the creases of `iso_world::terrain_normal`. They stand on one even
// grid, which a low sun lights as rows of diamonds across open snow.
fn ridge_slope(p: vec2<f32>) -> vec2<f32> {
    let k = vec2<f32>(0.077, 0.063);
    let s = sin(p * k);
    let c = cos(p * k);
    let side = select(-1.0, 1.0, (s.x < 0.0) == (s.y < 0.0));
    return side * 2.4 * k * vec2<f32>(c.x * s.y, s.x * c.y);
}

@vertex
fn vertex(vertex: TerrainVertex) -> TerrainVarying {
    var out: TerrainVarying;
    let world_from_local = mesh_functions::get_world_from_local(vertex.instance_index);
    out.world_position = mesh_functions::mesh_position_local_to_world(
        world_from_local,
        vec4<f32>(vertex.position, 1.0),
    );
    out.position = position_world_to_clip(out.world_position.xyz);
    out.world_normal = mesh_functions::mesh_normal_local_to_world(
        vertex.normal,
        vertex.instance_index,
    );
    out.color = vertex.color;
    out.splat_a = vertex.splat_a;
    out.splat_b = vertex.splat_b;
    // Taken per vertex, so it blends across a cell exactly as the normal
    // does. The far ring's vertices grow too sparse to hold the ridges, so
    // there it fades out past the edge of the map.
    let map = terrain.site.route_rect;
    let past = max(max(map.xy - out.world_position.xz, out.world_position.xz - map.xy - map.zw),
        vec2<f32>(0.0));
    out.ridge = ridge_slope(out.world_position.xz) * out.world_normal.y
        * (1.0 - smoothstep(40.0, 160.0, length(past)));
@if(VERTEX_OUTPUT_INSTANCE_INDEX) {
    out.instance_index = vertex.instance_index;
}
@if(VISIBILITY_RANGE_DITHER) {
    out.visibility_range_dither = mesh_functions::get_visibility_range_dither_level(
        vertex.instance_index,
        world_from_local[3],
    );
}
    return out;
}

fn hash22(p: vec2<f32>) -> vec2<f32> {
    var p3 = fract(vec3<f32>(p.xyx) * vec3<f32>(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

fn hash33(p: vec3<f32>) -> vec3<f32> {
    var q = fract(p * vec3<f32>(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yxx) * q.zyx);
}

// One broken-rock facet: the world is cut into Voronoi blocks and every
// fragment of a block shares one tilt, so steep ground shades as broad
// planes that meet along creases. A pure function of world position.
struct Facet {
    // The block's tilt, each component -1 to 1.
    tilt: vec3<f32>,
    // Distance to the nearest crease, in block units (0 on a crease).
    edge: f32,
    // The block's own tone, 0 to 1.
    tone: f32,
}

fn facets(p: vec3<f32>) -> Facet {
    // The eight cells round the nearest lattice corner, with each block's
    // point kept off its cell walls, find the two nearest points for a
    // third of the cost of the full 27-cell search.
    let cell = floor(p - 0.5);
    let f = p - cell;
    var d1 = 8.0;
    var d2 = 8.0;
    var nearest = vec3<f32>(0.0);
    for (var x = 0; x <= 1; x++) {
        for (var y = 0; y <= 1; y++) {
            for (var z = 0; z <= 1; z++) {
                let o = vec3<f32>(f32(x), f32(y), f32(z));
                let r = o + 0.15 + 0.7 * hash33(cell + o) - f;
                let d = dot(r, r);
                if d < d1 {
                    d2 = d1;
                    d1 = d;
                    nearest = cell + o;
                } else if d < d2 {
                    d2 = d;
                }
            }
        }
    }
    let k = hash33(nearest + 19.7);
    var out: Facet;
    out.tilt = k * 2.0 - 1.0;
    out.edge = sqrt(d2) - sqrt(d1);
    out.tone = hash33(nearest + 71.3).x;
    return out;
}

// Set one layer's share of the total weight, keeping the others in
// proportion.
fn set_share(w: ptr<function, array<f32, 7>>, layer: u32, share: f32) {
    var sum = 0.0;
    for (var i = 0u; i < LAYERS; i++) {
        sum += (*w)[i];
    }
    let rest = max(sum - (*w)[layer], 1e-5);
    let scale = (1.0 - share) * sum / rest;
    for (var i = 0u; i < LAYERS; i++) {
        (*w)[i] *= scale;
    }
    (*w)[layer] = share * sum;
}

// A soft share turned into a hard, noise-broken edge: `bias` moves the
// line only where the share is in transition, so pure ground gains no
// speckle.
fn crisp_share(share: f32, threshold: f32, bias: f32, k: f32) -> f32 {
    let gate = saturate(share * 5.0) * saturate((1.0 - share) * 5.0);
    return smoothstep(threshold - k, threshold + k, share + bias * gate);
}

// Move `amount` of every other layer's weight onto `layer`.
fn paint(w: ptr<function, array<f32, 7>>, layer: u32, amount: f32) {
    for (var i = 0u; i < LAYERS; i++) {
        (*w)[i] *= 1.0 - amount;
    }
    (*w)[layer] += amount;
}

// One projection of a layer array: uv plus its screen gradients.
struct Projection {
    uv: vec2<f32>,
    ddx: vec2<f32>,
    ddy: vec2<f32>,
}

fn sample_albedo(p: Projection, layer: u32, scale: f32) -> vec4<f32> {
    return textureSampleGrad(layers_albedo, layers_albedo_sampler, p.uv / scale, layer,
        p.ddx / scale, p.ddy / scale);
}

fn sample_normal(p: Projection, layer: u32, scale: f32) -> vec4<f32> {
    return textureSampleGrad(layers_normal, layers_normal_sampler, p.uv / scale, layer,
        p.ddx / scale, p.ddy / scale);
}

// The key is the brightest directional light; the look also adds a cool
// fill, and the order of the two is not fixed.
fn key_light() -> u32 {
    var key = 0u;
    var key_luma = -1.0;
    for (var i = 0u; i < lights.n_directional_lights; i++) {
        let l = dot(lights.directional_lights[i].color.rgb, luma);
        if l > key_luma {
            key_luma = l;
            key = i;
        }
    }
    return key;
}

@fragment
fn fragment(in: TerrainVarying, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    var vo: VertexOutput;
    vo.position = in.position;
    vo.world_position = in.world_position;
    vo.world_normal = in.world_normal;
    vo.color = vec4<f32>(1.0);
@if(VERTEX_OUTPUT_INSTANCE_INDEX) {
    vo.instance_index = in.instance_index;
}
@if(VISIBILITY_RANGE_DITHER) {
    vo.visibility_range_dither = in.visibility_range_dither;
}
    var pbr_input = pbr_input_from_standard_material(vo, is_front);

    let wp = in.world_position.xyz;
    let ng = normalize(in.world_normal);
    let dx = dpdx(wp);
    let dy = dpdy(wp);
    let top = Projection(wp.xz, dx.xz, dy.xz);
    let side_x = Projection(wp.zy, dx.zy, dy.zy);
    let side_z = Projection(wp.xy, dx.xy, dy.xy);
    var tri = pow(abs(ng), vec3<f32>(6.0));
    tri /= tri.x + tri.y + tri.z;
    tri = select(tri, vec3<f32>(0.0), tri < vec3<f32>(0.02));
    tri /= tri.x + tri.y + tri.z;

    let macro_a = textureSample(macro_noise, macro_noise_sampler, wp.xz / 190.0);
    let macro_b = textureSample(macro_noise, macro_noise_sampler, wp.xz / 47.0 + 0.37);
    let route_uv = (wp.xz - terrain.site.route_rect.xy) / terrain.site.route_rect.zw;
    let route_d = textureSample(route_distance, route_distance_sampler, route_uv).r * 32.0
        + (macro_b.w - 0.5) * 1.6;
    let fw = length(fwidth(wp.xz));

    // CPU weights, broken up below the vertex spacing by noise, then the
    // public route tread painted per fragment.
    var w = array<f32, 7>(in.splat_a.x, in.splat_a.y, in.splat_a.z, in.splat_a.w,
        in.splat_b.x, in.splat_b.y, in.splat_b.z);
    let wobble = macro_a.wzyx * 0.6 + macro_b * 0.4;
    for (var i = 0u; i < LAYERS; i++) {
        w[i] *= max(1.0 + (wobble[i % 4u] - 0.5) * 2.0 * terrain.look.blend.y, 0.0);
    }
    // Noise for layer edges, at 21, 6 and 3 world units, and the same
    // field at 47 and 11 units for patches of ground.
    // Value noise on one grid thresholds into boxes, so the edge fields
    // add two lattices at different turns, each pushed about by the other.
    let warp = (macro_a.xy - 0.5) * 34.0 + (macro_b.xy - 0.5) * 5.0;
    let turn_a = vec2<f32>(wp.x * 0.8 - wp.z * 0.6, wp.x * 0.6 + wp.z * 0.8);
    let turn_b = vec2<f32>(wp.x * 0.47 + wp.z * 0.88, wp.z * 0.47 - wp.x * 0.88);
    let field_a = textureSample(macro_noise, macro_noise_sampler, (turn_a + warp) / 170.0);
    let field_b = textureSample(macro_noise, macro_noise_sampler, (turn_b - warp.yx) / 97.0 + 0.31);
    // The same noise at 13 units, for lobes along the snow line and the
    // snow blown across flat ice.
    let fine = textureSample(macro_noise, macro_noise_sampler, wp.xz / 13.0 + 0.11);
    let wind = normalize(vec2<f32>(0.42, 0.91));
    let edge_noise = ((field_a.y - 0.5) * 0.4 + (field_b.z - 0.5) * 0.35 + (field_a.w - 0.5) * 0.25)
        * terrain.look.crisp.y;
    // Steep ground is bedded rock: beds of two thicknesses that dip and
    // wander a little, each a near-vertical riser under a flatter tread,
    // so faces shade in ledges that follow the contours. Beds thinner
    // than a pixel fade out.
    let slope = 1.0 - ng.y;
    let steep = smoothstep(terrain.look.facet.z, terrain.look.facet.w, slope);
    // Split, wind-scoured strata dip unevenly across the face. Soft
    // pockets interrupt the risers so they never ring the entire hill.
    let rift = 0.37 + 0.52 * smoothstep(0.29, 0.69, 0.65 * field_b.y + 0.35 * field_a.z);
    let bed = wp.y + dot(wp.xz, vec2<f32>(0.12, -0.09)) + (macro_a.y - 0.5) * 7.0
        + (field_a.x - 0.5) * 4.6 + (field_b.y - 0.5) * 2.5;
    let bed_px = fwidth(bed);
    let thick = bed / terrain.look.strata.x;
    let thin = bed / terrain.look.strata.y + (macro_a.x - 0.5) * 3.0;
    let s_thick = fract(thick);
    let s_thin = fract(thin);
    let riser_thick = smoothstep(0.0, 0.06, s_thick) * (1.0 - smoothstep(0.3, 0.38, s_thick));
    let riser_thin = smoothstep(0.0, 0.1, s_thin) * (1.0 - smoothstep(0.34, 0.46, s_thin));
    let seen_thick = 1.0 - smoothstep(0.2, 0.5, bed_px / terrain.look.strata.x);
    let seen_thin = 1.0 - smoothstep(0.2, 0.5, bed_px / terrain.look.strata.y);
    let ledge = ((0.36 - riser_thick) * seen_thick + (0.4 - riser_thin) * 0.5 * seen_thin)
        * terrain.look.strata.z * steep * rift;
    // Each bed is also broken along its length into blocks that turn a
    // little left or right, so a face is planes, not one smooth sheet.
    var facet: Facet;
    facet.tilt = vec3<f32>(0.0);
    facet.edge = 1.0;
    facet.tone = 0.5;
    if steep > 0.0 {
        facet = facets(vec3<f32>(wp.x, bed * 1.6, wp.z) / terrain.look.facet.x);
    }
    let n_rock = normalize(ng + vec3<f32>(0.0, ledge, 0.0)
        + facet.tilt * vec3<f32>(1.0, 0.25, 1.0) * terrain.look.facet.y * steep);
    // Ice breaks in blocks, not beds: little of the ledge, more of the
    // block's own plane.
    let n_ice = normalize(ng + vec3<f32>(0.0, ledge * 0.3, 0.0)
        + facet.tilt * vec3<f32>(1.0, 0.5, 1.0) * terrain.look.facet.y * terrain.look.ice_facet.x * steep);
    // Snow drapes over the ledges, so it follows them only in part.
    let n_facet = normalize(ng + vec3<f32>(0.0, ledge * terrain.look.strata.w, 0.0));
    // Gully streaks: noise stretched down the fall line of each face, so
    // snow runs down chutes and rock ribs stand between them.
    let face_x = ng.x * ng.x / max(ng.x * ng.x + ng.z * ng.z, 1e-4);
    let streak_x = textureSample(macro_noise, macro_noise_sampler, vec2<f32>(wp.z / 110.0, wp.y / 700.0)).z;
    let streak_z = textureSample(macro_noise, macro_noise_sampler, vec2<f32>(wp.x / 110.0, wp.y / 700.0 + 0.5)).z;
    let streak = (mix(streak_z, streak_x, face_x) - 0.5) * steep;
    // Ground the view knows as warm; rock away from it is cold country.
    let warm_ground = max(
        smoothstep(0.05, 0.3, in.splat_a.y + in.splat_b.x + in.splat_b.y + in.splat_b.z),
        smoothstep(0.0, 0.25, saturate(in.color.r)));
    // Snow leaves steep ground per fragment: it sits on the facets that
    // face up and sheds from the rest along a hard line. On the ice shelf
    // the bared face is ice, elsewhere rock.
    let to_ice = saturate(w[ICE] * 4.0);
    // The ice shelf's mesh is coarse, so a hard line on its normal would
    // draw the triangles; there the snow thins out over a wider band, up
    // the slope only, that the fine noise breaks.
    // The 13-unit noise only nudges the line, so it breaks into a few
    // lobes rather than a ring of dots; the shed band is wide enough that
    // the snow thins over the facet instead of ending as a cut-out.
    let shed_edge = (macro_b.x - 0.5) * terrain.look.slope_edge.z + streak * terrain.look.crisp.w
        + (macro_b.y - 0.5) * mix(0.06, 0.12, to_ice) + (fine.x - 0.5) * 0.04;
    let hold = smoothstep(terrain.look.slope_edge.x,
        terrain.look.slope_edge.y + 0.08 * to_ice, n_facet.y + shed_edge);
    w[ROCK] += w[SNOW] * (1.0 - hold) * (1.0 - to_ice);
    w[ICE] += w[SNOW] * (1.0 - hold) * to_ice;
    w[SNOW] *= hold;
    // Warm ground on steep faces is rock: the bowl walls and ridge flanks
    // read as carved rock rather than one sand.
    let steep_rock = smoothstep(terrain.look.rock_strata.x, terrain.look.rock_strata.y,
        1.0 - n_facet.y + edge_noise * 0.15) * terrain.look.rock_strata.z;
    w[ROCK] += (w[VENT] + w[GRAVEL]) * steep_rock;
    w[VENT] *= 1.0 - steep_rock;
    w[GRAVEL] *= 1.0 - steep_rock;
    // Hard edges where the vertex weights only fade: blue ice against
    // snow, snow against bare ground and rock, moss against ochre. Facets
    // that face up keep the snow and the rest lose it.
    let lift = (n_facet.y - ng.y) * terrain.look.crisp.z + streak * terrain.look.crisp.w * 2.0;
    let frozen = w[ICE] + w[SNOW];
    if frozen > 1e-4 {
        let ice_share = crisp_share(w[ICE] / frozen, terrain.look.ice_facet.z,
            edge_noise - lift + (macro_b.z - 0.5) * 0.12 + (fine.z - 0.5) * 0.06,
            mix(terrain.look.ice_facet.w, terrain.look.crisp.x * 2.5, steep));
        w[ICE] = frozen * ice_share;
        w[SNOW] = frozen * (1.0 - ice_share);
    }
    var sum = 0.0;
    for (var i = 0u; i < LAYERS; i++) {
        sum += w[i];
    }
    sum = max(sum, 1e-5);
    // The snow line, and how far each fragment lies from it in meters
    // (negative on bare ground), from the screen gradient of the share.
    let snow_raw = w[SNOW] / sum;
    let snow_gate = saturate(snow_raw * 5.0) * saturate((1.0 - snow_raw) * 5.0);
    // Gentle slopes take little of the edge noise, so drifts on open
    // ground keep whole shapes and only steep ground breaks into lobes.
    let snow_level = snow_raw + (edge_noise * mix(0.45, 1.0, steep) + lift
        + (fine.x - 0.5) * mix(0.02, 0.06, steep)) * snow_gate
        - terrain.look.ground_var.y;
    let level_px = vec2<f32>(dpdx(snow_level), dpdy(snow_level));
    let snow_m = snow_level / max(length(level_px), 1e-5) * fw * 0.7;
    // Toward the bare ground, in the map plane.
    let snow_out = -(dx.xz * level_px.x + dy.xz * level_px.y);
    set_share(&w, SNOW, smoothstep(-terrain.look.crisp.x, terrain.look.crisp.x, snow_level));
    // Snow blown across flat ice in long streaks down the wind, so scoured
    // ice shows in lanes between drifts instead of as one sheet.
    // The lanes wander with the broad warp so they read as irregular
    // drifts, not ruled stripes.
    let lane = textureSample(macro_noise, macro_noise_sampler,
        vec2<f32>(dot(wp.xz, wind) / 120.0 + warp.y * 0.01,
            (dot(wp.xz, vec2<f32>(-wind.y, wind.x)) + warp.x * 0.6) / 34.0)).y;
    // Level ice only: a tilted face stays bare.
    let level = 1.0 - smoothstep(0.03, 0.1, slope);
    // In first person the lanes run to the horizon and converge into
    // parallel stripes, so past a couple of dozen meters they fade to their
    // mean cover.
    let persp = 1.0 - view.clip_from_view[3][3];
    let eye_d = length(wp - view.world_position.xyz);
    let lane_far = persp * smoothstep(15.0, 90.0, eye_d);
    let blown = mix(smoothstep(0.36, 0.64, lane * 0.94 + macro_b.w * 0.06), 0.45, lane_far)
        * level * terrain.look.ice_flat.x;
    w[SNOW] += w[ICE] * blown;
    w[ICE] *= 1.0 - blown;
    // Moss and lichen in ragged patches on the flat warm ground.
    let moss_field = field_a.z * 0.45 + field_b.y * 0.35 + field_b.w * 0.2;
    let moss_patch = smoothstep(0.54, 0.57, moss_field + (field_a.x - 0.5) * 0.3)
        * warm_ground * (1.0 - steep) * terrain.look.ground_var.z;
    w[5u] += (w[GRAVEL] * 0.5 + w[VENT]) * moss_patch;
    w[GRAVEL] *= 1.0 - moss_patch * 0.5;
    w[VENT] *= 1.0 - moss_patch;
    // From far out a trail narrows to a pixel or two of tan on bright snow.
    // A wide map can draw it broader there.
    let broad = terrain.look.drift.w * (1.0 - persp) * smoothstep(1.0, 2.0, fw);
    let tread = 1.0 - smoothstep(2.8 + broad, 4.5 + broad, route_d);
    let shoulder = smoothstep(3.3, 5.2, route_d) * (1.0 - smoothstep(7.5, 11.5, route_d));
    paint(&w, GRAVEL, tread * terrain.look.route.x);
    paint(&w, GRAVEL, shoulder * terrain.look.route.y * (0.4 + macro_b.x));

    // Height blend: each layer's height map lifts its weight, and only the
    // layers within `blend.x` of the highest survive.
    var albedo_h: array<vec4<f32>, 7>;
    var key: array<f32, 7>;
    var top_key = -1.0;
    for (var i = 0u; i < LAYERS; i++) {
        key[i] = -1.0;
        if w[i] > 0.004 {
            let scale = terrain.look.surface[i].x;
            var a = vec4<f32>(0.0);
            if tri.y > 0.0 { a += sample_albedo(top, i, scale) * tri.y; }
            if tri.x > 0.0 { a += sample_albedo(side_x, i, scale) * tri.x; }
            if tri.z > 0.0 { a += sample_albedo(side_z, i, scale) * tri.z; }
            albedo_h[i] = a;
            // Gentle snow edges keep connected sheets instead of letting each
            // layer's height texture cut tiny gravel holes through the cover.
            let frozen_gate = saturate(frozen * 5.0) * saturate((1.0 - frozen) * 5.0);
            let height_detail = mix(1.0, 0.25, (1.0 - steep) * max(snow_gate, frozen_gate));
            key[i] = w[i] + a.a * terrain.look.surface[i].w * terrain.look.blend.z * 0.5 * height_detail;
            top_key = max(top_key, key[i]);
        }
    }
    // How far the rock facet faces the key, before shadows.
    var key_face = 0.0;
    if lights.n_directional_lights > 0u {
        let key_dir = lights.directional_lights[key_light()].direction_to_light;
        key_face = smoothstep(0.05, 0.35, dot(n_rock, key_dir));
    }
    var b: array<f32, 7>;
    var total = 0.0;
    for (var i = 0u; i < LAYERS; i++) {
        b[i] = max(key[i] - (top_key - terrain.look.blend.x), 0.0);
        total += b[i];
    }
    var base = vec3<f32>(0.0);
    var roughness = 0.0;
    var cavity = 0.0;
    var t_top = vec2<f32>(0.0);
    var t_x = vec2<f32>(0.0);
    var t_z = vec2<f32>(0.0);
    for (var i = 0u; i < LAYERS; i++) {
        b[i] /= max(total, 1e-4);
        if b[i] > 0.004 {
            let tint = terrain.look.tint[i];
            var hue = tint.rgb;
            if i == ROCK {
                // Rock away from warm ground goes cold only on faces turned
                // from the key: in the sun it keeps the warm rock.lit hue.
                hue = mix(hue, terrain.look.rock_cold.rgb, max(
                    terrain.site.field_enabled.x * smoothstep(12.0, 85.0, wp.x),
                    (1.0 - warm_ground) * terrain.look.rock_cold.a * (1.0 - key_face)));
            }
            let detail = mix(vec3<f32>(1.0), albedo_h[i].rgb / ALBEDO_SCALE, tint.a);
            var layer = hue * detail;
            if i == ROCK {
                // Planar strata on steep faces: bands by height, warped a
                // little by noise (flat ground would sit in one band).
                // Beds differ in tone, risers sit in their own shade, and
                // each block has its own value.
                let bed_tone = hash11(floor(thick)) - 0.5;
                layer *= 1.0 + (bed_tone * terrain.look.rock_strata.w * 2.0 * seen_thick
                    - riser_thick * 0.21 * seen_thick - riser_thin * 0.1 * seen_thin
                    + (facet.tone - 0.5) * 0.17) * steep * rift;
                // Salt collects in narrow fissures. On shaded slate it
                // cools the broken edges of otherwise warm ledges.
                let frost = (1.0 - smoothstep(0.02,0.18,facet.edge)) * steep * rift
                    * (1.0 - smoothstep(0.1, 1.5, fw)) * (0.6 + streak);
                layer = mix(layer, vec3<f32>(0.31,0.43,0.5), 0.47 * frost);
            }
            base += layer * b[i];
            let scale = terrain.look.surface[i].x;
            let strength = terrain.look.surface[i].y;
            var n = vec4<f32>(0.0);
            if tri.y > 0.0 {
                let s = sample_normal(top, i, scale);
                t_top += (s.xy * 2.0 - 1.0) * vec2<f32>(1.0, -1.0) * strength * b[i];
                n += s * tri.y;
                // Snow gets a finer second octave so it keeps crisp grain
                // at the seat cameras instead of a soft low-frequency smear.
                if i == SNOW {
                    let fine = sample_normal(top, i, scale * terrain.look.snow_detail.x);
                    t_top += (fine.xy * 2.0 - 1.0) * vec2<f32>(1.0, -1.0)
                        * terrain.look.snow_detail.y * b[i];
                }
            }
            if tri.x > 0.0 {
                let s = sample_normal(side_x, i, scale);
                t_x += (s.xy * 2.0 - 1.0) * vec2<f32>(1.0, -1.0) * strength * b[i];
                n += s * tri.x;
            }
            if tri.z > 0.0 {
                let s = sample_normal(side_z, i, scale);
                t_z += (s.xy * 2.0 - 1.0) * vec2<f32>(1.0, -1.0) * strength * b[i];
                n += s * tri.z;
            }
            roughness += n.z * terrain.look.surface[i].z * b[i];
            cavity += n.w * b[i];
        }
    }

    // Blue ice: dark and glossy, with fracture sheets sampled again below
    // the surface along the view ray so the cracks read as depth.
    let ice = b[ICE];
    if ice > 0.004 {
        let V = pbr_input.V;
        let march = -V.xz / max(V.y, 0.25) * terrain.look.ice.x;
        let scale = terrain.look.surface[ICE].x;
        var interior = vec3<f32>(0.0);
        var fall = 1.0;
        let steps = u32(terrain.look.ice.y);
        for (var k = 1u; k <= steps; k++) {
            fall *= 0.55;
            let deep = Projection(top.uv + march * f32(k), top.ddx, top.ddy);
            let s = sample_albedo(deep, ICE, scale);
            interior += terrain.look.ice_deep.rgb * (s.r / ALBEDO_SCALE) * fall;
        }
        let surface = base;
        // Level scoured ice is pale and milky, with little of the deep
        // fracture pattern, which from above reads as water; the cliff
        // keeps the full depth.
        let depth = mix(1.0, terrain.look.ice_flat.y, level);
        base = mix(base, surface * (1.0 - terrain.look.ice.z * depth) + interior * depth, ice);
        base = mix(base, terrain.look.ice_flat_tint.rgb * (0.85 + 0.3 * dot(surface, luma) / max(dot(terrain.look.tint[ICE].rgb, luma), 1e-4) * 0.5),
            ice * level * terrain.look.ice_flat_tint.a);
    }

    // A section's basin floor: darker, smoother ice against its walls.
    let basin = saturate(in.color.g) * ice;
    base *= mix(vec3<f32>(1.0), terrain.look.basin.rgb, basin);
    roughness *= mix(1.0, terrain.look.basin.a, basin);

    // The scanned coastal face over the seat-known thermal exposure.
    let exposure = smoothstep(0.04, 0.83, in.color.a);
    let relative = wp.xz - terrain.site.coastal_axis.xy;
    let along = dot(relative, terrain.site.coastal_axis.zw) / max(terrain.site.coastal_side.z, 1.0);
    let across = dot(relative, terrain.site.coastal_side.xy);
    let outer = across + sin(along * 10.9) * 2.7 + sin(along * 23.2 + across * 0.04) * 1.2;
    let scan_reach = smoothstep(-0.29, -0.16, along)
        * (1.0 - smoothstep(0.31, 0.49, along))
        * smoothstep(9.0, 15.0, outer)
        * (1.0 - smoothstep(40.0, 49.0, outer))
        * terrain.site.coastal_side.w;
    let scan_uv = vec2<f32>((along + 0.29) / 0.78, (outer - 9.0) / 40.0);
    let scanned = textureSample(coastal_face, coastal_face_sampler, scan_uv).rgb;
    base = mix(base, scanned * vec3<f32>(0.94, 0.89, 0.83), scan_reach * exposure * terrain.look.route.z);

    // The warm floor is not one ochre: pale worn dust on the open rises
    // and darker damp earth in the lows.
    let ground_share = b[GRAVEL] + b[4] + b[6];
    let flat_ground = ground_share * (1.0 - steep);
    let dust_field = textureSample(macro_noise, macro_noise_sampler, wp.xz / 420.0 + 0.6).y * 0.5
        + field_a.x * 0.3 + field_b.y * 0.2;
    let dust = smoothstep(0.54, 0.6, dust_field + edge_noise * 0.12) * terrain.look.ground_var.x;
    let damp = (1.0 - smoothstep(0.4, 0.46, dust_field + edge_noise * 0.12)) * terrain.look.ground_var.x;
    let ground_tone = mix(vec3<f32>(1.0), vec3<f32>(1.3, 1.25, 1.18), dust)
        * mix(vec3<f32>(1.0), vec3<f32>(0.66, 0.64, 0.6), damp);
    base *= mix(vec3<f32>(1.0), ground_tone, flat_ground);
    // Mineral deposits collect at the edges of wet ground. The broken
    // ochre line surrounds the cooler, slick silt exposed by the melt.
    let runoff = (0.48 - dust_field) + 0.17 * (macro_b.z - 0.5) + 0.06 * (fine.y - 0.5);
    let wet_area = flat_ground * (1.0 - tread) * (1.0 - smoothstep(0.02, 0.13, slope));
    let silt = smoothstep(0.085, 0.15, runoff) * wet_area;
    let minerals = (1.0 - smoothstep(0.0, 0.035, abs(runoff - 0.08))) * wet_area;
    base *= mix(vec3<f32>(1.0), vec3<f32>(0.53, 0.7, 0.84), silt);
    base *= mix(vec3<f32>(1.0), vec3<f32>(1.39, 1.2, 0.97), minerals);
    roughness = mix(roughness, 0.31, silt);
    // Receding water in the low bowl leaves scalloped pools with two
    // distinct high-water lines in the clay. Leave the tread itself dry.
    let basin_floor = terrain.look.route.w * wet_area;
    let depth = (field_a.z - 0.49) * 0.51 + (macro_b.x - 0.5) * 0.24
        + (field_b.w - 0.5) * 0.37 + (fine.z - 0.5) * 0.087;
    let intact = 1.0 - smoothstep(0.35, 1.9, fw);
    let waterline = 1.0 - smoothstep(0.0, 0.016, min(abs(depth - 0.09), abs(depth - 0.134)));
    let pocket = smoothstep(0.124, 0.168, depth) * basin_floor;
    // Meltwater collects on level exposed soil, leaving a pale tide
    // mark against the dark wet bank. Derive it from the existing ground
    // channels so a frozen, unseen zone cannot acquire a pool.
    let melt_plane = wet_area * (1.0 - smoothstep(0.01,0.058,slope))
        * (1.0 - smoothstep(2.5,6.0,wp.y)) * (1.0 - terrain.look.route.w);
    let melt_level = depth * 0.62 + runoff * 0.85 + 0.045 * (fine.x - 0.5);
    let margin = (1.0 - smoothstep(0.0,0.016, abs(melt_level-0.074))) * melt_plane;
    let pool = smoothstep(0.078,0.113,melt_level) * melt_plane;
    let pond = max(pool,pocket);
    base *= 1.0 + basin_floor * intact * waterline * 0.48;
    base *= 1.0 + margin * intact * 0.38;
    base = mix(base, base * vec3<f32>(0.10, 0.37, 0.56) + vec3<f32>(0.009, 0.061, 0.081), pond);
    roughness = mix(roughness, 0.16, pond);
    // Moss crowns catch warm light over a cooler root mat.
    let leaf = smoothstep(0.32, 0.67, macro_b.z * 0.7 + fine.x * 0.3);
    base *= mix(vec3<f32>(1.0), mix(vec3<f32>(0.53, 0.81, 0.85),
        vec3<f32>(1.22, 1.23, 0.89), leaf), b[5]);
    // The trodden route is paler than the ground beside it.
    base *= 1.0 + tread * flat_ground * terrain.look.ice_flat.z;
    // Compacted wheel tracks wander together on the pale tread. Fade
    // them as they narrow to a pixel, especially down a helmet sightline.
    let rut_d = route_d - 2.24 + 0.42 * (macro_a.z - 0.5);
    let worn = smoothstep(0.24, 0.63, macro_b.y) * (1.0 - smoothstep(0.42, 1.5, fw));
    let rut = (1.0 - smoothstep(0.1, 0.54, abs(rut_d))) * worn * flat_ground;
    base *= 1.0 - 0.29 * rut;
    roughness *= 1.0 - 0.18 * rut;
    // Ground at the foot of the snow is damp and in the lip's shade: a
    // dark band a little over a meter wide, so the snow sits on the
    // ground with some thickness instead of ending as a flat mask.
    let foot = smoothstep(-terrain.look.snow_rim.x, 0.0, snow_m) * step(snow_m, 0.0) * snow_gate
        * (1.0 - b[SNOW]);
    base *= 1.0 - foot * terrain.look.snow_rim.y * saturate(4.0 * snow_gate);

    // Large-scale variation so no layer tiles visibly across the map.
    base *= 1.0 + ((macro_a.x - 0.5) * 1.2 + (macro_b.z - 0.5) * 0.5) * terrain.look.blend.w;

    // Snow shades as if the grid of ridges under it were level, so only the
    // broad ground and the drifts below shape it.
    let level_xz = ng.xz + in.ridge * b[SNOW] * (1.0 - steep);

    // Keep the wave in wind space. Projecting a world position onto the
    // changing slope normal multiplied each bend by the distance from the
    // map origin. A single snowy hill could show dozens of concentric rings.
    let wander = textureSample(macro_noise, macro_noise_sampler, wp.xz / 260.0).x * 9.0;
    let phase = dot(wp.xz, wind) / terrain.look.drift.y * 6.2831853 + wander;
    // Fade out before one wave falls below two pixels along the sightline.
    let resolved_drift = 1.0 - smoothstep(1.5707963, 3.1415927, fwidth(phase));
    let flute = cos(phase) * (0.6 + 0.4 * macro_a.y) * resolved_drift;
    t_top += wind * flute * terrain.look.drift.x * b[SNOW];
    // Sastrugi. A scoured blue side under a narrow overhanging crest,
    // stretched in the prevailing wind and lost where the slope steepens.
    let crosswind = vec2<f32>(-wind.y, wind.x);
    let scour_uv = vec2<f32>(dot(wp.xz, wind) / 230.0,
        (dot(wp.xz, crosswind) + 0.45 * warp.x) / 42.0);
    let scour = textureSample(macro_noise, macro_noise_sampler, scour_uv);
    let lip_field = 0.81 * scour.y + 0.19 * scour.z - 0.53;
    let drift_cover = b[SNOW] * (1.0 - steep) * smoothstep(0.29, 0.65, macro_a.z)
        * (1.0 - smoothstep(0.7, 2.5, fw));
    let crest = (1.0 - smoothstep(0.01, 0.087, abs(lip_field))) * drift_cover;
    let lee = smoothstep(0.0, 0.095, lip_field) * drift_cover;
    t_top += crosswind * (crest * 0.24 - lee * 0.16);
    base *= mix(vec3<f32>(1.0), vec3<f32>(0.7, 0.83, 0.97), lee) * (1.0 + 0.15 * crest);
    // The lip of the snow rolls over toward the bare ground, so the edge
    // facing the sun is bright and the edge turned from it falls into the
    // cerulean shade.
    let lip = (1.0 - smoothstep(0.0, terrain.look.snow_rim.z, snow_m)) * step(0.0, snow_m)
        * snow_gate * b[SNOW];
    t_top += snow_out / max(length(snow_out), 1e-6) * lip * terrain.look.snow_rim.w;
    let n_top = normalize(vec3<f32>(t_top.x + level_xz.x, ng.y, t_top.y + level_xz.y));
    let n_x = normalize(vec3<f32>(ng.x, t_x.y + ng.y, t_x.x + ng.z));
    let n_z = normalize(vec3<f32>(t_z.x + ng.x, t_z.y + ng.y, ng.z));
    // Rock and steep ice shade on their facet planes; snow lying over
    // broken ground follows them only a little.
    let surface_n = normalize(n_x * tri.x + n_top * tri.y + n_z * tri.z
        + (n_rock - ng) * b[ROCK]
        + (n_ice - ng) * b[ICE]
        + (n_facet - ng) * b[SNOW]);
    let ripple = wind * (fine.y - 0.5) * 0.17 + crosswind * (lane - 0.5) * 0.083;
    let N = normalize(mix(surface_n,vec3<f32>(ripple.x,1.0,ripple.y),pond * 0.89));

    let baked = in.splat_b.w;
    let occlusion = baked * mix(1.0, cavity, 0.6);
    pbr_input.N = N;
    pbr_input.material.base_color = vec4<f32>(base, 1.0);
    pbr_input.material.perceptual_roughness = clamp(roughness, 0.08, 1.0);
    pbr_input.material.metallic = 0.0;
    pbr_input.material.reflectance = vec3<f32>(mix(0.5, terrain.look.ice.w, ice));
    let ambient_share = dot(vec4<f32>(b[0], b[1], b[2], b[3]), terrain.look.ambient_a)
        + dot(vec3<f32>(b[4], b[5], b[6]), terrain.look.ambient_b.xyz);
    pbr_input.diffuse_occlusion = vec3<f32>(mix(1.0, occlusion, terrain.look.ice_deep.a))
        * ambient_share;
    pbr_input.specular_occlusion = mix(1.0, occlusion, terrain.look.ice_deep.a);

    // Vent cracks: a fracture pattern round each known vent mouth, a few
    // kinked straight rays with one branch each (no closed loops), thinner
    // and dimmer toward the tips, on bare ground only.
    let heat = saturate(in.color.r);
    let bare = saturate(1.0 - b[SNOW] - b[ICE]);
    var crack = vec3<f32>(0.0);
    for (var i = 0u; i < VENT_MOUTHS; i++) {
        let mouth = terrain.site.vent_mouths[i];
        if mouth.z > 0.0 && distance(wp.xz, mouth.xy) < terrain.look.vent_crack.x + 1.0 {
            crack = max(crack, fracture(wp.xz - mouth.xy, mouth.w, fw));
        }
    }
    crack *= bare;
    // The ground either side of a fissure is dark, burnt rock.
    base = mix(base, terrain.look.rock_shadow_warm.rgb * 0.5, crack.z * 0.85);
    // Heated ground round a vent mouth is darker, scorched brown.
    let scorch = terrain.look.vent_crack.w * vec3<f32>(1.2, 1.0, 0.7);
    base *= mix(vec3<f32>(1.0), scorch, sqrt(heat) * bare);
    // A red reflected rim grounds the hot core in its basalt surround.
    let glow = crack.x;
    base += vec3<f32>(0.15, 0.035, 0.006) * crack.z * (0.42 + 0.58 * macro_b.z);
    // Orange core over a deep red glow band.
    pbr_input.material.emissive = vec4<f32>(terrain.look.vent_glow.a
        * (terrain.look.vent_glow.rgb * glow + vec3<f32>(0.5, 0.03, 0.0) * crack.y * 0.35), 0.0);
    pbr_input.material.base_color = vec4<f32>(base * (1.0 - glow), 1.0);

    var out: FragmentOutput;
    out.color = apply_pbr_lighting(pbr_input);

    // Snow: wrapped diffuse, a cold tint in shadow and creases, sparkle and
    // a faint rim. The orthographic camera has one view direction, so the
    // sparkle is hashed from world position rather than from the view.
    let snow = b[SNOW];
    let view_z = dot(vec4<f32>(
        view.view_from_world[0].z,
        view.view_from_world[1].z,
        view.view_from_world[2].z,
        view.view_from_world[3].z,
    ), in.world_position);
    var lit = 1.0;
    // In the sun or not: 1 on any face the key reaches at a useful angle,
    // unlike `lit`, which also carries the N.L falloff.
    var sunlit = 1.0;
    var sun = vec3<f32>(0.0);
    var n_dot_l = 1.0;
    if lights.n_directional_lights > 0u {
        let key = key_light();
        let light = lights.directional_lights[key];
        sun = light.color.rgb * view.exposure;
        n_dot_l = dot(N, light.direction_to_light);
        var shadow = 1.0;
        if (pbr_input.flags & MESH_FLAGS_SHADOW_RECEIVER_BIT) != 0u
            && (light.flags & DIRECTIONAL_LIGHT_FLAGS_SHADOWS_ENABLED_BIT) != 0u {
            shadow = shadows::fetch_directional_shadow(key, in.world_position, ng, view_z,
                in.position.xy);
        }
        lit = shadow * saturate(n_dot_l);
        sunlit = mix(lit, shadow * smoothstep(0.0, terrain.look.snow_fill_falloff.x, n_dot_l),
            terrain.look.snow_fill_falloff.y);
        let wrap = terrain.look.snow.x;
        let wrapped = saturate((n_dot_l + wrap) / (1.0 + wrap)) - saturate(n_dot_l);
        out.color += vec4<f32>(base * sun * wrapped * mix(0.1, 1.0, shadow) / PI * snow, 0.0);
    }
    // Snow in the sun can keep its own cool white under a warm key.
    out.color = vec4<f32>(mix(out.color.rgb,
        dot(out.color.rgb, luma) * vec3<f32>(0.9, 1.0, 1.08),
        snow * sunlit * terrain.look.drift.z), out.color.a);
    // Snow out of direct light takes the shadow token's hue and saturation
    // at its own luminance (lifted a little); rock and ground keep theirs.
    let token = terrain.look.snow_shadow.rgb;
    let shaded = token * (dot(out.color.rgb, luma) / max(dot(token, luma), 1e-4))
        * terrain.look.snow_shadow.a;
    let cold = snow * terrain.look.snow.y * saturate((1.0 - sunlit) * (2.0 - occlusion));
    out.color = vec4<f32>(mix(out.color.rgb, shaded, cold), out.color.a);
    // Shadow-only cerulean fill on snow: open-sky light scaled by the sun,
    // so snow in shadow rises toward snow.shadow.open without touching lit
    // snow or any other layer.
    let shade = saturate(1.0 - sunlit);
    // Ice keeps its own blue under a coloured key: its sunlit diffuse is
    // re-lit with the sun's luminance instead of its hue
    // (TerrainParams.ice_neutral).
    let sun_grey = vec3<f32>(dot(sun, luma));
    out.color += vec4<f32>(base * (sun_grey - sun) * lit * ice * terrain.look.ice_neutral.x / PI, 0.0);
    // Ice in the sun is pale (ice.face.lit); only its shaded faces are
    // deep blue. Sunlit ice keeps its luminance and loses most of its
    // saturation.
    let ice_luma = dot(out.color.rgb, luma);
    out.color = vec4<f32>(mix(out.color.rgb, ice_luma * vec3<f32>(0.9, 1.0, 1.08),
        ice * lit * terrain.look.ice_flat.w), out.color.a);
    // Scaled by the key's brightness, not its colour: a yellow seat key
    // must not turn the cerulean fill green.
    out.color += vec4<f32>(terrain.look.snow_fill.rgb * dot(sun, luma) * terrain.look.snow_fill.a
        * snow * shade * base / PI, 0.0);
    // Ice faces out of the sun take the ice.face.shadow token's hue and
    // saturation at their own luminance, lifted, so they read deep blue.
    let ice_token = terrain.look.ice_shadow.rgb;
    let ice_shaded = ice_token * (dot(out.color.rgb, luma) / max(dot(ice_token, luma), 1e-4))
        * terrain.look.ice_shadow.a;
    // Only the darker shaded ice takes the tint; bright glancing faces stay
    // pale so the cliff does not turn into one saturated blue sheet.
    let ice_dark = 1.0 - smoothstep(0.12, 0.26, dot(out.color.rgb, luma));
    out.color = vec4<f32>(mix(out.color.rgb, ice_shaded, ice * shade * ice_dark), out.color.a);
    // Bright edges where the ice blocks of a cliff meet.
    // They catch the sky as well as the sun, so they show on shaded faces.
    let ice_edge = (1.0 - smoothstep(0.0, 0.07, facet.edge)) * steep * ice;
    out.color += vec4<f32>(vec3<f32>(0.55, 0.78, 1.0) * (lit + 0.2) * dot(sun, luma)
        * ice_edge * terrain.look.ice_facet.y / PI, 0.0);
    // Ground bounce: warm ground out of the key round a vent (the heated
    // bowls) takes the warm-dark rock.shadow variant at its own luminance,
    // so the bowl shadows read brown while snow, rock and the open ochre
    // field keep their cool shadows.
    let ground = b[GRAVEL] + b[4] + b[5] + b[6];
    let bounce_token = terrain.look.rock_shadow_warm.rgb;
    let bounced = bounce_token * (dot(out.color.rgb, luma) / max(dot(bounce_token, luma), 1e-4));
    out.color = vec4<f32>(mix(out.color.rgb, bounced,
        ground * terrain.look.rock_shadow_warm.a * saturate(1.0 - lit) * sqrt(saturate(in.color.r))),
        out.color.a);
    // Round a vent the rock shadow is the warm-dark variant, not slate.
    // The same on rock that stands in warm ground, as the canyon walls
    // do; rock in ice country keeps the slate.
    let rock_token = mix(terrain.look.rock_shadow.rgb, terrain.look.rock_shadow_warm.rgb,
        max(sqrt(saturate(in.color.r)), warm_ground * terrain.look.rock_shadow_warm.a * 0.5));
    let rock_shaded = rock_token * (dot(out.color.rgb, luma) / max(dot(rock_token, luma), 1e-4));
    let rock_cold = b[ROCK] * saturate(terrain.look.rock_shadow.a * mix(0.3, 1.0, warm_ground))
        * saturate(1.0 - lit);
    out.color = vec4<f32>(mix(out.color.rgb, rock_shaded, rock_cold), out.color.a);
    // A small sky bounce keeps away-facing rock readable in deep shade.
    out.color += vec4<f32>(rock_token * dot(sun, luma) * 0.02
        * b[ROCK] * saturate(1.0 - lit) / PI, 0.0);
    let warm_token = terrain.look.rock_lit.rgb;
    let rock_warmed = warm_token * (dot(out.color.rgb, luma) / max(dot(warm_token, luma), 1e-4));
    // The warm lit-rock tint only on solid rock: thin rock in a snow or
    // ground fringe stays the colour of its neighbours instead of a tan wash.
    let solid_rock = smoothstep(0.35, 0.75, b[ROCK]);
    let rock_sun = solid_rock * terrain.look.rock_lit.a * smoothstep(0.0, 0.35, lit)
        * mix(0.6, 1.0, warm_ground);
    out.color = vec4<f32>(mix(out.color.rgb, rock_warmed, rock_sun), out.color.a);
    // Rock in the sun sits a step below the ochre floor beside it, so the
    // two do not merge into one tan field; its shaded faces are left alone.
    out.color = vec4<f32>(out.color.rgb
        * (1.0 - b[ROCK] * terrain.look.ground_var.w * smoothstep(0.0, 0.25, lit)), out.color.a);

    let cells = wp.xz * terrain.look.sparkle.x;
    let cell = floor(cells);
    let pick = hash22(cell);
    let spot = 0.2 + 0.6 * hash22(cell + 17.0);
    let radius = max(terrain.look.sparkle.w, fw * terrain.look.sparkle.x * 0.75);
    // The first-person camera (a perspective projection, so the projection
    // matrix's last element is 0, where an orthographic one has 1) sees
    // snow at grazing angles the orthographic cameras never do. There a
    // pixel spans many sparkle cells, which would alias into shimmer as the
    // eye moves, so the glints fade out where cells shrink under a pixel,
    // and the rim, which would light every far slope and silhouette into a
    // bloom halo, is kept to a trace. Both are unchanged in orthographic.
    let cell_px = fw * terrain.look.sparkle.x;
    let resolved = mix(1.0, 1.0 - smoothstep(0.35, 0.8, cell_px), persp);
    let glint = (1.0 - smoothstep(0.0, radius, length(fract(cells) - spot)))
        * pow(terrain.look.sparkle.w / radius, 2.0)
        * step(pick.x, terrain.look.sparkle.y)
        * resolved;
    out.color += vec4<f32>(sun * glint * terrain.look.sparkle.z * lit * snow / PI, 0.0);
    let rim = pow(1.0 - saturate(dot(N, pbr_input.V)), terrain.look.snow.w) * terrain.look.snow.z
        * mix(1.0, 0.15, persp);
    out.color += vec4<f32>(sun * terrain.look.snow_shadow.rgb * rim * snow / PI, 0.0);

    out.color = main_pass_post_lighting_processing(pbr_input, out.color);
    return out;
}
