//! First-person work points on bundled triangle surfaces.
//!
//! Points are exported scene coordinates, sampled with asset_contact_points.py.
//! The placement helpers are also used by the actual scene roots. Surface tests
//! check these points against the current meshes, including node transforms.

use crate::replay::{Replay, ResourceNode};
use bevy::prelude::*;

pub(crate) const CRYO_OUTCROP: &[[f32; 3]] = &[
    [16.870_87, 7.009859, 1.592323],
    [13.776063, 9.020524, 12.320567],
    [13.298983, 9.048_23, 13.510698],
    [12.259092, 9.244182, 13.656561],
    [-8.023157, 7.062005, 13.391954],
    [-8.912_25, 7.183252, 12.997552],
    [-17.919085, 3.080437, 1.655136],
    [-18.506767, 2.692998, 1.102538],
    [-13.862_04, 4.293492, -4.798965],
    [-13.720469, 3.917252, -5.469688],
    [-2.595115, 10.083864, -10.198771],
    [-0.581119, 17.306463, -10.225741],
    [0.018419, 9.989159, -10.505926],
    [17.322225, 5.405404, -3.653572],
    [17.705_95, 5.334952, -3.201844],
];

/// Raised crystal on the narrow end of the cluster. Reserve it for a
/// buried seat contact so ordinary nearest-face queries stay unchanged.
pub(crate) const CRYO_CROWN: [f32; 3] = [-10.952_65, 9.323_59, 0.916_92];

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

pub(crate) const MOSS_COLONY: &[[f32; 3]] = &[
    [8.456907, 17.166152, 0.030878],
    [8.383299, 17.192916, 1.766999],
    [7.916444, 17.272425, 2.467485],
    [3.234486, 16.554504, 5.817812],
    [-0.482321, 16.155789, 7.174036],
    [-0.758305, 16.064823, 7.125675],
    [-4.195978, 16.273268, 5.124836],
    [-4.390294, 16.217583, 4.905716],
    [-7.552515, 16.678933, -2.046029],
    [-7.456285, 15.941617, -6.004511],
    [-6.654882, 15.793882, -7.635763],
    [-3.088_48, 16.328_8, -8.937555],
    [-2.236769, 16.505875, -9.120177],
    [-1.374445, 16.748074, -9.012977],
    [8.369423, 17.093728, -3.340807],
    [8.536808, 17.126085, -3.112126],
];

/// Triangle center on the airlock's lit control port, below its canopy.
pub(crate) const STATION_PANEL: [f32; 3] = [-13.280_409, 6.712_666, 12.378_139];
/// The effect anchor in that same exported scene.
pub(crate) const STATION_DOOR: [f32; 3] = [-13.505_739, 3.0, 13.505_739];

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
