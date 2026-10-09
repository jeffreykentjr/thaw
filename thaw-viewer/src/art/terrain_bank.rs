//! Bounded preparation of the exposed Rime bank. The original scene
//! constructor remains an independent byte and partition oracle.

use super::{
    iso_mass::rime_glass_sites,
    iso_thermal_material::{ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B},
    terrain_prepare::KnownSurface,
};
use crate::replay::MapData;
use bevy::{
    asset::RenderAssetUsages,
    mesh::{Indices, PrimitiveTopology, VertexAttributeValues},
    prelude::*,
};

pub(super) struct PreparedBank {
    pub(super) mesh: Option<Mesh>,
    pub(super) active: bool,
    pub(super) rock_local: Vec<Option<u32>>,
    pub(super) full_indices: Vec<u32>,
    pub(super) triangle_zones: Vec<Option<u32>>,
    pub(super) rock_vertices: Vec<usize>,
    pub(super) rock_triangles: Vec<(u32, [u32; 3])>,
}
impl PreparedBank {
    pub(super) fn complete(&self, vertices: usize) -> bool {
        self.rock_local.len() == vertices
            && self.full_indices.len() == self.triangle_zones.len() * 3
            && self
                .mesh
                .as_ref()
                .map_or(self.rock_vertices.is_empty(), |mesh| {
                    mesh.count_vertices() == self.rock_vertices.len()
                        && self.rock_triangles.len() <= self.triangle_zones.len()
                        && (!self.active || mesh.indices().is_some_and(|i| !i.is_empty()))
                })
    }
}

/// Each call handles at most 64 vertices or triangles. Remapping and index
/// order match the original constructor, including ties at the two sites.
pub(super) struct BankBuilder {
    source: KnownSurface,
    sites: Option<[(u32, Vec2); 2]>,
    known: Vec<u32>,
    bank: PreparedBank,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
    a: Vec<[f32; 4]>,
    b: Vec<[f32; 4]>,
    plain: Vec<u32>,
    rock: Vec<u32>,
    cursor: usize,
    phase: u8,
}
impl BankBuilder {
    pub(super) fn new(source: KnownSurface, map: &MapData) -> Self {
        let sites = rime_glass_sites(map)
            .map(|(a, b)| [(a.id, Vec2::new(a.x, a.y)), (b.id, Vec2::new(b.x, b.y))]);
        let known = source.inputs.known.iter().map(|r| r.zone).collect();
        Self {
            source,
            sites,
            known,
            bank: PreparedBank {
                mesh: None,
                active: false,
                rock_local: vec![],
                full_indices: vec![],
                triangle_zones: vec![],
                rock_vertices: vec![],
                rock_triangles: vec![],
            },
            positions: vec![],
            normals: vec![],
            colors: vec![],
            a: vec![],
            b: vec![],
            plain: vec![],
            rock: vec![],
            cursor: 0,
            phase: 0,
        }
    }
    pub(super) fn step(&mut self) -> bool {
        if self.sites.is_none() || self.phase == 3 {
            return true;
        }
        let count = match self.phase {
            0 => self.source.build.sources.len(),
            1 => {
                self.source
                    .build
                    .mesh
                    .indices()
                    .expect("primary indices")
                    .len()
                    / 3
            }
            2 => self.bank.rock_vertices.len(),
            _ => unreachable!(),
        };
        let end = (self.cursor + 64).min(count);
        match self.phase {
            0 => self
                .bank
                .rock_local
                .extend((self.cursor..end).map(|_| None)),
            1 => {
                let Some(Indices::U32(full)) = self.source.build.mesh.indices() else {
                    panic!("primary u32 indices")
                };
                let sites = self.sites.unwrap();
                for i in self.cursor..end {
                    let triangle: [u32; 3] = full[i * 3..i * 3 + 3].try_into().unwrap();
                    let exposed = triangle
                        .iter()
                        .map(|&i| self.source.build.landform_samples[i as usize].glacier_exposure)
                        .sum::<f32>()
                        / 3.0;
                    let zone = if exposed > 0.08 {
                        let center = triangle
                            .iter()
                            .map(|&i| self.source.build.sources[i as usize])
                            .sum::<Vec2>()
                            / 3.0;
                        Some(
                            if center.distance_squared(sites[0].1)
                                <= center.distance_squared(sites[1].1)
                            {
                                sites[0].0
                            } else {
                                sites[1].0
                            },
                        )
                    } else {
                        None
                    };
                    self.bank.full_indices.extend_from_slice(&triangle);
                    self.bank.triangle_zones.push(zone);
                    if let Some(zone) = zone {
                        let mut local = [0; 3];
                        for (slot, &index) in local.iter_mut().zip(&triangle) {
                            *slot =
                                *self.bank.rock_local[index as usize].get_or_insert_with(|| {
                                    let next = self.bank.rock_vertices.len() as u32;
                                    self.bank.rock_vertices.push(index as usize);
                                    next
                                });
                        }
                        self.bank.rock_triangles.push((zone, local));
                        if !self.source.inputs.globals.field && self.known.contains(&zone) {
                            self.rock.extend_from_slice(&local);
                        }
                    }
                    if self.source.inputs.globals.field
                        || zone.is_none_or(|zone| !self.known.contains(&zone))
                    {
                        self.plain.extend_from_slice(&triangle);
                    }
                }
            }
            2 => {
                let attribute = |id| {
                    let Some(VertexAttributeValues::Float32x4(values)) =
                        self.source.build.mesh.attribute(id)
                    else {
                        panic!("primary vec4 attributes")
                    };
                    values
                };
                let colors = attribute(Mesh::ATTRIBUTE_COLOR);
                let a = attribute(ATTRIBUTE_SPLAT_A);
                let b = attribute(ATTRIBUTE_SPLAT_B);
                for &i in &self.bank.rock_vertices[self.cursor..end] {
                    // The existing rock bank's geometry stays on the neutral
                    // base; baked field geometry uses the primary surface.
                    self.positions.push(self.source.inputs.base_positions[i]);
                    self.normals.push(self.source.inputs.base_normals[i]);
                    self.colors.push(colors[i]);
                    self.a.push(a[i]);
                    self.b.push(b[i]);
                }
            }
            _ => unreachable!(),
        }
        self.cursor = end;
        if end == count {
            self.cursor = 0;
            self.phase += 1;
        }
        self.phase == 3
    }
    pub(super) fn finish(mut self) -> (KnownSurface, Option<PreparedBank>) {
        if self.sites.is_none() {
            return (self.source, None);
        }
        assert_eq!(self.phase, 3, "partial bank cannot finish");
        self.source
            .build
            .mesh
            .insert_indices(Indices::U32(self.plain));
        self.bank.active = !self.rock.is_empty();
        if !self.positions.is_empty() {
            let mut mesh = Mesh::new(
                PrimitiveTopology::TriangleList,
                RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
            );
            mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
            mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
            mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
            mesh.insert_attribute(ATTRIBUTE_SPLAT_A, self.a);
            mesh.insert_attribute(ATTRIBUTE_SPLAT_B, self.b);
            mesh.insert_indices(Indices::U32(self.rock));
            self.bank.mesh = Some(mesh);
        }
        (self.source, Some(self.bank))
    }
}
