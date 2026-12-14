//! Continuous outboard rock strata sampled by the ground mesh and visible
//! actors. Placement depends only on the public map and stays flat at routes
//! and work sites. It does not use a seat's hidden terrain or resources.

use bevy::prelude::*;

use crate::replay::{MapData, Zone};

use super::{iso_corridor, iso_rime_region};

fn shelf_axis(p: Vec2) -> f32 {
    p.x * 0.42 + p.y * 0.65 - 15.0
        + (p.x * 0.020 + p.y * 0.017).sin() * 17.0
        + (p.x * 0.041 - p.y * 0.013).cos() * 6.0
}

fn smooth(a: f32, b: f32, v: f32) -> f32 {
    let t = ((v - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Small top-view relief bake from Poly Haven's CC0 rock_face_01 source. Its
/// broad tilt was removed during baking; the existing pressure front still
/// supplies the parent slope and this sample only breaks up its surface.
fn scan_relief(u: f32, v: f32) -> f32 {
    const SIZE: usize = 64;
    const DATA: &[u8; SIZE * SIZE] = include_bytes!("../../assets/mesh/rock_face_01_relief_64.bin");
    let x = u.clamp(0.0, 1.0) * (SIZE - 1) as f32;
    let y = v.clamp(0.0, 1.0) * (SIZE - 1) as f32;
    let ix = x.floor() as usize;
    let iy = y.floor() as usize;
    let next_x = (ix + 1).min(SIZE - 1);
    let next_y = (iy + 1).min(SIZE - 1);
    let sample = |x: usize, y: usize| DATA[y * SIZE + x] as f32 / 255.0;
    let lower = sample(ix, iy) * (1.0 - x.fract()) + sample(next_x, iy) * x.fract();
    let upper = sample(ix, next_y) * (1.0 - x.fract()) + sample(next_x, next_y) * x.fract();
    lower * (1.0 - y.fract()) + upper * y.fract()
}

/// Front depth from a CC0 Coastal Cliff 01 scan, rasterized without its open
/// crop boundary. It displaces only the interior of the authored thermal
/// height field; the public terrain triangles supply the clean seam.
fn coastal_depth(u: f32, v: f32) -> f32 {
    const WIDTH: usize = 128;
    const HEIGHT: usize = 48;
    const DATA: &[u8; WIDTH * HEIGHT * 4] =
        include_bytes!("../../assets/mesh/coastal_thermal_depth_128x48.bin");
    let x = u.clamp(0.0, 1.0) * (WIDTH - 1) as f32;
    let y = v.clamp(0.0, 1.0) * (HEIGHT - 1) as f32;
    let ix = x.floor() as usize;
    let iy = y.floor() as usize;
    let sample = |x: usize, y: usize| {
        let at = (y * WIDTH + x) * 4;
        f32::from_le_bytes(DATA[at..at + 4].try_into().expect("coastal depth sample"))
    };
    let a = sample(ix, iy).lerp(sample((ix + 1).min(WIDTH - 1), iy), x.fract());
    let b = sample(ix, (iy + 1).min(HEIGHT - 1)).lerp(
        sample((ix + 1).min(WIDTH - 1), (iy + 1).min(HEIGHT - 1)),
        x.fract(),
    );
    a.lerp(b, y.fract())
}

fn route_distance(p: Vec2, map: &MapData) -> f32 {
    map.routes
        .iter()
        .map(|route| {
            let a = Vec2::from(route.a);
            let b = Vec2::from(route.b);
            let delta = b - a;
            let t = ((p - a).dot(delta) / delta.length_squared().max(0.01)).clamp(0.0, 1.0);
            p.distance(a + delta * t)
        })
        .fold(f32::MAX, f32::min)
}

// These authored landforms belong to the reference map. Zone names are not
// sent to a restricted seat, while IDs and positions are part of its public
// map. Require both so a different map does not acquire this art by accident.
fn public_site(map: &MapData, id: u32, at: Vec2) -> Option<&Zone> {
    map.zones
        .iter()
        .find(|zone| zone.id == id && Vec2::new(zone.x, zone.y).distance(at) < 0.25)
}

pub(crate) fn rime_glass_sites(map: &MapData) -> Option<(&Zone, &Zone)> {
    Some((
        public_site(map, 3, Vec2::new(90.0, 30.0))?,
        public_site(map, 4, Vec2::new(180.0, 30.0))?,
    ))
}

pub(crate) fn moss_vent_sites(map: &MapData) -> Option<(&Zone, &Zone)> {
    Some((
        public_site(map, 5, Vec2::new(0.0, -90.0))?,
        public_site(map, 6, Vec2::new(70.0, -140.0))?,
    ))
}

/// Match the skyline and rock beds to the public footprint of a survey.
/// A narrow traverse follows a high ridge. A station at the mouth of two
/// converging slopes looks into a valley. Enclosed camps are sheltered on
/// the east side of the range. The original sculpted sites retain their
/// authored profile. No resource, discovery, weather or seed is consulted.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Landscape {
    Original,
    Bowl,
    Ridge,
    Valley,
    Sheltered,
    Exposed,
}

pub(super) fn landscape(map: &MapData) -> Landscape {
    if rime_glass_sites(map).is_some() || moss_vent_sites(map).is_some() {
        return Landscape::Original;
    }
    let Some(camp) = map.zones.iter().find(|z| z.is_outpost) else {
        return Landscape::Original;
    };
    let mut lo = Vec2::ZERO;
    let mut hi = Vec2::ZERO;
    for zone in &map.zones {
        let delta = Vec2::new(zone.x - camp.x, zone.y - camp.y);
        lo = lo.min(delta);
        hi = hi.max(delta);
    }
    let span = hi - lo;
    if span.max_element() < 125.0 {
        Landscape::Original
    } else if span.max_element() < 200.0 {
        Landscape::Bowl
    } else if span.max_element() > 3.0 * span.min_element() {
        Landscape::Ridge
    } else if (lo.abs().min(hi) / span).max_element() < 0.15 {
        Landscape::Valley
    } else if hi.x > -lo.x {
        Landscape::Sheltered
    } else {
        Landscape::Exposed
    }
}

pub(crate) fn is_rime_glass_zone(map: &MapData, id: u32) -> bool {
    rime_glass_sites(map).is_some_and(|(rime, glass)| id == rime.id || id == glass.id)
}

/// One public pressure front runs from Rime Shelf past Glass Basin. Its
/// terraced face, eroded heel and buried crest share a height field with
/// actor feet and route geometry. The seat map withholds zone names, so this
/// authored field identifies the reference layout by public zone IDs and
/// positions. No hidden zone state or node position controls the field.
pub(crate) fn glacial_strata(p: Vec2, map: &MapData) -> (f32, f32, f32) {
    let Some((rime, glass)) = rime_glass_sites(map) else {
        return (0.0, 0.0, 0.0);
    };
    let a = Vec2::new(rime.x, rime.y);
    let axis = Vec2::new(glass.x, glass.y) - a;
    if axis.length() < 35.0 {
        return (0.0, 0.0, 0.0);
    }
    let forward = axis.normalize();
    let side = Vec2::new(-forward.y, forward.x);
    let local = p - a;
    let along = local.dot(forward);
    let across = local.dot(side);
    // The front enters diagonally through a broad, broken shoulder. A
    // narrow constant-along onset made a vertical slice across the map.
    let inlet = -4.0 + (across * 0.043).sin() * 9.0 + (across * 0.097 + 1.2).sin() * 4.0;
    let reach = smooth(inlet, inlet + 73.0, along)
        * (1.0 - smooth(139.0, 196.0, along))
        * smooth(-174.0, -125.0, across);
    if across > 48.0 {
        return (0.0, 0.0, 0.0);
    }
    // One broken pressure line joins the sites, but its scallops and a low
    // saddle at their midpoint prevent two copies of the same cliff.
    let wander = (along * 0.057).sin() * 5.5
        + (along * 0.127 + 1.2).sin() * 2.6
        + (p.x * 0.035 - p.y * 0.049).cos() * 1.5;
    let distance = -across - wander;
    let steps = smooth(17.0, 24.0, distance) * 0.29
        + smooth(28.0, 35.0, distance) * 0.37
        + smooth(40.0, 49.0, distance) * 0.34;
    let bury = 1.0 - smooth(78.0, 155.0, distance);
    let saddle = 1.0 - (1.0 - smooth(18.0, 45.0, (along - 47.0).abs())) * 0.31;
    let glass_rise = smooth(42.0, 102.0, along) * 4.8;
    let shear = ((along * 0.195 - distance * 0.033).sin() * 0.5 + 0.5).powf(8.0);
    let joints = ((along * 0.41 + distance * 0.069).sin() * 0.5 + 0.5).powf(11.0);
    let crest = (22.0 + glass_rise + (along * 0.045).sin() * 2.5 - shear * 5.0 - joints * 2.3)
        * steps
        * bury
        * reach
        * saddle;
    let toe = smooth(9.0, 16.0, distance)
        * (1.0 - smooth(25.0, 37.0, distance))
        * (0.9 + (along * 0.24).sin().abs() * 2.1)
        * reach;
    let clearance = smooth(12.0, 30.0, route_distance(p, map));
    let (scan_height, scan_exposure) = {
        let mask = smooth(8.0, 30.0, along)
            * (1.0 - smooth(105.0, 150.0, along))
            * smooth(15.0, 30.0, distance)
            * (1.0 - smooth(59.0, 92.0, distance));
        let relief = scan_relief((along - 5.0) / 135.0, (distance - 10.0) / 82.0);
        // A lower Rime shoulder meets the existing pressure face. Both
        // pieces sample the same public height field, with broad falloffs
        // that bury their edges in the surrounding ground.
        let rime_shoulder = smooth(-23.0, -1.0, along)
            * (1.0 - smooth(57.0, 94.0, along))
            * smooth(5.0, 21.0, distance)
            * (1.0 - smooth(52.0, 87.0, distance));
        let shoulder_relief = scan_relief((along + 12.0) / 110.0, (distance + 2.0) / 78.0);
        let rise = 11.0 * (1.0 - smooth(0.0, 23.0, (along - 6.0).abs()))
            + 15.0 * (1.0 - smooth(0.0, 22.0, (along - 30.0).abs()))
            + 8.0 * (1.0 - smooth(0.0, 19.0, (along - 54.0).abs()));
        let faults = ((along * 0.29 - distance * 0.038).sin() * 0.5 + 0.5).powf(10.0) * 4.1;
        let lower_ledge = smooth(15.0, 19.0, distance)
            * (1.0 - smooth(28.0, 36.0, distance))
            * (1.0 - smooth(31.0, 57.0, (along - 18.0).abs()))
            * 8.1;
        let upper_ledge = smooth(33.0, 38.0, distance)
            * (1.0 - smooth(47.0, 56.0, distance))
            * (1.0 - smooth(22.0, 43.0, (along - 41.0).abs()))
            * 5.8;
        let erosion_cut = smooth(9.0, 22.0, along)
            * (1.0 - smooth(51.0, 72.0, along))
            * smooth(23.0, 29.0, distance)
            * (1.0 - smooth(42.0, 53.0, distance))
            * 5.2;
        let talus = smooth(5.0, 10.0, distance)
            * (1.0 - smooth(17.0, 27.0, distance))
            * (1.4 + (along * 0.27).sin().abs() * 2.8);
        (
            (6.0 + (relief - 0.416) * 20.0) * mask * reach * saddle
                + (9.0 + rise - faults + lower_ledge + upper_ledge - erosion_cut
                    + talus
                    + (shoulder_relief - 0.416) * 9.0)
                    * rime_shoulder,
            mask * 0.30 + rime_shoulder * (0.47 + lower_ledge * 0.018 + upper_ledge * 0.017),
        )
    };
    let height = (crest + toe + scan_height) * clearance;
    let exposed = ((steps * bury * 0.76 + toe * 0.08) * reach * saddle + scan_exposure) * clearance;
    let ice_cap =
        smooth(35.0, 62.0, distance) * bury * reach * clearance * (1.0 - scan_exposure * 1.4);
    (height, exposed.clamp(0.0, 1.0), ice_cap.clamp(0.0, 1.0))
}

/// Public geology along the Moss-to-Vent approach. The floor, scarp, and
/// sediment shoulder are one height field, sampled by both the ground mesh
/// and `visible_ground_height`. Its placement uses public map sites;
/// no resource, terrain-state, or fog information enters the field.
pub(crate) fn vent_strata(p: Vec2, map: &MapData) -> (f32, f32) {
    let Some((moss, vent)) = moss_vent_sites(map) else {
        return (0.0, 0.0);
    };
    let a = Vec2::new(moss.x, moss.y);
    let b = Vec2::new(vent.x, vent.y);
    let axis = b - a;
    let length = axis.length();
    if length < 20.0 {
        return (0.0, 0.0);
    }
    let forward = axis / length;
    let side = Vec2::new(-forward.y, forward.x);
    let local = p - a;
    let along = local.dot(forward) / length;
    let across = local.dot(side);
    let reach = smooth(0.04, 0.29, along) * (1.0 - smooth(1.24, 1.61, along));
    if reach <= 0.0 || across.abs() > 112.0 {
        return (0.0, 0.0);
    }

    // Bands wander together rather than forming parallel extruded strips.
    // The short faults run down the face; broad backing slopes bury both
    // ends in the surrounding terrain.
    let wander = (along * 10.7).sin() * 3.8
        + (along * 22.1 + 0.8).sin() * 1.6
        + (p.x * 0.052 + p.y * 0.031).sin() * 1.3;
    let bank_distance = -across - wander;
    // Three staggered face breaks leave narrow ledges for scree. A single
    // continuous ramp produced the smooth olive terrace in the first trial.
    let front = smooth(13.0, 18.0, bank_distance) * 0.33
        + smooth(20.0, 25.0, bank_distance) * 0.37
        + smooth(29.0, 35.0, bank_distance) * 0.30;
    let rear = 1.0 - smooth(48.0, 91.0, bank_distance);
    let face = front * rear * reach;
    let rill = ((along * 25.0 + bank_distance * 0.042).sin() * 0.5 + 0.5).powf(5.0);
    let broken = (along * 17.7 + bank_distance * 0.025).sin() * 2.1;
    let joint = ((along * 41.0 - bank_distance * 0.083).sin() * 0.5 + 0.5).powf(10.0);
    let main_height = (21.0 + broken - 4.2 * rill - 2.2 * joint) * face;

    // Detached blocks settle into the foot of the face without introducing
    // another render mesh. These shallow cuts stop before the public tread.
    let talus_mask =
        smooth(10.0, 15.0, bank_distance) * (1.0 - smooth(20.0, 30.0, bank_distance)) * reach;
    let rubble = ((along * 67.0 + bank_distance * 0.34).sin()
        * (along * 51.0 - bank_distance * 0.55).cos())
    .abs()
    .powf(1.8);
    let talus_height = (0.4 + rubble * 1.65) * talus_mask;

    // A smaller opposite bank keeps the passage from looking like a single
    // wall laid on a flat plane. Its toe begins beyond the playable lane.
    let opposite = across + wander * 0.35;
    let small_bank = smooth(20.0, 39.0, opposite) * (1.0 - smooth(57.0, 100.0, opposite)) * reach;
    let small_height = (7.0 + (along * 14.3).sin() * 1.6) * small_bank;
    let route_clear = smooth(10.0, 23.0, route_distance(p, map));
    let height = (main_height + small_height + talus_height) * route_clear;
    let exposure = (front * rear * 0.67
        + smooth(0.07, 0.72, front) * (1.0 - smooth(0.78, 1.0, front)) * rear * 0.4
        + small_bank * 0.26
        + talus_mask * (0.16 + rubble * 0.24))
        * reach
        * route_clear;
    (height, exposure.clamp(0.0, 1.0))
}

/// A narrow thermal seam cut into the public scarp. Only the known Vent
/// region may color it; this geometric mask alone cannot reveal terrain or
/// resources in a focused seat.
pub(crate) fn vent_seam(p: Vec2, map: &MapData) -> f32 {
    let Some((moss, vent)) = moss_vent_sites(map) else {
        return 0.0;
    };
    let a = Vec2::new(moss.x, moss.y);
    let axis = Vec2::new(vent.x, vent.y) - a;
    let forward = axis.normalize_or_zero();
    let side = Vec2::new(-forward.y, forward.x);
    let along = (p - a).dot(forward) / axis.length().max(1.0);
    let across = (p - a).dot(side);
    let wander = (along * 10.7).sin() * 3.8
        + (along * 22.1 + 0.8).sin() * 1.6
        + (p.x * 0.052 + p.y * 0.031).sin() * 1.3;
    let face_distance = -across - wander;
    let line = (face_distance - 20.0 - (along * 23.0).sin() * 2.0).abs();
    let reach = smooth(0.62, 0.76, along) * (1.0 - smooth(1.13, 1.31, along));
    let fracture = ((along * 43.0).sin() * 0.5 + 0.5).powf(1.4);
    (1.0 - smooth(1.1, 5.0, line)) * reach * (0.28 + fracture * 0.52)
}

/// Low, connected basalt relief around the named public thermal flats. The
/// terrain mesh and actor feet both sample this function through mass_height.
/// A seat learns the thermal site only when it knows a geothermal node there.
pub(crate) fn thermal_scar(p: Vec2, map: &MapData) -> (f32, f32, f32) {
    let mut height = 0.0_f32;
    let mut exposure = 0.0_f32;
    let mut fracture = 0.0_f32;
    let thermal_site = |zone: &crate::replay::Zone, id: u32| {
        zone.id == id
            && map
                .resources
                .iter()
                .any(|node| node.zone_id == zone.id && node.resource_type == "geothermal_ore")
    };
    if let (Some(ember), Some(cinder)) = (
        map.zones.iter().find(|zone| thermal_site(zone, 1)),
        map.zones.iter().find(|zone| thermal_site(zone, 2)),
    ) {
        let a = Vec2::new(ember.x, ember.y);
        let b = Vec2::new(cinder.x, cinder.y);
        let axis = b - a;
        let length = axis.length();
        if length > 20.0 && p.distance((a + b) * 0.5) < length * 0.75 + 90.0 {
            let forward = axis / length;
            let mut side = Vec2::new(-forward.y, forward.x);
            if let Some(station) = map.zones.iter().find(|zone| zone.is_outpost) {
                let station_side = Vec2::new(station.x, station.y) - (a + b) * 0.5;
                if station_side.dot(side) > 0.0 {
                    side = -side;
                }
            }
            let d = p - a;
            let along = d.dot(forward) / length;
            let across = d.dot(side);
            let reach = smooth(-0.34, -0.10, along) * (1.0 - smooth(1.10, 1.36, along));
            if reach > 0.0 {
                let wander =
                    (along * 10.9).sin() * 2.7 + (along * 23.2 + across * 0.04).sin() * 1.2;
                let outer_raw = across + wander;
                let inner = -across + wander * 0.45;
                let base_face = smooth(12.0, 17.0, outer_raw) * 0.42
                    + smooth(21.0, 27.0, outer_raw) * 0.36
                    + smooth(31.0, 38.0, outer_raw) * 0.22;
                let scan_window = smooth(-0.29, -0.16, along)
                    * (1.0 - smooth(0.31, 0.49, along))
                    * smooth(9.0, 15.0, outer_raw)
                    * (1.0 - smooth(40.0, 49.0, outer_raw));
                let depth = coastal_depth((along + 0.29) / 0.78, base_face);
                let outer = outer_raw + depth * 1.25 * scan_window;
                // Keep the total rise but concentrate it into three broken
                // rock faces. The scanned depth moves their edges sideways;
                // the original broad steps made a smooth dirt berm.
                let outer_face = (smooth(12.8, 14.4, outer) * 0.42
                    + smooth(23.0, 24.8, outer) * 0.36
                    + smooth(34.5, 36.4, outer) * 0.22)
                    * (1.0 - smooth(53.0, 84.0, outer));
                let inner_face = smooth(18.0, 26.0, inner) * (1.0 - smooth(46.0, 73.0, inner));
                let broken = (along * 27.0 + outer * 0.13).sin() * 1.25
                    + (along * 53.0 - outer * 0.23).sin() * 0.75
                    + (p.x * 0.31 + p.y * 0.21).sin() * 0.55;
                let route_clear = smooth(5.0, 13.0, route_distance(p, map));
                height += (18.0 + broken * 1.8) * outer_face * reach * route_clear;
                height += (8.5 + broken * 0.85) * inner_face * reach * route_clear;
                exposure = exposure.max((outer_face + inner_face * 0.7) * reach * route_clear);
                fracture =
                    fracture.max((1.0 - smooth(1.0, 4.0, (outer - 17.0).abs())) * reach * 0.65);
            }
        }
    }
    for (id, width, depth, angle) in [(1, 33.0, 27.0, -0.32_f32), (2, 29.0, 24.0, 0.43_f32)] {
        let Some(site) = map.zones.iter().find(|zone| thermal_site(zone, id)) else {
            continue;
        };
        let d = p - Vec2::new(site.x, site.y);
        if d.x.abs() > 50.0 || d.y.abs() > 50.0 {
            continue;
        }
        let axis = Vec2::from_angle(angle);
        let side = Vec2::new(-axis.y, axis.x);
        let along = d.dot(axis);
        let across = d.dot(side);
        let wander = (along * 0.13 + across * 0.065).sin() * 0.09
            + (along * 0.29 - across * 0.15).sin() * 0.04;
        let radius = Vec2::new(along / width, across / depth).length() + wander;
        let reach = 1.0 - smooth(0.62, 1.05, radius);
        if reach <= 0.0 {
            continue;
        }
        let beds = ((along * 0.21 + across * 0.08).sin() * (along * 0.10 - across * 0.19).cos())
            .abs()
            .powf(1.7);
        let route_clear = smooth(5.0, 13.0, iso_corridor::distance(p, map));
        height += (0.4 + beds * 2.35) * reach * route_clear;
        exposure = exposure.max(reach * route_clear);
        let crack_line = (along * 0.22 + across * 0.09 + (across * 0.22).sin() * 0.75)
            .sin()
            .abs();
        let crack = (1.0 - smooth(0.07, 0.22, crack_line)) * reach;
        fracture = fracture.max(crack);
    }
    (height, exposure, fracture)
}

/// The older outer ridge is zero near public sites, routes, and the glacier.
/// Vent strata use a narrower route clearance so their talus can reach the
/// shoulder while the tread remains level. Both fields use the public map
/// and share the ground height sampled by moving actors.
pub(crate) fn mass_height(p: Vec2, map: &MapData) -> f32 {
    if super::basin::matches(map) {
        return super::basin::relief(p, map, route_distance(p, map));
    }
    if rime_glass_sites(map).is_none() && moss_vent_sites(map).is_none() {
        return local_relief(p, map);
    }
    let vent = vent_strata(p, map).0;
    let glacier = glacial_strata(p, map).0;
    let thermal = thermal_scar(p, map).0;
    let authored = iso_rime_region::base_delta(p, map);
    let dark_field = 1.0 - smooth(-90.0, -30.0, shelf_axis(p));
    if dark_field <= 0.0 {
        return vent + glacier + thermal + authored;
    }
    let zone_distance = map
        .zones
        .iter()
        .map(|zone| p.distance(Vec2::new(zone.x, zone.y)))
        .fold(f32::MAX, f32::min);
    let clearance = smooth(61.0, 101.0, zone_distance) * smooth(45.0, 84.0, route_distance(p, map));
    if clearance <= 0.0 {
        return vent + glacier + thermal + authored;
    }
    // Three scales of relief follow the same warped fold axes. Narrow
    // channels cut downslope through both large ridges and their talus,
    // instead of overlaying a second terrain patch or prop mesh.
    let warp = (p.x * 0.010 + p.y * 0.007).sin() * 11.0 + (p.x * 0.019 - p.y * 0.013).sin() * 4.0;
    let long = (p.x + warp) * 0.025 - p.y * 0.018;
    let cross = (p.x - warp * 0.31) * 0.016 + p.y * 0.039;
    let ridge = long.sin().max(0.0).powf(2.5) * 20.0;
    let fractured = cross.sin().max(0.0).powi(4) * 6.0;
    let folded = ((p.x + warp) * 0.083 + p.y * 0.059).sin() * (p.x * 0.048 - p.y * 0.086).cos();
    let grain = folded.abs().powf(2.2) * 3.8;
    let channel_axis = (p.x + warp * 0.7) * 0.057 - p.y * 0.032;
    let channel = (1.0 - smooth(0.06, 0.34, channel_axis.sin().abs())) * 5.5;
    (9.0 + ridge + fractured + grain - channel).max(0.0) * dark_field * clearance
        + vent
        + glacier
        + thermal
        + authored
}

/// Reusable local relief for arbitrary public layouts. Every site gets a
/// pressure ridge, weathered shoulder, or shallow basin rim. Site IDs select
/// the stamp and its rotation; positions place it. Routes and station clearings
/// share the same sampler used by terrain vertices and actor contact.
fn local_relief(p: Vec2, map: &MapData) -> f32 {
    // Even a neighboring zone's stamp can reach the hangars. Ease all
    // ridges away from the station's footprint before taking their maximum.
    let mut route_clearance = smooth(12.0, 28.0, route_distance(p, map));
    if let Some(camp) = map.zones.iter().find(|zone| zone.is_outpost) {
        let offset = p - Vec2::new(camp.x, camp.y);
        if offset.abs().max_element() < 105.0 {
            let pad = |center: Vec2, half: Vec2| {
                let gap = ((offset - center).abs() - half).max(Vec2::ZERO);
                smooth(2.0, 25.0, gap.length())
            };
            let dormitory = pad(Vec2::new(-49., -37.), Vec2::new(16., 12.));
            let collector = pad(Vec2::new(60., -50.), Vec2::new(16., 12.));
            let turbine = pad(Vec2::new(24., 41.), Vec2::new(13., 12.));
            route_clearance *= dormitory.min(collector).min(turbine);
        }
    }
    if route_clearance == 0.0 {
        return 0.0;
    }
    map.zones
        .iter()
        .map(|zone| {
            let seed = zone.id.wrapping_mul(747796405).wrapping_add(2891336453);
            let angle = (seed & 65535) as f32 * std::f32::consts::TAU / 65536.0;
            let delta = p - Vec2::new(zone.x, zone.y);
            let along = delta.x * angle.cos() + delta.y * angle.sin();
            let across = -delta.x * angle.sin() + delta.y * angle.cos();
            let clear = smooth(34.0, 57.0, delta.length());
            let fade = 1.0 - smooth(85.0, 125.0, delta.length());
            let stamp = match seed % 3 {
                0 => (1.0 - (across / 28.0).abs()).max(0.0) * 25.0,
                1 => ((along * 0.049).sin().abs() * 14.0 + (across * 0.08).cos().max(0.0) * 5.0)
                    .max(0.0),
                _ => (1.0 - ((delta.length() - 75.0) / 25.0).abs()).max(0.0) * 18.0,
            };
            let erosion = 0.75 + 0.25 * (along * 0.11 + across * 0.037).sin().abs();
            stamp * erosion * clear * fade * route_clearance
        })
        .fold(0.0, f32::max)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Route, Zone};

    #[test]
    fn landscapes_follow_public_geometry_even_when_the_seat_hides_names() {
        let zone = |id, (x, y)| Zone {
            id,
            x,
            y,
            is_outpost: id == 100,
            terrain: None,
            name: String::new(),
        };
        for (a, b, expected) in [
            ((-60., -60.), (60., 60.), Landscape::Original),
            ((-70., -80.), (85., 72.), Landscape::Bowl),
            ((-301., -20.), (200., 34.), Landscape::Ridge),
            ((0., 210.), (260., 30.), Landscape::Valley),
            ((-80., -160.), (180., 150.), Landscape::Sheltered),
            ((-180., -160.), (80., 150.), Landscape::Exposed),
        ] {
            let mut map = MapData {
                zones: vec![zone(100, (0., 0.)), zone(107, a), zone(114, b)],
                routes: vec![],
                resources: vec![],
            };
            assert_eq!(landscape(&map), expected);
            map.zones.reverse();
            for site in &mut map.zones {
                site.name = "Basin".into();
                site.terrain = Some("thawed".into());
                site.x += 40.;
                site.y -= 11.;
            }
            assert_eq!(landscape(&map), expected);
        }
    }

    #[test]
    fn neighboring_ridges_leave_hangar_pads_clear() {
        let zone = |id, x, y| Zone {
            id,
            x,
            y,
            is_outpost: id == 100,
            terrain: None,
            name: String::new(),
        };
        let map = MapData {
            zones: vec![
                zone(100, 0., 0.),
                zone(107, -65., -75.),
                zone(114, 30., -87.),
            ],
            routes: vec![],
            resources: vec![],
        };
        for point in [
            Vec2::new(-60., -30.),
            Vec2::new(61., -55.),
            Vec2::new(20., 50.),
        ] {
            assert_eq!(mass_height(point, &map), 0.0);
        }
    }

    #[test]
    fn outboard_ridge_clears_public_sites_and_routes() {
        let map = MapData {
            zones: vec![
                Zone {
                    id: 0,
                    name: "station".into(),
                    x: 0.0,
                    y: 0.0,
                    is_outpost: false,
                    terrain: None,
                },
                Zone {
                    id: 1,
                    name: "field".into(),
                    x: -80.0,
                    y: 0.0,
                    is_outpost: false,
                    terrain: None,
                },
            ],
            routes: vec![Route {
                id: None,
                a: [0.0, 0.0],
                b: [-80.0, 0.0],
                length: None,
            }],
            resources: vec![],
        };
        for point in [Vec2::ZERO, Vec2::new(-80.0, 0.0), Vec2::new(-40.0, 0.0)] {
            assert_eq!(mass_height(point, &map), 0.0);
        }
        assert!((-120..120).any(|y| mass_height(Vec2::new(-100.0, y as f32), &map) > 5.0));
        assert_eq!(mass_height(Vec2::new(180.0, 180.0), &map), 0.0);
    }
}
