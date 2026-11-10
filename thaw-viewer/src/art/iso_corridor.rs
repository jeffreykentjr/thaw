//! One public route field shared by the terrain mesh, guide and actor feet.
//!
//! Road arms are unioned by their minimum distance. Junctions therefore use
//! one surface instead of overlapping route strips. This field only reads the
//! public map and cannot disclose a seat's hidden biome or resource state.

use bevy::asset::RenderAssetUsages;
use bevy::image::ImageSampler;
use bevy::prelude::*;
use bevy::render::render_resource::{Extent3d, TextureDimension, TextureFormat};

use crate::replay::MapData;

use super::iso_routes::road_center;

#[derive(Clone, Copy)]
pub(crate) struct CorridorProfile {
    pub height: f32,
    pub tread: f32,
    pub shoulder: f32,
    pub bank: f32,
    pub approach: f32,
}

fn smooth(a: f32, b: f32, value: f32) -> f32 {
    let t = ((value - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Distance from the same curved centerline used by the route guide. A chord
/// projection provides a close parameter, then a small local search avoids
/// the 1 to 2 m drift at the apex of a bend.
pub(crate) fn distance(p: Vec2, map: &MapData) -> f32 {
    let nearest_squared = map
        .routes
        .iter()
        .enumerate()
        .map(|(index, route)| {
            let a = Vec2::from_array(route.a);
            let b = Vec2::from_array(route.b);
            let delta = b - a;
            let t = ((p - a).dot(delta) / delta.length_squared().max(0.01)).clamp(0.0, 1.0);
            if p.distance(a + delta * t) > 59.0 {
                return f32::INFINITY;
            }
            let salt = index as f32 * 2.19 + 0.73;
            [t - 0.035, t, t + 0.035]
                .into_iter()
                .map(|candidate| {
                    p.distance_squared(road_center(a, b, candidate.clamp(0.0, 1.0), salt))
                })
                .fold(f32::INFINITY, f32::min)
        })
        .fold(f32::INFINITY, f32::min);
    distance_from_squared(nearest_squared)
}

fn distance_from_squared(nearest_squared: f32) -> f32 {
    // Square root is monotonic for the nonnegative candidate distances.
    // Infinity preserves the empty/culled fallback without conflating a
    // real squared distance equal to f32::MAX with that fallback.
    nearest_squared.sqrt().min(f32::MAX)
}

pub(crate) fn profile(p: Vec2, map: &MapData) -> CorridorProfile {
    let d = distance(p, map);
    if d >= 54.0 {
        return CorridorProfile {
            height: 0.0,
            tread: 0.0,
            shoulder: 0.0,
            bank: 0.0,
            approach: 0.0,
        };
    }
    let zone_distance = map
        .zones
        .iter()
        .map(|zone| p.distance(Vec2::new(zone.x, zone.y)))
        .fold(f32::MAX, f32::min);
    let tread = 1.0 - smooth(3.4, 5.5, d);
    let shoulder = smooth(3.8, 6.0, d) * (1.0 - smooth(8.5, 13.0, d));
    let bank =
        smooth(11.0, 23.0, d) * (1.0 - smooth(34.0, 54.0, d)) * smooth(20.0, 40.0, zone_distance);
    // Route 0 is the public path from the station to the Vent work site. A
    // shallow formed cut belongs to the same height field as the tread and
    // actor feet. It disappears at the station threshold and at 16 m from
    // the curved centerline, where the surrounding authored terrain begins.
    let approach = map
        .routes
        .iter()
        .find(|route| route.id == Some(0))
        .map_or(0.0, |route| {
            let a = Vec2::from_array(route.a);
            let b = Vec2::from_array(route.b);
            let delta = b - a;
            let t = ((p - a).dot(delta) / delta.length_squared().max(0.01)).clamp(0.0, 1.0);
            if p.distance(a + delta * t) > 30.0 {
                return 0.0;
            }
            let (nearest_t, squared_distance) = [t - 0.035, t, t + 0.035]
                .into_iter()
                .map(|candidate| {
                    let c = candidate.clamp(0.0, 1.0);
                    (c, p.distance_squared(road_center(a, b, c, 0.73)))
                })
                .min_by(|left, right| left.1.total_cmp(&right.1))
                .unwrap_or((t, f32::MAX));
            let closest = squared_distance.sqrt();
            let center = road_center(a, b, nearest_t, 0.73);
            let tangent = road_center(a, b, (nearest_t + 0.002).min(1.0), 0.73)
                - road_center(a, b, (nearest_t - 0.002).max(0.0), 0.73);
            let side = Vec2::new(-tangent.y, tangent.x).normalize_or_zero();
            let side_gain = if (p - center).dot(side) > 0.0 {
                0.68
            } else {
                1.0
            };
            let along = smooth(0.05, 0.20, t);
            let crest = smooth(7.0, 11.0, closest) * (1.0 - smooth(14.0, 16.0, closest));
            side_gain * along * crest
        });
    let height = 0.68 * (1.0 - smooth(5.0, 13.0, d)) + bank * 1.25 + approach * 1.9;
    CorridorProfile {
        height,
        tread,
        shoulder,
        bank,
        approach,
    }
}

pub(crate) fn height(p: Vec2, map: &MapData) -> f32 {
    profile(p, map).height
}

/// Pixel-resolution distance to the public curved route graph. This texture
/// changes only ground material; the shared mesh and actor contact retain
/// their existing heights. One texel covers at most 0.75 m in the reference
/// world, avoiding a second terrain lattice just to resolve a 2.1 m edge.
pub(crate) fn material_distance_image(map: &MapData, lo: Vec2, hi: Vec2) -> Image {
    let size = hi - lo;
    let width = (size.x / 0.75).ceil().clamp(1.0, 1024.0) as u32;
    let height = (size.y / 0.75).ceil().clamp(1.0, 1024.0) as u32;
    let mut data = Vec::with_capacity(width as usize * height as usize);
    for row in 0..height {
        for col in 0..width {
            let p = lo
                + Vec2::new(
                    (col as f32 + 0.5) / width as f32 * size.x,
                    (row as f32 + 0.5) / height as f32 * size.y,
                );
            data.push((distance(p, map).min(32.0) * (255.0 / 32.0)).round() as u8);
        }
    }
    let mut image = Image::new(
        Extent3d {
            width,
            height,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        data,
        TextureFormat::R8Unorm,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.sampler = ImageSampler::linear();
    image
}

/// Detached texture construction advances at most 64 texels per call. The
/// original complete image above remains the independent byte oracle.
pub(super) struct DistanceImageBuilder {
    map: std::sync::Arc<MapData>,
    lo: Vec2,
    size: Vec2,
    width: u32,
    height: u32,
    data: Vec<u8>,
}
impl DistanceImageBuilder {
    pub(super) fn new(map: std::sync::Arc<MapData>, lo: Vec2, hi: Vec2) -> Self {
        let size = hi - lo;
        Self {
            map,
            lo,
            size,
            width: (size.x / 0.75).ceil().clamp(1.0, 1024.0) as u32,
            height: (size.y / 0.75).ceil().clamp(1.0, 1024.0) as u32,
            data: vec![],
        }
    }
    pub(super) fn step(&mut self) -> bool {
        let count = self.width as usize * self.height as usize;
        for i in self.data.len()..(self.data.len() + 64).min(count) {
            let col = i % self.width as usize;
            let row = i / self.width as usize;
            let p = self.lo
                + Vec2::new(
                    (col as f32 + 0.5) / self.width as f32 * self.size.x,
                    (row as f32 + 0.5) / self.height as f32 * self.size.y,
                );
            self.data
                .push((distance(p, &self.map).min(32.0) * (255.0 / 32.0)).round() as u8);
        }
        self.data.len() == count
    }
    pub(super) fn finish(self) -> Image {
        assert_eq!(
            self.data.len(),
            self.width as usize * self.height as usize,
            "partial distance image cannot finish"
        );
        let mut image = Image::new(
            Extent3d {
                width: self.width,
                height: self.height,
                depth_or_array_layers: 1,
            },
            TextureDimension::D2,
            self.data,
            TextureFormat::R8Unorm,
            RenderAssetUsages::RENDER_WORLD,
        );
        image.sampler = ImageSampler::linear();
        image
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Route, Zone};

    // The complete calculation before square-root reduction remains an
    // independent oracle, including route order, salt and chord rejection.
    fn reference_distance(p: Vec2, map: &MapData) -> f32 {
        map.routes
            .iter()
            .enumerate()
            .map(|(index, route)| {
                let a = Vec2::from_array(route.a);
                let b = Vec2::from_array(route.b);
                let delta = b - a;
                let t = ((p - a).dot(delta) / delta.length_squared().max(0.01)).clamp(0.0, 1.0);
                if p.distance(a + delta * t) > 59.0 {
                    return f32::MAX;
                }
                let salt = index as f32 * 2.19 + 0.73;
                [t - 0.035, t, t + 0.035]
                    .into_iter()
                    .map(|candidate| p.distance(road_center(a, b, candidate.clamp(0.0, 1.0), salt)))
                    .fold(f32::MAX, f32::min)
            })
            .fold(f32::MAX, f32::min)
    }

    fn route_map(endpoints: &[([f32; 2], [f32; 2])]) -> MapData {
        MapData {
            zones: vec![],
            routes: endpoints
                .iter()
                .enumerate()
                .map(|(index, &(a, b))| Route {
                    id: Some(index as u32),
                    a,
                    b,
                    length: None,
                })
                .collect(),
            resources: vec![],
        }
    }

    #[test]
    fn distance_matches_original_bits_at_curves_junctions_and_close_ties() {
        let maps = [
            route_map(&[([-400.0, -120.0], [400.0, 120.0])]),
            route_map(&[
                ([-400.0, 0.0], [400.0, 0.0]),
                ([0.0, -400.0], [0.0, 400.0]),
                ([-400.0, 0.001], [400.0, 0.001]),
                ([25.0, -70.0], [25.0, -70.0]),
            ]),
        ];
        for map in &maps {
            for y in -96..=96 {
                for x in -96..=96 {
                    let p = Vec2::new(x as f32 * 4.375, y as f32 * 3.125);
                    assert_eq!(
                        distance(p, map).to_bits(),
                        reference_distance(p, map).to_bits()
                    );
                }
            }
        }
    }

    #[test]
    fn distance_keeps_original_chord_boundary_and_endpoint_bits() {
        let map = route_map(&[([-100.0, 0.0], [100.0, 0.0])]);
        let at = 59.0_f32;
        for y in [
            f32::from_bits(at.to_bits() - 1),
            at,
            f32::from_bits(at.to_bits() + 1),
        ] {
            for x in [-200.0, -100.0, -99.999, 0.0, 99.999, 100.0, 200.0] {
                let p = Vec2::new(x, y);
                assert_eq!(
                    distance(p, &map).to_bits(),
                    reference_distance(p, &map).to_bits()
                );
            }
        }
        assert_ne!(distance(Vec2::new(0.0, at), &map), f32::MAX);
        assert_eq!(
            distance(Vec2::new(0.0, f32::from_bits(at.to_bits() + 1)), &map),
            f32::MAX
        );
    }

    #[test]
    fn distance_keeps_empty_culled_and_nonfinite_fallback_bits() {
        let maps = [
            route_map(&[]),
            route_map(&[([0.0, 0.0], [100.0, 0.0])]),
            route_map(&[([f32::NAN, 0.0], [f32::INFINITY, 1.0])]),
            route_map(&[([-1.0e30, 0.0], [1.0e30, 0.0])]),
        ];
        for map in &maps {
            for p in [
                Vec2::ZERO,
                Vec2::splat(1.0e20),
                Vec2::splat(f32::INFINITY),
                Vec2::splat(f32::NAN),
            ] {
                assert_eq!(
                    distance(p, map).to_bits(),
                    reference_distance(p, map).to_bits()
                );
            }
        }
    }

    #[test]
    fn squared_maximum_is_a_real_distance_not_the_empty_sentinel() {
        assert_eq!(
            distance_from_squared(f32::MAX).to_bits(),
            f32::MAX.sqrt().to_bits()
        );
        assert!(distance_from_squared(f32::MAX) < f32::MAX);
        assert_eq!(distance_from_squared(f32::INFINITY), f32::MAX);
        assert_eq!(distance_from_squared(f32::NAN), f32::MAX);
    }

    fn reference_image_bytes(map: &MapData, lo: Vec2, hi: Vec2) -> (u32, u32, Vec<u8>) {
        let size = hi - lo;
        let width = (size.x / 0.75).ceil().clamp(1.0, 1024.0) as u32;
        let height = (size.y / 0.75).ceil().clamp(1.0, 1024.0) as u32;
        let mut data = Vec::new();
        for row in 0..height {
            for col in 0..width {
                let p = lo
                    + Vec2::new(
                        (col as f32 + 0.5) / width as f32 * size.x,
                        (row as f32 + 0.5) / height as f32 * size.y,
                    );
                data.push((reference_distance(p, map).min(32.0) * (255.0 / 32.0)).round() as u8);
            }
        }
        (width, height, data)
    }

    #[test]
    fn complete_route_image_matches_original_bytes_and_format() {
        let map = route_map(&[
            ([-400.0, -240.0], [400.0, 240.0]),
            ([-400.0, 240.0], [400.0, -240.0]),
            ([-400.0, 0.0], [400.0, 0.0]),
            ([0.0, -240.0], [0.0, 240.0]),
        ]);
        let lo = Vec2::new(-420.0, -260.0);
        let hi = -lo;
        let reference_started = std::time::Instant::now();
        let (width, height, bytes) = reference_image_bytes(&map, lo, hi);
        let reference_elapsed = reference_started.elapsed();
        let optimized_started = std::time::Instant::now();
        let image = material_distance_image(&map, lo, hi);
        let optimized_elapsed = optimized_started.elapsed();
        assert_eq!(width, 1024);
        assert_eq!(
            image.texture_descriptor.size,
            Extent3d {
                width,
                height,
                depth_or_array_layers: 1
            }
        );
        assert_eq!(image.texture_descriptor.format, TextureFormat::R8Unorm);
        assert_eq!(image.texture_descriptor.dimension, TextureDimension::D2);
        assert_eq!(image.texture_descriptor.mip_level_count, 1);
        assert_eq!(image.data.as_ref(), Some(&bytes));
        println!(
            "route_image_reference_us={} route_image_optimized_us={} texels={}",
            reference_elapsed.as_micros(),
            optimized_elapsed.as_micros(),
            bytes.len()
        );
    }

    #[test]
    fn incremental_route_image_matches_independent_complete_oracle() {
        let map = route_map(&[([-40.0, 0.0], [40.0, 0.0]), ([0.0, -40.0], [0.0, 40.0])]);
        let lo = Vec2::splat(-64.0);
        let hi = -lo;
        let (width, height, bytes) = reference_image_bytes(&map, lo, hi);
        let mut builder = DistanceImageBuilder::new(std::sync::Arc::new(map), lo, hi);
        let mut steps = 0;
        while !builder.step() {
            steps += 1;
            assert!(steps <= (width * height).div_ceil(64));
        }
        let image = builder.finish();
        assert_eq!(
            image.texture_descriptor.size,
            Extent3d {
                width,
                height,
                depth_or_array_layers: 1
            }
        );
        assert_eq!(image.data.as_ref(), Some(&bytes));
    }

    #[test]
    fn unioned_junction_has_one_height_and_clear_banks() {
        let map = MapData {
            zones: vec![Zone {
                id: 0,
                name: "station".into(),
                x: 0.0,
                y: 0.0,
                is_outpost: true,
                terrain: None,
            }],
            routes: vec![
                Route {
                    id: None,
                    a: [0.0, 0.0],
                    b: [-100.0, 0.0],
                    length: None,
                },
                Route {
                    id: None,
                    a: [0.0, 0.0],
                    b: [0.0, -100.0],
                    length: None,
                },
            ],
            resources: vec![],
        };
        assert!(profile(Vec2::ZERO, &map).tread > 0.99);
        assert_eq!(profile(Vec2::ZERO, &map).bank, 0.0);
        assert!(profile(Vec2::new(-48.0, 16.0), &map).bank > 0.0);
        assert_eq!(profile(Vec2::new(100.0, 100.0), &map).height, 0.0);
    }
}
