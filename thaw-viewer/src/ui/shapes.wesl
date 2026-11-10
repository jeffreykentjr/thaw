// HUD shapes bevy_ui cannot draw: the reserve gauges' 270 degree arcs, the
// turn clock's ring, and the hexagon command keys. One signed-distance
// shader, picked by `params.x`. Runs on WebGL2.

import bevy_ui_render::ui_vertex_output::UiVertexOutput;

struct Shape {
    // The value arc, or a selected hexagon's rim and glow.
    color: vec4<f32>,
    // The empty track, or an idle hexagon's rim.
    track: vec4<f32>,
    // The hexagon's inside.
    fill: vec4<f32>,
    // x: kind (0 gauge arc, 1 ring, 2 hexagon), y: value 0-1,
    // z: stroke in px, w: glow in px.
    params: vec4<f32>,
    // x: hexagon rim in px, y: tick marks on (ring), z: hexagon selected.
    extra: vec4<f32>,
};

@group(1) @binding(0) var<uniform> shape: Shape;

const PI: f32 = 3.14159265;

fn over(dst: vec4<f32>, src: vec4<f32>) -> vec4<f32> {
    let a = src.a + dst.a * (1.0 - src.a);
    if a <= 0.0 {
        return vec4<f32>(0.0);
    }
    let rgb = (src.rgb * src.a + dst.rgb * dst.a * (1.0 - src.a)) / a;
    return vec4<f32>(rgb, a);
}

fn coverage(d: f32) -> f32 {
    return clamp(0.5 - d, 0.0, 1.0);
}

// Distance to an arc of radius r from angle a0 to a1 (radians clockwise
// from the top), with round caps of half-width w.
fn arc_distance(p: vec2<f32>, r: f32, a0: f32, a1: f32, w: f32) -> f32 {
    // The angle from 12 o'clock, clockwise, taken from a0 onward so an arc
    // may run past half a turn (atan2 alone stops at pi).
    var a = atan2(p.x, -p.y);
    if a < a0 {
        a = a + 2.0 * PI;
    }
    if a >= a0 && a <= a1 {
        return abs(length(p) - r) - w;
    }
    let e0 = r * vec2<f32>(sin(a0), -cos(a0));
    let e1 = r * vec2<f32>(sin(a1), -cos(a1));
    return min(length(p - e0), length(p - e1)) - w;
}

// Flat-top hexagon with inradius r (after the caller's scaling).
fn hex_distance(q: vec2<f32>, r: f32) -> f32 {
    let k = vec3<f32>(-0.866025404, 0.5, 0.577350269);
    var p = abs(q);
    p = p - 2.0 * min(dot(k.xy, p), 0.0) * k.xy;
    p = p - vec2<f32>(clamp(p.x, -k.z * r, k.z * r), r);
    return length(p) * sign(p.y);
}

@fragment
fn fragment(in: UiVertexOutput) -> @location(0) vec4<f32> {
    let size = in.size;
    let p = (in.uv - vec2<f32>(0.5)) * size;
    let kind = shape.params.x;
    let value = clamp(shape.params.y, 0.0, 1.0);
    let stroke = shape.params.z;
    let glow = shape.params.w;
    var out = vec4<f32>(0.0);

    if kind < 1.5 {
        let full = kind < 0.5;
        let r = min(size.x, size.y) * 0.5 - stroke * 0.5 - glow;
        let sweep = select(2.0 * PI, 1.5 * PI, full);
        let a0 = select(0.0, -0.75 * PI, full);
        let w = stroke * 0.5;
        // The track.
        let dt = select(abs(length(p) - r) - w, arc_distance(p, r, a0, a0 + sweep, w), full);
        out = over(out, vec4<f32>(shape.track.rgb, shape.track.a * coverage(dt)));
        if value > 0.001 {
            let dv = arc_distance(p, r, a0, a0 + sweep * value, w);
            if glow > 0.0 {
                let g = exp(-max(dv, 0.0) / (glow * 0.5)) * 0.45;
                out = over(out, vec4<f32>(shape.color.rgb, shape.color.a * g * step(0.0, dv)));
            }
            out = over(out, vec4<f32>(shape.color.rgb, shape.color.a * coverage(dv)));
        }
        if shape.extra.y > 0.5 {
            // Four tick marks just outside the ring.
            let a = atan2(p.x, -p.y);
            let quarter = PI * 0.5;
            let nearest = round(a / quarter) * quarter;
            let dir = vec2<f32>(sin(nearest), -cos(nearest));
            let along = dot(p, dir);
            let across = abs(dot(p, vec2<f32>(-dir.y, dir.x)));
            let inside = step(r + w + 2.0, along) * step(along, r + w + 7.0);
            let d = across - 0.75;
            out = over(out, vec4<f32>(0.84, 0.93, 1.0, 0.5 * inside * coverage(d)));
        }
        return out;
    }

    // Hexagon: squeeze x so a regular flat-top hexagon fills the box.
    let margin = glow;
    let h = size.y * 0.5 - margin;
    let q = vec2<f32>(p.x * (size.y - 2.0 * margin) / (size.x - 2.0 * margin) * 1.1547, p.y);
    let d = hex_distance(q, h);
    let rim = shape.extra.x;
    let selected = shape.extra.z > 0.5;
    if selected && glow > 0.0 {
        let g = exp(-max(d, 0.0) / (glow * 0.5)) * 0.55 * step(0.0, d);
        out = over(out, vec4<f32>(shape.color.rgb, shape.color.a * g));
    }
    // The rim fades from the top down, as a lit glass edge.
    let t = clamp(p.y / size.y + 0.5, 0.0, 1.0);
    let edge = select(shape.track, shape.color, selected);
    let rim_alpha = edge.a * mix(1.0, 0.3, t);
    // The fill first, then the rim as a ring only: a rim drawn under the
    // whole fill would show through it and lift the key to grey.
    out = over(out, vec4<f32>(shape.fill.rgb, shape.fill.a * coverage(d + rim)));
    let ring = clamp(coverage(d) - coverage(d + rim), 0.0, 1.0);
    out = over(out, vec4<f32>(edge.rgb, rim_alpha * ring));
    return out;
}
