//! Public placement shared by the authored transect and its vegetation gap.

use bevy::prelude::*;

use crate::replay::Replay;

use super::regions::{Biome, Region};

#[derive(Clone, Copy)]
pub(super) struct TransectPlacement {
    pub camp: Vec2,
    pub frontier: Vec2,
    pub direction: Vec2,
    pub side: Vec2,
    pub angle: f32,
    pub crawler: Vec2,
    pub frontier_zone: u32,
}

pub(super) fn public_transect(replay: &Replay, regions: &[Region]) -> Option<TransectPlacement> {
    let camp = regions.iter().find(|r| r.biome == Biome::Camp)?;
    let frontier = regions.iter().find(|r| r.biome == Biome::MossHollow)?;
    let route_exists = replay.map.routes.iter().any(|route| {
        let a = Vec2::from(route.a);
        let b = Vec2::from(route.b);
        (a.distance(camp.center) < 0.5 && b.distance(frontier.center) < 0.5)
            || (b.distance(camp.center) < 0.5 && a.distance(frontier.center) < 0.5)
    });
    if !route_exists {
        return None;
    }
    let direction = (frontier.center - camp.center).normalize_or_zero();
    let side = Vec2::new(-direction.y, direction.x);
    Some(TransectPlacement {
        camp: camp.center,
        frontier: frontier.center,
        direction,
        side,
        angle: (-direction.y).atan2(direction.x),
        crawler: camp.center.lerp(frontier.center, 0.90) + side * 35.0,
        frontier_zone: frontier.zone,
    })
}

impl TransectPlacement {
    /// Include the full traced hull, track width, arm sweep, and frond radius.
    /// This is a scenery gap only; actors and public roads keep their positions.
    pub(super) fn clears_crawler(self, at: Vec2) -> bool {
        let relative = at - self.crawler;
        relative.dot(self.direction).abs() < 18.0 && relative.dot(self.side).abs() < 13.0
    }
}
