//! Rule-driven layer weights for the terrain material
//! (`iso_thermal_material`). The rules read the heightfield (slope, height,
//! curvature), the public landforms and routes, and only the biomes and
//! terrain states the view is allowed to know: `regions` holds known zones
//! and `fields` holds states that are currently in sight. A seat therefore
//! never gains material from state it has not seen.

use bevy::prelude::*;

use super::iso_corridor::CorridorProfile;
use super::iso_thermal_material::{
    LAYER_COUNT, LAYER_GRAVEL, LAYER_ICE, LAYER_MOSS, LAYER_ROCK, LAYER_SNOW, LAYER_VENT, LAYER_WET,
};
use super::regions::{Biome, Region};

/// Tunable thresholds for the weight rules.
#[derive(Clone, Copy, Debug)]
pub(crate) struct SplatRules {
    /// Height below which flat ground turns to wind-scoured blue ice.
    pub snow_line: f32,
    /// Share of low, flat, drift-free ground shown as blue ice.
    pub scoured_ice: f32,
    /// Convex curvature (meters above the neighborhood mean) where wind
    /// strips snow off a ridge, and the rock share there.
    pub ridge_scour: Vec2,
    /// Concave curvature that reads as a fully closed crease in the baked
    /// cavity term.
    pub crease_depth: f32,
    /// Normal up component where snow starts to slide off onto rock, and
    /// where none holds.
    pub snow_hold: Vec2,
    /// Warm ground around known vent, moss and camp zones, in zone radii:
    /// snow is gone inside x and fully back at y (a thin rim between).
    pub warm_reach: Vec2,
    /// The warm valley joining each known vent or moss zone to a known
    /// camp: half-widths in zone radii where snow is gone (x) and back (y).
    /// A zero width leaves ice between the clearings.
    pub warm_valley: Vec2,
    /// The camp's warm apron as a share of the warm reach.
    pub camp_apron: f32,
    /// Heights above the zone's floor where warm ground starts to give way
    /// to snow caps (x) and is gone (y).
    pub warm_ceiling: Vec2,
    /// Share of exposed rock on upward faces that carries a snow mantle.
    pub rock_mantle: f32,
    /// Blob noise band where moss and lichen patches begin (x) and are full
    /// (y) on the warm ochre.
    pub moss_patch: Vec2,
}

impl Default for SplatRules {
    fn default() -> Self {
        Self {
            snow_line: -1.0,
            scoured_ice: 0.55,
            ridge_scour: Vec2::new(1.2, 0.35),
            crease_depth: 2.6,
            snow_hold: Vec2::new(0.70, 0.55),
            warm_reach: Vec2::new(1.3, 1.85),
            warm_valley: Vec2::new(0.85, 1.4),
            camp_apron: 0.7,
            warm_ceiling: Vec2::new(4.0, 9.0),
            rock_mantle: 0.6,
            moss_patch: Vec2::new(0.62, 0.8),
        }
    }
}

/// A terrain state in current sight.
#[derive(Clone)]
pub(crate) struct SplatField {
    pub region: Region,
    /// 1 thawing, 2 thawed, 3 flooded, 4 overgrown.
    pub state: u8,
    pub thaw_step: u8,
    pub pollution_step: u8,
}

/// Public landform measures at one vertex (see `iso_mass`).
#[derive(Clone, Copy, Default)]
pub(crate) struct SplatLandform {
    pub vent_height: f32,
    pub vent_exposure: f32,
    pub vent_seam: f32,
    pub thermal_exposure: f32,
    pub thermal_fracture: f32,
    pub glacier_height: f32,
    pub glacier_exposure: f32,
    pub glacier_cap: f32,
}

/// What the view knows beyond the region list itself.
#[derive(Clone, Copy, Default)]
pub(crate) struct SplatKnowledge {
    pub vent: bool,
    pub glacier: bool,
    /// Grove floor strength for this vertex, 0 when the grove is unknown.
    pub grove: f32,
    /// Station precinct wear for this vertex, 0 when the camp is unknown.
    pub precinct: f32,
}

/// One vertex's geometry.
#[derive(Clone, Copy)]
pub(crate) struct SplatGeometry {
    pub normal: Vec3,
    pub height: f32,
    /// Height minus the mean height of the ring around it; positive is a
    /// ridge or knob, negative a hollow.
    pub curvature: f32,
}

fn smooth(a: f32, b: f32, value: f32) -> f32 {
    let t = ((value - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Move `amount` of every other layer's weight onto `layer`, so the weights
/// always sum to one and later rules paint over earlier ones.
fn paint(w: &mut [f32; LAYER_COUNT], layer: usize, amount: f32) {
    let amount = amount.clamp(0.0, 1.0);
    if amount <= 0.0 {
        return;
    }
    for weight in w.iter_mut() {
        *weight *= 1.0 - amount;
    }
    w[layer] += amount;
}

/// Wind-drift bands shared with the prop scatter in `iso_world`.
pub(crate) fn snow_drift(p: Vec2) -> f32 {
    let drift_axis = p.x * 0.023 + p.y * 0.035 + (p.y * 0.019).sin() * 1.1;
    (drift_axis.sin() * 0.5 + 0.5).powf(3.0)
}

fn region_influence(p: Vec2, region: &Region) -> f32 {
    let boundary =
        (p.x * 0.038 + p.y * 0.014).sin() * 0.13 + (p.y * 0.067 - p.x * 0.021).cos() * 0.085;
    let d = p.distance(region.center) / region.radius.max(1.0) + boundary;
    ((2.25 - d) / 1.45).clamp(0.0, 1.0).powi(2)
}

fn field_reach(p: Vec2, field: &SplatField) -> f32 {
    let offset = p - field.region.center;
    let bearing = match field.region.biome {
        Biome::VentField => -0.32,
        Biome::CrystalField => 0.48,
        Biome::MossHollow => -0.68,
        _ => 0.20,
    };
    let along = offset.dot(Vec2::from_angle(bearing));
    let across = offset.dot(Vec2::from_angle(bearing + std::f32::consts::FRAC_PI_2));
    let radius = field.region.radius.max(1.0);
    let distance = Vec2::new(along / (radius * 1.55), across / (radius * 1.10)).length();
    let drainage =
        (p.x * 0.038 + p.y * 0.014).sin() * 0.13 + (p.y * 0.067 - p.x * 0.021).cos() * 0.085;
    1.0 - smooth(0.52, 1.52, distance + drainage * 0.25)
}

/// Vent heat for the shader's scorched ground: 1 at a known vent mouth,
/// easing to 0 at 48 m. The glowing fissures are drawn in the shader from
/// the mouths in the terrain uniform (`TerrainSite.vent_mouths`).
pub(crate) fn heat(p: Vec2, mouths: &[Vec2]) -> f32 {
    mouths
        .iter()
        .map(|&mouth| 1.0 - smooth(0.0, 48.0, p.distance(mouth)))
        .fold(0.0, f32::max)
}

/// The baked cavity term: 1 on open ground, falling toward 0 in creases.
pub(crate) fn cavity(curvature: f32, rules: &SplatRules) -> f32 {
    1.0 - smooth(0.0, rules.crease_depth, -curvature) * 0.85
}

/// Layer weights for one vertex, packed as the two splat attributes.
#[allow(clippy::too_many_arguments)]
pub(crate) fn weights(
    p: Vec2,
    geometry: SplatGeometry,
    profile: CorridorProfile,
    landform: SplatLandform,
    knowledge: SplatKnowledge,
    regions: &[Region],
    floors: &[f32],
    fields: &[SplatField],
    rules: &SplatRules,
    baked_cavity: f32,
) -> ([f32; 4], [f32; 4]) {
    // Warm ground gives way to snow caps with height above the zone's own
    // floor (`floors` runs parallel to `regions`).
    let ceiling = |index: usize| {
        let floor = floors.get(index).copied().unwrap_or(0.0);
        1.0 - smooth(
            rules.warm_ceiling.x,
            rules.warm_ceiling.y,
            geometry.height - floor,
        )
    };
    let mut w = [0.0; LAYER_COUNT];
    w[LAYER_SNOW] = 1.0;
    // Wind: ridges are scoured to rock, low drift-free flats to blue ice.
    let flat = smooth(0.90, 0.985, geometry.normal.y);
    let scour = smooth(
        rules.ridge_scour.x * 0.3,
        rules.ridge_scour.x,
        geometry.curvature,
    );
    let low = 1.0
        - smooth(
            rules.snow_line - 3.0,
            rules.snow_line + 3.0,
            geometry.height,
        );
    paint(
        &mut w,
        LAYER_ICE,
        (1.0 - snow_drift(p)) * flat * low * rules.scoured_ice,
    );
    paint(&mut w, LAYER_ROCK, scour * rules.ridge_scour.y);
    let shed = 1.0 - smooth(rules.snow_hold.y, rules.snow_hold.x, geometry.normal.y);
    w[LAYER_ROCK] += w[LAYER_SNOW] * shed;
    w[LAYER_SNOW] *= 1.0 - shed;
    // Public strata cut into the landforms.
    let strata = (landform.vent_exposure * 0.98 + smooth(2.0, 11.0, landform.vent_height) * 0.31)
        .clamp(0.0, 0.96);
    paint(&mut w, LAYER_ROCK, strata);
    // Snow mantles the upward faces of exposed rock; warm zones clear it
    // again below.
    let mantle = smooth(rules.snow_hold.x, 0.97, geometry.normal.y) * rules.rock_mantle;
    w[LAYER_SNOW] += w[LAYER_ROCK] * mantle;
    w[LAYER_ROCK] *= 1.0 - mantle;
    // Known biomes.
    for region in regions {
        let influence = region_influence(p, region);
        match region.biome {
            Biome::VentField => {
                // Heat keeps the vent ground and its rock free of snow.
                let melt = (influence * 1.6).min(1.0);
                w[LAYER_ROCK] += w[LAYER_SNOW] * melt * 0.6;
                w[LAYER_VENT] += w[LAYER_SNOW] * melt * 0.4;
                w[LAYER_SNOW] *= 1.0 - melt;
                paint(&mut w, LAYER_VENT, influence * 0.65);
            }
            Biome::CrystalField => paint(&mut w, LAYER_ICE, influence * 0.55),
            Biome::MossHollow => paint(&mut w, LAYER_MOSS, influence * 0.50),
            Biome::IceSheet => paint(&mut w, LAYER_ICE, influence * 0.35),
            Biome::Camp => paint(&mut w, LAYER_GRAVEL, influence * 0.18),
        }
    }
    let known_thermal = regions.iter().any(|region| {
        region.biome == Biome::VentField && p.distance(region.center) < region.radius * 1.4
    });
    if known_thermal && landform.thermal_exposure > 0.0 {
        let flooded = fields.iter().any(|field| {
            field.region.biome == Biome::VentField
                && field.state == 3
                && p.distance(field.region.center) < field.region.radius * 1.2
        });
        paint(&mut w, LAYER_ROCK, landform.thermal_exposure * 0.85);
        if !flooded {
            paint(&mut w, LAYER_VENT, landform.thermal_fracture * 0.35);
        }
    }
    if knowledge.vent {
        paint(&mut w, LAYER_VENT, landform.vent_seam * 0.75);
    }
    if knowledge.glacier && landform.glacier_height > 0.0 {
        let face = (landform.glacier_exposure * 0.83
            + smooth(2.0, 14.0, landform.glacier_height) * 0.24)
            .clamp(0.0, 0.95);
        paint(&mut w, LAYER_ROCK, face * (1.0 - landform.glacier_cap));
        paint(&mut w, LAYER_ICE, face * landform.glacier_cap);
    }
    // Warm ground: known vent, moss and camp zones and the valley between
    // them are thawed ochre with moss breaks, not snow. Snow and scoured ice
    // turn to ground; rock keeps its faces. Every term stays inside the
    // incremental update's zone reach (2.6 radii + 6 m).
    let mut warm = 0.0_f32;
    let mut mossy = 0.0_f32;
    for (index, region) in regions.iter().enumerate() {
        if !matches!(
            region.biome,
            Biome::VentField | Biome::MossHollow | Biome::Camp
        ) {
            continue;
        }
        // Lobed edge: low ground stays warm further out, and two noise
        // bands keep the rim from reading as the zone's circle.
        let boundary = (p.x * 0.041 + p.y * 0.017).sin() * 0.16
            + (p.y * 0.063 - p.x * 0.029).cos() * 0.10
            + (p.x * 0.13 + (p.y * 0.05).sin() * 2.0).sin() * 0.05
            + (geometry.height * 0.04).clamp(-0.12, 0.12);
        // The camp apron is a smaller clearing than the thawed biomes.
        let scale = if region.biome == Biome::Camp {
            rules.camp_apron
        } else {
            1.0
        };
        let d = p.distance(region.center) / (region.radius.max(1.0) * scale) + boundary;
        // The camp apron feathers out over a wider band than the biomes.
        let (inner, outer) = if region.biome == Biome::Camp {
            (rules.warm_reach.x * 0.7, rules.warm_reach.y)
        } else {
            (rules.warm_reach.x, rules.warm_reach.y)
        };
        let reach = (1.0 - smooth(inner, outer, d)) * ceiling(index);
        warm = warm.max(reach);
        if region.biome == Biome::MossHollow {
            mossy = mossy.max(reach);
        }
    }
    // The valleys between warm zones and the camp. The update path treats
    // a change in the known warm zones as a full rebuild (TerrainGlobals).
    let floor_of = |index: usize| floors.get(index).copied().unwrap_or(0.0);
    if rules.warm_valley.y > 0.0
        && let Some((camp_index, camp)) = regions
            .iter()
            .enumerate()
            .find(|(_, r)| r.biome == Biome::Camp)
    {
        for (index, region) in regions
            .iter()
            .enumerate()
            .filter(|(_, r)| matches!(r.biome, Biome::VentField | Biome::MossHollow))
        {
            let (a, b) = (region.center, camp.center);
            let ab = b - a;
            let t = ((p - a).dot(ab) / ab.length_squared().max(1.0)).clamp(0.0, 1.0);
            let width = region.radius.max(camp.radius).max(1.0);
            let wobble = (p.x * 0.047 - p.y * 0.031).sin() * 0.18
                + (geometry.height * 0.04).clamp(-0.15, 0.15);
            let d = p.distance(a + ab * t) / width + wobble;
            // The valley floor runs from the zone's floor down to the camp's.
            let floor = floor_of(index) + (floor_of(camp_index) - floor_of(index)) * t;
            let above = 1.0
                - smooth(
                    rules.warm_ceiling.x,
                    rules.warm_ceiling.y,
                    geometry.height - floor,
                );
            let reach = (1.0 - smooth(rules.warm_valley.x, rules.warm_valley.y, d)) * above;
            warm = warm.max(reach);
            if region.biome == Biome::MossHollow {
                mossy = mossy.max(reach * 0.6);
            }
        }
    }
    if warm > 0.0 {
        let cold = w[LAYER_SNOW] + w[LAYER_ICE];
        w[LAYER_SNOW] *= 1.0 - warm;
        w[LAYER_ICE] *= 1.0 - warm;
        let freed = cold * warm;
        w[LAYER_VENT] += freed;
        // Lichen and moss break the warm ochre in grouped patches: blobs from
        // two warped sine products, denser round the hollow.
        let blob = ((p.x * 0.085 + (p.y * 0.047).sin() * 2.0).sin()
            * (p.y * 0.078 + (p.x * 0.061).sin() * 2.0).sin())
            * 0.5
            + 0.5;
        let patches = smooth(rules.moss_patch.x, rules.moss_patch.y, blob);
        let breaks = (patches * (0.55 + mossy * 0.45)).min(0.9) * warm;
        let moved = w[LAYER_VENT] * breaks;
        w[LAYER_VENT] -= moved;
        w[LAYER_MOSS] += moved;
    }
    // Terrain states in current sight.
    for field in fields {
        let reach = field_reach(p, field);
        if reach <= 0.0 {
            continue;
        }
        // A recorded thaw clears cold layers instead of merely tinting them
        // wet. Only fields currently in sight reach this function.
        let melt = match field.state {
            1 => reach * (field.thaw_step as f32 / 10.0).clamp(0.0, 0.75),
            2..=4 => reach,
            _ => 0.0,
        };
        let removed = (w[LAYER_SNOW] + w[LAYER_ICE]) * melt;
        w[LAYER_SNOW] *= 1.0 - melt;
        w[LAYER_ICE] *= 1.0 - melt;
        w[LAYER_GRAVEL] += removed * 0.6;
        w[LAYER_WET] += removed * 0.4;
        // Observed extraction scars use the existing sediment surface.
        // Their extent comes from a quantized public pollution reading.
        paint(
            &mut w,
            LAYER_WET,
            reach * field.pollution_step as f32 / 10.0 * 0.4,
        );
        match field.state {
            1 => paint(
                &mut w,
                LAYER_WET,
                reach * (0.30 + field.thaw_step as f32 * 0.04),
            ),
            2 => match field.region.biome {
                Biome::VentField => {
                    paint(&mut w, LAYER_WET, reach * 0.35);
                    paint(&mut w, LAYER_VENT, reach * 0.45);
                }
                Biome::MossHollow => {
                    paint(&mut w, LAYER_WET, reach * 0.30);
                    paint(&mut w, LAYER_MOSS, reach * 0.55);
                }
                _ => paint(&mut w, LAYER_WET, reach * 0.70),
            },
            3 => paint(&mut w, LAYER_WET, reach * 0.95),
            // Dark wet soil with some moss: the folds stand on it.
            4 => {
                paint(&mut w, LAYER_MOSS, reach * 0.55);
                paint(&mut w, LAYER_WET, reach * 0.55);
            }
            _ => {}
        }
    }
    paint(&mut w, LAYER_GRAVEL, knowledge.precinct * 0.85);
    paint(&mut w, LAYER_MOSS, knowledge.grove * 0.85);
    // Public route work: the formed cut beside route 0 and its banks. The
    // tread itself is shaped per fragment from the route-distance image.
    paint(&mut w, LAYER_GRAVEL, profile.approach * 0.45);
    paint(&mut w, LAYER_GRAVEL, profile.shoulder * 0.15);
    paint(&mut w, LAYER_ROCK, profile.bank * 0.10);
    (
        [w[LAYER_ROCK], w[LAYER_GRAVEL], w[LAYER_SNOW], w[LAYER_ICE]],
        [w[LAYER_WET], w[LAYER_MOSS], w[LAYER_VENT], baked_cavity],
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    fn flat() -> SplatGeometry {
        SplatGeometry {
            normal: Vec3::Y,
            height: 4.0,
            curvature: 0.0,
        }
    }

    fn open_profile() -> CorridorProfile {
        CorridorProfile {
            height: 0.0,
            tread: 0.0,
            shoulder: 0.0,
            bank: 0.0,
            approach: 0.0,
        }
    }

    fn moss(center: Vec2) -> Region {
        Region {
            zone: 5,
            center,
            radius: 20.0,
            biome: Biome::MossHollow,
        }
    }

    #[test]
    fn weights_sum_to_one() {
        let region = moss(Vec2::ZERO);
        let field = SplatField {
            region: region.clone(),
            state: 3,
            thaw_step: 0,
            pollution_step: 0,
        };
        let (a, b) = weights(
            Vec2::new(4.0, 2.0),
            flat(),
            open_profile(),
            SplatLandform::default(),
            SplatKnowledge::default(),
            &[region],
            &[],
            &[field],
            &SplatRules::default(),
            1.0,
        );
        let sum: f32 = a.iter().sum::<f32>() + b[0] + b[1] + b[2];
        assert!((sum - 1.0).abs() < 1e-4, "{sum}");
    }

    #[test]
    fn unknown_biome_and_unseen_state_leave_no_material() {
        let p = Vec2::new(3.0, -2.0);
        let rules = SplatRules::default();
        let unknown = weights(
            p,
            flat(),
            open_profile(),
            SplatLandform::default(),
            SplatKnowledge::default(),
            &[],
            &[],
            &[],
            &rules,
            1.0,
        );
        let region = moss(Vec2::ZERO);
        let known = weights(
            p,
            flat(),
            open_profile(),
            SplatLandform::default(),
            SplatKnowledge::default(),
            std::slice::from_ref(&region),
            &[],
            &[],
            &rules,
            1.0,
        );
        // Moss and wet ground appear only once the zone is known and its
        // state is in sight.
        assert_eq!(unknown.1[1], 0.0);
        assert!(known.1[1] > 0.3);
        assert_eq!(known.1[0], 0.0);
        let seen = weights(
            p,
            flat(),
            open_profile(),
            SplatLandform::default(),
            SplatKnowledge::default(),
            std::slice::from_ref(&region),
            &[],
            &[SplatField {
                region: region.clone(),
                state: 3,
                thaw_step: 0,
                pollution_step: 0,
            }],
            &rules,
            1.0,
        );
        assert!(seen.1[0] > 0.5);
    }

    #[test]
    fn known_warm_zones_carry_no_snow_but_unknown_ones_do() {
        let vent = Region {
            zone: 1,
            center: Vec2::ZERO,
            radius: 20.0,
            biome: Biome::VentField,
        };
        let at = |regions: &[Region]| {
            weights(
                Vec2::new(12.0, 5.0),
                flat(),
                open_profile(),
                SplatLandform::default(),
                SplatKnowledge::default(),
                regions,
                &[],
                &[],
                &SplatRules::default(),
                1.0,
            )
        };
        assert!(at(&[]).0[2] > 0.5);
        let (a, b) = at(std::slice::from_ref(&vent));
        assert_eq!(a[2], 0.0);
        // Warm ground is ochre with moss and lichen patches.
        assert!(b[1] + b[2] > 0.5, "ochre ground {b:?}");
    }

    #[test]
    fn isolated_heat_does_not_repaint_the_ice_between_sites() {
        let sites = [
            Region {
                zone: 100,
                center: Vec2::ZERO,
                radius: 46.,
                biome: Biome::Camp,
            },
            Region {
                zone: 107,
                center: Vec2::new(-355., 0.),
                radius: 46.,
                biome: Biome::VentField,
            },
        ];
        let at = |regions: &[Region], rules: &SplatRules| {
            weights(
                Vec2::new(-152., 0.),
                flat(),
                open_profile(),
                SplatLandform::default(),
                SplatKnowledge::default(),
                regions,
                &[],
                &[],
                rules,
                1.,
            )
        };
        let isolated = SplatRules {
            warm_valley: Vec2::ZERO,
            ..Default::default()
        };
        assert_eq!(at(&sites[..1], &isolated), at(&sites, &isolated));
        assert_ne!(at(&sites, &SplatRules::default()), at(&sites, &isolated));
    }

    #[test]
    fn ridges_scour_to_rock_and_hollows_close_the_cavity() {
        let rules = SplatRules::default();
        // A ridge flank: steep enough that no snow mantle forms.
        let ridge = SplatGeometry {
            curvature: 1.5,
            normal: Vec3::new(0.0, 0.78, 0.63).normalize(),
            ..flat()
        };
        let (a, _) = weights(
            Vec2::ZERO,
            ridge,
            open_profile(),
            SplatLandform::default(),
            SplatKnowledge::default(),
            &[],
            &[],
            &[],
            &rules,
            1.0,
        );
        assert!(a[0] > 0.3);
        assert!(cavity(-3.0, &rules) < 0.3);
        assert_eq!(cavity(1.0, &rules), 1.0);
    }
}
