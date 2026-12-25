//! Crystal that melts as the ground warms.
//!
//! The clusters and the worked face at a site slump toward the ground as its
//! thaw nears the level the crystal melts at, and nothing is left of them once
//! it gets there. How far along a site is comes from the panel that says "Crystal
//! melts in 21 s", so the world and the label always agree.

use std::collections::HashMap;

use bevy::prelude::*;

/// How far each site's thaw has come toward melting its crystal, by zone: 0
/// is frozen, 1 is gone. Written by the seat's panels from what the seat has
/// seen. A view without them never melts anything.
#[derive(Resource, Default, Debug, PartialEq)]
pub(crate) struct Melting(pub(crate) HashMap<u32, f32>);

/// The slump begins this far along.
const FROM: f32 = 0.45;

impl Melting {
    /// The share of its height a crystal at `zone` still has, 1 to 0.
    pub(crate) fn left(&self, zone: u32) -> f32 {
        let Some(along) = self.0.get(&zone) else {
            return 1.0;
        };
        let slump = ((along - FROM) / (1.0 - FROM)).clamp(0.0, 1.0);
        1.0 - slump.powf(1.4)
    }
}

/// How a piece with this share left is scaled: it loses its height first and
/// keeps a wider foot, as melting ice does.
pub(super) fn slump(left: f32) -> Vec3 {
    let wide = 0.45 + 0.55 * left.sqrt();
    // Never quite flat: a zero scale has no normals.
    if left > 0.0 {
        Vec3::new(wide, left.max(0.02), wide)
    } else {
        Vec3::splat(0.001)
    }
}

/// A site's loose shards share one mesh, so they go down into the ground
/// together. False for dressing that holds more than crystal.
#[derive(Component)]
pub(super) struct Sinks(pub(super) bool);

/// Deep enough to bury the tallest shard.
const SHARD: f32 = 4.0;

pub(super) fn sink_shards(
    melting: Res<Melting>,
    mut shards: Query<(&super::iso_dressing::DressingZone, &Sinks, &mut Transform)>,
) {
    for (zone, _, mut at) in shards.iter_mut().filter(|(_, sinks, _)| sinks.0) {
        let down = (melting.left(zone.zone()) - 1.0) * SHARD;
        if at.translation.y != down {
            at.translation.y = down;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn crystal_slumps_as_its_site_warms_and_is_gone_at_the_melting_level() {
        let mut melting = Melting::default();
        assert_eq!(melting.left(4), 1.0);
        let mut last = 1.0;
        for step in 0..=120 {
            let along = step as f32 / 100.0;
            melting.0.insert(4, along);
            let left = melting.left(4);
            assert!(left <= last);
            assert_eq!(left == 1.0, along <= FROM);
            assert_eq!(left == 0.0, along >= 1.0);
            last = left;
        }
        assert_eq!(slump(1.0), Vec3::ONE);
        assert!(slump(0.3).y < slump(0.3).x);
        assert_eq!(melting.left(5), 1.0);
    }
}
