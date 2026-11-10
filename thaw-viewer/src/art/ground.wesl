// The art theme's ground (art_design.md sections 1.2 to 1.4 and 1.10).
//
// One quad under the map. Every fragment computes the thaw level at its
// world position from the sim's own formula:
//   level(p) = min(1, init(p) + g(p) * S),  g(p) = sum_c I_c / (1 + 0.01 d_c)
// with S the thaw scalar solved on the CPU from the frame's zone levels
// (ground.rs), init(p) the zones' start levels interpolated between zone
// centers (exact at each center), and g(p) computed from the thaw centers.
// Without thaw centers the zone levels are interpolated instead.
//
// Colors are mixed in sRGB units (0 to 255), as the token table is written,
// and converted to linear at the end.

import bevy_sprite_render::mesh2d::vertex_output::VertexOutput;

const MAX_CENTERS: u32 = 8u;
const MAX_ZONES: u32 = 128u;
const MAX_ROUTES: u32 = 256u;

struct Ground {
    // origin.x, origin.y, size.x, size.y of the quad in world units
    frame: vec4<f32>,
    // S, 1 when the field comes from thaw centers, center count, zone count
    thaw: vec4<f32>,
    // analysis dim, fog on, fog floor, playhead tick
    look: vec4<f32>,
    // station x, y, light scale (0 without a station, 0.75 with the power
    // down, else 1), route count
    station: vec4<f32>,
    // edge margin, flood radius without regions, weather tick (0 while
    // playing fast), the art's growth with the zoom
    extra: vec4<f32>,
    // x, y, intensity, 0
    centers: array<vec4<f32>, 8>,
    // x, y, start level, level now
    zones: array<vec4<f32>, 128>,
    // terrain (0 dry, 1 flooded, 2 overgrown), biosphere activity, fog
    // factor, fog memory (0 known, 1 remembered, 2 never seen)
    zone_state: array<vec4<f32>, 128>,
    // a.x, a.y, b.x, b.y
    routes: array<vec4<f32>, 256>,
    // 1 when flooded, four routes per vec4
    route_state: array<vec4<f32>, 64>,
    // biome (-1 none, 0 ice sheet, 1 vent field, 2 crystal field, 3 moss
    // hollow, 4 camp), region radius, depletion, plague wither
    zone_look: array<vec4<f32>, 128>,
}

@group(constants::MATERIAL_BIND_GROUP) @binding(0) var<uniform> ground: Ground;
@group(constants::MATERIAL_BIND_GROUP) @binding(1) var noise_texture: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(2) var noise_sampler: sampler;

// Tokens (tokens.rs), sRGB 0 to 255.
const NIGHT = vec3<f32>(7.0, 11.0, 19.0);
const SNOW_SHADOW = vec3<f32>(38.0, 50.0, 64.0);
const SNOW = vec3<f32>(58.0, 74.0, 92.0);
const SNOW_LIGHT = vec3<f32>(70.0, 86.0, 104.0);
const SLUSH_DARK = vec3<f32>(34.0, 44.0, 48.0);
const SLUSH = vec3<f32>(48.0, 60.0, 62.0);
const SOIL = vec3<f32>(36.0, 28.0, 22.0);
const MOSS = vec3<f32>(38.0, 50.0, 30.0);
const WATER_DEEP = vec3<f32>(18.0, 48.0, 84.0);
const WATER = vec3<f32>(30.0, 78.0, 128.0);
const OVERGROWN = vec3<f32>(52.0, 34.0, 78.0);
const BIO_TEAL = vec3<f32>(61.0, 224.0, 200.0);
const BIO_VIOLET = vec3<f32>(160.0, 112.0, 255.0);
const MELT_RIM = vec3<f32>(170.0, 232.0, 255.0);
const AMBER = vec3<f32>(255.0, 180.0, 92.0);
// Regions (regions.rs). Every biome stays at or under the ground cap
// except thin crack and facet glints, which are few pixels and never under
// text.
const ICE_DARK = vec3<f32>(34.0, 54.0, 76.0);
const ICE = vec3<f32>(56.0, 82.0, 108.0);
const BASALT_DARK = vec3<f32>(26.0, 26.0, 32.0);
const BASALT = vec3<f32>(54.0, 52.0, 60.0);
const CRYSTAL_DARK = vec3<f32>(30.0, 44.0, 62.0);
const CRYSTAL = vec3<f32>(56.0, 78.0, 102.0);
const MOSS_DEEP = vec3<f32>(24.0, 50.0, 36.0);
const MOSS_LIGHT = vec3<f32>(38.0, 70.0, 50.0);
const ASH_DARK = vec3<f32>(40.0, 34.0, 44.0);
const ASH = vec3<f32>(70.0, 62.0, 76.0);
const ASH_LINE = vec3<f32>(18.0, 12.0, 22.0);
// Trails: packed snow (darker than the snow round it) and thawed dirt.
const TRAIL_SNOW = vec3<f32>(30.0, 40.0, 52.0);
const TRAIL_DIRT = vec3<f32>(62.0, 52.0, 42.0);

fn srgb_to_linear(c: vec3<f32>) -> vec3<f32> {
    let lo = c / 12.92;
    let hi = pow((c + vec3<f32>(0.055)) / 1.055, vec3<f32>(2.4));
    return select(hi, lo, c <= vec3<f32>(0.04045));
}

fn thaw_gain(p: vec2<f32>) -> f32 {
    var g = 0.0;
    let n = u32(ground.thaw.z);
    for (var i = 0u; i < MAX_CENTERS; i++) {
        if i >= n {
            break;
        }
        let c = ground.centers[i];
        let d = max(distance(p, c.xy), 1.0);
        g += c.z / (1.0 + d * 0.01);
    }
    return g;
}

// Inverse-distance weight, exact at a zone center.
fn idw(d2: f32) -> f32 {
    return 1.0 / (d2 * d2 + 1e-6);
}

fn thaw_level(p: vec2<f32>) -> f32 {
    let n = u32(ground.thaw.w);
    var num = 0.0;
    var den = 0.0;
    let from_centers = ground.thaw.y > 0.5;
    for (var i = 0u; i < MAX_ZONES; i++) {
        if i >= n {
            break;
        }
        let z = ground.zones[i];
        let d2 = dot(p - z.xy, p - z.xy);
        if from_centers {
            let w = idw(d2);
            num += w * z.z;
            den += w;
        } else {
            let w = 1.0 / (d2 + 400.0);
            num += w * z.w;
            den += w;
        }
    }
    let interp = select(0.0, num / den, den > 0.0);
    if from_centers {
        return min(1.0, interp + thaw_gain(p) * ground.thaw.x);
    }
    return interp;
}

// Boulders: world units per cell of the rock grid, and their colors.
const ROCK_CELL: f32 = 16.0;
const ROCK = vec3<f32>(62.0, 66.0, 76.0);
const ROCK_DARK = vec3<f32>(24.0, 26.0, 32.0);
// A rock's snow cap: brighter than the ground cap allows, but a few pixels
// each, never under text (map text sits on plates).
const ROCK_CAP = vec3<f32>(128.0, 144.0, 162.0);

// Four stable pseudo-random numbers in [0, 1) per rock cell (integer
// hashing, so every GPU agrees).
fn rock_hash(cell: vec2<f32>) -> vec4<f32> {
    var h = (u32(i32(cell.x) + 4096) * 374761393u) ^ (u32(i32(cell.y) + 4096) * 668265263u);
    var out = vec4<f32>(0.0);
    for (var k = 0u; k < 4u; k++) {
        h = (h ^ (h >> 13u)) * 1274126177u;
        h = h ^ (h >> 16u);
        out[k] = f32(h & 65535u) / 65536.0;
        h = h + 2654435769u;
    }
    return out;
}

// Value noise from an integer hash, for marks that move (drift) or need
// more range than the baked texture.
fn h21(q: vec2<f32>) -> f32 {
    let i = vec2<i32>(floor(q));
    var h = (u32(i.x + 65536) * 374761393u) ^ (u32(i.y + 65536) * 668265263u);
    h = (h ^ (h >> 13u)) * 1274126177u;
    h = h ^ (h >> 16u);
    return f32(h & 65535u) / 65535.0;
}

fn vnoise(q: vec2<f32>) -> f32 {
    let i = floor(q);
    let f = fract(q);
    let s = f * f * (vec2<f32>(3.0) - 2.0 * f);
    let a = h21(i);
    let b = h21(i + vec2<f32>(1.0, 0.0));
    let c = h21(i + vec2<f32>(0.0, 1.0));
    let d = h21(i + vec2<f32>(1.0, 1.0));
    return mix(mix(a, b, s.x), mix(c, d, s.x), s.y);
}

// Thin parallel lines `period` pixels apart along `dir`, 1 on a line: the
// hatching that marks plague ash and fog memory without color.
fn hatch(p: vec2<f32>, px: f32, dir: vec2<f32>, period: f32) -> f32 {
    let s = dot(p, dir) / px / period;
    return 1.0 - smoothstep(0.08, 0.2, abs(fract(s) - 0.5));
}

// Cellular noise: distances to the nearest and second nearest jittered
// point, and the nearest point's cell (for a per-facet shade).
fn cells(q: vec2<f32>) -> vec4<f32> {
    let i = floor(q);
    var d1 = 9.0;
    var d2 = 9.0;
    var id = vec2<f32>(0.0);
    for (var y = -1; y <= 1; y++) {
        for (var x = -1; x <= 1; x++) {
            let c = i + vec2<f32>(f32(x), f32(y));
            let pt = c + vec2<f32>(h21(c), h21(c + vec2<f32>(31.0, 17.0)));
            let d = distance(q, pt);
            if d < d1 {
                d2 = d1;
                d1 = d;
                id = c;
            } else if d < d2 {
                d2 = d;
            }
        }
    }
    return vec4<f32>(d1, d2, id);
}

// A thin line where `v` crosses a whole number, `w` pixels wide.
fn isoline(v: f32, w: f32) -> f32 {
    let d = abs(fract(v + 0.5) - 0.5);
    return 1.0 - smoothstep(0.0, max(fwidth(v), 1e-5) * w, d);
}

// The ground of a region's biome at `p`.
fn biome_ground(
    biome: f32,
    p: vec2<f32>,
    melt: f32,
    dep: f32,
    n1: f32,
    n2: f32,
    n3: f32,
    base: vec3<f32>,
) -> vec3<f32> {
    if biome < 0.5 {
        // Ice sheet: a plate with hairline cracks while frozen; the cracks
        // open into dark meltwater channels as it thaws, until floes float
        // on open water.
        var c = mix(ICE_DARK, ICE, smoothstep(0.2, 0.8, n1));
        let v = n1 * 7.0 + n3 * 3.0;
        let d = abs(fract(v + 0.5) - 0.5);
        let crack = isoline(v, 1.4);
        c = mix(c, MELT_RIM, crack * 0.3 * (1.0 - melt));
        let channel = 1.0 - smoothstep(0.02 + 0.3 * melt, 0.05 + 0.32 * melt, d);
        c = mix(c, mix(WATER_DEEP, WATER, n2 * 0.5), channel * smoothstep(0.02, 0.2, melt));
        return c;
    }
    if biome < 1.5 {
        // Vent field: basalt with dark fissures, snow in its hollows while
        // frozen; depletion leaves cold craters.
        var c = mix(BASALT_DARK, BASALT, smoothstep(0.25, 0.75, n1));
        c = mix(c, BASALT_DARK * 0.7, isoline(n3 * 5.0, 1.6) * 0.8);
        c = mix(c, SNOW_SHADOW, (1.0 - smoothstep(0.35, 0.5, n1)) * (1.0 - melt) * 0.8);
        let cell = floor(p / 7.0);
        let h = h21(cell * 1.7 + 3.0);
        let q = fract(p / 7.0) - vec2<f32>(0.5);
        let crater = (1.0 - smoothstep(0.18, 0.3, length(q))) * step(h, dep * 0.7);
        c = mix(c, BASALT_DARK * 0.5, crater);
        return c;
    }
    if biome < 2.5 {
        // Crystal field: glassy ground cut into irregular facets with
        // sparse glints; the thaw wets its hollows, and depletion leaves
        // dark pits where facets were.
        let v = cells(p / 6.0);
        let f = h21(v.zw);
        var c = mix(CRYSTAL_DARK, CRYSTAL, 0.25 + 0.75 * f);
        let edge = v.y - v.x;
        c = mix(c, CRYSTAL_DARK * 0.75, (1.0 - smoothstep(0.0, 0.12, edge)) * 0.7);
        c = mix(c, MELT_RIM, (1.0 - smoothstep(0.0, 0.05, edge)) * step(0.8, f) * 0.35 * (1.0 - dep));
        c = mix(c, WATER_DEEP, melt * (1.0 - smoothstep(0.3, 0.5, n1)) * 0.5);
        let pit = (1.0 - smoothstep(0.15, 0.3, v.x)) * step(h21(v.zw + vec2<f32>(9.0)), dep * 0.85);
        c = mix(c, CRYSTAL_DARK * 0.3, pit);
        return c;
    }
    if biome < 3.5 {
        // Moss hollow: snow hummocks while frozen; moss spreads through
        // them as the thaw rises; depletion leaves bare soil.
        let hummock = smoothstep(0.3, 0.8, n2);
        var c = mix(SNOW_SHADOW, SNOW, hummock);
        let moss = mix(MOSS_DEEP, MOSS_LIGHT, smoothstep(0.4, 0.8, n1));
        let cover = smoothstep(1.0 - 1.15 * melt - 0.05, 1.0 - 1.15 * melt + 0.05, n3);
        c = mix(c, moss, max(cover, 0.18));
        c = mix(c, SOIL, smoothstep(dep * 0.9 - 0.05, dep * 0.9 + 0.05, 1.0 - n1) * step(0.02, dep));
        return c;
    }
    // Camp: ground trodden round the station.
    let trod = mix(TRAIL_SNOW, TRAIL_DIRT, smoothstep(0.35, 0.7, melt));
    return mix(base, trod, 0.6 + 0.25 * n1);
}

fn route_flooded(i: u32) -> bool {
    let v = ground.route_state[i / 4u];
    let k = i % 4u;
    var f = v.x;
    if k == 1u {
        f = v.y;
    } else if k == 2u {
        f = v.z;
    } else if k == 3u {
        f = v.w;
    }
    return f > 0.5;
}

@fragment
fn fragment(in: VertexOutput) -> @location(0) vec4<f32> {
    let p = in.world_position.xy;
    let origin = ground.frame.xy;
    let size = ground.frame.zw;
    let uv = vec2<f32>((p.x - origin.x) / size.x, 1.0 - (p.y - origin.y) / size.y);
    let nz = textureSample(noise_texture, noise_sampler, uv);
    let n1 = nz.r;
    let n2 = nz.g;
    let n3 = nz.b;

    // The level and its screen-space gradient, before any branch.
    let level = thaw_level(p);
    let grad = max(length(vec2<f32>(dpdx(level), dpdy(level))), 1e-7);
    // World units per screen pixel, for marks sized on screen.
    let wpp = max(length(dpdx(p)), 1e-4);

    // Frozen ground: hollows, wind ridges, sparse glints.
    let base = mix(SNOW_SHADOW, SNOW, smoothstep(0.25, 0.7, n1));
    var frozen = mix(base, SNOW_LIGHT, smoothstep(0.62, 0.78, n1) * 0.5);
    if n2 > 0.985 {
        frozen = mix(frozen, MELT_RIM, 0.22);
    }
    let slush = mix(SLUSH_DARK, SLUSH, n1);
    let soil = mix(SOIL, MOSS, smoothstep(0.5, 0.72, n3) * 0.8);
    var c: vec3<f32>;
    if level < 0.3 {
        c = mix(frozen, slush, smoothstep(0.18, 0.3, level));
    } else {
        c = mix(slush, soil, smoothstep(0.45, 0.7, level));
    }

    // Nearest zone: floods and overgrowth are painted as discs.
    let nzones = u32(ground.thaw.w);
    var k = 0u;
    var dk = 1e9;
    for (var i = 0u; i < MAX_ZONES; i++) {
        if i >= nzones {
            break;
        }
        let d = distance(p, ground.zones[i].xy);
        if d < dk {
            dk = d;
            k = i;
        }
    }
    let st = ground.zone_state[k];
    let zl = ground.zone_look[k];
    let gr = max(ground.extra.w, 1.0);
    let has_region = zl.x > -0.5 && st.w < 1.5;
    let rr = max(zl.y, 1.0);
    // Floods and overgrowth take the region's size where there is one.
    let zr = select(ground.extra.y, rr * 0.82, zl.x > -0.5);
    let inside = 1.0 - smoothstep(zr * 0.7, zr * 1.25, dk);
    let tick = ground.look.w;

    // The zone's region: its biome's ground inside a noisy disc, with the
    // state of the place on it (thaw, depletion, plague, fog memory).
    let shape = dk / rr + (n3 - 0.5) * 0.55 + (n1 - 0.5) * 0.2;
    if has_region && shape < 1.0 {
        let region = 1.0 - smoothstep(0.8, 1.0, shape);
        let melt = smoothstep(0.22, 0.75, level);
        var rc = biome_ground(zl.x, p, melt, zl.z, n1, n2, n3, c);
        let wither = zl.w;
        if wither > 0.0 {
            // Plague: grey-violet ash, hatched.
            rc = mix(rc, mix(ASH_DARK, ASH, n1), wither * 0.8);
            let lines = hatch(p, wpp * gr, vec2<f32>(0.7071, 0.7071), 6.0);
            rc = mix(rc, ASH_LINE, lines * wither * 0.7);
        }
        if st.w > 0.5 {
            // Remembered, not seen: greyed and cross-hatched.
            let g = dot(rc, vec3<f32>(0.3, 0.59, 0.11));
            rc = mix(rc, vec3<f32>(g), 0.6);
            let lines = hatch(p, wpp * gr, vec2<f32>(0.7071, -0.7071), 7.0);
            rc = mix(rc, rc * 0.5, lines * 0.7);
        }
        // A darker lip at the edge, heavier on the lower side, so the
        // region reads as a place set into the snow.
        let lip = smoothstep(0.72, 0.9, shape) * (1.0 - smoothstep(0.9, 1.0, shape));
        let lower = 0.6 + 0.4 * clamp((ground.zones[k].y - p.y) / rr, 0.0, 1.0);
        rc = rc * (1.0 - 0.3 * lip * lower);
        c = mix(c, rc, region);
    }
    if st.x > 0.5 && st.x < 1.5 {
        // Flooded: water, with concentric ripple lines so a flood reads
        // without its hue (review R6).
        // A ragged shore, so the lake reads as water rather than a
        // target: the distance is bent by the noise.
        let shore = dk + (n1 - 0.5) * 12.0 + (n3 - 0.5) * 10.0;
        let wet = 1.0 - smoothstep(zr * 0.75, zr * 1.1, shore);
        var water = mix(WATER_DEEP, WATER, smoothstep(0.35, 0.75, n1));
        let ripple = 0.5 + 0.5 * sin(shore * 0.9 - tick * 0.01);
        water = mix(water, MELT_RIM, smoothstep(0.86, 1.0, ripple) * 0.28);
        c = mix(c, water, wet);
        let foam = exp(-pow((shore - zr * 0.92) / 1.2, 2.0));
        c = mix(c, MELT_RIM, foam * 0.3);
    } else if st.x > 1.5 {
        c = mix(c, OVERGROWN, inside * 0.85);
    }

    // Routes. A flooded one is a water band flanked by two wavy bright
    // lines. Any other is a trail, sized in screen pixels: a trodden band
    // with ragged edges (dark packed snow on frozen ground, pale dirt on
    // thawed), a berm of pushed-aside snow along each edge, and a line of
    // alternating footprints down the middle.
    let nroutes = u32(ground.station.w);
    let wet = smoothstep(0.35, 0.7, level);
    var near_route = 1e9;
    let trodden = mix(TRAIL_SNOW, TRAIL_DIRT, wet);
    let berm_color = mix(SNOW_LIGHT, SLUSH, wet);
    for (var i = 0u; i < MAX_ROUTES; i++) {
        if i >= nroutes {
            break;
        }
        let r = ground.routes[i];
        let ab = r.zw - r.xy;
        let len2 = max(dot(ab, ab), 1e-6);
        let len = sqrt(len2);
        let t = clamp(dot(p - r.xy, ab) / len2, 0.0, 1.0);
        let along = t * len;
        let dist = distance(p, r.xy + ab * t);
        near_route = min(near_route, dist);
        if route_flooded(i) {
            let band = 1.0 - smoothstep(3.5, 5.5, dist);
            c = mix(c, WATER, band * 0.8);
            let offset = 4.2 + 0.7 * sin(along * 0.35);
            let lines = exp(-pow((dist - offset) / 0.55, 2.0));
            c = mix(c, MELT_RIM, lines * 0.45);
            continue;
        }
        let dpx = dist / (wpp * gr);
        if dpx > 9.0 {
            continue;
        }
        let side = (ab.x * (p.y - r.y) - ab.y * (p.x - r.x)) / len / (wpp * gr);
        let wob = (n1 - 0.5) * 1.8;
        let band = 1.0 - smoothstep(2.6 + wob, 4.2 + wob, dpx);
        c = mix(c, trodden, band * 0.7);
        let berm = exp(-pow((dpx - (4.8 + wob)) / 1.0, 2.0));
        c = mix(c, berm_color, berm * 0.4);
        // Footprints, left and right in turn, spaced a little unevenly.
        let cell = along / (wpp * gr) / 6.0 + (n3 - 0.5) * 0.6;
        let fx = fract(cell) - 0.5;
        let foot = select(-1.3, 1.3, fract(floor(cell) * 0.5) > 0.25);
        let print = (1.0 - smoothstep(0.12, 0.24, abs(fx)))
            * (1.0 - smoothstep(0.5, 0.95, abs(side - foot)));
        c = c * (1.0 - 0.22 * print * band);
    }

    // Scattered boulders, off the trails, the zones and the water: one
    // chance per cell of the rock grid, a dark stone with a pale top and a
    // shadow to its lower right. Pure dressing; they mean nothing.
    let cell = floor(p / ROCK_CELL);
    let h = rock_hash(cell);
    let clear = near_route > 9.0 && dk > 34.0 && !(st.x > 0.5 && st.x < 1.5 && dk < zr * 1.4)
        && !(has_region && shape < 1.1);
    if h.x < 0.1 && clear {
        let center = (cell + vec2<f32>(0.2, 0.2) + h.yz * 0.6) * ROCK_CELL;
        let size = 1.4 + h.w * 1.8;
        let q = (p - center) / vec2<f32>(size, size * 0.72);
        let body = 1.0 - smoothstep(0.85, 1.0, length(q));
        let shadow = 1.0 - smoothstep(0.8, 1.0, length(q - vec2<f32>(0.35, -0.45)));
        c = mix(c, c * 0.62, shadow * (1.0 - body) * 0.8);
        let stone = mix(ROCK_DARK, ROCK, smoothstep(-0.6, 0.6, q.y - q.x * 0.4));
        let cap = smoothstep(0.1, 0.6, q.y) * (1.0 - wet);
        c = mix(c, mix(stone, ROCK_CAP, cap * 0.9), body);
    }

    // Biosphere: clumped bioluminescent specks, denser as activity grows.
    let local_bio = select(0.0, (level - 0.7) / 0.3, level >= 0.7);
    let b = max(local_bio, st.y * inside);
    if b > 0.0 {
        let clump = smoothstep(0.42, 0.72, n3);
        let speck = smoothstep(1.0 - 0.3 * b * clump, 1.0, n2);
        let hue = select(BIO_VIOLET, BIO_TEAL, n1 > 0.52);
        c += hue * speck * 0.75;
        c += BIO_TEAL * 0.035 * b * clump;
    }

    // Drifting snow: streaks that blow across frozen ground on the
    // playhead, dense where the ground is frozen and gone once it thaws, so
    // the thaw shows as the wind dropping as well as a color.
    let frozen_amt = 1.0 - smoothstep(0.12, 0.45, level);
    if frozen_amt > 0.0 {
        let wt = ground.extra.z;
        let w1 = p - vec2<f32>(wt * 0.3, wt * 0.05);
        let s1 = vnoise(vec2<f32>(w1.x * 0.06, w1.y * 0.5));
        let w2 = p - vec2<f32>(wt * 0.45, wt * 0.08);
        let s2 = vnoise(vec2<f32>(w2.x * 0.1 + 17.0, w2.y * 0.8));
        let streak = smoothstep(0.8, 0.97, s1) + 0.6 * smoothstep(0.86, 0.98, s2);
        c = mix(c, SNOW_LIGHT, clamp(streak, 0.0, 1.0) * frozen_amt * 0.5);
    }

    // The thaw front: a meltwater rim on the 0.3 contour and a fainter one
    // on 0.7, a constant width on screen (distance from the gradient).
    if ground.thaw.x > 0.0 || ground.thaw.y < 0.5 {
        let d1 = abs(level - 0.3) / grad;
        let d2 = abs(level - 0.7) / grad;
        let rim = exp(-pow(d1 / 1.3, 2.0));
        let halo = exp(-pow(d1 / 6.0, 2.0));
        let rim2 = exp(-pow(d2 / 1.0, 2.0));
        c = mix(c, MELT_RIM, clamp(rim * 0.55 + halo * 0.08 + rim2 * 0.22, 0.0, 1.0));
    }

    // The station's warm light.
    if ground.station.z > 0.5 {
        let d = distance(p, ground.station.xy);
        // station.z is 1, or 0.75 while the power is down (the sim's
        // perception factor): the pool shrinks with it.
        let warm = pow(clamp(1.0 - d / (70.0 * ground.station.z), 0.0, 1.0), 1.6);
        c += AMBER * 0.16 * warm;
    }

    // Fog: the floor everywhere, lifted smoothly near the zones the view
    // knows, so no hard region edges appear.
    var fog = 1.0;
    if ground.look.y > 0.5 {
        let floor = ground.look.z;
        var lift = 0.0;
        for (var i = 0u; i < MAX_ZONES; i++) {
            if i >= nzones {
                break;
            }
            let m = ground.zone_state[i].z;
            let d = distance(p, ground.zones[i].xy);
            lift = max(lift, (m - floor) * (1.0 - smoothstep(22.0, 70.0, d)));
        }
        fog = floor + lift;
    }
    c = c * fog * ground.look.x;

    // Fade into the night at the map edge.
    let margin = ground.extra.x;
    let dx = min(p.x - origin.x, origin.x + size.x - p.x);
    let dy = min(p.y - origin.y, origin.y + size.y - p.y);
    let edge = clamp(min(dx, dy) / (margin * 0.8), 0.0, 1.0);
    c = mix(NIGHT, c, smoothstep(0.0, 1.0, edge));

    let srgb = clamp(c / 255.0, vec3<f32>(0.0), vec3<f32>(1.0));
    return vec4<f32>(srgb_to_linear(srgb), 1.0);
}
