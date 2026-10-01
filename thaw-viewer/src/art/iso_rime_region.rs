//! Authored public Rime/Glass region relief for a bounded full-scene art trial.
//! The source bake is `tools/viewer/build_rime_region_relief.py`. It carries
//! no hidden replay or resource data, and fades to the old public surface at
//! its perimeter and around the route.

use bevy::prelude::*;

use crate::replay::MapData;

use super::iso_corridor;

const X0: f32 = -36.0;
const Y0: f32 = -78.0;
const STEP: f32 = 2.0;
const NX: usize = 145;
const NY: usize = 139;
const DATA: &[u8; NX * NY * 2] = include_bytes!("../../assets/mesh/rime_region_relief_2m.bin");

fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

fn sample(p: Vec2, channel: usize) -> f32 {
    let x = ((p.x - X0) / STEP).clamp(0.0, (NX - 1) as f32);
    let y = ((p.y - Y0) / STEP).clamp(0.0, (NY - 1) as f32);
    let ix = x.floor() as usize;
    let iy = y.floor() as usize;
    let next_x = (ix + 1).min(NX - 1);
    let next_y = (iy + 1).min(NY - 1);
    let at = |ix: usize, iy: usize| DATA[(iy * NX + ix) * 2 + channel] as i8 as f32 * 0.2;
    let a = at(ix, iy) + (at(next_x, iy) - at(ix, iy)) * x.fract();
    let b = at(ix, next_y) + (at(next_x, next_y) - at(ix, next_y)) * x.fract();
    a + (b - a) * y.fract()
}

fn route_clearance(p: Vec2, map: &MapData) -> f32 {
    smooth(16.0, 30.0, iso_corridor::distance(p, map))
}

pub(crate) fn base_delta(p: Vec2, map: &MapData) -> f32 {
    sample(p, 0) * route_clearance(p, map)
}

pub(crate) fn ice_delta(p: Vec2, map: &MapData) -> f32 {
    sample(p, 1) * route_clearance(p, map)
}
