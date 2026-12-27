//! Weather and dirty air in words: what they do to the scientist, the trail
//! or the station, and how long a slowed trail stays slow.
//!
//! Everything comes from the seat's own view. The view gives no end time for
//! weather over a site, and no effect besides its energy loss, so neither is
//! shown.

use super::ground::Ground;
use super::*;
use crate::map::{ChipBehind, ChipFill, ZoneMark, ZoneName, ZoneNameOffset};
use std::collections::BTreeMap;
use thaw_protocol::seat::{SeatEpisode, SeatRouteView, SeatZoneView};

/// The last air reading at one site.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Reading {
    level: f64,
    tick: u64,
    clearing: bool,
}

/// Dirty air keeps draining the filters after everyone leaves, so the last
/// reading at each site is kept until someone reads it again.
#[derive(Resource, Default)]
pub(super) struct Air {
    session: String,
    tick: u64,
    sites: BTreeMap<u32, Reading>,
    /// The filter reserve last read, and how fast it falls now and at its
    /// slowest, which is clean air.
    filters: f64,
    falls: Option<(f64, f64)>,
}

impl Air {
    fn read(&mut self, session: &str, obs: &SeatObservation) {
        if self.session != session || obs.tick < self.tick {
            *self = Self {
                session: session.into(),
                ..default()
            };
        }
        let filters = obs.base.subsystems.biofilter.buffer;
        let fall = (self.filters - filters) / obs.tick.saturating_sub(self.tick).max(1) as f64;
        // A delivery lifts the reserve and an empty one can't fall.
        if self.tick > 0 && fall > 0.0 && filters > 0.0 {
            let slowest = self.falls.map_or(fall, |(_, slowest)| slowest.min(fall));
            self.falls = Some((fall, slowest));
        }
        (self.filters, self.tick) = (filters, obs.tick);
        for zone in &obs.world {
            let (Some(id), Some(level)) = (zone.zone_id, zone.extraction_pollution) else {
                continue;
            };
            let clearing = match self.sites.get(&id) {
                Some(last) if last.tick == obs.tick || last.level == level => last.clearing,
                Some(last) => level < last.level,
                None => false,
            };
            self.sites.insert(
                id,
                Reading {
                    level,
                    tick: obs.tick,
                    clearing,
                },
            );
        }
    }

    /// " 6 times as fast", once the filters fall at least twice as fast as
    /// they do in clean air.
    fn cost(&self) -> String {
        self.falls
            .map(|(now, clean)| (now / clean).round())
            .filter(|times| *times >= 2.0)
            .map(|times| format!(" {times} times as fast"))
            .unwrap_or_default()
    }

    /// Sites with dirty air, dirtiest first.
    fn dirty(&self) -> Vec<(u32, Reading)> {
        let mut sites: Vec<_> = self
            .sites
            .iter()
            .filter(|(_, r)| dirt(r.level) > 0)
            .map(|(id, r)| (*id, *r))
            .collect();
        sites.sort_by(|a, b| b.1.level.total_cmp(&a.1.level));
        sites
    }
}

/// Percent dirty, rounded up so air just over a mission's limit never reads
/// as if it had met it. The small slack absorbs single-precision noise.
pub(super) fn dirt(level: f64) -> u32 {
    (level.clamp(0.0, 1.0) * 100.0 - 1e-3).ceil().max(0.0) as u32
}

fn site(ep: &SeatEpisode, id: u32) -> String {
    let name = ep.zones.iter().find(|z| z.zone_id == id);
    words::zone_name(name.and_then(|z| z.name.as_deref()), id, ep.outpost.zone_id)
}

/// "3 energy a second", or "0.6 energy a second" for a slow loss.
fn loss(per_tick: f64, pace: f32) -> String {
    let rate = per_tick * pace as f64;
    if rate >= 9.95 {
        format!("{rate:.0} energy a second")
    } else {
        let rate = format!("{rate:.1}");
        format!("{} energy a second", rate.trim_end_matches(".0"))
    }
}

/// "half speed for 40 s". The view gives the tick when the speed next
/// changes, which with two storms is not yet the end of both, and it does
/// not say what slows the trail.
fn slowed(route: &SeatRouteView, tick: u64, pace: f32) -> Option<String> {
    let speed = route.movement_speed_multiplier.filter(|s| *s < 1.0)?;
    let speed = match (speed * 100.0).round() as u32 {
        50 => "half speed".into(),
        percent => format!("{percent}% of full speed"),
    };
    Some(match route.slowdown_ends_at_tick {
        Some(end) => format!(
            "{speed} for {}",
            words::span(end.saturating_sub(tick), pace)
        ),
        None => speed,
    })
}

/// What a trail with a control still needs before anyone can use it. The
/// control is the one named for the site at the trail's end.
fn shut(route: &SeatRouteView, ep: &SeatEpisode, obs: &SeatObservation) -> Option<String> {
    if route.traversable {
        return None;
    }
    let ends = ep
        .routes
        .iter()
        .find(|r| Some(r.route_id) == route.route_id)?;
    let named = |id: u32, control: &str| {
        let zone = ep.zones.iter().find(|z| z.zone_id == id);
        zone.and_then(|z| z.name.as_deref())
            .is_some_and(|name| control.ends_with(name))
    };
    let control = (obs.available_actions.can_interact.iter())
        .find(|c| named(ends.zone_a, &c.name) || named(ends.zone_b, &c.name))?;
    if crate::seat::desk::openable(control) {
        return Some(format!("Open it from {}", site(ep, control.zone_id)));
    }
    let node = (control.unavailable_reason.as_deref())?.strip_prefix("requires research: ")?;
    let other = obs.research_chosen.iter().all(|id| id != node) && !obs.research_chosen.is_empty();
    Some(if other {
        "Shut".into()
    } else {
        format!(
            "Shut. Needs the {}",
            crate::seat::state::resource_words(node)
        )
    })
}

fn drain(zone: &SeatZoneView) -> Option<f64> {
    zone.weather_energy_drain_per_tick.filter(|d| *d > 0.0)
}

/// What the weather is doing to the selected scientist right now.
pub(super) fn exposure_to_weather(obs: &SeatObservation, pace: f32) -> Option<String> {
    let place = obs.agent.location.as_ref();
    if let Some(id) = place.and_then(|l| l.route_id) {
        let route = obs.visible_routes.iter().find(|r| r.route_id == Some(id))?;
        return slowed(route, obs.tick, pace).map(|s| format!("Trail slowed: {s}"));
    }
    let here = obs.agent.zone?;
    let zone = obs.world.iter().find(|z| z.zone_id == Some(here))?;
    drain(zone).map(|d| format!("Weather here drains {}", loss(d, pace)))
}

/// Why the filters are falling faster than usual.
fn filter_drain(air: &Air, ep: &SeatEpisode, tick: u64, pace: f32) -> Option<String> {
    let dirty = air.dirty();
    let (id, worst) = *dirty.first()?;
    let cost = air.cost();
    Some(if dirty.len() > 1 {
        format!(
            "Dirty air at {} sites\ndrains the filters{cost}",
            dirty.len()
        )
    } else if worst.tick == tick {
        format!("Dirty air at {}\ndrains the filters{cost}", site(ep, id))
    } else {
        format!(
            "Dirty air at {}\ndrains the filters{cost}. Checked {}",
            site(ep, id),
            words::ago(tick, worst.tick, pace)
        )
    })
}

/// The line under a site's name on the map.
fn site_label(air: &Air, obs: &SeatObservation, id: u32, pace: f32) -> String {
    let mut lines = Vec::new();
    let zone = obs.world.iter().find(|z| z.zone_id == Some(id));
    if let Some(d) = zone.and_then(drain) {
        lines.push(format!("Weather drains {}", loss(d, pace)));
    }
    if let Some(r) = air.sites.get(&id).filter(|r| dirt(r.level) > 0) {
        let state = if r.tick != obs.tick {
            format!(", {}", words::ago(obs.tick, r.tick, pace))
        } else if r.clearing {
            ", clearing".into()
        } else {
            ", costs filters".into()
        };
        lines.push(format!("Air {}% dirty{state}", dirt(r.level)));
    }
    lines.join("\n")
}

/// The map labels every site. The helmet warns only about the ground underfoot
/// or the next stop on the trail.
enum SurgeLabel {
    Map(u32),
    Helmet,
}

fn surge(
    due: &[(u64, Vec<u32>)],
    ep: &SeatEpisode,
    obs: &SeatObservation,
    label: SurgeLabel,
    pace: f32,
) -> Option<String> {
    let (id, what) = match label {
        SurgeLabel::Map(id) => (id, "Surge"),
        SurgeLabel::Helmet => match obs.agent.location.as_ref() {
            Some(l) if l.kind == "on_route" => (l.heading_to_zone?, "Surge ahead"),
            loc => (
                loc.and_then(|l| l.zone_id).or(obs.agent.zone)?,
                "Surge here",
            ),
        },
    };
    if matches!(label, SurgeLabel::Map(_)) {
        let zone = obs.world.iter().find(|z| z.zone_id == Some(id));
        let now = zone.and_then(|z| {
            let (activity, thaw) = (z.biosphere_activity?, z.thaw_level?);
            Some(crate::worldstate::surging(activity as f32, thaw as f32))
        });
        if now.is_some_and(|s| s > 0.) {
            return Some("Surging".into());
        }
    }
    let next = due
        .iter()
        .filter(|(from, at)| *from > obs.tick && at.contains(&id))
        .map(|(from, _)| from - obs.tick)
        .min()?;
    if matches!(label, SurgeLabel::Helmet) && next as f32 > 10. * pace {
        return None;
    }
    let mut warning = format!("{what} in {}", words::span_about(next, pace));
    if ep.exposure.is_some() && next as f32 <= 5. * pace {
        warning.push_str("\nMoss exposure doubles");
    }
    Some(warning)
}

/// A leviathan the briefing gave a time for, until it lands. Then it is there
/// to be seen.
fn landing(due: Option<(u64, u32)>, tick: u64, id: u32, pace: f32) -> Option<String> {
    let (at, _) = due.filter(|&(at, zone)| tick < at && zone == id)?;
    let left = words::span_about(at - tick, pace);
    Some(format!("Leviathan lands in {left}"))
}

/// The details pane's line about the scientist's surroundings.
pub(super) fn surroundings(obs: &SeatObservation, pace: f32) -> Option<String> {
    let mut parts: Vec<_> = exposure_to_weather(obs, pace).into_iter().collect();
    let air = obs
        .agent
        .zone
        .and_then(|here| obs.world.iter().find(|z| z.zone_id == Some(here)))
        .and_then(|z| z.extraction_pollution)
        .map(dirt)
        .filter(|d| *d > 0);
    if let Some(d) = air {
        parts.push(format!("Air here {d}% dirty, draining the filters"));
    }
    (!parts.is_empty()).then(|| parts.join("\n"))
}

/// A warning line on a panel, shown only while it has something to say.
#[derive(Component, Clone, Copy)]
#[cfg_attr(
    not(all(feature = "expedition", not(target_arch = "wasm32"))),
    allow(dead_code)
)]
pub(super) enum Condition {
    HelmetSurge,
    Weather,
    Filters,
    Noise,
    Processing,
}

/// Where a map label belongs.
#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
enum Place {
    Site(u32),
    Trail(u32),
}

/// The point on a trail its label hangs from.
#[derive(Component)]
struct TrailPoint;

pub(super) fn install(app: &mut App) {
    app.init_resource::<Air>()
        .init_resource::<Ground>()
        .add_systems(
            Update,
            (
                read_air,
                (lines, map_labels.run_if(in_state(ViewState::Ready))),
            )
                .chain()
                .run_if(resource_exists::<LocalPanels>),
        );
}

fn read_air(
    seat: Res<SeatRes>,
    mut air: ResMut<Air>,
    mut ground: ResMut<Ground>,
    mut melting: Option<ResMut<crate::art::melt::Melting>>,
) {
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    if view.obs.tick != air.tick || hello.session_id != air.session {
        air.read(&hello.session_id, &view.obs);
    }
    if ground.stale(&hello.session_id, view.obs.tick) {
        ground.read(&hello.session_id, &hello.episode, &view.obs);
        if let Some(melting) = &mut melting {
            melting.0 = ground.melting(&hello.episode, view.obs.tick);
        }
    }
}

fn lines(
    seat: Res<SeatRes>,
    air: Res<Air>,
    ground: Res<Ground>,
    rig: Option<Res<crate::camera::CameraRig>>,
    mut rows: Query<(&Condition, &mut Text, &mut Node)>,
) {
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    let pace = hello.arm.pace_tps as f32;
    let helmet = rig.is_some_and(|r| r.mode.is_ego());
    for (row, mut text, mut node) in &mut rows {
        let words = match row {
            Condition::HelmetSurge if helmet => surge(
                &seat.surges,
                &hello.episode,
                &view.obs,
                SurgeLabel::Helmet,
                pace,
            ),
            Condition::HelmetSurge => None,
            Condition::Weather => exposure_to_weather(&view.obs, pace),
            Condition::Filters => filter_drain(&air, &hello.episode, view.obs.tick, pace),
            Condition::Noise => ground.noise(&view.obs),
            Condition::Processing => super::ground::processing(&view.obs),
        };
        let display = if words.is_some() {
            Display::Flex
        } else {
            Display::None
        };
        if node.display != display {
            node.display = display;
        }
        set(&mut text, words.unwrap_or_default());
    }
}

/// Every label the map needs now.
fn labels(air: &Air, ep: &SeatEpisode, obs: &SeatObservation, pace: f32) -> Vec<(Place, String)> {
    let sites = ep.zones.iter().map(|z| {
        (
            Place::Site(z.zone_id),
            site_label(air, obs, z.zone_id, pace),
        )
    });
    let trails = obs.visible_routes.iter().filter_map(|r| {
        let words = shut(r, ep, obs).or_else(|| slowed(r, obs.tick, pace))?;
        Some((Place::Trail(r.route_id?), words.replacen("half", "Half", 1)))
    });
    sites.chain(trails).filter(|(_, w)| !w.is_empty()).collect()
}

fn map_label(fonts: &crate::ui::UiFonts, place: Place, words: String, ink: Color) -> impl Bundle {
    (
        place,
        ChipBehind,
        ChipFill(glass::FILL),
        Text2d::new(words),
        fonts.font(Face::Strong, 14.0),
        TextColor(ink),
        bevy::sprite::Text2dShadow {
            offset: Vec2::new(1.0, -1.0),
            color: Color::srgba(0.0, 0.0, 0.0, 0.85),
        },
    )
}

/// Who the selected scientist can reach from here. The radio supplies
/// recipients, not a radius. Never put a listening teammate on the map
/// just because the radio can reach them through the fog.
fn reach(ep: &SeatEpisode, obs: &SeatObservation) -> Option<(Place, String, Color)> {
    let place = match obs.agent.location.as_ref().and_then(|l| l.route_id) {
        Some(id) => Place::Trail(id),
        None => Place::Site(obs.agent.zone?),
    };
    let offer = obs.available_actions.can_send_message.as_ref()?;
    let heard: Vec<_> = obs
        .team
        .iter()
        .filter_map(|mate| mate.agent_id)
        .filter(|&id| id != obs.agent.id && offer.agents_in_comm_range.contains(&id))
        .map(|id| words::scientist_name(id as usize))
        .collect();
    let count = heard.len();
    let crew = ep.agent_count.saturating_sub(1) as usize;
    let (label, ink) = if count == 0 {
        ("Radio out of range".into(), color::AMBER)
    } else if count == crew {
        (format!("Radio reaches all {count}"), color::OK)
    } else {
        (format!("In range: {}", heard.join(", ")), color::AMBER)
    };
    Some((place, label, ink))
}

/// The simulator assigns a structure to the closest site. Only show
/// operational status for a relay the crew can currently see.
fn relay_site(ep: &SeatEpisode, relay: &thaw_protocol::seat::SeatStructureView) -> Option<u32> {
    if relay.structure_type != "CommRelay" {
        return None;
    }
    let distance = |z: &thaw_protocol::seat::SeatZone| {
        (z.position.x - relay.position.x).hypot(z.position.y - relay.position.y)
    };
    ep.zones
        .iter()
        .min_by(|a, b| distance(a).total_cmp(&distance(b)))
        .map(|z| z.zone_id)
}

/// A cracked relay can still carry calls. The mission sets the health
/// target, but only a relay in the current view supplies a reading.
fn relay_lines(
    ep: &SeatEpisode,
    obs: &SeatObservation,
    show_reach: bool,
) -> impl Iterator<Item = MapLine> {
    use thaw_protocol::seat::SeatScenarioGoal;
    use thaw_protocol::types::StructureType;
    obs.visible_structures.iter().filter_map(move |relay| {
        let id = relay_site(ep, relay)?;
        let target = ep
            .scenario_goal_groups
            .iter()
            .flat_map(|g| &g.goals)
            .find_map(|goal| match goal {
                SeatScenarioGoal::MaintainStructureHealth {
                    structure: StructureType::CommRelay,
                    zone_id,
                    min_health_fraction,
                } if *zone_id == id => Some(*min_health_fraction),
                _ => None,
            });
        if !show_reach && target.is_none() {
            return None;
        }
        let state = if relay.operational {
            "online"
        } else {
            "offline"
        };
        let ink = if relay.operational && relay.health_fraction >= target.unwrap_or(1.) {
            color::OK
        } else {
            color::AMBER
        };
        let health = words::percent(relay.health_fraction);
        Some((
            Place::Site(id),
            format!("Relay {state}, {health} health"),
            ink,
        ))
    })
}

fn harvest_label(bank: &super::super::state::Harvest, tick: u64, pace: f32) -> String {
    let mut label = match bank.spare {
        0 => "No safe loads".into(),
        1 => "1 safe load".into(),
        n => format!("{n} safe loads"),
    };
    if let Some(at) = bank.next_tick.filter(|&at| at > tick) {
        let time = words::span(at - tick, pace);
        label.push_str(&format!("\nNext in {time} if untouched"));
    }
    label
}

type MapLine = (Place, String, Color);

/// Keep a single label at each site or trail. A warning takes precedence.
fn add_line(wanted: &mut Vec<MapLine>, (place, line, ink): MapLine) {
    match wanted.iter_mut().find(|(p, ..)| *p == place) {
        Some((_, words, current)) => {
            words.push('\n');
            words.push_str(&line);
            if ink == color::AMBER {
                *current = ink;
            }
        }
        None => wanted.push((place, line, ink)),
    }
}

/// A site's label sits under its name and a trail's past the middle of the
/// trail. Each exists only while it has something to say.
#[allow(clippy::too_many_arguments)]
fn map_labels(
    mut commands: Commands,
    seat: Res<SeatRes>,
    (air, ground): (Res<Air>, Res<Ground>),
    desk: Res<super::super::controls::SeatDesk>,
    replay: Res<ReplayRes>,
    fonts: Res<crate::ui::UiFonts>,
    mut shown: Query<(Entity, &Place, &mut Text2d, &mut TextColor, &ChildOf)>,
    points: Query<(), With<TrailPoint>>,
    names: Query<(&ZoneMark, &ZoneNameOffset, &ChildOf), With<ZoneName>>,
) {
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    let ep = &hello.episode;
    let pace = hello.arm.pace_tps as f32;
    let choosing = desk.mode == super::super::desk::Mode::Target;
    let mut wanted: Vec<_> = labels(&air, ep, &view.obs, pace)
        .into_iter()
        .map(|(place, words)| (place, words, color::AMBER))
        .collect();
    for zone in &ep.zones {
        let mut more = ground.label(ep, zone.zone_id, view.obs.tick, pace, choosing);
        let due = landing(seat.landing, view.obs.tick, zone.zone_id, pace);
        for words in surge(
            &seat.surges,
            ep,
            &view.obs,
            SurgeLabel::Map(zone.zone_id),
            pace,
        )
        .into_iter()
        .chain(due)
        {
            more.losing = true;
            more.text = [words, more.text].join("\n").trim_end().into();
        }
        let place = Place::Site(zone.zone_id);
        if !more.text.is_empty() {
            let ink = if more.losing {
                color::AMBER
            } else {
                color::INK
            };
            add_line(&mut wanted, (place, more.text, ink));
        }
        if let Some(bank) = seat.harvest.as_ref().and_then(|h| h.get(&zone.zone_id)) {
            let ink = if bank.spare == 0 {
                color::AMBER
            } else {
                color::OK
            };
            add_line(
                &mut wanted,
                (place, harvest_label(bank, view.obs.tick, pace), ink),
            );
        }
    }
    for line in relay_lines(ep, &view.obs, seat.show_reach) {
        add_line(&mut wanted, line);
    }
    if seat.show_reach
        && let Some(line) = reach(ep, &view.obs)
    {
        add_line(&mut wanted, line);
    }
    for (label, place, mut text, mut ink, parent) in &mut shown {
        match wanted.iter().position(|(p, ..)| p == place) {
            Some(i) => {
                let (_, words, wants) = wanted.swap_remove(i);
                if ink.0 != wants {
                    ink.0 = wants;
                }
                if text.0 != words {
                    text.0 = words;
                }
            }
            None => {
                let whole = points.contains(parent.parent());
                let gone = if whole { parent.parent() } else { label };
                commands.entity(gone).despawn();
            }
        }
    }
    let at = |id: u32| {
        let zone = replay.map.zones.iter().find(|z| z.id == id)?;
        Some(Vec2::new(zone.x, zone.y))
    };
    for (place, words, ink) in wanted {
        match place {
            Place::Site(id) => {
                let Some((_, offset, parent)) = names.iter().find(|(m, _, _)| m.zone() == id)
                else {
                    continue;
                };
                commands.entity(parent.parent()).with_child((
                    map_label(&fonts, place, words, ink),
                    ZoneNameOffset(offset.0 - 13.0),
                    Anchor::TOP_LEFT,
                    Transform::from_xyz(0.0, 0.0, 0.5),
                ));
            }
            Place::Trail(id) => {
                let ends = ep
                    .routes
                    .iter()
                    .find(|r| r.route_id == id)
                    .and_then(|r| Some((at(r.zone_a)?, at(r.zone_b)?, r.zone_b)));
                let Some((a, b, far)) = ends else {
                    continue;
                };
                // Clear of the station's own name and the people around it.
                let along = if far == ep.outpost.zone_id {
                    0.36
                } else {
                    0.64
                };
                commands
                    .spawn((
                        DespawnOnExit(ViewState::Ready),
                        TrailPoint,
                        ScreenScaled,
                        Visibility::Inherited,
                        Transform::from_translation(a.lerp(b, along).extend(MARK_Z)),
                    ))
                    .with_child((
                        map_label(&fonts, place, words, ink),
                        // Site names and forecasts run to the right of the
                        // trail, so its own label extends to the left.
                        Anchor::CENTER_RIGHT,
                        Transform::default(),
                    ));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use serde_json::json;
    use thaw_protocol::seat::SeatServerMessage as Server;

    const PACE: f32 = 30.0;

    /// Two sites, a trail between them, and nothing wrong anywhere.
    fn quiet() -> (SeatEpisode, SeatObservation) {
        let read = |name: &str| {
            let text = fixtures::SERVER.iter().find(|(n, _)| *n == name).unwrap().1;
            serde_json::from_str::<Server>(text).unwrap()
        };
        let (Server::Hello(hello), Server::View(view)) =
            (read("server_hello"), read("server_view"))
        else {
            panic!("the fixtures changed type");
        };
        let mut ep = hello.episode;
        ep.outpost.zone_id = 0;
        let mut ridge = ep.zones[0].clone();
        ridge.zone_id = 1;
        ridge.name = Some("Vent Ridge".into());
        ep.zones.push(ridge);
        let mut obs = view.obs;
        obs.tick = 300;
        obs.agent.zone = Some(1);
        obs.agent.location = None;
        obs.world.truncate(1);
        obs.world[0].zone_id = Some(1);
        obs.world[0].weather_active = None;
        obs.world[0].weather_energy_drain_per_tick = None;
        obs.world[0].extraction_pollution = None;
        obs.visible_routes.clear();
        (ep, obs)
    }

    fn walk(obs: &mut SeatObservation, speed: f32, ends: Option<u64>) {
        obs.agent.location =
            serde_json::from_value(json!({"kind": "on_route", "route_id": 7})).unwrap();
        obs.visible_routes = vec![
            serde_json::from_value(json!({
                "route_id": 7,
                "traversable": true,
                "movement_speed_multiplier": speed,
                "slowdown_ends_at_tick": ends,
            }))
            .unwrap(),
        ];
    }

    #[test]
    fn a_mission_without_weather_or_dirty_air_says_nothing() {
        let (ep, mut obs) = quiet();
        let mut air = Air::default();
        air.read("a", &obs);
        assert_eq!(exposure_to_weather(&obs, PACE), None);
        assert_eq!(surroundings(&obs, PACE), None);
        assert_eq!(filter_drain(&air, &ep, 300, PACE), None);
        assert!(labels(&air, &ep, &obs, PACE).is_empty());
        // Extraction pollution is on here, and the air is still clean.
        obs.world[0].extraction_pollution = Some(0.0);
        air.read("a", &obs);
        assert_eq!(filter_drain(&air, &ep, 300, PACE), None);
        assert_eq!(surroundings(&obs, PACE), None);
        // Weather with no effect the view names stays unannounced.
        obs.world[0].weather_active = Some(true);
        assert_eq!(surroundings(&obs, PACE), None);
    }

    #[test]
    fn weather_says_what_it_costs_the_scientist_in_it() {
        let (_, mut obs) = quiet();
        obs.world[0].weather_active = Some(true);
        obs.world[0].weather_energy_drain_per_tick = Some(0.1);
        assert_eq!(
            exposure_to_weather(&obs, PACE).unwrap(),
            "Weather here drains 3 energy a second"
        );
        assert_eq!(loss(0.02, PACE), "0.6 energy a second");
        // Someone elsewhere is not in it; the map still marks the site.
        obs.agent.zone = Some(0);
        assert_eq!(exposure_to_weather(&obs, PACE), None);
        assert_eq!(
            site_label(&Air::default(), &obs, 1, PACE),
            "Weather drains 3 energy a second"
        );
    }

    #[test]
    fn a_slow_trail_says_how_slow_and_for_how_long() {
        let (_, mut obs) = quiet();
        walk(&mut obs, 0.5, Some(1500));
        assert_eq!(
            exposure_to_weather(&obs, PACE).unwrap(),
            "Trail slowed: half speed for 40 s"
        );
        assert_eq!(
            labels(&Air::default(), &quiet().0, &obs, PACE),
            [(Place::Trail(7), "Half speed for 40 s".to_string())]
        );
        walk(&mut obs, 0.25, None);
        assert_eq!(
            exposure_to_weather(&obs, PACE).unwrap(),
            "Trail slowed: 25% of full speed"
        );
        walk(&mut obs, 1.0, Some(1500));
        assert_eq!(exposure_to_weather(&obs, PACE), None);
    }

    #[test]
    fn dirty_air_says_how_much_faster_the_filters_go() {
        let (ep, mut obs) = quiet();
        let mut air = Air::default();
        let mut step = |tick: u64, filters: f64, dirt: f64| {
            obs.tick = tick;
            obs.base.subsystems.biofilter.buffer = filters;
            obs.world[0].extraction_pollution = Some(dirt);
            air.read("a", &obs);
            filter_drain(&air, &ep, tick, PACE)
        };
        assert_eq!(step(300, 20.0, 0.0), None);
        assert_eq!(step(310, 19.97, 0.0), None);
        let six = "Dirty air at Vent Ridge\ndrains the filters 6 times as fast";
        assert_eq!(step(320, 19.79, 0.3).as_deref(), Some(six));
        // A delivery is no change of pace.
        assert_eq!(step(330, 24.6, 0.3).as_deref(), Some(six));
        let slow = "Dirty air at Vent Ridge\ndrains the filters";
        assert_eq!(step(340, 24.56, 0.01).as_deref(), Some(slow));
    }

    #[test]
    fn dirty_air_names_the_filters_and_is_remembered_after_leaving() {
        let (ep, mut obs) = quiet();
        let mut air = Air::default();
        obs.world[0].extraction_pollution = Some(0.5);
        air.read("a", &obs);
        assert_eq!(
            filter_drain(&air, &ep, obs.tick, PACE).unwrap(),
            "Dirty air at Vent Ridge\ndrains the filters"
        );
        assert_eq!(
            site_label(&air, &obs, 1, PACE),
            "Air 50% dirty, costs filters"
        );
        obs.tick = 330;
        obs.world[0].extraction_pollution = Some(0.4);
        air.read("a", &obs);
        assert_eq!(site_label(&air, &obs, 1, PACE), "Air 40% dirty, clearing");
        // Nobody can see the site now, and the filters still pay for it.
        obs.tick = 1230;
        obs.world.clear();
        air.read("a", &obs);
        assert_eq!(
            filter_drain(&air, &ep, obs.tick, PACE).unwrap(),
            "Dirty air at Vent Ridge\ndrains the filters. Checked 30 s ago"
        );
        assert_eq!(site_label(&air, &obs, 1, PACE), "Air 40% dirty, 30 s ago");
        assert_eq!([dirt(0.104), dirt(0.1f32.into()), dirt(0.0)], [11, 10, 0]);
        // A new shift starts with no readings.
        air.read("b", &obs);
        assert_eq!(filter_drain(&air, &ep, obs.tick, PACE), None);
    }

    #[test]
    fn relay_health_and_radio_service_are_separate_and_need_a_current_sighting() {
        use thaw_protocol::seat::{SeatScenarioGoal, SeatScenarioGoalGroup, SeatStructureView};
        use thaw_protocol::types::StructureType;
        let (mut ep, mut obs) = quiet();
        let ridge = ep.zones.last_mut().unwrap();
        ridge.position.x += 100.;
        obs.visible_structures = vec![SeatStructureView {
            structure_id: 7,
            position: ridge.position.clone(),
            structure_type: "CommRelay".into(),
            health_fraction: 0.65,
            operational: true,
        }];
        ep.scenario_goal_groups.clear();
        assert!(relay_lines(&ep, &obs, false).next().is_none());
        let cracked: MapLine = (
            Place::Site(1),
            "Relay online, 65% health".into(),
            color::AMBER,
        );
        assert_eq!(relay_lines(&ep, &obs, true).next().as_ref(), Some(&cracked));

        ep.scenario_goal_groups.push(SeatScenarioGoalGroup {
            any_of: false,
            goals: vec![SeatScenarioGoal::MaintainStructureHealth {
                structure: StructureType::CommRelay,
                zone_id: 1,
                min_health_fraction: 0.85,
            }],
        });
        assert_eq!(relay_lines(&ep, &obs, false).collect::<Vec<_>>(), [cracked]);
        obs.visible_structures[0].health_fraction = 0.90;
        assert_eq!(
            relay_lines(&ep, &obs, false).next(),
            Some((Place::Site(1), "Relay online, 90% health".into(), color::OK))
        );
        obs.visible_structures[0].operational = false;
        assert_eq!(
            relay_lines(&ep, &obs, true).collect::<Vec<_>>(),
            [(
                Place::Site(1),
                "Relay offline, 90% health".into(),
                color::AMBER
            )]
        );
        // A goal reading alone cannot place a relay on the map.
        obs.scenario_structure_health_progress =
            Some(vec![thaw_protocol::wire::ScenarioStructureHealthProgress {
                structure: StructureType::CommRelay,
                zone_id: 1,
                present: true,
                health_fraction: 0.90,
                required_fraction: 0.85,
            }]);
        obs.visible_structures.clear();
        assert!(relay_lines(&ep, &obs, false).next().is_none());
        assert!(relay_lines(&ep, &obs, true).next().is_none());
    }

    #[test]
    fn a_call_names_only_listeners_and_tracks_the_selected_scientist() {
        let (mut ep, mut obs) = quiet();
        ep.agent_count = 4;
        obs.agent.id = 0;
        let mate = &mut obs.team[0];
        mate.agent_id = Some(1);
        mate.in_view = Some(false);
        mate.zone = None;
        obs.available_actions.can_send_message = Some(thaw_protocol::seat::SeatSendInfo {
            bandwidth_remaining: Some(1.),
            agents_in_comm_range: vec![1],
        });
        let (place, label, _) = reach(&ep, &obs).unwrap();
        assert_eq!(place, Place::Site(1));
        assert_eq!(label, "In range: Kepler");
        walk(&mut obs, 1., None);
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .agents_in_comm_range
            .clear();
        let (place, label, _) = reach(&ep, &obs).unwrap();
        assert!(matches!(place, Place::Trail(_)));
        assert_eq!(label, "Radio out of range");
        obs.available_actions.can_send_message = None;
        assert!(reach(&ep, &obs).is_none());
    }

    #[test]
    fn a_shut_trails_label_stays_left_of_the_trail() {
        let mut seat = crate::seat::state::SeatState::new(false);
        for message in fixtures::session() {
            seat.apply(message);
            if seat.latest.is_some() {
                break;
            }
        }
        let ep = &mut seat.hello.as_mut().unwrap().episode;
        let (route, far) = (ep.routes[0].route_id, ep.routes[0].zone_b);
        let zone = ep.zones.iter_mut().find(|z| z.zone_id == far).unwrap();
        zone.name = Some("Glass Basin".into());
        let shut = json!({"route_id": route, "traversable": false});
        let control = json!({
            "interaction_id": 41, "name": "Open Glass Basin", "description": "",
            "zone_id": far, "available": true
        });
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.visible_routes = vec![serde_json::from_value(shut).unwrap()];
        obs.available_actions.can_interact = vec![serde_json::from_value(control).unwrap()];
        let (replay, _) = crate::seat::model::replay_from_hello(seat.hello.as_ref().unwrap());
        let mut app = App::new();
        app.insert_resource(SeatRes(seat))
            .insert_resource(ReplayRes(replay))
            .init_resource::<Air>()
            .init_resource::<Ground>()
            .init_resource::<crate::seat::controls::SeatDesk>()
            .init_resource::<Assets<Font>>()
            .init_resource::<crate::ui::UiFonts>()
            .add_systems(Update, map_labels);
        app.update();
        let mut labels = app.world_mut().query::<(&Place, &Anchor)>();
        let trail = labels
            .iter(app.world())
            .find(|(place, _)| **place == Place::Trail(route));
        assert_eq!(trail.unwrap().1, &Anchor::CENTER_RIGHT);
    }

    #[test]
    fn the_station_counts_down_to_a_landing_until_it_happens() {
        let told = |tick, id| landing(Some((1250, 100)), tick, id, 30.);
        assert_eq!(told(950, 100).unwrap(), "Leviathan lands in 10 s");
        assert_eq!(told(950, 107), None);
        assert_eq!(told(1250, 100), None);
        assert_eq!(landing(None, 950, 100, 30.), None);
    }

    #[test]
    fn a_site_counts_down_to_a_surge_and_then_shows_only_what_is_seen() {
        let due = vec![(400, vec![100, 135]), (1300, vec![135])];
        let (mut ep, mut obs) = quiet();
        ep.exposure = Some(thaw_protocol::seat::SeatExposure {
            onset: 1.,
            treatment: None,
        });
        let mut told = |tick: u64, id: u32, activity: f64| {
            obs.tick = tick;
            obs.world = serde_json::from_value(serde_json::json!([
                {"zone_id": 135, "thaw_level": 0.85, "biosphere_activity": activity, "resources": []}
            ]))
            .unwrap();
            surge(&due, &ep, &obs, SurgeLabel::Map(id), PACE)
        };
        assert_eq!(told(100, 135, 0.5).unwrap(), "Surge in 10 s");
        assert_eq!(told(100, 100, 0.5).unwrap(), "Surge in 10 s");
        assert_eq!(told(100, 107, 0.5), None);
        assert_eq!(
            told(250, 135, 0.5).unwrap(),
            "Surge in 5 s\nMoss exposure doubles"
        );
        // The time has come and the ground is quiet, so it says nothing of it.
        assert_eq!(told(400, 100, 0.5), None);
        assert_eq!(told(400, 135, 0.5).unwrap(), "Surge in 30 s");
        // One the briefing never mentioned shows as soon as it is seen.
        assert_eq!(told(50, 135, 1.0).unwrap(), "Surging");
        assert_eq!(told(1400, 135, 0.5), None);
    }

    #[test]
    fn helmet_warns_only_about_an_announced_surge_here_or_ahead() {
        let (mut ep, mut obs) = quiet();
        ep.exposure = None;
        obs.world.clear();
        let due = [(600, vec![1])];
        let warning = |obs: &SeatObservation| surge(&due, &ep, obs, SurgeLabel::Helmet, PACE);
        obs.tick = 299;
        assert_eq!(warning(&obs), None);
        obs.tick = 300;
        assert_eq!(warning(&obs).unwrap(), "Surge here in 10 s");
        assert_eq!(surge(&[], &ep, &obs, SurgeLabel::Helmet, PACE), None);
        walk(&mut obs, 1., None);
        assert_eq!(warning(&obs), None);
        obs.agent.location.as_mut().unwrap().heading_to_zone = Some(0);
        assert_eq!(warning(&obs), None);
        obs.agent.location.as_mut().unwrap().heading_to_zone = Some(1);
        obs.tick = 450;
        assert_eq!(warning(&obs).unwrap(), "Surge ahead in 5 s");
        assert_eq!(
            surge(&due, &ep, &obs, SurgeLabel::Map(1), PACE).unwrap(),
            "Surge in 5 s"
        );
        obs.tick = 600;
        assert_eq!(warning(&obs), None);
        ep.exposure = Some(thaw_protocol::seat::SeatExposure {
            onset: 1.,
            treatment: None,
        });
        obs.tick = 450;
        assert_eq!(
            surge(&due, &ep, &obs, SurgeLabel::Helmet, PACE).unwrap(),
            "Surge ahead in 5 s\nMoss exposure doubles"
        );
    }
}
