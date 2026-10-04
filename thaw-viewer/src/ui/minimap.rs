//! A fog-honest minimap. `seat_minimap` builds what it shows from the seat
//! model alone: the public map (zones and routes from the seat's hello),
//! the seat frame's fog state per zone, the seat's own scientist, where
//! each teammate stands as far as the seat knows (in view at a zone, or
//! last seen at one; nothing for a teammate on a route or unknown), and
//! the fauna in the seat's current observation. The map is turned the way
//! the art camera looks at the ground, so up on the minimap is up on
//! screen. In first person the seat's own mark also shows which way the
//! eye looks (`with_heading`).

use bevy::prelude::*;

use super::assets::{Face, UiIcon};
use super::tokens::{color, space};
use super::widgets::UiKit;
use crate::overlay_fog::FogState;
use crate::replay::MapData;
use crate::seat::model::{SeatFrame, TeamPlace};

/// One thing drawn on the minimap, in map coordinates.
#[derive(Clone, Debug, PartialEq)]
pub enum MiniMark {
    Zone {
        id: u32,
        at: Vec2,
        name: String,
        fog: FogState,
        outpost: bool,
    },
    Route {
        a: Vec2,
        b: Vec2,
        open: bool,
    },
    /// The seat's own scientist.
    Me {
        at: Vec2,
        agent: usize,
    },
    /// A teammate in view at a zone (`stale: false`) or last seen there.
    Mate {
        at: Vec2,
        agent: usize,
        stale: bool,
    },
    Fauna {
        at: Vec2,
        kind: String,
    },
    /// Which way the seat's own scientist looks (first person), a unit
    /// vector on the map from its mark.
    Heading {
        at: Vec2,
        dir: Vec2,
    },
}

/// Add the way the seat's own scientist looks to its mark, rounded to a
/// whole degree so a still eye does not redraw the map. Nothing is added
/// without the seat's own mark.
pub fn with_heading(marks: &mut Vec<MiniMark>, dir: Vec2) {
    let Some(at) = marks.iter().find_map(|m| match m {
        MiniMark::Me { at, .. } => Some(*at),
        _ => None,
    }) else {
        return;
    };
    let Some(dir) = dir.try_normalize() else {
        return;
    };
    let deg = dir.y.atan2(dir.x).to_degrees().round();
    marks.push(MiniMark::Heading {
        at,
        dir: Vec2::from_angle(deg.to_radians()),
    });
}

/// The minimap's marks for a seat at one frame.
pub fn seat_minimap(
    map: &MapData,
    frame: Option<&SeatFrame>,
    me: Option<(usize, Vec2)>,
    route_open: impl Fn(u32) -> bool,
) -> Vec<MiniMark> {
    let zone_at = |id: u32| {
        map.zones
            .iter()
            .find(|z| z.id == id)
            .map(|z| Vec2::new(z.x, z.y))
    };
    let mut out = Vec::new();
    for route in &map.routes {
        out.push(MiniMark::Route {
            a: Vec2::from(route.a),
            b: Vec2::from(route.b),
            open: route.id.is_none_or(&route_open),
        });
    }
    for zone in &map.zones {
        let fog = match frame {
            Some(f) if f.fogged => f.zones.get(&zone.id).copied().unwrap_or(FogState::Never),
            _ => FogState::InView,
        };
        out.push(MiniMark::Zone {
            id: zone.id,
            at: Vec2::new(zone.x, zone.y),
            name: zone.name.clone(),
            fog,
            outpost: zone.is_outpost,
        });
    }
    if let Some(frame) = frame {
        for fauna in &frame.visible_fauna {
            if let Some(at) = fauna.zone_id.and_then(zone_at) {
                out.push(MiniMark::Fauna {
                    at,
                    kind: fauna.fauna_type.clone().unwrap_or_default(),
                });
            }
        }
        for mark in &frame.team {
            let (zone, stale) = match &mark.place {
                TeamPlace::InZone(z) => (Some(*z), false),
                TeamPlace::LastSeen { zone, .. } => (*zone, true),
                TeamPlace::OnRoute | TeamPlace::Unknown => (None, false),
            };
            if let Some(at) = zone.and_then(zone_at) {
                out.push(MiniMark::Mate {
                    at,
                    agent: mark.agent as usize,
                    stale,
                });
            }
        }
    }
    if let Some((agent, at)) = me {
        out.push(MiniMark::Me { at, agent });
    }
    out
}

/// Map to minimap: the camera's 45 degree turn and a light squash, into a
/// unit box with a margin, y down.
pub fn fit(points: &[Vec2]) -> impl Fn(Vec2) -> Vec2 + use<> {
    let turn = |p: Vec2| {
        let (s, c) = std::f32::consts::FRAC_PI_4.sin_cos();
        Vec2::new(c * p.x + s * p.y, -(s * p.x - c * p.y) * 0.72)
    };
    let (mut lo, mut hi) = (Vec2::splat(f32::MAX), Vec2::splat(f32::MIN));
    for p in points {
        let q = turn(*p);
        lo = lo.min(q);
        hi = hi.max(q);
    }
    if points.is_empty() {
        lo = Vec2::ZERO;
        hi = Vec2::ONE;
    }
    let span = (hi - lo).max_element().max(1e-3);
    let pad = (Vec2::ONE - (hi - lo) / span) / 2.0;
    move |p: Vec2| {
        let q = (turn(p) - lo) / span + pad;
        Vec2::splat(0.1) + q * 0.8
    }
}

/// The minimap panel's drawing area.
#[derive(Component)]
pub struct MinimapCanvas {
    pub size: f32,
}

/// Marks drawn last time, to skip rebuilding an unchanged map.
#[derive(Component, Default)]
pub struct MinimapDrawn(pub Vec<MiniMark>, pub f32);

/// Spawn a minimap panel; the caller positions it with `node`.
pub fn spawn_minimap(
    commands: &mut Commands,
    kit: &UiKit,
    size: f32,
    extra: impl Bundle,
) -> Entity {
    commands
        .spawn((
            kit.panel(Node {
                position_type: PositionType::Absolute,
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::XS),
                // The kit's 14 px panel padding at the top keeps the caption
                // under the glass's top glow band.
                padding: UiRect::new(
                    Val::Px(space::SM + 2.0),
                    Val::Px(space::SM + 2.0),
                    Val::Px(14.0),
                    Val::Px(space::SM + 2.0),
                ),
                ..default()
            }),
            extra,
        ))
        .with_children(|p| {
            p.spawn(Node {
                flex_direction: FlexDirection::Row,
                align_items: AlignItems::Center,
                column_gap: Val::Px(space::XS + 2.0),
                ..default()
            })
            .with_children(|h| {
                h.spawn(kit.icon(UiIcon::Map, 16.0, color::INK_MUTED));
                h.spawn(kit.caption("Survey map"));
            });
            p.spawn((
                MinimapCanvas { size },
                MinimapDrawn::default(),
                Node {
                    width: Val::Px(size),
                    height: Val::Px(size),
                    overflow: Overflow::clip(),
                    ..default()
                },
                BackgroundColor(Color::srgba(0.0, 0.02, 0.05, 0.35)),
            ));
        })
        .id()
}

/// Replace a canvas's children with `marks`.
pub fn draw_minimap(
    commands: &mut Commands,
    kit: &UiKit,
    canvas: Entity,
    size: f32,
    marks: &[MiniMark],
) {
    commands.entity(canvas).despawn_children();
    let points: Vec<Vec2> = marks
        .iter()
        .filter_map(|m| match m {
            MiniMark::Zone { at, .. } => Some(*at),
            _ => None,
        })
        .collect();
    let to = fit(&points);
    let px = |p: Vec2| to(p) * size;
    commands.entity(canvas).with_children(|c| {
        for mark in marks {
            if let MiniMark::Route { a, b, open } = mark {
                let (pa, pb) = (px(*a), px(*b));
                let d = pb - pa;
                let len = d.length();
                let mid = (pa + pb) / 2.0;
                c.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(mid.x - len / 2.0),
                        top: Val::Px(mid.y - 1.0),
                        width: Val::Px(len),
                        height: Val::Px(2.0),
                        ..default()
                    },
                    UiTransform {
                        rotation: Rot2::radians(d.y.atan2(d.x)),
                        ..default()
                    },
                    BackgroundColor(if *open {
                        color::INK_FAINT.with_alpha(0.55)
                    } else {
                        color::CRITICAL.with_alpha(0.5)
                    }),
                ));
            }
        }
        // The zone the seat's scientist stands in reads in ink; the rest dim.
        let here = marks.iter().find_map(|m| match m {
            MiniMark::Me { at, .. } => Some(*at),
            _ => None,
        });
        // Labels placed so far, so a name moves to the free side of its dot
        // rather than run into its neighbor's.
        let mut placed: Vec<Rect> = Vec::new();
        let mut zones: Vec<_> = marks
            .iter()
            .filter(|m| matches!(m, MiniMark::Zone { .. }))
            .collect();
        zones.sort_by_key(|m| match m {
            MiniMark::Zone {
                at, outpost, fog, ..
            } => (
                !here.is_some_and(|h| h.distance(*at) < 1.0),
                !*outpost,
                *fog != FogState::InView,
            ),
            _ => unreachable!(),
        });
        for mark in zones {
            if let MiniMark::Zone {
                id,
                at,
                name,
                fog,
                outpost,
            } = mark
            {
                let name = &zone_label(*id, name, size);
                let p = px(*at);
                let (dot, alpha) = match fog {
                    FogState::InView => (color::INK, 1.0),
                    FogState::Remembered => (color::INK_MUTED, 0.7),
                    FogState::Never => (color::INK_FAINT, 0.35),
                };
                if *outpost {
                    c.spawn((
                        at_px(p, 20.0),
                        kit.art.icon(UiIcon::Station, color::WARN.with_alpha(alpha)),
                    ));
                } else {
                    c.spawn((
                        Node {
                            border: UiRect::all(Val::Px(1.0)),
                            border_radius: BorderRadius::MAX,
                            ..at_px(p, 7.0)
                        },
                        BackgroundColor(dot.with_alpha(alpha)),
                        BorderColor::all(Color::BLACK.with_alpha(0.6)),
                    ));
                }
                // Names on the right half sit left of their dot, so they
                // stay inside the map, 8 px clear of the dot (more beside
                // the outpost's icon and the current zone's ring).
                let current = here.is_some_and(|h| h.distance(*at) < 1.0);
                let gap = if *outpost || current { 14.0 } else { 8.0 };
                let w = name.chars().count() as f32 * 8.4 + 2.0;
                let side = |left_of: bool, dy: f32| {
                    let x = if left_of { p.x - gap - w } else { p.x + gap };
                    Rect::new(x, p.y - 7.0 + dy, x + w, p.y + 7.0 + dy)
                };
                // Beside the dot on the side with room, then nudged up or
                // down a line, so no two names run together.
                let prefer_left = p.x > size * 0.6;
                let Some((right_half, dy)) = [
                    (prefer_left, 0.0),
                    (!prefer_left, 0.0),
                    (prefer_left, -10.0),
                    (prefer_left, 10.0),
                    (!prefer_left, -10.0),
                    (!prefer_left, 10.0),
                ]
                .into_iter()
                .find(|&(l, dy)| label_fits(side(l, dy), size, &placed)) else {
                    // Keep every site's dot and route. Labels that cannot
                    // fit belong on the full map; overlapping them here
                    // makes the selected site unreadable too.
                    continue;
                };
                placed.push(side(right_half, dy));
                c.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: if right_half {
                            Val::Auto
                        } else {
                            Val::Px(p.x + gap)
                        },
                        right: if right_half {
                            Val::Px(size - p.x + gap)
                        } else {
                            Val::Auto
                        },
                        top: Val::Px(p.y - 7.0 + dy),
                        ..default()
                    },
                    kit.caps(
                        name.clone(),
                        Face::Caption,
                        12.0,
                        if current {
                            color::INK
                        } else {
                            color::DIM.with_alpha(alpha.max(0.7))
                        },
                        0.14,
                    ),
                    TextShadow {
                        offset: Vec2::new(1.0, 1.0),
                        color: color::TEXT_SHADOW,
                    },
                ));
            }
        }
        for mark in marks {
            match mark {
                MiniMark::Fauna { at, kind } => {
                    let tint = if kind == "grazer" {
                        color::GOOD
                    } else {
                        color::CRITICAL
                    };
                    c.spawn((
                        at_px(px(*at) + Vec2::new(-10.0, 9.0), 16.0),
                        kit.art.icon(UiIcon::fauna(kind), tint),
                    ));
                }
                MiniMark::Mate { at, agent, stale } => {
                    let tint = crate::palette::agent_color(*agent);
                    c.spawn((
                        at_px(px(*at) + Vec2::new(9.0, 9.0), 16.0),
                        kit.art.icon(
                            UiIcon::role(*agent),
                            if *stale { tint.with_alpha(0.45) } else { tint },
                        ),
                    ));
                }
                MiniMark::Heading { at, dir } => {
                    // The move arrow inside the seat's ring (drawn after
                    // it), turned the way the eye looks on the map's turn.
                    // The icon points up the screen.
                    let p = px(*at);
                    let d = (px(*at + *dir * 10.0) - p).normalize_or(Vec2::X);
                    c.spawn((
                        at_px(p, 12.0),
                        UiTransform {
                            rotation: Rot2::radians(d.y.atan2(d.x) + std::f32::consts::FRAC_PI_2),
                            ..default()
                        },
                        kit.art.icon(UiIcon::Move, color::ICE),
                    ));
                }
                MiniMark::Me { at, .. } => {
                    let p = px(*at);
                    c.spawn((
                        Node {
                            border: UiRect::all(Val::Px(2.0)),
                            border_radius: BorderRadius::MAX,
                            ..at_px(p, 14.0)
                        },
                        // The seat's own ring in ice, the kit's focus color.
                        BorderColor::all(color::ICE),
                        BackgroundColor(Color::BLACK.with_alpha(0.35)),
                    ));
                }
                _ => {}
            }
        }
    });
}

/// Below this size a map labels its zones by id, not name: full names run
/// together there, and an id is what a move key takes.
pub const SHORT_LABELS_BELOW: f32 = 140.0;

/// A zone's label on a map of this size.
pub fn zone_label(id: u32, name: &str, size: f32) -> String {
    if size < SHORT_LABELS_BELOW {
        id.to_string()
    } else {
        name.to_string()
    }
}

fn label_fits(candidate: Rect, size: f32, placed: &[Rect]) -> bool {
    candidate.min.min_element() >= 0.0
        && candidate.max.max_element() <= size
        && !placed
            .iter()
            .any(|q| !q.inflate(2.0).intersect(candidate).is_empty())
}

fn at_px(p: Vec2, size: f32) -> Node {
    Node {
        position_type: PositionType::Absolute,
        left: Val::Px(p.x - size / 2.0),
        top: Val::Px(p.y - size / 2.0),
        width: Val::Px(size),
        height: Val::Px(size),
        ..default()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Route, Zone};
    use std::collections::HashMap;

    fn map() -> MapData {
        let zone = |id, x, y, name: &str| Zone {
            id,
            name: name.into(),
            x,
            y,
            is_outpost: id == 0,
            terrain: None,
        };
        MapData {
            zones: vec![
                zone(0, 0.0, 0.0, "Station Nansen"),
                zone(1, 100.0, 0.0, "Moss Hollow"),
                zone(2, 0.0, 100.0, "Vent Ridge"),
            ],
            routes: vec![Route {
                id: Some(4),
                a: [0.0, 0.0],
                b: [100.0, 0.0],
                length: None,
            }],
            resources: Vec::new(),
        }
    }

    #[test]
    fn teammates_appear_only_where_the_seat_knows_them() {
        let frame = SeatFrame {
            fogged: true,
            zones: HashMap::from([(0, FogState::InView), (1, FogState::Remembered)]),
            team: vec![
                crate::seat::model::TeamMark {
                    agent: 1,
                    place: TeamPlace::LastSeen {
                        zone: Some(1),
                        tick: Some(10),
                    },
                    action: None,
                },
                crate::seat::model::TeamMark {
                    agent: 2,
                    place: TeamPlace::OnRoute,
                    action: None,
                },
            ],
            ..default()
        };
        let marks = seat_minimap(&map(), Some(&frame), Some((0, Vec2::ZERO)), |_| true);
        let mates: Vec<_> = marks
            .iter()
            .filter(|m| matches!(m, MiniMark::Mate { .. }))
            .collect();
        assert_eq!(
            mates,
            vec![&MiniMark::Mate {
                at: Vec2::new(100.0, 0.0),
                agent: 1,
                stale: true
            }]
        );
        // A zone the frame does not list is unexplored.
        assert!(marks.iter().any(|m| matches!(
            m,
            MiniMark::Zone {
                id: 2,
                fog: FogState::Never,
                ..
            }
        )));
        assert!(marks.contains(&MiniMark::Me {
            at: Vec2::ZERO,
            agent: 0
        }));
    }

    #[test]
    fn the_heading_rides_the_seats_own_mark() {
        let mut marks = seat_minimap(&map(), None, Some((0, Vec2::new(100.0, 0.0))), |_| true);
        with_heading(&mut marks, Vec2::new(0.0, 3.0));
        let heading = marks.iter().find_map(|m| match m {
            MiniMark::Heading { at, dir } => Some((*at, *dir)),
            _ => None,
        });
        let (at, dir) = heading.expect("a heading mark");
        assert_eq!(at, Vec2::new(100.0, 0.0));
        assert!((dir - Vec2::Y).length() < 1e-5, "{dir}");
        // Rounded to a whole degree: a turn under half a degree is the
        // same mark, so the map is not redrawn.
        let mut a = seat_minimap(&map(), None, Some((0, Vec2::ZERO)), |_| true);
        let mut b = a.clone();
        with_heading(&mut a, Vec2::from_angle(0.30f32.to_radians()));
        with_heading(&mut b, Vec2::from_angle(0.10f32.to_radians()));
        assert_eq!(a, b);
        // No own mark (or no direction), no heading.
        let mut none = seat_minimap(&map(), None, None, |_| true);
        with_heading(&mut none, Vec2::X);
        assert!(!none.iter().any(|m| matches!(m, MiniMark::Heading { .. })));
        let mut still = seat_minimap(&map(), None, Some((0, Vec2::ZERO)), |_| true);
        with_heading(&mut still, Vec2::ZERO);
        assert!(!still.iter().any(|m| matches!(m, MiniMark::Heading { .. })));
    }

    #[test]
    fn a_small_map_labels_zones_by_id() {
        assert_eq!(zone_label(4, "Moss Hollow", 168.0), "Moss Hollow");
        assert_eq!(zone_label(4, "Moss Hollow", 112.0), "4");
    }

    #[test]
    fn closed_routes_and_fitting() {
        let marks = seat_minimap(&map(), None, None, |id| id != 4);
        assert!(marks.contains(&MiniMark::Route {
            a: Vec2::ZERO,
            b: Vec2::new(100.0, 0.0),
            open: false
        }));
        let to = fit(&[Vec2::ZERO, Vec2::new(100.0, 0.0), Vec2::new(0.0, 100.0)]);
        for p in [Vec2::ZERO, Vec2::new(100.0, 0.0), Vec2::new(0.0, 100.0)] {
            let q = to(p);
            assert!(
                (0.09..=0.91).contains(&q.x) && (0.09..=0.91).contains(&q.y),
                "{q}"
            );
        }
    }
}
