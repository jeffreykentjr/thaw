//! Seat data to the viewer's model (HS-4a).
//!
//! The views draw from `Replay`. In seat mode that model is built here from
//! the seat's own messages and nothing else:
//!
//! - the map from `SeatEpisode` (zones, routes, the outpost), with no nodes;
//! - a node table that grows as the seat sees nodes or is told of them
//!   (`world` and `known_nodes`), every node at its zone's center;
//! - the seat's scientist placed from its zone, or from its route, progress
//!   and heading;
//! - teammates only by zone: at a zone's center while in view in a zone,
//!   otherwise no point at all (in view on a route, or out of view);
//! - fauna at their observed positions, or zone offsets in older recordings;
//! - zones and routes as last seen, else as they started.
//!
//! Alongside each frame, a `SeatFrame` holds what the seat's fog view needs
//! at that tick: the zones and nodes in view, remembered and never seen,
//! and where each teammate stands as far as the seat knows. Nothing here
//! reads the spectator stream; the `no_spectator_reads` test in `mod.rs`
//! checks the source.

use std::collections::{BTreeMap, HashMap};

use bevy::prelude::*;
use thaw_protocol::seat::{SeatHello, SeatObservation, SeatTeamEntry};

use crate::adapter::snake_case;
use crate::overlay_fog::{FogState, FogView, NodeFog};
use crate::replay::{
    AgentFrame, Bandwidth, EpisodeInfo, EventFrame, FaunaFrame, Frame, MapData, NodeFrame, Replay,
    ResourceNode, Route, RouteFrame, SubsystemInfo, Zone, ZoneFrame,
};

/// Where a teammate is, as far as the seat knows.
#[derive(Debug, Clone, PartialEq)]
pub enum TeamPlace {
    /// In view, in this zone.
    InZone(u32),
    /// In view, not in a zone: the seat is told no more (no point).
    OnRoute,
    /// Out of view: the zone it was last seen in (None when last seen on a
    /// route) and the tick.
    LastSeen {
        zone: Option<u32>,
        tick: Option<u64>,
    },
    /// Full vision's team entry without a zone, or an entry with nothing.
    Unknown,
}

#[derive(Debug, Clone, PartialEq)]
pub struct TeamMark {
    pub agent: u32,
    pub place: TeamPlace,
    /// The team block's action word ("moving"), when in view.
    pub action: Option<String>,
}

/// What the seat's fog view shows at one view tick.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct SeatFrame {
    pub tick: u64,
    pub fogged: bool,
    /// Current sightings from this seat's observation. Never inferred from
    /// the spectator replay or from the display-only fauna offsets.
    pub visible_fauna: Vec<thaw_protocol::seat::SeatFaunaView>,
    /// Current observed pollution only, without remembered hidden updates.
    pub pollution: HashMap<u32, f32>,
    pub zones: HashMap<u32, FogState>,
    pub nodes: HashMap<u64, NodeFog>,
    pub team: Vec<TeamMark>,
    /// Where the seat's scientist is, in words ("on the way to Zone 2,
    /// 26% along").
    pub place: String,
}

/// The seat frames, one per view, in tick order.
#[derive(Resource, Debug, Clone, Default)]
pub struct SeatFrames(pub Vec<SeatFrame>);

impl SeatFrames {
    /// Add a frame; one at the same tick replaces it, and one before the
    /// last cuts the later ones (as `Replay::push_frame` does).
    pub fn push(&mut self, frame: SeatFrame) {
        let keep = self.0.partition_point(|f| f.tick < frame.tick);
        self.0.truncate(keep);
        self.0.push(frame);
    }

    /// The frame at or before `tick`.
    pub fn at(&self, tick: f32) -> Option<&SeatFrame> {
        let i = self.0.partition_point(|f| f.tick as f32 <= tick);
        i.checked_sub(1).map(|i| &self.0[i]).or(self.0.first())
    }

    /// The fog view the map, props and regions apply: the seat's own fog,
    /// never a derived one.
    pub fn fog_view(&self, tick: f32, seat: usize) -> FogView {
        match self.at(tick) {
            Some(f) if f.fogged => FogView {
                on: true,
                focus: Some(seat),
                zones: f.zones.clone(),
                nodes: f.nodes.clone(),
                ..default()
            },
            _ => FogView::default(),
        }
    }
}

/// Zone and route state carried between views: the last seen, else the
/// start.
#[derive(Debug, Clone, Default)]
pub struct SeatWorld {
    zones: BTreeMap<u32, ZoneFrame>,
    routes: BTreeMap<u32, RouteFrame>,
}

impl SeatWorld {
    /// Whether a route is open as the seat last saw it (at the start, as
    /// the map gives it). An unknown route counts as open.
    pub fn route_ok(&self, id: u32) -> bool {
        self.routes.get(&id).is_none_or(|r| r.ok)
    }
}

/// A zone's name as the viewer shows it.
pub fn zone_name(name: Option<&str>, id: u32, outpost: u32) -> String {
    crate::ui::words::zone_name(name, id, outpost)
}

/// An empty model with the map the seat may know, and the carried world
/// state at the start.
pub fn replay_from_hello(h: &SeatHello) -> (Replay, SeatWorld) {
    let ep = &h.episode;
    let outpost = ep.outpost.zone_id;
    let mut zones: Vec<Zone> = ep
        .zones
        .iter()
        .map(|z| Zone {
            id: z.zone_id,
            name: zone_name(z.name.as_deref(), z.zone_id, outpost),
            x: z.position.x as f32,
            y: z.position.y as f32,
            is_outpost: z.zone_id == outpost,
            terrain: Some(z.initial_terrain.clone()),
        })
        .collect();
    zones.sort_by_key(|z| z.id);
    let pos = |id: u32| {
        zones
            .iter()
            .find(|z| z.id == id)
            .map(|z| [z.x, z.y])
            .unwrap_or([0.0, 0.0])
    };
    let routes: Vec<Route> = ep
        .routes
        .iter()
        .map(|r| Route {
            id: Some(r.route_id),
            a: pos(r.zone_a),
            b: pos(r.zone_b),
            length: Some(r.length as f32),
        })
        .collect();
    let world = SeatWorld {
        zones: zones
            .iter()
            .map(|z| {
                (
                    z.id,
                    ZoneFrame {
                        id: z.id,
                        terrain: z.terrain.clone().unwrap_or_else(|| "frozen".into()),
                        thaw: 0.0,
                        bio: 0.0,
                    },
                )
            })
            .collect(),
        routes: ep
            .routes
            .iter()
            .map(|r| {
                (
                    r.route_id,
                    RouteFrame {
                        id: r.route_id,
                        terrain: r.initial_terrain.clone(),
                        ok: r.initial_traversable,
                    },
                )
            })
            .collect(),
    };
    let teammates: Vec<String> = h.teammates.iter().map(|t| t.name.clone()).collect();
    let replay = Replay {
        episode: EpisodeInfo {
            config: format!("seat {} with {}", h.seat, teammates.join(", ")),
            max_ticks: ep.max_ticks,
            agent_count: ep.agent_count as usize,
            max_energy: ep.max_energy as f32,
            controller: Some(format!("{} clock", h.arm.clock)),
            // The playhead follows at the display pace.
            tick_rate: Some((h.arm.pace_tps as f32).max(60.0)),
            run_id: Some(h.session_id.clone()),
            perception_range: Some(ep.perception_range as f32),
            bandwidth: Some(Bandwidth {
                max: ep.bandwidth_budget.max,
                refill_per_tick: ep.bandwidth_budget.refill_per_tick,
                refill_every_ticks: ep.bandwidth_budget.refill_every_ticks,
            }),
            shortest_route: ep
                .routes
                .iter()
                .map(|r| r.length as f32)
                .filter(|l| l.is_finite())
                .reduce(f32::min),
            ..default()
        },
        has_buffers: true,
        map: MapData {
            zones,
            routes,
            resources: Vec::new(),
        },
        live: true,
        ..default()
    };
    (replay, world)
}

/// The zone center of `id`.
fn center(replay: &Replay, id: u32) -> Option<Vec2> {
    replay
        .map
        .zones
        .iter()
        .find(|z| z.id == id)
        .map(|z| Vec2::new(z.x, z.y))
}

/// The seat's scientist: at its zone, or along its route from the zone it
/// left toward `heading_to_zone` by `progress` (the sim's own lerp).
pub fn self_position(replay: &Replay, hello: &SeatHello, obs: &SeatObservation) -> Option<Vec2> {
    let loc = obs.agent.location.as_ref();
    if let Some(l) = loc.filter(|l| l.kind == "on_route")
        && let (Some(route), Some(progress)) = (l.route_id, l.progress)
        && let Some(r) = hello.episode.routes.iter().find(|r| r.route_id == route)
    {
        let to = l.heading_to_zone.unwrap_or(r.zone_b);
        let from = if to == r.zone_a { r.zone_b } else { r.zone_a };
        let (a, b) = (center(replay, from)?, center(replay, to)?);
        return Some(a.lerp(b, progress.clamp(0.0, 1.0) as f32));
    }
    let zone = loc.and_then(|l| l.zone_id).or(obs.agent.zone)?;
    center(replay, zone)
}

/// Where the seat's scientist is, in words.
pub fn place_words(replay: &Replay, obs: &SeatObservation) -> String {
    let name = |z: u32| replay.target_label_zone(z).to_string();
    let loc = obs.agent.location.as_ref();
    let target = loc.and_then(|l| l.commanded_target_zone);
    let mut text = match loc {
        Some(l) if l.kind == "on_route" => {
            let to = l.heading_to_zone.map(name).unwrap_or_else(|| "?".into());
            let pct = (l.progress.unwrap_or(0.0) * 100.0).round();
            format!("on the way to {to}, {pct:.0}% along")
        }
        _ => match loc.and_then(|l| l.zone_id).or(obs.agent.zone) {
            Some(z) => format!("at {}", name(z)),
            None => "location unknown".to_string(),
        },
    };
    let heading = loc.and_then(|l| l.heading_to_zone);
    if let Some(t) = target.filter(|t| Some(*t) != heading) {
        text.push_str(&format!(", bound for {}", name(t)));
    }
    text
}

/// The team block's action words as the viewer's action names.
fn team_action(word: &str) -> String {
    match word {
        "moving" => "move",
        "gathering" => "gather",
        "processing" => "process",
        "depositing" => "deposit",
        "repelling" => "repel",
        "idle" | "" => "noop",
        other => other,
    }
    .to_string()
}

fn team_place(e: &SeatTeamEntry) -> TeamPlace {
    match (e.in_view, e.zone) {
        (Some(false), _) => TeamPlace::LastSeen {
            zone: e.last_seen_zone,
            tick: e.last_seen_tick,
        },
        (_, Some(z)) => TeamPlace::InZone(z),
        (Some(true), None) => TeamPlace::OnRoute,
        (None, None) => TeamPlace::Unknown,
    }
}

/// Add the nodes the seat sees or knows of that the table lacks. Returns
/// whether it grew (the views are then rebuilt).
pub fn grow_nodes(replay: &mut Replay, obs: &SeatObservation) -> bool {
    let mut grew = false;
    let mut add = |id: u64, zone: u32, kind: &str, max: Option<f64>, regen: Option<f64>| {
        if replay.map.resources.iter().any(|n| n.id == id) {
            return;
        }
        replay.map.resources.push(ResourceNode {
            id,
            zone_id: zone,
            resource_type: snake_case(kind),
            quantity_max: max.map(|m| m as f32),
            requires_thaw_level: 0.0,
            // Nodes sit at their zone's center; the seat is given no
            // position.
            x: None,
            y: None,
            regen_rate: regen.map(|r| r as f32),
            quality: None,
        });
        grew = true;
    };
    for z in &obs.world {
        let Some(zone) = z.zone_id else { continue };
        for n in &z.resources {
            if let (Some(id), Some(kind)) = (n.node_id, n.resource_type.as_deref()) {
                add(id, zone, kind, n.quantity_max, n.regen_rate);
            }
        }
    }
    for n in &obs.known_nodes {
        if let (Some(id), Some(zone), Some(kind)) = (n.node_id, n.zone, n.resource_type.as_deref())
        {
            add(id, zone, kind, n.quantity_max, n.regen_rate);
        }
    }
    if grew {
        replay.map.resources.sort_by_key(|n| n.id);
    }
    grew
}

/// A fauna marker's offset from its zone center, so several in one zone
/// stay apart.
fn fauna_offset(id: u32) -> Vec2 {
    Vec2::from_angle(id as f32 * 2.4) * 14.0
}

/// One view as a model frame and a seat frame. `grow_nodes` runs first.
pub fn frames_from_view(
    replay: &Replay,
    world: &mut SeatWorld,
    hello: &SeatHello,
    tick: u64,
    obs: &SeatObservation,
) -> (Frame, SeatFrame) {
    let seat = hello.seat;
    let fogged = hello.arm.fogged;

    // Zones and routes: this view's, over the last seen.
    let in_view_zones: Vec<u32> = obs.world.iter().filter_map(|z| z.zone_id).collect();
    for z in &obs.world {
        let Some(id) = z.zone_id else { continue };
        let entry = world.zones.entry(id).or_insert_with(|| ZoneFrame {
            id,
            terrain: "frozen".into(),
            thaw: 0.0,
            bio: 0.0,
        });
        entry.thaw = z.thaw_level.unwrap_or(entry.thaw as f64) as f32;
        entry.bio = z.biosphere_activity.unwrap_or(entry.bio as f64) as f32;
        if let Some(terrain) = &z.terrain {
            entry.terrain = terrain.clone();
        }
    }
    if let (Some(zone), Some(terrain)) = (obs.agent.zone, obs.agent.zone_terrain.as_ref())
        && let Some(entry) = world.zones.get_mut(&zone)
        && obs
            .agent
            .location
            .as_ref()
            .is_none_or(|l| l.kind == "in_zone")
    {
        entry.terrain = terrain.clone();
    }
    for r in &obs.visible_routes {
        let Some(id) = r.route_id else { continue };
        let entry = world.routes.entry(id).or_insert_with(|| RouteFrame {
            id,
            terrain: "frozen".into(),
            ok: true,
        });
        if let Some(t) = &r.terrain {
            entry.terrain = t.clone();
        }
        entry.ok = r.traversable;
    }

    // Nodes: the estimate while in view, else what the seat remembers.
    let mut in_view_nodes: HashMap<u64, (f64, bool, Option<u32>)> = HashMap::new();
    for z in &obs.world {
        for n in &z.resources {
            if let (Some(id), Some(q)) = (n.node_id, n.quantity) {
                in_view_nodes.insert(id, (q, n.accessible, n.gathered_by));
            }
        }
    }
    let known: HashMap<u64, _> = obs
        .known_nodes
        .iter()
        .filter_map(|n| n.node_id.map(|id| (id, n)))
        .collect();
    let mut node_frames = Vec::new();
    let mut node_fog = HashMap::new();
    for n in &replay.map.resources {
        if let Some((q, acc, by)) = in_view_nodes.get(&n.id) {
            node_frames.push(NodeFrame {
                id: n.id,
                q: *q as f32,
                acc: *acc,
                by: *by,
            });
            node_fog.insert(
                n.id,
                NodeFog {
                    state: FogState::InView,
                    remembered: None,
                    seen: Some(tick),
                },
            );
        } else if let Some(k) = known.get(&n.id) {
            node_frames.push(NodeFrame {
                id: n.id,
                q: k.quantity as f32,
                acc: k.accessible,
                by: None,
            });
            node_fog.insert(
                n.id,
                NodeFog {
                    state: FogState::Remembered,
                    remembered: Some(k.quantity as f32),
                    seen: Some(k.known_at_tick),
                },
            );
        } else {
            // Known once, now in neither list (full vision out of range):
            // the frame carries its last value.
            node_fog.insert(
                n.id,
                NodeFog {
                    state: FogState::Remembered,
                    remembered: None,
                    seen: None,
                },
            );
        }
    }
    let zone_fog: HashMap<u32, FogState> = replay
        .map
        .zones
        .iter()
        .map(|z| {
            let state = if in_view_zones.contains(&z.id) {
                FogState::InView
            } else if obs.unseen_zones.contains(&z.id) {
                FogState::Never
            } else {
                FogState::Remembered
            };
            (z.id, state)
        })
        .collect();

    // Scientists: the seat by its location; teammates only at a zone.
    let count = (hello.episode.agent_count as usize).max(seat as usize + 1);
    let mut agents = vec![AgentFrame::default(); count];
    let team: Vec<TeamMark> = obs
        .team
        .iter()
        .filter_map(|e| {
            let agent = e.agent_id?;
            (agent != seat).then(|| TeamMark {
                agent,
                place: team_place(e),
                action: e.action.clone().filter(|_| e.in_view != Some(false)),
            })
        })
        .collect();
    for mark in &team {
        let Some(a) = agents.get_mut(mark.agent as usize) else {
            continue;
        };
        if let TeamPlace::InZone(z) = mark.place
            && let Some(p) = center(replay, z)
        {
            a.x = Some(p.x);
            a.y = Some(p.y);
            a.zone = Some(z);
            // Never drawn between two zones.
            a.snap = true;
        }
        a.action = team_action(mark.action.as_deref().unwrap_or(""));
        let entry = obs.team.iter().find(|e| e.agent_id == Some(mark.agent));
        a.exhausted = entry.and_then(|e| e.is_exhausted).unwrap_or(false);
    }
    if let Some(controller) = &hello.controller {
        for controlled in &obs.controlled_scientists {
            if !controller.scientists.contains(&controlled.scientist) {
                continue;
            }
            if let Some(agent) = agents.get_mut(controlled.scientist as usize) {
                agent.x = Some(controlled.position.x as f32);
                agent.y = Some(controlled.position.y as f32);
                agent.energy = Some(controlled.energy as f32);
                agent.zone = controlled.zone;
                agent.action = snake_case(&controlled.action);
                agent.snap = false;
            }
        }
    }
    if let Some(me) = agents.get_mut(seat as usize) {
        let s = &obs.agent;
        let pos = s
            .position
            .as_ref()
            .map(|p| Vec2::new(p.x as f32, p.y as f32))
            .or_else(|| self_position(replay, hello, obs));
        me.x = pos.map(|p| p.x);
        me.y = pos.map(|p| p.y);
        me.energy = Some(s.energy as f32);
        me.zone = s.zone;
        me.carrying = s
            .inventory
            .iter()
            .filter_map(|slot| {
                let item = slot.item.as_deref()?;
                Some(format!("{} x{}", snake_case(item), slot.quantity))
            })
            .collect();
        let outcome = s.last_action_outcome.as_ref();
        let result = outcome
            .and_then(|o| o.get("result"))
            .and_then(|r| r.as_str());
        let executed = outcome
            .and_then(|o| o.get("action_executed"))
            .and_then(|a| a.get("action_type"))
            .and_then(|t| t.as_str())
            .map(snake_case);
        let on_route = s.location.as_ref().is_some_and(|l| l.kind == "on_route");
        me.action = if on_route {
            "move".into()
        } else if matches!(result, Some("started" | "pending" | "in_progress")) {
            executed.clone().unwrap_or_else(|| "noop".into())
        } else {
            "noop".into()
        };
        me.target = if executed.as_deref() == Some("gather") {
            outcome
                .and_then(|o| o.get("action_executed"))
                .and_then(|a| a.get("target"))
                .and_then(|target| target.as_u64())
                .map(|node| format!("node {node}"))
        } else {
            s.location
                .as_ref()
                .and_then(|l| l.commanded_target_zone)
                .filter(|_| me.action == "move")
                .map(|z| format!("zone {z}"))
        };
        me.last = executed;
        me.last_result = result.map(str::to_string);
        me.last_tick = outcome
            .and_then(|o| o.get("outcome_tick"))
            .and_then(|t| t.as_u64());
        me.bandwidth = obs
            .available_actions
            .can_send_message
            .as_ref()
            .and_then(|c| c.bandwidth_remaining)
            .map(|b| b.max(0.0) as u32);
    }

    let fauna = obs
        .visible_fauna
        .iter()
        .filter_map(|f| {
            let id = f.fauna_id?;
            let zone = f.zone_id?;
            let p = f
                .position
                .as_ref()
                .map(|p| Vec2::new(p.x as f32, p.y as f32))
                .filter(|p| p.is_finite())
                .or_else(|| center(replay, zone).map(|p| p + fauna_offset(id)))?;
            Some(FaunaFrame {
                id,
                kind: f.fauna_type.clone().unwrap_or_default().to_lowercase(),
                x: p.x,
                y: p.y,
                state: f.behavior_state.clone().unwrap_or_default().to_lowercase(),
                zone: Some(zone),
                target: f.apparent_target,
                departs_in: f.departs_in_ticks,
                repel_points: f.repel_points,
                repel_left: f.repel_window_remaining.map(|r| r as u32),
                strike_ready: f.strike_ready,
            })
        })
        .collect();

    let b = &obs.base;
    let power = &b.subsystems.power;
    let frame = Frame {
        tick,
        base_health: Some(b.integrity as f32),
        agents,
        buffers: Some(BTreeMap::from([
            ("thermal".to_string(), b.subsystems.thermal.buffer as f32),
            ("power".to_string(), power.buffer as f32),
            (
                "biofilter".to_string(),
                b.subsystems.biofilter.buffer as f32,
            ),
        ])),
        thaw: None,
        nodes: Some(node_frames),
        zones: Some(world.zones.values().cloned().collect()),
        routes: Some(world.routes.values().cloned().collect()),
        events: obs
            .observed_events
            .iter()
            .filter(|e| {
                e.tick <= tick
                    && replay
                        .frames
                        .iter()
                        .rev()
                        .find(|f| f.tick < tick)
                        .is_none_or(|f| e.tick > f.tick)
            })
            .map(|e| EventFrame {
                text: e.text.clone(),
                kind: Some(e.kind.clone()),
                effect: e.effect.clone(),
                tick: Some(e.tick),
                zones: e.zones.clone(),
                fauna: e.fauna.as_ref().map(|f| crate::replay::EventFauna {
                    fauna_id: f.fauna_id,
                    agent: f.agent,
                    energy_lost: f.energy_lost,
                    contributors: f.contributors.clone(),
                }),
            })
            .chain(
                obs.events
                    .iter()
                    .filter(|text| !obs.observed_events.iter().any(|e| &e.text == *text))
                    .map(|e| EventFrame::from(e.as_str())),
            )
            .collect(),
        fauna,
        structures: obs
            .visible_structures
            .iter()
            .map(|s| crate::replay::StructureFrame {
                id: s.structure_id,
                kind: snake_case(&s.structure_type),
                x: s.position.x as f32,
                y: s.position.y as f32,
                hp: s.health_fraction,
                op: s.operational,
            })
            .collect(),
        power_ok: Some(power.operational && power.buffer > 0.0),
        messages: Vec::new(),
    };
    let seat_frame = SeatFrame {
        tick,
        fogged,
        visible_fauna: obs.visible_fauna.clone(),
        pollution: obs
            .world
            .iter()
            .filter_map(|z| Some((z.zone_id?, z.extraction_pollution? as f32)))
            .collect(),
        zones: zone_fog,
        nodes: node_fog,
        team,
        place: place_words(replay, obs),
    };
    (frame, seat_frame)
}

/// The subsystem maxima, from a view.
pub fn subsystems(obs: &SeatObservation) -> BTreeMap<String, SubsystemInfo> {
    let s = &obs.base.subsystems;
    BTreeMap::from([
        (
            "thermal".to_string(),
            SubsystemInfo {
                buffer_max: s.thermal.buffer_max as f32,
            },
        ),
        (
            "power".to_string(),
            SubsystemInfo {
                buffer_max: s.power.buffer_max as f32,
            },
        ),
        (
            "biofilter".to_string(),
            SubsystemInfo {
                buffer_max: s.biofilter.buffer_max as f32,
            },
        ),
    ])
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use thaw_protocol::seat::{SeatServerMessage, SeatView};

    fn hello_and_views(msgs: &[SeatServerMessage]) -> (SeatHello, Vec<SeatView>) {
        let hello = msgs
            .iter()
            .find_map(|m| match m {
                SeatServerMessage::Hello(h) => Some(h.clone()),
                _ => None,
            })
            .unwrap();
        let views = msgs
            .iter()
            .filter_map(|m| match m {
                SeatServerMessage::View(v) => Some(v.clone()),
                _ => None,
            })
            .collect();
        (hello, views)
    }

    /// The seat's first-person eye reads its history's fog from the seat's
    /// own frames and nothing after the playhead: cutting the seat's data
    /// after a view leaves the eye at that view unchanged, and the history
    /// reads the seat frames' fog, not one derived from true frames.
    #[test]
    fn the_seat_eye_reads_only_the_seats_own_frames_up_to_the_playhead() {
        use crate::ego::{EyeMemo, FogHistory, eye_pose};
        use crate::replay::ReplayRes;
        let (hello, views) = hello_and_views(&fixtures::session());
        let k = hello.seat as usize;
        let build = |upto: usize| {
            let (mut r, mut world) = replay_from_hello(&hello);
            r.register::<crate::fx::beats::BeatTable>();
            r.register::<EyeMemo>();
            let mut frames = SeatFrames::default();
            for v in &views[..upto] {
                grow_nodes(&mut r, &v.obs);
                let (frame, seat) = frames_from_view(&r, &mut world, &hello, v.tick, &v.obs);
                r.push_frame(frame);
                frames.push(seat);
            }
            (ReplayRes(r), frames)
        };
        let (full, full_frames) = build(views.len());
        let eye = |r: &ReplayRes, frames: &SeatFrames, tick: f32| {
            let fog = frames.fog_view(tick, k);
            assert!(fog.on);
            eye_pose(
                r,
                Some(&fog),
                FogHistory::Seat(frames, k),
                None,
                k,
                tick,
                tick / 60.0,
            )
        };
        for cut in [views.len() / 3, views.len() / 2, views.len() * 2 / 3] {
            let (part, part_frames) = build(cut + 1);
            let tick = views[cut].tick as f32;
            let whole = eye(&full, &full_frames, tick);
            assert!(whole.is_some());
            assert_eq!(whole, eye(&part, &part_frames, tick), "view {cut}");
        }
        let tick = views[views.len() / 2].tick as f32;
        assert_eq!(
            FogHistory::Seat(&full_frames, k).at(&full, tick),
            Some(full_frames.fog_view(tick, k))
        );
    }

    #[test]
    fn the_map_comes_from_the_seat_episode_without_nodes() {
        let (hello, _) = hello_and_views(&fixtures::capture());
        let (r, _) = replay_from_hello(&hello);
        assert_eq!(r.map.zones.len(), 7);
        assert_eq!(r.map.routes.len(), 7);
        assert!(r.map.resources.is_empty(), "no node is known at hello");
        assert_eq!(r.map.zones[0].name, "Station Nansen");
        assert_eq!(r.map.zones[2].name, "Zone 2");
        assert!(r.episode.fauna_schedule.is_empty());
        assert!(r.episode.thaw_centers.is_empty());
        assert_eq!(r.episode.perception_range, Some(60.0));
        assert_eq!(r.episode.agent_count, 2);
    }

    #[test]
    fn the_capture_view_places_the_seat_on_its_route_and_no_teammate_point() {
        let (hello, views) = hello_and_views(&fixtures::capture());
        let (mut r, mut world) = replay_from_hello(&hello);
        let v = &views[0];
        assert!(grow_nodes(&mut r, &v.obs), "node 9 joins the table");
        assert!(!grow_nodes(&mut r, &v.obs));
        assert_eq!(r.map.resources.len(), 1);
        let node = &r.map.resources[0];
        assert_eq!((node.id, node.zone_id), (9, 2));
        assert_eq!(node.resource_type, "geothermal_ore");
        assert_eq!(node.position(), None, "at the zone center");
        let (frame, seat) = frames_from_view(&r, &mut world, &hello, v.tick, &v.obs);
        // Route 1 runs from zone 0 (0, 0) to zone 2 (-80, 0); 0.256 along.
        let me = &frame.agents[0];
        assert!((me.x.unwrap() - -80.0 * 0.2562499).abs() < 1e-3);
        assert_eq!(me.y, Some(0.0));
        assert_eq!(me.action, "move");
        assert_eq!(me.target.as_deref(), Some("zone 2"));
        // Kepler is in view on a route: no point, a badge.
        assert_eq!(frame.agents[1].x, None);
        assert_eq!(seat.team[0].place, TeamPlace::OnRoute);
        // Fog states from the seat data.
        assert_eq!(seat.zones[&0], FogState::InView);
        assert_eq!(seat.zones[&2], FogState::InView);
        assert_eq!(seat.zones[&1], FogState::Never);
        assert_eq!(seat.nodes[&9].state, FogState::InView);
        let n = &frame.nodes.as_ref().unwrap()[0];
        assert!((n.q - 29.967).abs() < 1e-3, "the seat's estimate");
    }

    #[test]
    fn a_session_grows_its_nodes_and_remembers_them() {
        let (hello, views) = hello_and_views(&fixtures::session());
        let (mut r, mut world) = replay_from_hello(&hello);
        let mut frames = SeatFrames::default();
        let mut remembered = 0;
        let mut ghosts = 0;
        for v in &views {
            grow_nodes(&mut r, &v.obs);
            let (frame, seat) = frames_from_view(&r, &mut world, &hello, v.tick, &v.obs);
            // A teammate has a point only at a zone's center.
            if let (Some(x), Some(y)) = (frame.agents[1].x, frame.agents[1].y) {
                assert!(
                    r.map.zones.iter().any(|z| z.x == x && z.y == y),
                    "teammate between zones at tick {}",
                    v.tick
                );
                assert!(frame.agents[1].snap);
            }
            remembered += seat
                .nodes
                .values()
                .filter(|n| n.state == FogState::Remembered)
                .count();
            ghosts += seat
                .team
                .iter()
                .filter(|m| matches!(m.place, TeamPlace::LastSeen { .. }))
                .count();
            r.push_frame(frame);
            frames.push(seat);
        }
        assert!(r.map.resources.len() >= 5, "{}", r.map.resources.len());
        assert!(remembered > 0 && ghosts > 0);
        // Every node in the table was seen or told: none from anywhere else.
        let last = views.last().unwrap();
        for n in &r.map.resources {
            assert!(
                last.obs.known_nodes.iter().any(|k| k.node_id == Some(n.id)),
                "node {} not in the seat's memory",
                n.id
            );
        }
        let fog = frames.fog_view(last.tick as f32, 0);
        assert!(fog.on && fog.focus == Some(0));
        assert!(fog.hidden_fauna.is_empty() && fog.dimmed_agents.is_empty());
    }

    #[test]
    fn observed_events_keep_original_time_and_do_not_repeat_on_refresh() {
        use thaw_protocol::seat::{SeatEventFauna, SeatObservedEvent};

        let (hello, views) = hello_and_views(&fixtures::capture());
        let (mut replay, mut world) = replay_from_hello(&hello);
        let mut obs = views[0].obs.clone();
        obs.events.clear();
        obs.observed_events.clear();
        let tick = views[0].tick;
        let (before, _) = frames_from_view(&replay, &mut world, &hello, tick - 4, &obs);
        replay.push_frame(before);
        obs.observed_events = vec![SeatObservedEvent {
            text: "leviathan_repelled".into(),
            kind: "leviathan_repelled".into(),
            effect: None,
            tick: tick - 2,
            zones: vec![0],
            fauna: Some(SeatEventFauna {
                fauna_id: Some(7),
                agent: None,
                energy_lost: None,
                contributors: vec![0],
            }),
        }];
        obs.events.push("leviathan_repelled".into());
        let (frame, _) = frames_from_view(&replay, &mut world, &hello, tick, &obs);
        assert_eq!(frame.events.len(), 1);
        assert_eq!(frame.events[0].tick, Some(tick - 2));
        assert_eq!(frame.events[0].fauna.as_ref().unwrap().fauna_id, Some(7));
        replay.push_frame(frame);
        let (replacement, _) = frames_from_view(&replay, &mut world, &hello, tick, &obs);
        assert_eq!(
            replacement.events.len(),
            1,
            "same-tick replacement keeps its event"
        );
        let (refresh, _) = frames_from_view(&replay, &mut world, &hello, tick + 3, &obs);
        assert!(
            refresh.events.is_empty(),
            "cached history must not trigger twice"
        );
        obs.observed_events[0].tick = tick + 20;
        let (future, _) = frames_from_view(&replay, &mut world, &hello, tick + 3, &obs);
        assert!(future.events.is_empty(), "future effects remain unknown");
    }

    #[test]
    fn fauna_uses_observed_coordinates_with_legacy_zone_fallback() {
        let messages: Vec<_> = fixtures::SERVER
            .iter()
            .map(|(_, text)| serde_json::from_str(text).unwrap())
            .collect();
        let (hello, views) = hello_and_views(&messages);
        let (r, mut world) = replay_from_hello(&hello);
        let mut obs = views[0].obs.clone();
        let zone = r.map.zones[0].id;
        obs.visible_fauna[0].zone_id = Some(zone);
        let (frame, _) = frames_from_view(&r, &mut world, &hello, 120, &obs);
        assert_eq!(
            Vec2::new(frame.fauna[0].x, frame.fauna[0].y),
            Vec2::new(14.0, -7.0)
        );

        obs.visible_fauna[0].position = None;
        let (legacy, _) = frames_from_view(&r, &mut world, &hello, 120, &obs);
        let old = center(&r, zone).unwrap() + fauna_offset(9);
        assert_eq!(Vec2::new(legacy.fauna[0].x, legacy.fauna[0].y), old);

        obs.visible_fauna[0].position = Some(thaw_protocol::seat::SeatPoint {
            x: f64::MAX,
            y: 0.0,
        });
        let (invalid, _) = frames_from_view(&r, &mut world, &hello, 120, &obs);
        assert_eq!(invalid.fauna[0], legacy.fauna[0]);
        obs.visible_fauna.clear();
        let (hidden, seat) = frames_from_view(&r, &mut world, &hello, 121, &obs);
        assert!(hidden.fauna.is_empty() && seat.visible_fauna.is_empty());
    }
}
