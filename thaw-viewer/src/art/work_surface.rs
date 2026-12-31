//! Work points on bundled triangle surfaces.
//!
//! Points are exported scene coordinates, sampled with asset_contact_points.py.
//! The placement helpers are also used by the actual scene roots. Surface tests
//! check these points against the current meshes, including node transforms.

use crate::replay::{Replay, ResourceNode};
use bevy::prelude::*;

pub(crate) const CRYO_OUTCROP: &[[f32; 3]] = &[
    [16.180323, 5.168144, 2.386628],
    [13.375455, 9.053657, 11.583402],
    [12.544947, 9.503502, 12.449024],
    [-7.12852, 6.856445, 13.168919],
    [-8.761686, 6.870968, 12.263533],
    [-16.536889, 2.36295, 1.60786],
    [-16.753222, 1.91919, 1.55685],
    [-14.03445, 4.514649, -4.133104],
    [-14.27915, 3.835738, -5.418833],
    [-2.335039, 11.049826, -7.278606],
    [-0.76754, 16.614405, -8.40871],
    [2.436847, 9.190855, -10.283425],
    [14.845934, 5.756779, -3.637942],
    [16.520426, 4.870424, -1.080091],
];

/// Raised triangles on both shoulders of the cluster. Reserve them for a
/// buried seat contact so ordinary nearest-face queries stay unchanged.
pub(crate) const CRYO_RIM: &[[f32; 3]] = &[
    [-11.328571, 8.997943, 0.801393],
    [-9.206823, 10.979793, -11.027958],
];

/// Upper edge of the geothermal rocks, for contact on rising ground.
pub(crate) const ORE_RIM: &[[f32; 3]] = &[
    [-4.85918, 1.78261, -1.37289],
    [-4.84562, 1.19786, -2.82162],
    [-1.04943, 1.13366, -6.79484],
    [0.00521, 1.06074, -6.43638],
    [4.81244, 0.67836, -2.82469],
    [6.68164, 0.89435, -1.17533],
    [4.86868, 0.50828, 1.99904],
    [4.49924, 0.50937, 2.71279],
    [0.15066, 0.31734, 4.55821],
    [-0.13221, 0.18948, 5.00295],
    [-4.65093, 1.11028, 3.10646],
    [-4.80948, 1.03866, 2.7752],
];

pub(crate) const GEOTHERMAL_SITE: &[[f32; 3]] = &[
    [7.432223, -0.200050, -2.935239],
    [6.772_91, 0.466950, -0.437210],
    [3.498018, -0.531206, 5.072213],
    [-0.056451, -0.479200, 5.529198],
    [-4.152_08, 0.005267, 4.594966],
    [-4.530186, -0.320820, 4.544076],
    [-5.515715, -0.653794, 3.500_58],
    [-8.380272, -1.380_32, -2.200468],
    [-8.277233, -1.484259, -3.156605],
    [-5.878793, -1.789887, -6.713088],
    [-3.511424, -1.799591, -8.710783],
    [-2.929952, -1.184_45, -8.546376],
    [0.744909, 0.812104, -6.355178],
    [7.111092, -0.892970, -3.890692],
    [7.516_79, -0.529587, -3.116_84],
];

// Use the upper shoulder of the large trumpet for the rear approach.
// The low folded skirt on this side is outside the sampling arc.
pub(crate) const MOSS_COLONY: &[[f32; 3]] = &[
    [7.67386, 14.71813, -0.11023],
    [7.33605, 14.80299, 3.14941],
    [6.97832, 14.88637, 3.42548],
    [2.45381, 14.26329, 7.07927],
    [0.01605, 13.82618, 7.66864],
    [-2.83047, 13.40343, 7.18316],
    [-3.92211, 13.52396, 5.43713],
    [-7.29169, 15.82063, 1.22956],
    [-7.32609, 15.55626, -0.05459],
    [-5.13959, 16.37241, -5.67546],
    [-4.9869, 15.97562, -5.61555],
    [-3.27904, 15.72179, -6.21359],
    [-3.20679, 16.26077, -6.32184],
];

/// Triangle center on the airlock's lit control port, below its canopy.
pub(crate) const STATION_PANEL: [f32; 3] = [-13.280_409, 6.712_666, 12.378_139];
/// The effect anchor in that same exported scene.
pub(crate) const STATION_DOOR: [f32; 3] = [-13.505_739, 3.0, 13.505_739];

/// The living patch shrinks about its root as it runs out. Apply the same
/// scale to the work point while freezing this observation for either view.
pub(crate) fn at_growth(
    replay: &Replay,
    node: &ResourceNode,
    tick: f32,
    ground: impl Fn(Vec2) -> f32,
    point: Vec3,
) -> Vec3 {
    if node.resource_type == "xenoflora_sample" {
        let scale = super::iso_geothermal_site::growth(replay, node.id, tick);
        if scale < 1.
            && let Some(model) = super::iso_geothermal_site::colony_placement(replay, node, ground)
        {
            return model.translation.lerp(point, scale);
        }
    }
    point
}

pub(crate) fn resource(
    replay: &Replay,
    node: &ResourceNode,
    ground: impl Fn(Vec2) -> f32,
) -> Option<Vec3> {
    // A presentation step must not change which exterior face it works.
    let from = node.position().or_else(|| replay.node_position(node))?;
    resource_from(replay, node, ground, from)
}

pub(crate) fn resource_from(
    replay: &Replay,
    node: &ResourceNode,
    ground: impl Fn(Vec2) -> f32,
    from: Vec2,
) -> Option<Vec3> {
    let (points, transform) = match node.resource_type.as_str() {
        "cryo_crystal" => (
            CRYO_OUTCROP,
            super::iso_resource_site::placement(replay, node, ground, true)?,
        ),
        "geothermal_ore" => (
            GEOTHERMAL_SITE,
            super::iso_geothermal_site::rock_placement(replay, node.zone_id, ground)?,
        ),
        "xenoflora_sample" => (
            MOSS_COLONY,
            super::iso_geothermal_site::colony_placement(replay, node, ground)?,
        ),
        _ => return None,
    };
    points
        .iter()
        .map(|p| transform.transform_point(Vec3::from_array(*p)))
        .min_by(|a, b| {
            a.xz()
                .distance_squared(from)
                .total_cmp(&b.xz().distance_squared(from))
        })
}
