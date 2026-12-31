//! Public placement shared by the authored transect and its vegetation gap.

use bevy::prelude::*;

use crate::replay::Replay;

use super::regions::{Biome, Region};

/// The transect's equipment: its scene, share of the way from the camp,
/// distance off the road and the radius its deck covers.
pub(super) const PROPS: [(&str, f32, f32, f32); 4] = [
    ("thaw_transect_hub.glb", 0.55, 32.0, 11.0),
    ("thaw_transect_crawler.glb", 0.90, 35.0, 15.0),
    ("thaw_transect_pylon.glb", 0.69, 12.7, 5.0),
    ("thaw_transect_sampler.glb", 0.86, 13.4, 11.0),
];

#[derive(Clone, Copy)]
pub(crate) struct TransectPlacement {
    pub camp: Vec2,
    pub frontier: Vec2,
    pub direction: Vec2,
    pub side: Vec2,
    pub angle: f32,
    pub crawler: Vec2,
    pub frontier_zone: u32,
    /// How far along the road each of `PROPS` stands, or None where a short
    /// road has no room for it.
    along: [Option<f32>; PROPS.len()],
}

pub(crate) fn public_transect(replay: &Replay, regions: &[Region]) -> Option<TransectPlacement> {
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
    // Each piece moves along the road from a station or work site it would
    // stand in. The decks reach a little past what is on them.
    let mut stood: Vec<(Vec2, f32)> = Vec::new();
    let along = PROPS.map(|(_, t, shoulder, radius)| {
        let place = |t: f32| camp.center.lerp(frontier.center, t) + side * shoulder;
        let found = [0.0, -0.08, 0.08, -0.16, 0.16, -0.24, 0.24]
            .into_iter()
            .map(|shift| t + shift)
            .filter(|t| *t < 0.95)
            .find(|t| {
                let at = place(*t);
                let reach = radius * 0.75;
                !super::seating::on_station(at - camp.center, reach)
                    && !super::seating::on_site(replay, at, reach)
                    && stood.iter().all(|(p, r)| p.distance(at) > r + reach)
            });
        stood.extend(found.map(|t| (place(t), radius * 0.75)));
        found
    });
    Some(TransectPlacement {
        along,
        camp: camp.center,
        frontier: frontier.center,
        direction,
        side,
        angle: (-direction.y).atan2(direction.x),
        crawler: camp.center.lerp(frontier.center, along[1].unwrap_or(0.90)) + side * 35.0,
        frontier_zone: frontier.zone,
    })
}

impl TransectPlacement {
    /// The equipment that stands along this road.
    pub(super) fn props(self) -> impl Iterator<Item = (&'static str, f32, f32, f32)> {
        PROPS
            .into_iter()
            .zip(self.along)
            .filter_map(|((scene, _, shoulder, radius), t)| Some((scene, t?, shoulder, radius)))
    }

    /// Where each piece stands and what its deck covers, for a walker `reach`
    /// wide. The road past it always stays open.
    pub(crate) fn decks(self, reach: f32) -> impl Iterator<Item = (Vec2, f32)> {
        self.props().map(move |(_, t, shoulder, radius)| {
            let prop = self.camp.lerp(self.frontier, t) + self.side * shoulder;
            (prop, (radius + reach).min(shoulder - 0.5))
        })
    }

    /// Whether anything `reach` wide at `at` would touch the equipment.
    pub(super) fn touches(self, at: Vec2, reach: f32) -> bool {
        self.props().any(|(_, t, shoulder, radius)| {
            let prop = self.camp.lerp(self.frontier, t) + self.side * shoulder;
            at.distance(prop) < radius + reach
        })
    }

    /// Include the full traced hull, track width, arm sweep, and frond radius.
    /// This is a scenery gap only; actors and public roads keep their positions.
    pub(super) fn clears_crawler(self, at: Vec2) -> bool {
        let relative = at - self.crawler;
        relative.dot(self.direction).abs() < 18.0 && relative.dot(self.side).abs() < 13.0
    }
}
