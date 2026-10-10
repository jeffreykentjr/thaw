//! Bounded preparation of the neutral primary surface. The original builder
//! remains the byte oracle; this builder preserves its map/grid order.
use super::iso_thermal_material::{ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B};
use super::iso_world::{
    LandformSample, TerrainBuild, height_at, landform_sample, terrain_colors, terrain_normal,
    terrain_splats,
};
use super::{
    iso_corridor::{self, CorridorProfile},
    iso_mass::mass_height,
    landform_patch,
};
use crate::replay::MapData;
use bevy::asset::RenderAssetUsages;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;
use std::sync::Arc;

/// One call processes at most 64 vertices or cells. Native workers may run
/// to completion; the web calls steps only inside its existing frame budget.
pub(super) struct BaselineBuilder {
    map: Arc<MapData>,
    axes: Arc<(landform_patch::Axis, landform_patch::Axis)>,
    xs: Vec<f32>,
    ys: Vec<f32>,
    nx: usize,
    ny: usize,
    phase: u8,
    cursor: usize,
    profiles: Vec<CorridorProfile>,
    heights: Vec<f32>,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    slope_normals: Vec<[f32; 3]>,
    sources: Vec<Vec2>,
    curvature: Vec<f32>,
    landforms: Vec<LandformSample>,
    colors: Vec<[f32; 4]>,
    splat_a: Vec<[f32; 4]>,
    splat_b: Vec<[f32; 4]>,
    indices: Vec<u32>,
}
impl BaselineBuilder {
    pub(super) fn new(map: Arc<MapData>) -> Self {
        let (lo, hi) = super::iso_world::terrain_bounds(&map);
        let axes = landform_patch::mesh_axes(lo, hi, &map);
        let xs = axes.0.lines();
        let ys = axes.1.lines();
        let nx = axes.0.cells();
        let ny = axes.1.cells();
        Self {
            map,
            axes,
            xs,
            ys,
            nx,
            ny,
            phase: 0,
            cursor: 0,
            profiles: vec![],
            heights: vec![],
            positions: vec![],
            normals: vec![],
            slope_normals: vec![],
            sources: vec![],
            curvature: vec![],
            landforms: vec![],
            colors: vec![],
            splat_a: vec![],
            splat_b: vec![],
            indices: vec![],
        }
    }
    fn index(&self, x: usize, y: usize) -> usize {
        y * (self.nx + 1) + x
    }
    fn source(&self, i: usize) -> Vec2 {
        Vec2::new(self.xs[i % (self.nx + 1)], self.ys[i / (self.nx + 1)])
    }
    fn grid_height(&self, p: Vec2) -> f32 {
        let (x0, left, dx) = self.axes.0.locate(p.x);
        let (y0, bottom, dy) = self.axes.1.locate(p.y);
        let tx = ((p.x - left) / dx).clamp(0.0, 1.0);
        let ty = ((p.y - bottom) / dy).clamp(0.0, 1.0);
        let h = |x, y| self.positions[self.index(x, y)][1];
        let bottom = h(x0, y0) + (h(x0 + 1, y0) - h(x0, y0)) * tx;
        let top = h(x0, y0 + 1) + (h(x0 + 1, y0 + 1) - h(x0, y0 + 1)) * tx;
        bottom + (top - bottom) * ty
    }
    pub(super) fn step(&mut self) -> bool {
        if self.phase == 6 {
            return true;
        }
        let count = if self.phase == 5 {
            self.nx * self.ny
        } else {
            (self.nx + 1) * (self.ny + 1)
        };
        let end = (self.cursor + 64).min(count);
        for i in self.cursor..end {
            match self.phase {
                0 => self
                    .profiles
                    .push(iso_corridor::profile(self.source(i), &self.map)),
                1 => self
                    .heights
                    .push(mass_height(self.source(i), &self.map) + self.profiles[i].height),
                2 => {
                    let p = self.source(i);
                    let ix = i % (self.nx + 1);
                    let iy = i / (self.nx + 1);
                    let base = terrain_normal(p);
                    let left = ix.saturating_sub(1);
                    let right = (ix + 1).min(self.nx);
                    let bottom = iy.saturating_sub(1);
                    let top = (iy + 1).min(self.ny);
                    let sx = (self.heights[self.index(right, iy)]
                        - self.heights[self.index(left, iy)])
                        / (self.xs[right] - self.xs[left]);
                    let sy = (self.heights[self.index(ix, top)]
                        - self.heights[self.index(ix, bottom)])
                        / (self.ys[top] - self.ys[bottom]);
                    self.sources.push(p);
                    self.positions
                        .push([p.x, height_at(p) + self.heights[i], p.y]);
                    let normal = Vec3::new(base.x / base.y - sx, 1.0, base.z / base.y - sy)
                        .normalize()
                        .to_array();
                    self.normals.push(normal);
                    self.slope_normals.push(normal);
                }
                3 => {
                    let p = self.sources[i];
                    let height = self.positions[i][1];
                    let curvature = [4.5_f32, 11.0]
                        .into_iter()
                        .zip([0.6_f32, 0.4])
                        .map(|(r, share)| {
                            let ring = (self.grid_height(p + Vec2::X * r)
                                + self.grid_height(p - Vec2::X * r)
                                + self.grid_height(p + Vec2::Y * r)
                                + self.grid_height(p - Vec2::Y * r))
                                / 4.0;
                            (height - ring) * share
                        })
                        .sum();
                    self.curvature.push(curvature);
                    self.landforms.push(landform_sample(p, &self.map));
                }
                4 => {}
                5 => {
                    let ix = i % self.nx;
                    let iy = i / self.nx;
                    let a = self.index(ix, iy) as u32;
                    let b = self.index(ix + 1, iy) as u32;
                    let c = self.index(ix + 1, iy + 1) as u32;
                    let d = self.index(ix, iy + 1) as u32;
                    // The neutral baseline has no known region, so the
                    // original refine_triangle predicate is always false.
                    self.indices.extend_from_slice(&[a, c, b, a, d, c]);
                }
                _ => unreachable!(),
            }
        }
        if self.phase == 4 {
            let at: Vec<_> = (self.cursor..end).collect();
            self.colors.extend(terrain_colors(
                &at,
                &self.sources,
                &self.profiles,
                &self.landforms,
                &[],
                &[],
            ));
            let (a, b) = terrain_splats(
                &at,
                &self.sources,
                &self.profiles,
                &self.landforms,
                &self.normals,
                &self.positions,
                &self.curvature,
                &[],
                &[],
                &self.map,
                &[],
                None,
            );
            self.splat_a.extend(a);
            self.splat_b.extend(b);
        }
        self.cursor = end;
        if self.cursor == count {
            self.cursor = 0;
            self.phase += 1;
        }
        self.phase == 6
    }
    pub(super) fn finish(self) -> TerrainBuild {
        assert_eq!(self.phase, 6, "a partial baseline cannot install");
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        mesh.insert_attribute(ATTRIBUTE_SPLAT_A, self.splat_a);
        mesh.insert_attribute(ATTRIBUTE_SPLAT_B, self.splat_b);
        mesh.insert_indices(Indices::U32(self.indices));
        TerrainBuild {
            mesh,
            sources: self.sources,
            profiles: self.profiles,
            landform_samples: self.landforms,
            curvature: self.curvature,
            slope_normals: self.slope_normals,
        }
    }
}

/// Prepare known-region attributes on the neutral surface in bounded source
/// order. Until finish, no mesh asset or installed height input changes.
pub(super) struct KnownSurface {
    pub(super) build: TerrainBuild,
    pub(super) inputs: KnownInputs,
}
/// Constructor data moves with the staged mesh. Recomputing it at install
/// would both block controls and risk mixing newer public inputs into it.
pub(super) struct KnownInputs {
    pub(super) known: Vec<super::regions::Region>,
    pub(super) base_positions: Vec<[f32; 3]>,
    pub(super) base_normals: Vec<[f32; 3]>,
    pub(super) shown_slopes: Vec<[f32; 3]>,
    pub(super) samples: landform_patch::VertexSamples,
    pub(super) zone_floors: Vec<(u32, f32)>,
    pub(super) vent_mouths: Vec<(u32, Vec2)>,
    pub(super) globals: super::iso_world::TerrainGlobals,
    pub(super) tiles: super::iso_world::TerrainTiles,
}
impl KnownInputs {
    pub(super) fn complete(&self, vertices: usize, map: &MapData) -> bool {
        self.tiles.complete(vertices)
            && self.base_positions.len() == vertices
            && self.known.len() <= map.zones.len()
            && self.base_normals.len() == vertices
            && self.shown_slopes.len() == vertices
            && self.samples.complete(&self.globals.patches, vertices)
            && self.zone_floors.len() == map.zones.len()
            && self.vent_mouths.len()
                == map
                    .resources
                    .iter()
                    .filter(|node| {
                        node.resource_type == "geothermal_ore"
                            && super::iso_geothermal_site::contact_on_map(map, node).is_some()
                    })
                    .count()
    }
}
pub(super) struct KnownBuilder {
    map: Arc<MapData>,
    baseline: Arc<TerrainBuild>,
    build: TerrainBuild,
    known: Vec<super::regions::Region>,
    fields: Vec<super::iso_world::TerrainField>,
    globals: super::iso_world::TerrainGlobals,
    samples: landform_patch::VertexSamples,
    base_positions: Vec<[f32; 3]>,
    base_normals: Vec<[f32; 3]>,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    shown_slopes: Vec<[f32; 3]>,
    floor_regions: Vec<super::regions::Region>,
    bounds: (Vec2, Vec2),
    tiles: Option<super::iso_world::TerrainTiles>,
    floors: Vec<Median>,
    zone_floors: Vec<(u32, f32)>,
    vent_mouths: Vec<(u32, Vec2)>,
    colors: Vec<[f32; 4]>,
    splat_a: Vec<[f32; 4]>,
    splat_b: Vec<[f32; 4]>,
    indices: Vec<u32>,
    cursor: usize,
    phase: u8,
}

// The original builder selects the upper median after f32::total_cmp sorting.
// Two heaps preserve exactly that selection without one whole-array sort.
#[derive(Clone, Copy)]
struct Height(f32);
impl PartialEq for Height {
    fn eq(&self, other: &Self) -> bool {
        self.cmp(other).is_eq()
    }
}
impl Eq for Height {}
impl PartialOrd for Height {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}
impl Ord for Height {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        self.0.total_cmp(&other.0)
    }
}
#[derive(Default)]
struct Median {
    lower: std::collections::BinaryHeap<Height>,
    upper: std::collections::BinaryHeap<std::cmp::Reverse<Height>>,
}
impl Median {
    fn push(&mut self, value: f32) {
        let value = Height(value);
        if self.upper.peek().is_none_or(|head| value >= head.0) {
            self.upper.push(std::cmp::Reverse(value));
        } else {
            self.lower.push(value);
        }
        if self.upper.len() < self.lower.len() {
            self.upper
                .push(std::cmp::Reverse(self.lower.pop().unwrap()));
        } else if self.upper.len() > self.lower.len() + 1 {
            self.lower.push(self.upper.pop().unwrap().0);
        }
    }
    fn value(&self) -> f32 {
        self.upper.peek().map_or(0.0, |head| head.0.0)
    }
}
impl KnownBuilder {
    pub(super) fn new(
        baseline: Arc<TerrainBuild>,
        map: Arc<MapData>,
        regions: &[super::regions::Region],
        known: Vec<super::regions::Region>,
        fields: Vec<super::iso_world::TerrainField>,
    ) -> Self {
        let build = TerrainBuild {
            mesh: Mesh::new(
                PrimitiveTopology::TriangleList,
                RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
            ),
            sources: vec![],
            profiles: vec![],
            landform_samples: vec![],
            curvature: vec![],
            slope_normals: vec![],
        };
        let vent_mouths = map
            .resources
            .iter()
            .filter(|node| node.resource_type == "geothermal_ore")
            .filter_map(|node| {
                super::iso_geothermal_site::contact_on_map(&map, node).map(|at| (node.zone_id, at))
            })
            .collect();
        let mut result = Self {
            globals: super::iso_world::terrain_globals(&known, &map),
            floor_regions: vec![],
            bounds: (Vec2::splat(f32::MAX), Vec2::splat(f32::MIN)),
            tiles: None,
            floors: regions.iter().map(|_| Median::default()).collect(),
            zone_floors: regions.iter().map(|region| (region.zone, 0.0)).collect(),
            map,
            baseline,
            build,
            known,
            fields,
            vent_mouths,
            samples: Default::default(),
            base_positions: vec![],
            base_normals: vec![],
            positions: vec![],
            normals: vec![],
            shown_slopes: vec![],
            colors: vec![],
            splat_a: vec![],
            splat_b: vec![],
            indices: vec![],
            cursor: 0,
            phase: 0,
        };
        // Floors depend on every public region, including currently unknown
        // regions. They do not contribute until that region is permitted.
        result.floor_regions = regions.to_vec();
        result
    }
    pub(super) fn step(&mut self) -> bool {
        if self.phase == 5 {
            return true;
        }
        let count = if self.phase == 4 {
            self.baseline
                .mesh
                .indices()
                .expect("baseline indices")
                .len()
        } else {
            self.baseline.sources.len()
        };
        let end = (self.cursor + 64).min(count);
        match self.phase {
            0 => {
                let positions = self
                    .baseline
                    .mesh
                    .attribute(Mesh::ATTRIBUTE_POSITION)
                    .and_then(bevy::mesh::VertexAttributeValues::as_float3)
                    .expect("baseline positions");
                let normals = self
                    .baseline
                    .mesh
                    .attribute(Mesh::ATTRIBUTE_NORMAL)
                    .and_then(bevy::mesh::VertexAttributeValues::as_float3)
                    .expect("baseline normals");
                self.base_positions
                    .extend_from_slice(&positions[self.cursor..end]);
                self.base_normals
                    .extend_from_slice(&normals[self.cursor..end]);
                self.build
                    .sources
                    .extend_from_slice(&self.baseline.sources[self.cursor..end]);
                self.build
                    .profiles
                    .extend_from_slice(&self.baseline.profiles[self.cursor..end]);
                self.build
                    .landform_samples
                    .extend_from_slice(&self.baseline.landform_samples[self.cursor..end]);
                self.build
                    .curvature
                    .extend_from_slice(&self.baseline.curvature[self.cursor..end]);
                self.build
                    .slope_normals
                    .extend_from_slice(&self.baseline.slope_normals[self.cursor..end]);
                for i in self.cursor..end {
                    self.bounds.0 = self.bounds.0.min(self.build.sources[i]);
                    self.bounds.1 = self.bounds.1.max(self.build.sources[i]);
                    for (region, median) in self.floor_regions.iter().zip(&mut self.floors) {
                        if self.build.sources[i].distance(region.center)
                            < region.radius.max(4.0) * 0.5
                        {
                            median.push(self.base_positions[i][1]);
                        }
                    }
                }
            }
            1 => {
                self.samples.append_range(
                    &self.globals.patches,
                    &self.build.sources,
                    self.cursor,
                    end,
                );
                self.tiles.as_mut().expect("source bounds complete").append(
                    &self.build.sources,
                    self.cursor,
                    end,
                );
            }
            2 => {
                for i in self.cursor..end {
                    let base = self.base_positions[i];
                    self.positions.push([
                        base[0],
                        base[1] + self.samples.delta(i, &self.globals.patches),
                        base[2],
                    ]);
                    self.normals.push(super::iso_world::patch_normal(
                        &self.samples,
                        &self.globals.patches,
                        i,
                        self.base_normals[i],
                    ));
                    self.shown_slopes.push(super::iso_world::patch_normal(
                        &self.samples,
                        &self.globals.patches,
                        i,
                        self.build.slope_normals[i],
                    ));
                }
            }
            3 => {
                let indices: Vec<_> = (self.cursor..end).collect();
                let (colors, a, b) = super::iso_world::vertex_attributes(
                    super::iso_world::TerrainAttributes {
                        sources: &self.build.sources,
                        profiles: &self.build.profiles,
                        landform_samples: &self.build.landform_samples,
                        curvature: &self.build.curvature,
                        vent_mouths: &self.vent_mouths,
                        zone_floors: &self.zone_floors,
                        patch_samples: &self.samples,
                    },
                    &indices,
                    &self.positions,
                    &self.shown_slopes,
                    &self.known,
                    &self.fields,
                    &self.map,
                    &self.globals,
                );
                self.colors.extend(colors);
                self.splat_a.extend(a);
                self.splat_b.extend(b);
            }
            4 => {
                let Some(Indices::U32(indices)) = self.baseline.mesh.indices() else {
                    panic!("baseline u32 indices")
                };
                self.indices.extend_from_slice(&indices[self.cursor..end]);
            }
            _ => unreachable!(),
        }
        self.cursor = end;
        if end == count {
            if self.phase == 0 {
                self.tiles = Some(super::iso_world::TerrainTiles::empty(
                    self.bounds.0,
                    self.bounds.1,
                    32.0,
                ));
                for ((_, floor), median) in self.zone_floors.iter_mut().zip(&self.floors) {
                    *floor = median.value();
                }
            }
            self.cursor = 0;
            self.phase += 1;
        }
        self.phase == 5
    }
    pub(super) fn finish(mut self) -> KnownSurface {
        assert_eq!(self.phase, 5, "partial knowledge attributes cannot finish");
        self.build
            .mesh
            .insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        self.build
            .mesh
            .insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        self.build
            .mesh
            .insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        self.build
            .mesh
            .insert_attribute(ATTRIBUTE_SPLAT_A, self.splat_a);
        self.build
            .mesh
            .insert_attribute(ATTRIBUTE_SPLAT_B, self.splat_b);
        self.build.mesh.insert_indices(Indices::U32(self.indices));
        KnownSurface {
            build: self.build,
            inputs: KnownInputs {
                known: self.known,
                base_positions: self.base_positions,
                base_normals: self.base_normals,
                shown_slopes: self.shown_slopes,
                samples: self.samples,
                zone_floors: self.zone_floors,
                vent_mouths: self.vent_mouths,
                globals: self.globals,
                tiles: self.tiles.expect("completed constructor tiles"),
            },
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Replay, SAMPLE_REPLAY};
    #[test]
    fn repeated_attribute_builds_preserve_the_shared_neutral_baseline() {
        let replay = Replay::from_json(SAMPLE_REPLAY).unwrap();
        let map = Arc::new(replay.map.clone());
        let regions = super::super::regions::regions(&replay);
        let mut baseline = BaselineBuilder::new(map.clone());
        while !baseline.step() {}
        let baseline = Arc::new(baseline.finish());
        let original = super::super::geometry::mesh_bytes(&baseline.mesh);
        let mut known = KnownBuilder::new(
            baseline.clone(),
            map.clone(),
            &regions,
            regions.clone(),
            vec![],
        );
        while !known.step() {}
        let known = known.finish();
        assert_ne!(
            super::super::geometry::mesh_bytes(&known.build.mesh),
            original
        );
        let mut restricted = KnownBuilder::new(baseline.clone(), map, &regions, vec![], vec![]);
        while !restricted.step() {}
        assert_eq!(
            super::super::geometry::mesh_bytes(&restricted.finish().build.mesh),
            original
        );
        assert_eq!(
            super::super::geometry::mesh_bytes(&baseline.mesh),
            original,
            "knowledge application cannot mutate its cached baseline"
        );
    }

    #[test]
    fn bounded_median_matches_original_total_order_selection() {
        for values in [
            vec![],
            vec![3.0],
            vec![2.0, -0.0, 0.0, 3.0],
            vec![7.0, 3.0, -1.0, 2.0, 9.0],
        ] {
            let mut median = Median::default();
            for &value in &values {
                median.push(value);
            }
            let mut ordered = values;
            ordered.sort_by(f32::total_cmp);
            assert_eq!(
                median.value().to_bits(),
                ordered
                    .get(ordered.len() / 2)
                    .copied()
                    .unwrap_or(0.0)
                    .to_bits()
            );
        }
    }
    #[test]
    fn sliced_baseline_matches_the_independent_original_builder_bytes() {
        let replay = Replay::from_json(SAMPLE_REPLAY).unwrap();
        for thermal in [false, true] {
            let mut map = replay.map.clone();
            if !thermal {
                map.resources.retain(|n| {
                    ![1, 2].contains(&n.zone_id) || n.resource_type != "geothermal_ore"
                });
            }
            let original = super::super::iso_world::public_baseline(&map);
            let mut builder = BaselineBuilder::new(Arc::new(map));
            let mut steps = 0;
            while !builder.step() {
                steps += 1;
            }
            assert!(steps > 1, "construction really spans bounded steps");
            let actual = builder.finish();
            assert_eq!(
                super::super::geometry::mesh_bytes(&actual.mesh),
                super::super::geometry::mesh_bytes(&original)
            );
        }
    }
}
