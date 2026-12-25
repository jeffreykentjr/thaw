//! Continuous, terrain-following routes for the isometric world.
//!
//! Route centers still come only from the map. The subtle edge variation
//! changes their appearance, not navigation, collision or visibility.

use bevy::asset::RenderAssetUsages;
use bevy::mesh::PrimitiveTopology;
use bevy::prelude::*;

use crate::replay::MapData;

use super::iso_corridor;

// At the follow camera, a 2.4 m section can span several pixels. The old
// straight-sided strips made broad curves look faceted, especially at the
// snow shoulder. Route geometry is static, so the extra sections cost only
// a small amount of upload memory.
const STEP: f32 = 1.0;

fn height_at(p: Vec2) -> f32 {
    let broad = (p.x * 0.018).sin() * (p.y * 0.025).cos() * 3.2;
    let ridges = ((p.x * 0.077).sin() * (p.y * 0.063).sin()).abs() * 2.4;
    broad + ridges - 1.8
}

fn normal_at(p: Vec2) -> [f32; 3] {
    let x = height_at(p + Vec2::X * 0.5) - height_at(p - Vec2::X * 0.5);
    let z = height_at(p + Vec2::Y * 0.5) - height_at(p - Vec2::Y * 0.5);
    Vec3::new(-x, 1.0, -z).normalize().to_array()
}

pub(crate) fn road_center(a: Vec2, b: Vec2, t: f32, salt: f32) -> Vec2 {
    let delta = b - a;
    let side = Vec2::new(-delta.y, delta.x).normalize_or_zero();
    // The ends meet zone landmarks exactly. Curvature remains within the
    // trail width, so recorded straight-line movement stays on the path.
    a.lerp(b, t)
        + side * (std::f32::consts::PI * t).sin() * (std::f32::consts::TAU * t + salt).sin() * 1.8
}

pub(super) fn road_side(a: Vec2, b: Vec2, t: f32, salt: f32) -> Vec2 {
    // Sweep each cross-section perpendicular to the actual curved centerline.
    // A fixed chord normal pinches the outer edge and widens the inner edge
    // through every bend, producing the conspicuous zig-zag in follow view.
    let before = road_center(a, b, (t - 0.002).max(0.0), salt);
    let after = road_center(a, b, (t + 0.002).min(1.0), salt);
    let tangent = (after - before).normalize_or_zero();
    Vec2::new(-tangent.y, tangent.x)
}

fn emit_quad(
    positions: &mut Vec<[f32; 3]>,
    normals: &mut Vec<[f32; 3]>,
    colors: &mut Vec<[f32; 4]>,
    corners: [(Vec3, [f32; 3], [f32; 4]); 4],
) {
    for index in [0, 2, 1, 0, 3, 2] {
        let (point, normal, color) = corners[index];
        positions.push(point.to_array());
        normals.push(normal);
        colors.push(color);
    }
}

fn finish_mesh(positions: Vec<[f32; 3]>, normals: Vec<[f32; 3]>, colors: Vec<[f32; 4]>) -> Mesh {
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
    mesh
}

fn hash(index: u32, salt: u32) -> f32 {
    let mut value = index.wrapping_mul(0x9e37_79b9) ^ salt;
    value ^= value >> 16;
    value = value.wrapping_mul(0x7feb_352d);
    value ^= value >> 15;
    (value & 0xffff) as f32 / 65535.0
}

/// Fine embedded grit adds close-view grain without forming bright dotted
/// route markers at map scale. Its stable positions have no simulation meaning.
pub fn trail_gravel(a: Vec2, b: Vec2, route_index: usize, map: &MapData) -> Mesh {
    let distance = a.distance(b);
    let count = (distance * 3.2).ceil() as u32;
    let direction = (b - a).normalize_or_zero();
    let salt = route_index as f32 * 2.19 + 0.73;
    let mut positions = Vec::with_capacity(count as usize * 6);
    let mut normals = Vec::with_capacity(count as usize * 6);
    let mut colors = Vec::with_capacity(count as usize * 6);
    let grays = [
        Color::srgb(0.38, 0.36, 0.31).to_linear().to_f32_array(),
        Color::srgb(0.49, 0.44, 0.36).to_linear().to_f32_array(),
        Color::srgb(0.52, 0.49, 0.43).to_linear().to_f32_array(),
    ];
    for index in 0..count {
        let key = index ^ (route_index as u32).wrapping_mul(0x6a31_b4d1);
        let t = ((index as f32 + hash(key, 17)) / count as f32).clamp(0.0, 1.0);
        let side = road_side(a, b, t, salt);
        let across = (hash(key, 29) * 2.0 - 1.0) * 4.0;
        let center = road_center(a, b, t, salt) + side * across;
        let size = 0.04 + 0.055 * hash(key, 43);
        let length = size * (1.1 + hash(key, 53));
        let skew = side * (hash(key, 67) - 0.5) * size;
        let points = [
            center - direction * length - side * size,
            center + direction * length * 0.7 - side * size * 0.6,
            center + direction * length + side * size,
            center - direction * length * 0.4 + side * size + skew,
        ];
        let tint = grays[(hash(key, 71) * grays.len() as f32).floor().min(2.0) as usize];
        let corners = points.map(|p| {
            (
                Vec3::new(p.x, height_at(p) + iso_corridor::height(p, map) + 0.10, p.y),
                normal_at(p),
                tint,
            )
        });
        emit_quad(&mut positions, &mut normals, &mut colors, corners);
    }
    finish_mesh(positions, normals, colors)
}

/// Narrow guide inset at one edge. Its material carries recorded
/// flooded/blocked state; the road surface itself remains neutral.
pub fn guide_inlay(a: Vec2, b: Vec2, route_index: usize, map: &MapData) -> Mesh {
    let distance = a.distance(b);
    let count = (distance / STEP).ceil().max(1.0) as usize;
    let salt = route_index as f32 * 2.19 + 0.73;
    let mut positions = Vec::with_capacity(count * 6);
    let mut normals = Vec::with_capacity(count * 6);
    let mut colors = Vec::with_capacity(count * 6);
    let point = |step: usize, offset: f32| {
        let t = step as f32 / count as f32;
        let side = road_side(a, b, t, salt);
        // Let route-state guides disappear into a junction. The road itself
        // is already a unioned surface; full-width guide strips crossing at
        // each shared endpoint created an amber X over that clean join.
        let end_distance = (t * distance).min((1.0 - t) * distance);
        let fade = ((end_distance - 16.0) / 6.0).clamp(0.0, 1.0);
        let fade = fade * fade * (3.0 - 2.0 * fade);
        let p = road_center(a, b, t, salt) + side * (1.8 + offset * fade);
        (
            Vec3::new(p.x, height_at(p) + iso_corridor::height(p, map) + 0.09, p.y),
            normal_at(p),
            [1.0; 4],
        )
    };
    for step in 0..count {
        let midpoint = (step as f32 + 0.5) / count as f32 * distance;
        if midpoint.min(distance - midpoint) < 16.0 {
            continue;
        }
        emit_quad(
            &mut positions,
            &mut normals,
            &mut colors,
            [
                point(step, -0.28),
                point(step + 1, -0.28),
                point(step + 1, 0.28),
                point(step, 0.28),
            ],
        );
    }
    finish_mesh(positions, normals, colors)
}
