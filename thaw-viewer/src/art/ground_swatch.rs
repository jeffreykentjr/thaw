//! Surface dressing shares the drawn terrain's normals and material layers.

use bevy::mesh::VertexAttributeValues;
use bevy::prelude::*;

use super::iso_thermal_material::{ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B};
use super::iso_world::{IsoTerrain, terrain_bounds};
use super::landform_patch;
use crate::replay::ReplayRes;

#[derive(Component)]
pub(super) struct GroundSwatch {
    samples: Vec<([usize; 3], [f32; 3])>,
    mesh: Handle<Mesh>,
    accents: Vec<f32>,
}

impl GroundSwatch {
    pub(super) fn new(
        mesh: Handle<Mesh>,
        positions: &[[f32; 3]],
        accents: Vec<f32>,
        replay: &ReplayRes,
    ) -> Self {
        let (lo, hi) = terrain_bounds(&replay.map);
        let axes = landform_patch::mesh_axes(lo, hi, &replay.map);
        let stride = axes.0.cells() + 1;
        let samples = positions
            .iter()
            .map(|p| {
                let (ix, x0, dx) = axes.0.locate(p[0]);
                let (iy, y0, dy) = axes.1.locate(p[2]);
                let fx = ((p[0] - x0) / dx).clamp(0.0, 1.0);
                let fy = ((p[2] - y0) / dy).clamp(0.0, 1.0);
                let a = iy * stride + ix;
                let b = a + 1;
                let d = a + stride;
                let c = d + 1;
                if fy <= fx {
                    ([a, c, b], [1.0 - fx, fy, fx - fy])
                } else {
                    ([a, d, c], [1.0 - fy, fy - fx, fx])
                }
            })
            .collect();
        Self {
            samples,
            mesh,
            accents,
        }
    }

    pub(super) fn shade(&self, source: &Mesh, target: &mut Mesh) {
        if let Some(VertexAttributeValues::Float32x3(normals)) =
            source.attribute(Mesh::ATTRIBUTE_NORMAL)
        {
            let normals: Vec<[f32; 3]> = self
                .samples
                .iter()
                .map(|(ids, weights)| {
                    ids.iter()
                        .zip(weights)
                        .map(|(&id, &w)| Vec3::from_array(normals[id]) * w)
                        .sum::<Vec3>()
                        .normalize_or_zero()
                        .to_array()
                })
                .collect();
            target.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
        }
        for attribute in [Mesh::ATTRIBUTE_COLOR, ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B] {
            let Some(VertexAttributeValues::Float32x4(values)) = source.attribute(attribute) else {
                continue;
            };
            let mut values: Vec<[f32; 4]> = self
                .samples
                .iter()
                .map(|(ids, weights)| {
                    ids.iter()
                        .zip(weights)
                        .map(|(&id, &w)| Vec4::from_array(values[id]) * w)
                        .sum::<Vec4>()
                        .to_array()
                })
                .collect();
            if attribute == ATTRIBUTE_SPLAT_A {
                for (value, &accent) in values.iter_mut().zip(&self.accents) {
                    let ice = value[2] * accent;
                    value[2] -= ice;
                    value[3] += ice;
                }
            }
            target.insert_attribute(attribute, values);
        }
    }
}

/// Copy only changes to the drawn terrain. A swatch's own asset events do
/// not retrigger this system, and hidden simulation state is never sampled.
pub(super) fn update_ground_swatches(
    terrain: Res<IsoTerrain>,
    mut events: MessageReader<AssetEvent<Mesh>>,
    swatches: Query<&GroundSwatch, Without<super::surface_layers::StagedLayer>>,
    mut meshes: ResMut<Assets<Mesh>>,
) {
    let source = terrain.surface();
    if !events.read().any(|event| {
        matches!(event,
        AssetEvent::Added { id } | AssetEvent::Modified { id } if *id == source.id())
    }) {
        return;
    }
    let Some(source) = meshes.get(&source).cloned() else {
        return;
    };
    for swatch in &swatches {
        if let Some(mut target) = meshes.get_mut(&swatch.mesh) {
            swatch.shade(&source, &mut target);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::asset::RenderAssetUsages;
    use bevy::mesh::PrimitiveTopology;

    #[test]
    fn changing_observed_surface_layers_updates_the_swatch_without_flat_face_normals() {
        let make = || Mesh::new(PrimitiveTopology::TriangleList, RenderAssetUsages::all());
        let swatch = GroundSwatch {
            samples: vec![([0, 1, 2], [0.25, 0.5, 0.25])],
            mesh: default(),
            accents: vec![0.18],
        };
        let mut source = make();
        source.insert_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; 3]);
        source.insert_attribute(ATTRIBUTE_SPLAT_A, vec![[0.0, 0.0, 1.0, 0.0]; 3]);
        let mut target = make();
        swatch.shade(&source, &mut target);
        assert_eq!(
            target.attribute(ATTRIBUTE_SPLAT_A),
            Some(&VertexAttributeValues::Float32x4(vec![[
                0.0, 0.0, 0.82, 0.18
            ]]))
        );
        source.insert_attribute(ATTRIBUTE_SPLAT_A, vec![[1.0, 0.0, 0.0, 0.0]; 3]);
        swatch.shade(&source, &mut target);
        assert_eq!(
            target.attribute(ATTRIBUTE_SPLAT_A),
            Some(&VertexAttributeValues::Float32x4(vec![[
                1.0, 0.0, 0.0, 0.0
            ]]))
        );
        assert_eq!(
            target.attribute(Mesh::ATTRIBUTE_NORMAL),
            Some(&VertexAttributeValues::Float32x3(vec![[0.0, 1.0, 0.0]]))
        );
    }
}
