//! Local subdivision of the existing public terrain triangles at Zone 1.
//!
//! The original three-meter triangle edges stay fixed. Its interior uses the
//! same analytic ground height as the viewer actor sampler. No second shell,
//! new simulation surface, or cross-zone merged visibility group is created.

use bevy::prelude::*;

use crate::replay::MapData;

use super::iso_corridor;
use super::iso_mass::thermal_scar;
use super::regions::Region;

pub(crate) const SUBDIVISIONS: usize = 6;

pub(crate) fn refine_triangle(center: Vec2, known: &[Region], map: &MapData) -> bool {
    known
        .iter()
        .any(|region| region.zone == 1 && center.distance(region.center) < region.radius * 1.65)
        && iso_corridor::distance(center, map) > 11.0
        && thermal_scar(center, map).1 > 0.045
}

pub(crate) fn lattice_source(triangle: [Vec2; 3], i: usize, j: usize) -> Vec2 {
    let n = SUBDIVISIONS as f32;
    let u = i as f32 / n;
    let v = j as f32 / n;
    triangle[0] * (1.0 - u - v) + triangle[1] * u + triangle[2] * v
}

/// For each of the three edges, pin only when the neighboring base triangle
/// remains planar. Two refined neighbors sample one analytic edge together.
pub(crate) fn outer_edges(triangle: [Vec2; 3], known: &[Region], map: &MapData) -> [bool; 3] {
    let neighbor = |a: usize, b: usize, opposite: usize| {
        let other = triangle[a] + triangle[b] - triangle[opposite];
        let center = (triangle[a] + triangle[b] + other) / 3.0;
        !refine_triangle(center, known, map)
    };
    [neighbor(0, 2, 1), neighbor(0, 1, 2), neighbor(1, 2, 0)]
}

pub(crate) fn lattice_height(
    triangle: [Vec2; 3],
    corner_heights: [f32; 3],
    outer_edges: [bool; 3],
    i: usize,
    j: usize,
    height_at: impl Fn(Vec2) -> f32,
) -> f32 {
    let n = SUBDIVISIONS as f32;
    let u = i as f32 / n;
    let v = j as f32 / n;
    if (i == 0 && outer_edges[0])
        || (j == 0 && outer_edges[1])
        || (i + j == SUBDIVISIONS && outer_edges[2])
    {
        return corner_heights[0] * (1.0 - u - v) + corner_heights[1] * u + corner_heights[2] * v;
    }
    height_at(lattice_source(triangle, i, j))
}

/// Interpolate the exact microtriangle vertices used by the render mesh.
pub(crate) fn height_within(
    triangle: [Vec2; 3],
    weights: [f32; 3],
    corner_heights: [f32; 3],
    outer_edges: [bool; 3],
    height_at: impl Fn(Vec2) -> f32 + Copy,
) -> f32 {
    let n = SUBDIVISIONS as f32;
    let u = (weights[1] * n).clamp(0.0, n - f32::EPSILON);
    let v = (weights[2] * n).clamp(0.0, n - f32::EPSILON);
    let i = u.floor() as usize;
    let j = v.floor() as usize;
    let du = u - i as f32;
    let dv = v - j as f32;
    let sample = |i, j| lattice_height(triangle, corner_heights, outer_edges, i, j, height_at);
    if du + dv <= 1.0 || i + j >= SUBDIVISIONS - 1 {
        sample(i, j) * (1.0 - du - dv) + sample(i + 1, j) * du + sample(i, j + 1) * dv
    } else {
        sample(i + 1, j) * (1.0 - dv)
            + sample(i + 1, j + 1) * (du + dv - 1.0)
            + sample(i, j + 1) * (1.0 - du)
    }
}
