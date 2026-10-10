//! Public ground wear within the occupied station precinct.
//!
//! The color follows the existing terrain surface, including its thaw state.
//! A focused seat receives only known regions from the replay projection, so
//! the caller must pass a Camp region from that restricted slice.

use bevy::prelude::*;

fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

fn rounded_box(p: Vec2, center: Vec2, half: Vec2, radius: f32) -> f32 {
    let q = (p - center).abs() - half + Vec2::splat(radius);
    q.max(Vec2::ZERO).length() + q.x.max(q.y).min(0.0) - radius
}

fn site_distance(q: Vec2) -> f32 {
    // Footprints of the station GLB's modules in viewer (x, z) about the
    // camp center (tools/viewer/build_station_kit.py): the hab, the two
    // Quonset huts, the thermal plant and the tank pair.
    [
        q.length() - 21.0,
        rounded_box(q, Vec2::new(-49.0, -37.0), Vec2::new(19.0, 13.5), 5.0),
        rounded_box(q, Vec2::new(60.0, -50.0), Vec2::new(19.0, 14.0), 5.0),
        rounded_box(q, Vec2::new(25.0, 41.0), Vec2::new(14.0, 12.0), 5.0),
        rounded_box(q, Vec2::new(45.0, -16.5), Vec2::new(12.0, 11.0), 5.0),
    ]
    .into_iter()
    .fold(f32::MAX, f32::min)
}

/// Windblown gravel and old work stains around visible station structures.
/// Corridor treads are painted after this, so their entrances stay readable.
pub(crate) fn grade(
    p: Vec2,
    camp_center: Vec2,
    current: Vec3,
    footprints: Option<&[super::station_layout::Footprint]>,
) -> Vec3 {
    let q = p - camp_center;
    if footprints.is_none() && q.length_squared() > 68.0_f32.powi(2) {
        return current;
    }
    let irregularity = 1.3 * (q.x * 0.13).sin() * (q.y * 0.10).cos();
    let distance = footprints.map_or_else(
        || site_distance(q),
        |footprints| {
            footprints
                .iter()
                .map(|f| rounded_box(p, (f.lo + f.hi) * 0.5, (f.hi - f.lo) * 0.5, 0.0))
                .fold(f32::MAX, f32::min)
        },
    ) + irregularity;
    let strength = 1.0 - smooth(-5.0, 12.0, distance);
    if strength <= 0.0 {
        return current;
    }
    let grit =
        0.025 * (q.x * 0.19).sin() * (q.y * 0.14).cos() + 0.012 * (q.x * 0.51 + q.y * 0.41).sin();
    let stained_gravel = Vec3::new(0.39, 0.355, 0.30) + Vec3::splat(grit);
    current.lerp(stained_gravel, strength * 0.84)
}
