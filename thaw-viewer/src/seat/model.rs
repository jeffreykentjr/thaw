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

/// A field control as the seat observes it. The offer names its zone alone.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SeatControl {
    pub id: u32,
    pub zone: u32,
    /// The offer says it has done its work.
    pub used: bool,
}

/// What the seat's fog view shows at one view tick.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct SeatFrame {
    pub tick: u64,
    /// The scientist's own processing or delivery receipt at this view.
    pub cargo_receipt: Option<String>,
    pub fogged: bool,
    /// Current sightings from this seat's observation. Never inferred from
    /// the spectator replay or from the display-only fauna offsets.
    pub visible_fauna: Vec<thaw_protocol::seat::SeatFaunaView>,
    /// Current observed pollution only, without remembered hidden updates.
    pub pollution: HashMap<u32, f32>,
    /// Zones shown with a deposit that melts, and whether it has.
    pub melted: HashMap<u32, bool>,
    /// What each living patch the seat knows of has left.
    pub patches: HashMap<u32, f32>,
    /// The trail under the scientist's boots is slowed for a time, as by an
    /// icefall.
    pub icefall: bool,
    /// Zones this observation shows under active weather.
    pub weather: std::collections::HashSet<u32>,
    /// Routes this observation lists, and the slowed ones' multipliers.
    pub routes_seen: std::collections::HashSet<u32>,
    pub route_slow: HashMap<u32, f32>,
    /// Listed routes shut or slowed for a time by snow or an icefall.
    pub snowed: std::collections::HashSet<u32>,
    /// A leviathan and the noise level in each zone this observation shows.
    pub presence: HashMap<u32, (bool, f32)>,
    /// Quarantines by agent id, from the public quarantine list.
    pub quarantined: HashMap<u32, u64>,
    /// Whether the station's thermal system works, when the base status
    /// says.
    pub thermal_ok: Option<bool>,
    /// Team research already reported by this observation at this tick.
    pub research_count: usize,
    /// The exposure of each scientist the player commands, as a share of the
    /// level where it takes hold, as on the gauges; empty without gauges.
    pub exposure: HashMap<u32, f32>,
    /// The zone the seat's scientist stands in, and its ground.
    pub zone: Option<u32>,
    pub terrain: Option<String>,
    /// Field controls this observation offers.
    pub controls: Vec<SeatControl>,
    /// Item and quantity in each slot of the station's raw cache, on episodes
    /// that have one.
    pub cache: Option<Vec<(Option<String>, u32)>>,
    /// Item, loaded and required count of each good the departure depot
    /// takes, on episodes that have one.
    pub depot: Option<Vec<(String, u32, u32)>>,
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
        i.checked_sub(1).map(|i| &self.0[i])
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
            Some(_) => FogView::default(),
            None => FogView {
                on: true,
                focus: Some(seat),
                ..default()
            },
        }
    }
}

/// Zone and route state carried between views: the last seen, else the
/// start.
#[derive(Debug, Clone, Default)]
pub struct SeatWorld {
    zones: BTreeMap<u32, ZoneFrame>,
    routes: BTreeMap<u32, RouteFrame>,
    builds: BTreeMap<u32, Build>,
}

/// A build in hand. The order's first report names the structure and the
/// ticks it takes ("started CommRelay, ticks_remaining=120"); later ones
/// give only the ticks left. The scientists the player directs report the
/// same way. A teammate who only happens to be in view gives neither.
#[derive(Debug, Clone, Default)]
struct Build {
    kind: Option<String>,
    total: Option<u64>,
    done_at: Option<u64>,
}

impl Build {
    fn report(&mut self, detail: &str, tick: u64) {
        let left = detail
            .rsplit_once("ticks_remaining=")
            .and_then(|(_, n)| n.trim().parse::<u64>().ok());
        if let Some(left) = left {
            self.done_at = Some(tick + left);
        }
        if let Some(started) = detail.strip_prefix("started ") {
            self.kind = started.split(',').next().map(|kind| kind.trim().into());
            self.total = left;
        }
    }

    fn progress(&self, tick: u64) -> Option<f32> {
        let total = self.total.filter(|total| *total > 0)?;
        let left = self.done_at?.saturating_sub(tick);
        Some((1.0 - left as f32 / total as f32).clamp(0.0, 1.0))
    }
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
        builds: BTreeMap::new(),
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
            pace: Some(h.arm.pace_tps as f32).filter(|pace| *pace > 0.0),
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
            let shut = obs
                .visible_routes
                .iter()
                .any(|r| r.route_id == l.route_id && !r.traversable);
            if shut {
                format!("stuck at {pct:.0}%, trail shut")
            } else {
                format!("on the way to {to}, {pct:.0}% along")
            }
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
/// whether it grew (the dependent presentation layers are then refreshed).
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
        // A move that has arrived is the last action until the next one.
        if a.action == "move" && matches!(mark.place, TeamPlace::InZone(_)) {
            a.action = "noop".into();
        }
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
        me.own_inventory_complete = s.inventory.iter().all(|slot| {
            slot.quantity.is_finite()
                && slot.quantity >= 0.0
                && slot.quantity.fract() == 0.0
                && (slot.quantity == 0.0
                    || slot
                        .item
                        .as_deref()
                        .is_some_and(|item| !item.trim().is_empty()))
        });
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
        me.target = if let Some(label) = match executed.as_deref() {
            Some("gather") => Some("node"),
            Some("repair") => Some("structure"),
            Some("give_raw") => Some("scientist"),
            _ => None,
        } {
            outcome
                .and_then(|o| o.get("action_executed"))
                .and_then(|a| a.get("target"))
                .and_then(|target| target.as_u64())
                .map(|target| format!("{label} {target}"))
        } else {
            s.location
                .as_ref()
                // Keyboard travel exposes its next zone without a latched
                // point-and-click destination. Both are owned observations.
                .and_then(|l| l.commanded_target_zone.or(l.heading_to_zone))
                .filter(|_| me.action == "move")
                .map(|z| format!("zone {z}"))
        };
        me.last = executed;
        me.last_result = result.map(str::to_string);
        me.last_tick = outcome
            .and_then(|o| o.get("outcome_tick"))
            .and_then(|t| t.as_u64());
        me.own_action_observed = true;
        if me.last.as_deref() == Some("gather") {
            let node = outcome
                .and_then(|o| o.get("action_executed"))
                .and_then(|a| a.get("target"))
                .and_then(|n| n.as_u64());
            // Use only descriptors in this observation. The map may already
            // contain nodes learned by later frames during an offline rebuild.
            let kinds: Vec<String> = obs
                .world
                .iter()
                .flat_map(|z| &z.resources)
                .filter(|n| n.node_id.is_some() && n.node_id == node)
                .filter_map(|n| n.resource_type.as_deref().map(snake_case))
                .chain(
                    obs.known_nodes
                        .iter()
                        .filter(|n| {
                            n.node_id.is_some() && n.node_id == node && n.known_at_tick <= tick
                        })
                        .filter_map(|n| n.resource_type.as_deref().map(snake_case)),
                )
                .collect();
            let material = kinds
                .first()
                .filter(|first| kinds.iter().all(|kind| kind == *first))
                .map_or(crate::fx::contact::ContactMaterial::Generic, |kind| {
                    crate::fx::contact::ContactMaterial::from_resource(kind)
                });
            me.gather_receipt = Some(crate::fx::contact::GatherReceipt {
                node,
                material,
                at: None,
                surface: None,
            });
        }
        me.own_work_pending = matches!(me.action.as_str(), "gather" | "process")
            && me.last_tick.is_some_and(|at| at <= tick)
            && matches!(result, Some("started" | "pending" | "in_progress"));
        me.bandwidth = obs
            .available_actions
            .can_send_message
            .as_ref()
            .and_then(|c| c.bandwidth_remaining)
            .map(|b| b.max(0.0) as u32);
    }
    world
        .builds
        .retain(|k, _| agents.get(*k as usize).is_some_and(|a| a.action == "build"));
    for (k, agent) in agents.iter_mut().enumerate() {
        if agent.action != "build" {
            continue;
        }
        let build = world.builds.entry(k as u32).or_default();
        if k == seat as usize
            && let Some(outcome) = &obs.agent.last_action_outcome
            && let Some(detail) = outcome.get("detail").and_then(|d| d.as_str())
        {
            let at = outcome.get("outcome_tick").and_then(|t| t.as_u64());
            build.report(detail, at.unwrap_or(tick));
        } else if let Some(detail) = obs
            .controlled_scientists
            .iter()
            .find(|c| c.scientist == k as u32)
            .and_then(|c| c.build.as_deref())
        {
            build.report(detail, tick);
        }
        agent.target = build.kind.clone();
        agent.progress = build.progress(tick);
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
    let mut frame = Frame {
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
    let earlier = replay.frames.partition_point(|f| f.tick < tick);
    let window = replay.episode.repel_window.unwrap_or(u64::MAX);
    land_crew_signals(&mut frame, &replay.frames[..earlier], window, seat as usize);
    let seat_frame = SeatFrame {
        tick,
        cargo_receipt: obs.agent.last_action_outcome.as_ref().and_then(|r| {
            if r["result"] != "success"
                || r["outcome_tick"].as_u64()? > tick
                || !matches!(
                    r["action_executed"]["action_type"].as_str(),
                    Some("process" | "deposit")
                )
            {
                return None;
            }
            Some(r["detail"].as_str()?.to_owned())
        }),
        fogged,
        visible_fauna: obs.visible_fauna.clone(),
        pollution: obs
            .world
            .iter()
            .filter_map(|z| Some((z.zone_id?, z.extraction_pollution? as f32)))
            .collect(),
        snowed: obs
            .visible_routes
            .iter()
            .filter(|r| {
                let slowed = r.slowdown_ends_at_tick.is_some()
                    && r.movement_speed_multiplier.is_some_and(|s| s < 1.0);
                slowed
                    || !r.traversable
                        && !r
                            .terrain
                            .as_deref()
                            .is_some_and(|t| t.eq_ignore_ascii_case("flooded"))
            })
            .filter_map(|r| r.route_id)
            .collect(),
        icefall: obs
            .agent
            .location
            .as_ref()
            .and_then(|l| l.route_id)
            .and_then(|id| obs.visible_routes.iter().find(|r| r.route_id == Some(id)))
            .is_some_and(|r| {
                r.slowdown_ends_at_tick.is_some()
                    && r.movement_speed_multiplier.is_some_and(|s| s < 1.0)
            }),
        patches: obs
            .known_nodes
            .iter()
            .filter(|n| {
                (n.resource_type.as_deref()).is_some_and(|r| snake_case(r) == "xenoflora_sample")
            })
            .filter_map(|n| Some((n.zone?, n.quantity as f32)))
            .collect(),
        melted: obs
            .world
            .iter()
            .filter_map(|z| {
                let mark = z
                    .resources
                    .iter()
                    .filter_map(|r| r.melts_at_thaw)
                    .reduce(f64::min)?;
                Some((z.zone_id?, z.thaw_level? >= mark))
            })
            .collect(),
        weather: obs
            .world
            .iter()
            .filter(|z| z.weather_active == Some(true))
            .filter_map(|z| z.zone_id)
            .collect(),
        routes_seen: obs
            .visible_routes
            .iter()
            .filter_map(|r| r.route_id)
            .collect(),
        route_slow: obs
            .visible_routes
            .iter()
            .filter_map(|r| Some((r.route_id?, r.movement_speed_multiplier?)))
            .collect(),
        presence: obs
            .world
            .iter()
            .filter_map(|z| {
                Some((
                    z.zone_id?,
                    (
                        z.has_leviathan.unwrap_or(false),
                        z.noise_level.unwrap_or(0.0) as f32,
                    ),
                ))
            })
            .collect(),
        quarantined: obs
            .quarantined_until
            .iter()
            .flatten()
            .filter_map(|q| Some((q.agent_id, q.until_tick?)))
            .collect(),
        thermal_ok: Some(obs.base.subsystems.thermal.operational),
        research_count: obs.research_unlocked.as_ref().map_or(0, Vec::len),
        exposure: hello
            .episode
            .exposure
            .iter()
            .flat_map(|rules| {
                obs.controlled_scientists
                    .iter()
                    .filter_map(|s| Some((s.scientist, (s.exposure? / rules.onset) as f32)))
            })
            .collect(),
        zone: obs.agent.zone,
        terrain: match obs.agent.location.as_ref() {
            // Between zones the scientist walks the route's own ground.
            Some(l) if l.kind == "on_route" => obs
                .visible_routes
                .iter()
                .find(|r| r.route_id.is_some() && r.route_id == l.route_id)
                .and_then(|r| r.terrain.as_deref()),
            _ => obs.agent.zone_terrain.as_deref(),
        }
        .map(snake_case),
        controls: obs
            .available_actions
            .can_interact
            .iter()
            .map(|offer| SeatControl {
                id: offer.interaction_id,
                zone: offer.zone_id,
                used: matches!(
                    offer.unavailable_reason.as_deref(),
                    Some("already used" | "route gate is already open")
                ),
            })
            .collect(),
        cache: obs.raw_cache.as_ref().map(|cache| {
            cache
                .slots
                .iter()
                .map(|slot| (slot.item_type.clone(), slot.quantity))
                .collect()
        }),
        depot: obs.extraction.as_ref().map(|depot| {
            let count = |v: &serde_json::Value, key: &str| {
                v.get(key)
                    .and_then(serde_json::Value::as_u64)
                    .map_or(0, |n| u32::try_from(n).unwrap_or(u32::MAX))
            };
            let supplies = [
                ("heat_cell", &depot.heat_cells),
                ("fuel_rod", &depot.fuel_rods),
                ("filter_compound", &depot.filter_compound),
            ]
            .into_iter()
            .filter_map(|(item, v)| {
                let v = v.as_ref()?;
                Some((item.to_string(), count(v, "stored"), count(v, "required")))
            });
            // An extraction mission lists its custom goods as delivery goals.
            let custom = obs.scenario_item_progress.iter().flatten();
            supplies
                .chain(custom.map(|g| (g.item.observation_id(), g.delivered, g.required)))
                .collect()
        }),
        zones: zone_fog,
        nodes: node_fog,
        team,
        place: place_words(replay, obs),
    };
    let fog = SeatFrames(vec![seat_frame.clone()]).fog_view(tick as f32, seat as usize);
    let me = &frame.agents[seat as usize];
    let support = if me
        .x
        .zip(me.y)
        .is_some_and(|(x, y)| x.is_finite() && y.is_finite())
    {
        crate::fx::contact::GatherSupport::from_view(&replay.map, &frame, &fog)
    } else {
        default()
    };
    frame.agents[seat as usize].own_gather_support = Some(support);
    if frame.agents[seat as usize].gather_receipt.is_some() {
        // Reprojecting a prefix with a fully grown map must not select a
        // later crystal or ore site's layout. Use this observation's public
        // descriptors, including only remembered knowledge already acquired.
        let mut kinds: HashMap<u64, Vec<(u32, String)>> = HashMap::new();
        for (id, zone, kind) in obs
            .world
            .iter()
            .flat_map(|z| {
                z.resources.iter().filter_map(move |n| {
                    Some((n.node_id?, z.zone_id?, n.resource_type.as_deref()?))
                })
            })
            .chain(
                obs.known_nodes
                    .iter()
                    .filter(|n| n.known_at_tick <= tick)
                    .filter_map(|n| Some((n.node_id?, n.zone?, n.resource_type.as_deref()?))),
            )
        {
            kinds.entry(id).or_default().push((zone, snake_case(kind)));
        }
        let mut map = replay.map.clone();
        map.resources.retain(|n| {
            kinds.get(&n.id).is_some_and(|kinds| {
                !kinds.is_empty()
                    && kinds
                        .iter()
                        .all(|(zone, kind)| *zone == n.zone_id && kind == &n.resource_type)
            })
        });
        let mut prefix = crate::replay::ReplayRes(Replay {
            episode: replay.episode.clone(),
            map,
            frames: vec![frame.clone()],
            ..default()
        });
        crate::art::installed_terrain::carry_into_prefix(replay, &mut prefix);
        crate::art::station_layout::carry_into_prefix(replay, &mut prefix);
        let me = &mut frame.agents[seat as usize];
        let eye =
            me.x.zip(me.y)
                .map(|(x, y)| Vec3::new(x, crate::ego::EYE_HEIGHT, y));
        let heading = crate::ego::heading_in(
            replay,
            crate::ego::EgoInputs {
                fog: Some(&fog),
                anchors: None,
            },
            seat as usize,
            tick as f32,
        );
        let receipt = me.gather_receipt.as_mut().unwrap();
        receipt.surface = receipt.node.zip(eye).and_then(|(id, eye)| {
            crate::fx::beats::gather_surface(&prefix, &fog, id, tick as f32, eye, heading)
        });
        receipt.at = receipt.surface.map(|surface| surface.at);
    }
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

/// A view shows that a crewmate is signaling but not that the signal landed.
/// The leviathan's count says how many just landed: mark that many crewmates,
/// longest signaling first, and nobody when the view can't tell which it was. The event that
/// drives it off names everyone who took part: mark those not yet marked.
fn land_crew_signals(frame: &mut Frame, earlier: &[Frame], window: u64, seat: usize) {
    let Some(before) = earlier.last() else {
        return;
    };
    let signaling = |a: &AgentFrame| a.action.starts_with("repel");
    let mut landings = Vec::new();
    for leviathan in before.fauna.iter().filter(|f| f.kind == "leviathan") {
        let mut crew: Vec<usize> = (0..frame.agents.len())
            .filter(|&k| {
                k != seat
                    && frame.agents[k].zone == leviathan.zone
                    && before
                        .agents
                        .get(k)
                        .is_some_and(|a| a.zone == leviathan.zone && signaling(a))
            })
            .collect();
        let driven_off = frame
            .events
            .iter()
            .find(|e| crate::art::beasts::repel_matches(e, leviathan, before.tick, frame.tick));
        let mut at = frame.tick;
        if let Some(event) = driven_off {
            at = event.tick.unwrap_or(at);
            let names = event.fauna.as_ref().map_or(&[][..], |f| &f.contributors);
            let marked = |k: usize| {
                earlier
                    .iter()
                    .rev()
                    .take_while(|f| at - f.tick < window)
                    .any(|f| f.agents.get(k).is_some_and(|a| a.signal_observed))
            };
            crew.retain(|&k| names.contains(&(k as u32)) && !marked(k));
        } else {
            let now = frame.fauna.iter().find(|f| f.id == leviathan.id);
            let Some(count) = now.and_then(|f| f.repel_points) else {
                continue;
            };
            // The oldest signal stops counting when its window runs out.
            let expired = leviathan
                .repel_left
                .is_some_and(|left| u64::from(left) <= at - before.tick);
            let had = leviathan.repel_points.unwrap_or(0);
            let own = frame.agents.get(seat).is_some_and(|a| {
                a.zone == leviathan.zone
                    && a.last.as_deref() == Some("repel")
                    && a.last_result.as_deref() == Some("success")
                    && a.last_tick.is_some_and(|t| t > before.tick && t <= at)
            });
            let landed = count
                .saturating_sub(had.saturating_sub(expired.into()))
                .saturating_sub(own.into()) as usize;
            // Signals take equally long, so they land in the order they
            // began. Of two that began together, the one now over landed.
            let order = |&k: &usize| {
                let began = earlier
                    .iter()
                    .rev()
                    .map_while(|f| {
                        f.agents
                            .get(k)
                            .filter(|a| signaling(a))
                            .map(|a| (f.tick, a))
                    })
                    .scan(false, |done, (tick, a)| {
                        let again = std::mem::replace(done, a.signal_observed);
                        (!again).then_some(tick)
                    })
                    .last();
                (began, signaling(&frame.agents[k]))
            };
            crew.sort_by_cached_key(order);
            if landed > 0
                && let (Some(a), Some(b)) = (crew.get(landed - 1), crew.get(landed))
                && order(a) == order(b)
            {
                continue;
            }
            crew.truncate(landed);
        }
        landings.extend(crew.into_iter().map(|k| (k, at)));
    }
    for (k, at) in landings {
        let agent = &mut frame.agents[k];
        agent.last = Some("repel".into());
        agent.last_result = Some("success".into());
        agent.last_tick = Some(at);
        agent.signal_observed = true;
    }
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

    #[test]
    fn a_live_seat_states_its_real_pace() {
        let (mut hello, _) = hello_and_views(&fixtures::capture());
        // Slower than the episode's own clock, as the offline game plays.
        hello.arm.pace_tps = 10.0;
        let (replay, _) = replay_from_hello(&hello);
        assert_eq!(replay.episode.pace, Some(10.0));
        assert_eq!(replay.episode.tick_rate, Some(60.0));
        // A turn-based seat has none.
        hello.arm.pace_tps = 0.0;
        assert_eq!(replay_from_hello(&hello).0.episode.pace, None);
    }

    #[test]
    fn keyboard_route_heading_preserves_the_observed_work_destination() {
        let (hello, views) = hello_and_views(&fixtures::capture());
        let (replay, _) = replay_from_hello(&hello);
        for (heading, commanded, expected) in [
            (Some(1), None, Some("zone 1")),
            (Some(1), Some(2), Some("zone 2")),
            (None, Some(2), Some("zone 2")),
            (None, None, None),
        ] {
            let mut obs = views[0].obs.clone();
            obs.agent.location = Some(thaw_protocol::seat::SeatLocation {
                kind: "on_route".into(),
                zone_id: None,
                route_id: None,
                progress: None,
                heading_to_zone: heading,
                commanded_target_zone: commanded,
            });
            obs.agent.last_action_outcome = None;
            let (_, mut world) = replay_from_hello(&hello);
            let (frame, _) = frames_from_view(&replay, &mut world, &hello, 100, &obs);
            let me = &frame.agents[hello.seat as usize];
            assert_eq!(me.action, "move");
            assert_eq!(me.target.as_deref(), expected);
        }
    }

    #[test]
    fn a_seat_sees_its_own_trail_slowed_and_a_deposit_melt() {
        let mut fix = ContactFixture::new();
        fix.node(9, "cryo_crystal");
        let zone = fix.obs.world[0].zone_id.unwrap();
        fix.obs.world[0].resources[0].melts_at_thaw = Some(0.5);
        fix.obs.world[0].thaw_level = Some(0.4);
        fix.obs.visible_routes = [(1, 0.35), (2, 1.0)]
            .map(|(id, speed)| thaw_protocol::seat::SeatRouteView {
                route_id: Some(id),
                traversable: true,
                terrain: None,
                movement_speed_multiplier: Some(speed),
                slowdown_ends_at_tick: Some(200),
            })
            .into();
        let mut see = |route: Option<u32>, thaw: f64| {
            fix.obs.world[0].thaw_level = Some(thaw);
            fix.obs.agent.location = Some(thaw_protocol::seat::SeatLocation {
                kind: "on_route".into(),
                zone_id: None,
                route_id: route,
                progress: None,
                heading_to_zone: None,
                commanded_target_zone: None,
            });
            frames_from_view(&fix.replay, &mut fix.world, &fix.hello, 110, &fix.obs).1
        };
        let seen = see(Some(1), 0.4);
        assert!(seen.icefall);
        assert_eq!(seen.melted.get(&zone), Some(&false));
        let seen = see(Some(2), 0.5);
        assert!(!seen.icefall, "another trail is slowed");
        assert_eq!(seen.melted.get(&zone), Some(&true));
    }

    /// Relays used to go up as a field station that stood at half height
    /// until the tick it finished.
    #[test]
    fn a_build_keeps_its_kind_and_rises_to_its_end() {
        let mut fix = ContactFixture::new();
        let seat = fix.hello.seat as usize;
        let mut see = |tick: u64, detail: Option<&str>| {
            fix.obs.agent.last_action_outcome = detail.map(|detail| {
                serde_json::json!({
                    "action_executed": {"action_type": "build", "target": null},
                    "detail": detail, "outcome_tick": tick,
                    "result": if detail.starts_with("built") { "success" } else { "pending" },
                })
            });
            let (frame, _) =
                frames_from_view(&fix.replay, &mut fix.world, &fix.hello, tick, &fix.obs);
            let me = &frame.agents[seat];
            (me.target.clone(), me.progress)
        };
        let relay = Some("CommRelay".to_string());
        assert_eq!(
            see(110, Some("started CommRelay, ticks_remaining=120")),
            (relay.clone(), Some(0.0))
        );
        assert_eq!(
            see(140, Some("ticks_remaining=90")),
            (relay.clone(), Some(0.25))
        );
        assert_eq!(
            see(229, Some("ticks_remaining=1")),
            (relay, Some(1.0 - 1.0 / 120.0))
        );
        assert_eq!(see(230, Some("built CommRelay (id=9)")), (None, None));
        // Joined part way: neither is known, and the last build is not it.
        assert_eq!(see(300, Some("ticks_remaining=40")), (None, None));
    }

    /// A build ordered from someone else's helmet had no scaffold at all.
    #[test]
    fn a_crew_members_build_is_known_from_another_helmet() {
        let mut fix = ContactFixture::new();
        let mate = (fix.hello.seat + 1) % fix.hello.episode.agent_count;
        fix.hello.controller = Some(
            serde_json::from_value(serde_json::json!({
                "name": "crew", "scientists": [fix.hello.seat, mate]
            }))
            .unwrap(),
        );
        for (tick, report, progress) in [
            (110, "started CommRelay, ticks_remaining=120", 0.0),
            (140, "ticks_remaining=90", 0.25),
        ] {
            fix.obs.controlled_scientists = vec![thaw_protocol::SeatControlledScientist {
                scientist: mate,
                position: thaw_protocol::seat::SeatPoint { x: 80.0, y: 345.0 },
                zone: None,
                energy: 100.0,
                action: "build".into(),
                build: Some(report.into()),
                exposure: None,
                corruption_phase: None,
            }];
            let (frame, _) =
                frames_from_view(&fix.replay, &mut fix.world, &fix.hello, tick, &fix.obs);
            let agent = &frame.agents[mate as usize];
            assert_eq!(agent.target.as_deref(), Some("CommRelay"));
            assert_eq!(agent.progress, Some(progress));
            fix.replay.push_frame(frame);
            let sites = crate::art::presentation::building_sites(
                &fix.replay,
                &crate::worldstate::View::new(&fix.replay, None, &FogView::default()),
                &FogView::default(),
                tick as f32,
            );
            assert_eq!(
                sites.len(),
                1,
                "one scaffold, whoever the player looks through"
            );
            assert!(sites[0].known && sites[0].kind == "comm_relay");
        }
    }

    struct ContactFixture {
        replay: Replay,
        world: SeatWorld,
        hello: SeatHello,
        obs: SeatObservation,
    }

    impl ContactFixture {
        fn new() -> Self {
            let (hello, views) = hello_and_views(&fixtures::capture());
            let (mut replay, world) = replay_from_hello(&hello);
            // These synthetic contact timelines use a 60-tick clock, rather
            // than the protocol fixture's deliberately accelerated clock.
            replay.episode.tick_rate = Some(60.0);
            replay.register::<crate::fx::beats::BeatTable>();
            let mut obs = views[0].obs.clone();
            obs.agent.location = None;
            obs.agent.last_action_outcome = None;
            obs.agent.inventory.clear();
            obs.known_nodes.clear();
            for zone in &mut obs.world {
                zone.resources.clear();
            }
            let mut fixture = Self {
                replay,
                world,
                hello,
                obs,
            };
            fixture.push(100);
            fixture
        }

        fn node(&mut self, id: u64, kind: &str) {
            self.obs.world[0]
                .resources
                .push(thaw_protocol::seat::SeatNodeView {
                    node_id: Some(id),
                    resource_type: Some(kind.into()),
                    quantity: Some(10.0),
                    quality: Some(1.0),
                    quantity_max: Some(10.0),
                    regen_rate: None,
                    accessible: true,
                    gathered_by: None,
                    opens_at_thaw: None,
                    melts_at_thaw: None,
                });
        }

        fn inventory(&mut self, kind: &str, quantity: f64) {
            self.obs.agent.inventory = vec![thaw_protocol::seat::SeatSlot {
                slot: 0,
                item: Some(kind.into()),
                quantity,
                quality: 1.0,
            }];
        }

        fn receipt(&mut self, node: Option<u64>, tick: u64, result: &str) {
            self.obs.agent.last_action_outcome = Some(serde_json::json!({
                "action_executed": {"action_type": "gather", "target": node},
                "outcome_tick": tick, "result": result,
            }));
        }

        fn push(&mut self, tick: u64) {
            grow_nodes(&mut self.replay, &self.obs);
            let (frame, _) =
                frames_from_view(&self.replay, &mut self.world, &self.hello, tick, &self.obs);
            self.replay.push_frame(frame);
        }

        fn contacts(&self) -> Vec<crate::fx::beats::GatherContact> {
            self.replay
                .table::<crate::fx::beats::BeatTable>()
                .unwrap()
                .gather_contacts(0.0, 10000.0)
                .cloned()
                .collect()
        }
    }

    /// Three scientists at one leviathan; the player is the first.
    fn signal_frames(points: u32) -> (Frame, Frame) {
        let agent = |action: &str| AgentFrame {
            zone: Some(3),
            action: action.into(),
            ..default()
        };
        let frame = |tick, action, repel_points| Frame {
            tick,
            agents: vec![agent("noop"), agent(action), agent(action)],
            fauna: vec![FaunaFrame {
                id: 7,
                kind: "leviathan".into(),
                zone: Some(3),
                repel_points: Some(repel_points),
                ..default()
            }],
            ..default()
        };
        (frame(100, "repel", 0), frame(101, "noop", points))
    }

    fn landed(frame: &Frame) -> Vec<usize> {
        (0..frame.agents.len())
            .filter(|&k| frame.agents[k].signal_observed)
            .collect()
    }

    fn own_signal_lands(frame: &mut Frame) {
        let me = &mut frame.agents[0];
        me.last = Some("repel".into());
        me.last_result = Some("success".into());
        me.last_tick = Some(frame.tick);
    }

    #[test]
    fn crew_signals_land_together_when_the_leviathan_is_driven_off() {
        let (before, mut after) = signal_frames(0);
        after.fauna.clear();
        after.events = vec![EventFrame {
            text: "leviathan_repelled".into(),
            kind: Some("leviathan_repelled".into()),
            effect: None,
            tick: Some(101),
            zones: vec![3],
            fauna: Some(crate::replay::EventFauna {
                fauna_id: Some(7),
                agent: None,
                energy_lost: None,
                contributors: vec![0, 1, 2],
            }),
        }];
        own_signal_lands(&mut after);
        let named = after.clone();
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert_eq!(landed(&after), [1, 2]);
        assert_eq!(after.agents[2].last_tick, Some(101));
        // Only the scientists the event names took part.
        let mut two = named;
        two.events[0].fauna.as_mut().unwrap().contributors = vec![0, 2];
        land_crew_signals(&mut two, std::slice::from_ref(&before), 120, 0);
        assert_eq!(landed(&two), [2]);
    }

    #[test]
    fn signals_land_in_the_order_they_began() {
        let frame = |tick, one: &str, two: &str, points| {
            let (_, mut f) = signal_frames(points);
            f.tick = tick;
            f.agents[1].action = one.into();
            f.agents[2].action = two.into();
            f
        };
        // Both keep signaling, so neither is seen to stop.
        let mut frames = vec![
            frame(100, "repel", "move", 0),
            frame(108, "repel", "repel", 0),
        ];
        for (tick, points, who) in [(130, 1, 1), (138, 2, 2)] {
            let mut next = frame(tick, "repel", "repel", points);
            land_crew_signals(&mut next, &frames, 120, 0);
            assert_eq!(landed(&next), [who], "tick {tick}");
            frames.push(next);
        }
    }

    #[test]
    fn driving_it_off_marks_everyone_who_took_part_once() {
        // One of two signals landed a tick early. The view couldn't tell
        // whose, so neither was drawn, and both are when it leaves.
        let (first, mut second) = signal_frames(1);
        for agent in &mut second.agents[1..] {
            agent.action = "repel".into();
        }
        let mut last = second.clone();
        last.tick = 102;
        last.fauna.clear();
        last.events = vec![EventFrame {
            text: "leviathan_repelled".into(),
            kind: Some("leviathan_repelled".into()),
            effect: None,
            tick: Some(102),
            zones: vec![3],
            fauna: Some(crate::replay::EventFauna {
                fauna_id: Some(7),
                agent: None,
                energy_lost: None,
                contributors: vec![1, 2],
            }),
        }];
        land_crew_signals(&mut second, std::slice::from_ref(&first), 120, 0);
        assert!(landed(&second).is_empty());
        let mut both = last.clone();
        land_crew_signals(&mut both, &[first.clone(), second.clone()], 120, 0);
        assert_eq!(landed(&both), [1, 2]);
        // One already drawn is not drawn again.
        second.agents[1].signal_observed = true;
        land_crew_signals(&mut last, &[first, second], 120, 0);
        assert_eq!(landed(&last), [2]);
    }

    #[test]
    fn a_crewmate_lands_a_signal_alone() {
        let (before, mut after) = signal_frames(1);
        after.agents[2].action = "repel".into();
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert_eq!(landed(&after), [1]);
    }

    #[test]
    fn a_signal_the_leviathan_did_not_count_is_not_drawn() {
        // Both stopped and nothing landed.
        let (before, mut after) = signal_frames(0);
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert!(landed(&after).is_empty());
        // The one that landed is the player's.
        let (before, mut after) = signal_frames(1);
        own_signal_lands(&mut after);
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert!(landed(&after).is_empty());
        // One landed, but the view can't tell whose.
        let (before, mut after) = signal_frames(1);
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert!(landed(&after).is_empty());
    }

    #[test]
    fn a_crewmate_out_of_view_draws_no_signal() {
        let (before, mut after) = signal_frames(2);
        after.agents[1].zone = None;
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert_eq!(landed(&after), [2]);
        let (mut before, mut after) = signal_frames(1);
        before.agents[2].action = "noop".into();
        before.agents[1].zone = None;
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert!(landed(&after).is_empty());
    }

    #[test]
    fn a_new_signal_counts_when_an_old_one_runs_out() {
        let (mut before, mut after) = signal_frames(1);
        before.fauna[0].repel_points = Some(1);
        before.fauna[0].repel_left = Some(1);
        after.agents[2].action = "repel".into();
        land_crew_signals(&mut after, std::slice::from_ref(&before), 120, 0);
        assert_eq!(landed(&after), [1]);
    }

    #[test]
    fn only_successful_observed_work_gives_a_cargo_receipt() {
        let mut f = ContactFixture::new();
        let mut receipt = |tick, result: &str, work: &str| {
            f.obs.agent.last_action_outcome = Some(serde_json::json!({
                "action_executed": {"action_type": work},
                "outcome_tick": tick, "result": result, "detail":"produced 2 units of HeatCell"
            }));
            frames_from_view(&f.replay, &mut f.world, &f.hello, 110, &f.obs)
                .1
                .cargo_receipt
        };
        assert_eq!(receipt(111, "success", "process"), None);
        assert_eq!(receipt(110, "pending", "process"), None);
        assert_eq!(receipt(110, "success", "gather"), None);
        assert_eq!(
            receipt(110, "success", "process").as_deref(),
            Some("produced 2 units of HeatCell")
        );
    }

    #[test]
    fn the_helmet_and_map_sample_the_remaining_colony_at_its_observed_size() {
        let contact = |left| {
            let mut f = ContactFixture::new();
            f.node(1001, "XenofloraSample");
            let patch = &mut f.obs.world[0].resources[0];
            patch.regen_rate = Some(0.);
            patch.quantity = Some(left);
            f.receipt(Some(1001), 110, "started");
            f.push(110);
            let me = &f.replay.frames.last().unwrap().agents[f.hello.seat as usize];
            me.gather_receipt.as_ref().unwrap().surface.unwrap()
        };
        let full = contact(10.);
        let cut = contact(5.);
        assert_eq!(cut.at, full.at);
        assert!(cut.approach.is_some());
        assert!(cut.world.y + 1. < full.world.y);
        assert!(cut.eye.y + 1. < full.eye.y);
    }

    fn contact_map_growth_oracle(kind: &str, later_id: u64, later_kind: &str) {
        let mut f = ContactFixture::new();
        f.node(1001, kind);
        f.inventory(kind, 1.0);
        f.receipt(Some(1001), 110, "success");
        f.push(110);
        let earlier_observation = f.obs.clone();
        let c = f.contacts().pop().unwrap();
        let prefix = f.replay.clone();
        let sites = crate::fx::beats::contact_test_sites(
            &crate::replay::ReplayRes(prefix.clone()),
            &c.beat,
            c.tick,
        );
        assert_eq!(sites.0, c.beat.surface.map(|surface| surface.eye.xz()));
        assert!(sites.1.is_some() && sites.2.is_some());
        f.node(later_id, later_kind);
        f.push(200);
        assert_eq!(f.contacts()[0], c);
        let later_sites = crate::fx::beats::contact_test_sites(
            &crate::replay::ReplayRes(f.replay.clone()),
            &c.beat,
            c.tick,
        );
        for ego in [false, true] {
            let before = crate::fx::beats::contact_test_particles(
                prefix.clone(),
                c.tick + 3.0,
                c.agent,
                ego,
            );
            assert!(
                !before.is_empty(),
                "actual consumer must emit positive particles"
            );
            let after = crate::fx::beats::contact_test_particles(
                f.replay.clone(),
                c.tick + 3.0,
                c.agent,
                ego,
            );
            eprintln!(
                "CONTACT_PREFIX {kind} ego={ego} frozen={:?} before={:?} after={:?} sites={sites:?} later_sites={later_sites:?}",
                c.at,
                before[0],
                after.first()
            );
            assert_eq!(
                before, after,
                "later map growth must not move the earlier result"
            );
        }
        assert_eq!(sites, later_sites);
        let camera_samples = |replay: &Replay| {
            let replay = crate::replay::ReplayRes(replay.clone());
            [c.beat.start + 0.1, c.tick, c.tick + 3.0].map(|tick| {
                crate::ego::eye_pose(
                    &replay,
                    None,
                    crate::ego::FogHistory::Off,
                    None,
                    c.agent,
                    tick,
                    tick / 60.0,
                )
            })
        };
        assert_eq!(
            camera_samples(&prefix),
            camera_samples(&f.replay),
            "later discoveries must not change historical camera acquisition"
        );
        let (reprojected, _) =
            frames_from_view(&f.replay, &mut f.world, &f.hello, 110, &earlier_observation);
        assert_eq!(
            prefix.frames.last().unwrap().agents[c.agent].gather_receipt,
            reprojected.agents[c.agent].gather_receipt,
            "projection against a later map also conserves the prefix"
        );
    }

    #[test]
    fn material_contact_lower_crystal_cannot_move_earlier_physical_consumers() {
        contact_map_growth_oracle("CryoCrystal", 1000, "CryoCrystal");
    }

    #[test]
    fn material_contact_higher_ore_cannot_move_earlier_biological_consumers() {
        contact_map_growth_oracle("XenofloraSample", 1002, "GeothermalOre");
    }

    #[test]
    fn material_contact_held_surface_survives_discovery_before_completion() {
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.receipt(Some(1001), 110, "pending");
        f.push(110);
        let pending_at = f.replay.frames.last().unwrap().agents[f.hello.seat as usize]
            .gather_receipt
            .as_ref()
            .unwrap()
            .at;
        f.node(1000, "CryoCrystal");
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 200, "success");
        f.push(200);
        let c = f.contacts().pop().unwrap();
        assert_eq!(c.beat.start, 110.0);
        assert_eq!(
            c.at, pending_at,
            "held result uses the existing hand surface"
        );
        let sites = crate::fx::beats::contact_test_sites(
            &crate::replay::ReplayRes(f.replay.clone()),
            &c.beat,
            c.tick,
        );
        assert_eq!(sites.0, c.beat.surface.map(|surface| surface.eye.xz()));
        assert!(sites.1.is_some() && sites.2.is_some());
    }

    #[test]
    fn material_contact_missing_physical_target_has_no_sound() {
        for node in [None, Some(1001)] {
            let mut f = ContactFixture::new();
            f.inventory("CryoCrystal", 1.0);
            f.receipt(node, 110, "success");
            f.push(110);
            assert!(
                f.contacts().is_empty(),
                "identity without a public physical surface is not a contact"
            );
            assert!(
                crate::audio::heard_interval(
                    &f.replay,
                    109.0,
                    200.0,
                    true,
                    Some(f.hello.seat as usize),
                    4
                )
                .is_empty()
            );
            assert!(
                crate::fx::beats::contact_test_particles(
                    f.replay.clone(),
                    131.0,
                    f.hello.seat as usize,
                    false
                )
                .is_empty()
            );
        }
    }

    #[test]
    fn material_contact_remembered_surface_is_not_current_physical_contact() {
        let mut f = ContactFixture::new();
        f.hello.arm.fogged = true;
        f.obs.known_nodes.push(thaw_protocol::seat::SeatKnownNode {
            node_id: Some(1001),
            zone: f.obs.world[0].zone_id,
            resource_type: Some("CryoCrystal".into()),
            quantity: 10.0,
            quantity_max: Some(10.0),
            regen_rate: None,
            accessible: true,
            known_at_tick: 100,
            source: "seen".into(),
        });
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        f.push(110);
        assert!(f.contacts().is_empty());
        assert!(
            crate::audio::heard_interval(
                &f.replay,
                109.0,
                200.0,
                true,
                Some(f.hello.seat as usize),
                4
            )
            .is_empty()
        );
    }

    #[test]
    fn material_contact_partial_inventory_is_generic_and_valid_stacks_remain_specific() {
        use crate::fx::contact::ContactMaterial;
        for malformed in [
            "unknown",
            "empty-name",
            "fractional",
            "negative",
            "unknown-before",
        ] {
            let mut f = ContactFixture::new();
            f.node(1001, "CryoCrystal");
            f.inventory("CryoCrystal", 0.0);
            let mut other = f.obs.agent.inventory[0].clone();
            other.slot = 1;
            other.item = match malformed {
                "unknown" | "unknown-before" => None,
                "empty-name" => Some(String::new()),
                _ => Some("HeatCell".into()),
            };
            other.quantity = match malformed {
                "fractional" => 1.5,
                "negative" => -1.0,
                _ => 3.0,
            };
            if malformed == "unknown-before" {
                f.obs.agent.inventory.push(other.clone());
                f.push(105);
            }
            f.inventory("CryoCrystal", 1.0);
            if malformed != "unknown-before" {
                f.obs.agent.inventory.push(other);
            }
            f.receipt(Some(1001), 110, "success");
            f.push(110);
            let c = f.contacts().pop().unwrap();
            assert_eq!(c.material, ContactMaterial::Generic, "{malformed}");
            assert!(!c.beat.result);
            assert_eq!(
                crate::audio::heard_interval(
                    &f.replay,
                    c.tick - 0.01,
                    c.tick,
                    true,
                    Some(c.agent),
                    4
                )
                .len(),
                1,
                "incomplete material evidence retains generic audio on a real surface"
            );
        }
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.inventory("CryoCrystal", 2.0);
        let mut known = f.obs.agent.inventory[0].clone();
        known.slot = 1;
        known.item = Some("HeatCell".into());
        known.quantity = 3.0;
        f.obs.agent.inventory.push(known.clone());
        f.push(105);
        f.inventory("CryoCrystal", 2.0);
        f.obs.agent.inventory.push(known.clone());
        let mut split = f.obs.agent.inventory[0].clone();
        split.slot = 2;
        split.quantity = 1.0;
        f.obs.agent.inventory.push(split);
        let mut empty = known;
        empty.slot = 3;
        empty.item = None;
        empty.quantity = 0.0;
        f.obs.agent.inventory.push(empty);
        f.receipt(Some(1001), 110, "success");
        f.push(110);
        assert_eq!(
            f.contacts()[0].material,
            ContactMaterial::Crystal,
            "split stacks, unchanged known unrelated cargo and empty slots are valid evidence"
        );
    }

    #[test]
    fn material_contact_inventory_and_surface_facts_cannot_be_injected() {
        let agent: AgentFrame = serde_json::from_value(serde_json::json!({
            "own_action_observed": true, "own_inventory_complete": true,
            "own_gather_support": {"nodes":[1001]},
            "gather_receipt": {"node":1001,"material":"Crystal",
                "surface":{"at":[1,2],"world":[1,2,3],"eye":[1,2,3]}}
        }))
        .unwrap();
        assert!(!agent.own_action_observed && !agent.own_inventory_complete);
        assert!(agent.gather_receipt.is_none());
        assert!(agent.own_gather_support.is_none());
    }

    #[test]
    fn material_contact_packed_surface_uses_actual_contact_and_terrain_resolvers() {
        // The appearance pack is process-global. Run this exact oracle in
        // a child so it cannot change unrelated suite presentation settings.
        const CHILD: &str = "THAW_CONTACT_PACK_ORACLE";
        if std::env::var_os(CHILD).is_none() {
            let output = std::process::Command::new(std::env::current_exe().unwrap())
                .args(["seat::model::tests::material_contact_packed_surface_uses_actual_contact_and_terrain_resolvers", "--exact", "--nocapture"])
                .env(CHILD, "1").output().unwrap();
            assert!(
                output.status.success(),
                "{}\n{}",
                String::from_utf8_lossy(&output.stdout),
                String::from_utf8_lossy(&output.stderr)
            );
            return;
        }
        crate::palette::set_isometric(true);
        crate::art::presentation::install(
            crate::art::presentation::parse(
                r#"{
            "version":1,"resources":{"cryo_crystal":{
                "scene":"embedded://mesh/thaw_cryo_outcrop.glb#Scene0",
                "scale":1.25,"contacts":[[2,3,4],[-2,3,-4]]
            }}}
        "#,
            )
            .unwrap(),
        );
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        f.push(110);
        let c = f.contacts().pop().unwrap();
        let prefix = crate::replay::ReplayRes(f.replay.clone());
        let node = prefix.map.resources.iter().find(|n| n.id == 1001).unwrap();
        let known = crate::art::presentation::known_resource_regions(
            &prefix,
            &crate::overlay_fog::FogView::default(),
        );
        let ground = |p| crate::art::iso_surface::visible_ground_height(p, &known, &prefix);
        let origin = prefix.node_position(node).unwrap();
        let from = Vec3::new(origin.x, ground(origin) + crate::ego::EYE_HEIGHT, origin.y);
        let authored =
            crate::art::presentation::resource_contact(&prefix, node, 110.0, from, ground).unwrap();
        let sites = crate::fx::beats::contact_test_sites(&prefix, &c.beat, c.tick);
        assert_eq!(sites.1, Some(authored));
        assert_eq!(sites.2, Some(authored));
        assert_eq!(sites.0, c.beat.surface.map(|surface| surface.eye.xz()));
        let fallback = Vec3::new(
            c.at.unwrap().x,
            ground(c.at.unwrap()) + 1.2,
            c.at.unwrap().y,
        );
        assert!(
            authored.distance(fallback) > 1.0,
            "the actual exported contact must beat the fallback"
        );
        f.node(1000, "CryoCrystal");
        f.push(200);
        assert_eq!(
            sites,
            crate::fx::beats::contact_test_sites(
                &crate::replay::ReplayRes(f.replay.clone()),
                &c.beat,
                c.tick
            )
        );
        for ego in [false, true] {
            let before = crate::fx::beats::contact_test_particles(
                prefix.0.clone(),
                c.tick + 3.0,
                c.agent,
                ego,
            );
            assert!(!before.is_empty());
            assert_eq!(
                before,
                crate::fx::beats::contact_test_particles(
                    f.replay.clone(),
                    c.tick + 3.0,
                    c.agent,
                    ego
                )
            );
        }
    }

    // These controls use the actual filtered observation and production consumers.
    fn contact_push_fog(f: &mut ContactFixture, tick: u64) -> crate::overlay_fog::FogView {
        grow_nodes(&mut f.replay, &f.obs);
        let (frame, seat) = frames_from_view(&f.replay, &mut f.world, &f.hello, tick, &f.obs);
        f.replay.push_frame(frame);
        SeatFrames(vec![seat]).fog_view(tick as f32, f.hello.seat as usize)
    }

    fn contact_sites(
        f: &ContactFixture,
        beat: &crate::fx::beats::Beat,
        tick: f32,
        fog: &crate::overlay_fog::FogView,
    ) -> (Option<Vec2>, Option<Vec3>, Option<Vec3>) {
        crate::fx::beats::contact_test_sites_with_fog(
            &crate::replay::ReplayRes(f.replay.clone()),
            beat,
            tick,
            fog,
        )
    }

    fn contact_audio(f: &ContactFixture, after: f32, through: f32) -> Vec<crate::audio::Heard> {
        crate::audio::heard_interval(
            &f.replay,
            after,
            through,
            true,
            Some(f.hello.seat as usize),
            4,
        )
    }

    #[test]
    fn material_contact_visibility_loss_suppresses_every_boundary_consumer() {
        let mut f = ContactFixture::new();
        f.hello.arm.fogged = true;
        f.node(1001, "CryoCrystal");
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        let visible = contact_push_fog(&mut f, 110);
        let c = f.contacts()[0].clone();
        let frozen = f.replay.frames.last().unwrap().agents[c.agent]
            .gather_receipt
            .clone();
        let sites = contact_sites(&f, &c.beat, c.tick, &visible);
        assert!(sites.0.is_some() && sites.1.is_some() && sites.2.is_some());
        assert_eq!(contact_audio(&f, c.tick - 0.001, c.tick).len(), 1);
        for ego in [false, true] {
            let fx = crate::fx::beats::contact_test_particles_with_fog(
                f.replay.clone(),
                c.tick + 2.0,
                c.agent,
                ego,
                &visible,
            );
            assert!(!fx.is_empty(), "visible physical positive ego={ego}");
        }
        f.obs.world[0].resources.clear();
        let hidden = contact_push_fog(&mut f, c.tick.floor() as u64 - 1);
        assert_eq!(
            hidden.node(1001).unwrap().state,
            crate::overlay_fog::FogState::Remembered
        );
        assert_eq!(contact_sites(&f, &c.beat, 126.0, &visible), sites);
        assert!(contact_audio(&f, 125.0, 126.0).is_empty());
        let hidden_sites = contact_sites(&f, &c.beat, c.tick, &hidden);
        let heard = contact_audio(&f, c.tick - 0.001, c.tick);
        eprintln!(
            "FINITE_HIDDEN boundary={} sites={hidden_sites:?} cues={}",
            c.tick,
            heard.len()
        );
        assert_eq!(hidden_sites, (None, None, None));
        for ego in [false, true] {
            let fx = crate::fx::beats::contact_test_particles_with_fog(
                f.replay.clone(),
                c.tick + 2.0,
                c.agent,
                ego,
                &hidden,
            );
            assert!(fx.is_empty(), "hidden boundary particles ego={ego}");
        }
        assert!(heard.is_empty(), "hidden hand contact cannot sound");
        assert!(f.contacts().is_empty());
        assert_eq!(f.replay.frames[1].agents[c.agent].gather_receipt, frozen);
    }

    #[test]
    fn material_contact_rediscovery_cannot_revive_a_hidden_historical_boundary() {
        let mut f = ContactFixture::new();
        f.hello.arm.fogged = true;
        f.node(1001, "CryoCrystal");
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        let visible = contact_push_fog(&mut f, 110);
        let c = f.contacts()[0].clone();
        let prefix = f.replay.clone();
        f.obs.world[0].resources.clear();
        contact_push_fog(&mut f, 127);
        f.node(1001, "CryoCrystal");
        let rediscovered = contact_push_fog(&mut f, 130);
        assert_eq!(
            rediscovered.node(1001).unwrap().state,
            crate::overlay_fog::FogState::InView
        );
        let after = contact_sites(&f, &c.beat, 130.0, &rediscovered);
        assert!(after.0.is_some() && after.1.is_some() && after.2.is_some());
        assert_eq!(
            contact_sites(&f, &c.beat, c.tick, &rediscovered),
            (None, None, None)
        );
        for ego in [false, true] {
            let fx = crate::fx::beats::contact_test_particles_with_fog(
                f.replay.clone(),
                130.0,
                c.agent,
                ego,
                &rediscovered,
            );
            assert!(
                fx.is_empty(),
                "rediscovery must not revive a missed burst ego={ego}"
            );
        }
        let crossing = contact_audio(&f, 127.0, 140.0);
        eprintln!(
            "REDISCOVERY current_sites={after:?} historical_cues={}",
            crossing.len()
        );
        assert!(
            crossing.is_empty(),
            "a spanning interval needs historical support, not its end's support"
        );
        assert!(contact_audio(&f, c.tick - 0.001, c.tick).is_empty());
        assert!(contact_audio(&f, 130.0, 140.0).is_empty());
        assert!(f.contacts().is_empty());
        assert_eq!(
            crate::fx::beats::contact_test_sites_with_fog(
                &crate::replay::ReplayRes(prefix),
                &c.beat,
                126.0,
                &visible
            ),
            contact_sites(&f, &c.beat, 126.0, &visible),
            "full history retains the independently built visible prefix"
        );
    }

    #[test]
    fn material_contact_held_hidden_completion_does_not_reuse_permission() {
        let mut f = ContactFixture::new();
        f.hello.arm.fogged = true;
        f.node(1001, "CryoCrystal");
        f.receipt(Some(1001), 110, "started");
        let visible = contact_push_fog(&mut f, 110);
        f.receipt(Some(1001), 110, "pending");
        contact_push_fog(&mut f, 140);
        let pending = f
            .replay
            .table::<crate::fx::beats::BeatTable>()
            .unwrap()
            .active(f.hello.seat as usize, 140.0)
            .unwrap()
            .0
            .clone();
        let before = contact_sites(&f, &pending, 140.0, &visible);
        assert!(before.0.is_some() && before.1.is_some() && before.2.is_some());
        assert!(f.contacts().is_empty());
        f.obs.world[0].resources.clear();
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 180, "success");
        let hidden = contact_push_fog(&mut f, 180);
        let sites = contact_sites(&f, &pending, 180.0, &hidden);
        let heard = contact_audio(&f, 179.0, 180.0);
        eprintln!(
            "HELD_HIDDEN sites={sites:?} cues={} contacts={}",
            heard.len(),
            f.contacts().len()
        );
        assert_eq!(sites, (None, None, None));
        for ego in [false, true] {
            assert!(
                crate::fx::beats::contact_test_particles_with_fog(
                    f.replay.clone(),
                    182.0,
                    f.hello.seat as usize,
                    ego,
                    &hidden,
                )
                .is_empty()
            );
        }
        assert!(
            heard.is_empty(),
            "remembered held completion cannot authorize sound"
        );
        assert!(f.contacts().is_empty());
        f.node(1001, "CryoCrystal");
        contact_push_fog(&mut f, 190);
        assert!(contact_audio(&f, 179.0, 200.0).is_empty());
        assert!(
            f.contacts().is_empty(),
            "duplicate receipt after rediscovery cannot invent a new reach"
        );
    }

    #[test]
    fn material_contact_support_replacement_and_generation_clear_future_permission() {
        let mut f = ContactFixture::new();
        f.hello.arm.fogged = true;
        f.node(1001, "CryoCrystal");
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        contact_push_fog(&mut f, 110);
        let c = f.contacts()[0].clone();
        f.obs.world[0].resources.clear();
        contact_push_fog(&mut f, 127);
        f.node(1001, "CryoCrystal");
        contact_push_fog(&mut f, 130);
        assert!(contact_audio(&f, 127.0, 140.0).is_empty());
        contact_push_fog(&mut f, 127);
        assert_eq!(f.replay.frames.last().unwrap().tick, 127);
        assert_eq!(contact_audio(&f, c.tick - 0.001, c.tick).len(), 1);
        f.obs.world[0].resources.clear();
        contact_push_fog(&mut f, 127);
        assert!(contact_audio(&f, c.tick - 0.001, c.tick).is_empty());
        f.node(1001, "CryoCrystal");
        contact_push_fog(&mut f, 127);
        assert_eq!(f.contacts().len(), 1);
        assert_eq!(contact_audio(&f, c.tick - 0.001, c.tick).len(), 1);
        let own = f.hello.seat as usize;
        let mut default_frame = f.replay.frames.last().unwrap().clone();
        default_frame.agents[own].own_action_observed = false;
        f.replay.push_frame(default_frame);
        assert!(
            f.contacts().is_empty(),
            "non-own defaults cannot carry private support"
        );
        f.replay.reset_keeping_tables();
        assert!(f.contacts().is_empty());
        assert!(contact_audio(&f, 127.0, 140.0).is_empty());
        let (fresh, world) = replay_from_hello(&f.hello);
        f.replay.map = fresh.map;
        f.replay.episode = fresh.episode;
        f.replay.episode.tick_rate = Some(60.0);
        f.world = world;
        f.obs.agent.last_action_outcome = None;
        f.obs.agent.inventory.clear();
        contact_push_fog(&mut f, 100);
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        contact_push_fog(&mut f, 110);
        assert_eq!(
            f.contacts().len(),
            1,
            "new generation has its own supported contact"
        );
    }

    #[test]
    fn material_contact_packed_stock_loss_before_boundary_cannot_revive() {
        const CHILD: &str = "THAW_CONTACT_STOCK_ORACLE";
        if std::env::var_os(CHILD).is_none() {
            let output = std::process::Command::new(std::env::current_exe().unwrap())
                .args(["seat::model::tests::material_contact_packed_stock_loss_before_boundary_cannot_revive", "--exact", "--nocapture"])
                .env(CHILD, "1").output().unwrap();
            assert!(
                output.status.success(),
                "{}\n{}",
                String::from_utf8_lossy(&output.stdout),
                String::from_utf8_lossy(&output.stderr)
            );
            return;
        }
        crate::palette::set_isometric(true);
        crate::art::presentation::install(
            crate::art::presentation::parse(
                r#"{
            "version":1,"resources":{"cryo_crystal":{
                "scene":"embedded://mesh/thaw_cryo_outcrop.glb#Scene0",
                "scale":1.75,"contacts":[[3,4,5]]
            }}}
        "#,
            )
            .unwrap(),
        );
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.inventory("CryoCrystal", 1.0);
        f.receipt(Some(1001), 110, "success");
        let visible = contact_push_fog(&mut f, 110);
        let c = f.contacts()[0].clone();
        let prefix = crate::replay::ReplayRes(f.replay.clone());
        let node = prefix.map.resources.iter().find(|n| n.id == 1001).unwrap();
        let known = crate::art::presentation::known_resource_regions(&prefix, &visible);
        let ground = |p| crate::art::iso_surface::visible_ground_height(p, &known, &prefix);
        let origin = prefix.node_position(node).unwrap();
        let from = Vec3::new(origin.x, ground(origin) + crate::ego::EYE_HEIGHT, origin.y);
        let authored =
            crate::art::presentation::resource_contact(&prefix, node, 110.0, from, ground).unwrap();
        let sites = contact_sites(&f, &c.beat, c.tick, &visible);
        assert_eq!(sites.1, Some(authored));
        assert_eq!(sites.2, Some(authored));
        assert_eq!(contact_audio(&f, c.tick - 0.001, c.tick).len(), 1);
        f.obs.world[0].resources[0].quantity = Some(0.0);
        let depleted = contact_push_fog(&mut f, 127);
        assert_eq!(
            contact_sites(&f, &c.beat, c.tick, &depleted),
            (None, None, None)
        );
        assert!(contact_audio(&f, c.tick - 0.001, c.tick).is_empty());
        f.obs.world[0].resources[0].quantity = Some(10.0);
        let stocked = contact_push_fog(&mut f, 130);
        let after = contact_sites(&f, &c.beat, 130.0, &stocked);
        assert_eq!(
            after, sites,
            "stock recovery preserves the frozen packed transform"
        );
        assert!(contact_audio(&f, 127.0, 140.0).is_empty());
        for ego in [false, true] {
            assert!(
                crate::fx::beats::contact_test_particles_with_fog(
                    f.replay.clone(),
                    130.0,
                    c.agent,
                    ego,
                    &stocked
                )
                .is_empty()
            );
        }
    }

    #[test]
    fn material_contact_bundled_colony_has_no_touch_after_observed_depletion() {
        let mut f = ContactFixture::new();
        f.node(1001, "XenofloraSample");
        f.inventory("XenofloraSample", 1.0);
        f.receipt(Some(1001), 110, "success");
        let visible = contact_push_fog(&mut f, 110);
        let c = f.contacts()[0].clone();
        let sites = contact_sites(&f, &c.beat, c.tick, &visible);
        assert!(sites.0.is_some() && sites.1.is_some() && sites.2.is_some());
        f.obs.world[0].resources[0].quantity = Some(0.0);
        let depleted = contact_push_fog(&mut f, 127);
        assert_eq!(
            contact_sites(&f, &c.beat, c.tick, &depleted),
            (None, None, None)
        );
        assert!(contact_audio(&f, c.tick - 0.001, c.tick).is_empty());
    }

    #[test]
    fn material_contact_positive_classes_share_pose_and_audio_between_frames() {
        use crate::fx::contact::ContactMaterial;
        for (kind, material) in [
            ("CryoCrystal", ContactMaterial::Crystal),
            ("GeothermalOre", ContactMaterial::Ore),
            ("XenofloraSample", ContactMaterial::Biological),
        ] {
            let mut f = ContactFixture::new();
            f.node(1001, kind);
            f.receipt(Some(1001), 110, "success");
            f.inventory(kind, 1.0);
            f.push(110);
            let contacts = f.contacts();
            assert_eq!(contacts.len(), 1);
            let c = &contacts[0];
            assert_eq!(c.material, material);
            assert_eq!(c.beat.node, Some(1001));
            assert!(c.beat.result);
            let table = f.replay.table::<crate::fx::beats::BeatTable>().unwrap();
            let (pose, u) = table.active(f.hello.seat as usize, c.tick).unwrap();
            assert_eq!(pose.node, c.beat.node);
            assert!((u - crate::fx::beats::IMPACT).abs() < 1e-5);
            assert_eq!(crate::art::motion_plan::reach_weight(u), 1.0);
            assert!(
                crate::audio::heard_interval(&f.replay, 109.0, 110.0, true, Some(c.agent), 4)
                    .is_empty(),
                "receipt is not the hand impact"
            );
            assert!(
                crate::audio::heard_interval(
                    &f.replay,
                    c.tick - 1.0,
                    c.tick - 0.01,
                    true,
                    Some(c.agent),
                    4
                )
                .is_empty()
            );
            assert_eq!(f.replay.sample(c.tick - 0.01).a, f.replay.sample(c.tick).a);
            let heard = crate::audio::heard_interval(
                &f.replay,
                c.tick - 0.01,
                c.tick,
                true,
                Some(c.agent),
                4,
            );
            assert_eq!(heard.len(), 1);
            assert_eq!(heard[0].cue, crate::audio::gather_cue(material));
            assert_eq!(heard[0].tick, c.tick.ceil() as u64);
            assert_eq!(heard[0].at, c.at);
            assert!(
                crate::audio::heard_interval(&f.replay, c.tick, c.tick, true, Some(c.agent), 4)
                    .is_empty()
            );
            assert!(
                crate::audio::heard_interval(&f.replay, c.tick - 1.0, c.tick, true, None, 4)
                    .is_empty()
            );
        }
    }

    #[test]
    fn material_contact_delayed_switch_uses_executed_node_and_waits_for_authorization() {
        use crate::fx::contact::ContactMaterial;
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.node(1002, "GeothermalOre");
        f.receipt(Some(1002), 105, "pending");
        f.push(110);
        let prefix = f.replay.clone();
        f.receipt(Some(1001), 111, "success");
        f.inventory("CryoCrystal", 2.0);
        f.push(200);
        let c = f.contacts().pop().unwrap();
        assert_eq!(
            c.beat.node,
            Some(1001),
            "the previous pending target must not override execution"
        );
        assert_eq!(c.material, ContactMaterial::Crystal);
        assert!(c.tick > 200.0);
        let table = f.replay.table::<crate::fx::beats::BeatTable>().unwrap();
        assert!(table.gather_contacts(0.0, 199.0).next().is_none());
        assert_eq!(
            table.active(c.agent, 150.0),
            prefix
                .table::<crate::fx::beats::BeatTable>()
                .unwrap()
                .active(c.agent, 150.0)
        );
        assert_eq!(table.active(c.agent, c.tick).unwrap().0.node, Some(1001));
    }

    #[test]
    fn material_contact_held_completion_does_not_restart_and_early_completion_waits_for_contact() {
        for complete in [112, 300] {
            let mut f = ContactFixture::new();
            f.node(1001, "CryoCrystal");
            f.receipt(Some(1001), 110, "pending");
            f.push(110);
            let before = f.replay.clone();
            f.receipt(Some(1001), complete, "success");
            f.inventory("CryoCrystal", 1.0);
            f.push(complete);
            let c = f.contacts().pop().unwrap();
            let table = f.replay.table::<crate::fx::beats::BeatTable>().unwrap();
            assert_eq!(
                table.active(c.agent, complete as f32 - 0.5),
                before
                    .table::<crate::fx::beats::BeatTable>()
                    .unwrap()
                    .active(c.agent, complete as f32 - 0.5)
            );
            let (pose, u) = table.active(c.agent, c.tick).unwrap();
            assert_eq!(pose.start, 110.0);
            assert_eq!(crate::art::motion_plan::reach_weight(u), 1.0);
            assert!(c.tick >= complete as f32);
            assert_eq!(
                c.tick,
                (110.0 + crate::fx::beats::IMPACT * pose.length).max(complete as f32)
            );
        }
    }

    #[test]
    fn material_contact_duplicates_replacement_and_rewind_are_prefix_stable() {
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.receipt(Some(1001), 110, "success");
        f.inventory("CryoCrystal", 1.0);
        f.push(110);
        let original = f.contacts();
        f.push(110);
        assert_eq!(original, f.contacts());
        for tick in [120, 130, 140] {
            f.push(tick);
        }
        assert_eq!(original, f.contacts());
        f.receipt(Some(1001), 300, "success");
        f.inventory("CryoCrystal", 2.0);
        f.push(300);
        assert_eq!(f.contacts().len(), 2);
        let prefix = f.replay.clone();
        f.receipt(Some(1001), 400, "success");
        f.inventory("CryoCrystal", 3.0);
        f.push(400);
        for tick in 100..400 {
            let query = |r: &Replay| {
                r.table::<crate::fx::beats::BeatTable>()
                    .unwrap()
                    .gather_contacts(0.0, tick as f32)
                    .cloned()
                    .collect::<Vec<_>>()
            };
            assert_eq!(query(&prefix), query(&f.replay));
        }
        f.receipt(Some(1001), 300, "success");
        f.inventory("CryoCrystal", 2.0);
        f.push(300);
        assert_eq!(f.contacts().len(), 2);
        assert!(
            crate::audio::heard_interval(
                &f.replay,
                400.0,
                100.0,
                true,
                Some(f.hello.seat as usize),
                4
            )
            .is_empty()
        );
    }

    #[test]
    fn material_contact_nonpositive_mismatched_and_ambiguous_cargo_use_generic() {
        use crate::fx::contact::ContactMaterial;
        for (kind, amount, extra) in [
            ("CryoCrystal", 0.0, false),
            ("CryoCrystal", -1.0, false),
            ("GeothermalOre", 2.0, false),
            ("CryoCrystal", 2.0, true),
            ("CryoCrystal", 1.5, false),
        ] {
            let mut f = ContactFixture::new();
            f.node(1001, "CryoCrystal");
            f.inventory("CryoCrystal", 1.0);
            f.push(105);
            f.receipt(Some(1001), 110, "success");
            f.inventory(kind, amount);
            if extra {
                f.obs.agent.inventory.push(thaw_protocol::seat::SeatSlot {
                    slot: 1,
                    item: Some("GeothermalOre".into()),
                    quantity: 1.0,
                    quality: 1.0,
                });
            }
            f.push(110);
            let c = f.contacts().pop().unwrap();
            assert_eq!(
                c.material,
                ContactMaterial::Generic,
                "count evidence is conservative"
            );
            assert!(!c.beat.result);
        }
    }

    #[test]
    fn material_contact_later_learning_and_private_teammates_cannot_reclassify_a_prefix() {
        use crate::fx::contact::ContactMaterial;
        let mut f = ContactFixture::new();
        f.receipt(Some(1001), 110, "success");
        f.inventory("CryoCrystal", 1.0);
        f.push(110);
        let prefix = f.contacts();
        assert!(
            prefix.is_empty(),
            "no public node has a physical work surface yet"
        );
        f.node(1001, "CryoCrystal");
        f.push(140);
        assert_eq!(prefix, f.contacts());
        let frames = f.replay.frames.clone();
        let mut rebuilt = Replay {
            map: f.replay.map.clone(),
            episode: f.replay.episode.clone(),
            ..default()
        };
        rebuilt.register::<crate::fx::beats::BeatTable>();
        for frame in frames {
            rebuilt.push_frame(frame);
        }
        assert_eq!(
            prefix,
            rebuilt
                .table::<crate::fx::beats::BeatTable>()
                .unwrap()
                .gather_contacts(0.0, 1000.0)
                .cloned()
                .collect::<Vec<_>>()
        );
        let unknown = rebuilt
            .table::<crate::fx::beats::BeatTable>()
            .unwrap()
            .active(f.hello.seat as usize, 130.0)
            .unwrap()
            .0;
        assert!(
            !unknown.result && unknown.lane.is_empty(),
            "later discovery cannot establish earlier extraction evidence"
        );
        assert!(
            crate::audio::heard_interval(
                &f.replay,
                100.0,
                1000.0,
                true,
                Some(f.hello.seat as usize + 1),
                4
            )
            .is_empty()
        );
        // Replay the same raw earlier observation with a map already grown
        // by later discovery. Projection must not consult that later map.
        for zone in &mut f.obs.world {
            zone.resources.clear();
        }
        let (frame, _) = frames_from_view(&f.replay, &mut f.world, &f.hello, 110, &f.obs);
        assert_eq!(
            frame.agents[f.hello.seat as usize]
                .gather_receipt
                .as_ref()
                .unwrap()
                .material,
            ContactMaterial::Generic
        );
    }

    #[test]
    fn material_contact_failed_pending_cancel_and_future_receipts_emit_no_success() {
        for result in [
            "started",
            "pending",
            "in_progress",
            "failed",
            "canceled",
            "interrupted",
        ] {
            let mut f = ContactFixture::new();
            f.node(1001, "CryoCrystal");
            f.receipt(Some(1001), 110, result);
            f.inventory("CryoCrystal", 1.0);
            f.push(110);
            assert!(f.contacts().is_empty(), "{result}");
        }
        let mut f = ContactFixture::new();
        f.node(1001, "CryoCrystal");
        f.receipt(Some(1001), 500, "success");
        f.inventory("CryoCrystal", 1.0);
        f.push(110);
        assert!(f.contacts().is_empty());
    }

    #[test]
    fn material_contact_missing_custom_conflicting_and_future_knowledge_use_generic() {
        use crate::fx::contact::ContactMaterial;
        for case in ["missing", "custom", "conflict", "future"] {
            let mut f = ContactFixture::new();
            if case == "custom" {
                f.node(1001, "CustomCrystal");
            }
            if case == "conflict" {
                f.node(1001, "CryoCrystal");
                f.node(1001, "GeothermalOre");
            }
            if case == "future" {
                f.obs.known_nodes.push(thaw_protocol::seat::SeatKnownNode {
                    node_id: Some(1001),
                    zone: f.obs.world[0].zone_id,
                    resource_type: Some("CryoCrystal".into()),
                    quantity: 10.0,
                    quantity_max: Some(10.0),
                    regen_rate: None,
                    accessible: true,
                    known_at_tick: 500,
                    source: "seen".into(),
                });
            }
            f.receipt(
                if case == "missing" { None } else { Some(1001) },
                110,
                "success",
            );
            f.inventory("CryoCrystal", 1.0);
            f.push(110);
            if case != "custom" {
                assert!(
                    f.contacts().is_empty(),
                    "{case}: no unambiguous reachable surface"
                );
                continue;
            }
            let c = f.contacts().pop().unwrap();
            assert_eq!(c.material, ContactMaterial::Generic, "{case}");
            assert!(!c.beat.result);
        }
    }

    #[test]
    fn material_contact_preempted_reach_does_not_sound_at_a_later_target() {
        for moving in [false, true] {
            let mut f = ContactFixture::new();
            f.node(1001, "CryoCrystal");
            f.node(1002, "GeothermalOre");
            f.receipt(Some(1001), 110, "success");
            f.inventory("CryoCrystal", 1.0);
            f.push(110);
            let prefix = f.replay.clone();
            let contact = f.contacts().pop().unwrap();
            let mut frame = f.replay.frames.last().unwrap().clone();
            frame.tick = 115;
            let me = &mut frame.agents[f.hello.seat as usize];
            if moving {
                me.action = "move".into();
            } else {
                f.receipt(Some(1002), 115, "pending");
                let (new, _) = frames_from_view(&f.replay, &mut f.world, &f.hello, 115, &f.obs);
                frame = new;
            }
            f.replay.push_frame(frame);
            assert!(f.contacts().is_empty(), "a displayed reach was preempted");
            assert!(
                crate::audio::heard_interval(
                    &f.replay,
                    contact.tick - 1.0,
                    contact.tick,
                    true,
                    Some(contact.agent),
                    4
                )
                .is_empty()
            );
            assert_eq!(
                prefix
                    .table::<crate::fx::beats::BeatTable>()
                    .unwrap()
                    .active(contact.agent, 114.0),
                f.replay
                    .table::<crate::fx::beats::BeatTable>()
                    .unwrap()
                    .active(contact.agent, 114.0)
            );
        }
    }

    /// The seat's first-person eye reads its history's fog from the seat's
    /// own frames and nothing after the playhead: cutting the seat's data
    /// after a view leaves the eye at that view unchanged, and the history
    /// reads the seat frames' fog, not one derived from true frames.
    #[test]
    fn the_seat_eye_reads_only_the_seats_own_frames_up_to_the_playhead() {
        check_seat_eye_history();
    }

    #[test]
    fn isometric_seat_eye_ignores_nodes_discovered_after_the_playhead() {
        // The palette is process-global. Exercise both eyes independently
        // of the order in which the other rendering tests ran.
        const CHILD: &str = "THAW_ISOMETRIC_SEAT_EYE";
        if std::env::var_os(CHILD).is_none() {
            let result = std::process::Command::new(std::env::current_exe().unwrap())
                .args([
                    "--exact",
                    std::thread::current().name().unwrap(),
                    "--nocapture",
                ])
                .env(CHILD, "1")
                .output()
                .unwrap();
            assert!(
                result.status.success()
                    && String::from_utf8_lossy(&result.stdout).contains("1 passed"),
                "{}\n{}",
                String::from_utf8_lossy(&result.stdout),
                String::from_utf8_lossy(&result.stderr)
            );
            return;
        }
        crate::palette::set_isometric(true);
        check_seat_eye_history();
    }

    fn check_seat_eye_history() {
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
    fn only_observed_own_work_uses_continuous_poses() {
        let (hello, views) = hello_and_views(&fixtures::capture());
        let (replay, mut world) = replay_from_hello(&hello);
        let mut obs = views[0].obs.clone();
        // Isolate outcome projection from travel in the source fixture.
        obs.agent.location = None;
        for action in ["gather", "process"] {
            for result in [
                "pending",
                "started",
                "in_progress",
                "success",
                "canceled",
                "failed",
            ] {
                obs.agent.last_action_outcome = Some(serde_json::json!({
                    "action_executed": {"action_type": action, "target": 3},
                    "result": result,
                    "outcome_tick": 110,
                }));
                let (frame, _) = frames_from_view(&replay, &mut world, &hello, 110, &obs);
                let me = hello.seat as usize;
                assert_eq!(
                    frame.agents[me].own_work_pending,
                    matches!(result, "pending" | "started" | "in_progress")
                );
                assert!(
                    frame
                        .agents
                        .iter()
                        .enumerate()
                        .all(|(k, a)| k == me || !a.own_work_pending)
                );
                assert!(frame.agents[me].own_action_observed);
                assert!(
                    frame
                        .agents
                        .iter()
                        .enumerate()
                        .all(|(k, a)| k == me || !a.own_action_observed)
                );
            }
        }
        for (action, at) in [
            ("move", Some(110)),
            ("gather", None),
            ("process", Some(111)),
        ] {
            obs.agent.last_action_outcome = Some(serde_json::json!({
                "action_executed": {"action_type": action},
                "result": "pending",
                "outcome_tick": at,
            }));
            let (frame, _) = frames_from_view(&replay, &mut world, &hello, 110, &obs);
            assert!(!frame.agents[hello.seat as usize].own_work_pending);
        }
    }

    #[test]
    fn seat_projection_keeps_the_glove_working_until_an_observed_outcome() {
        use crate::fx::beats::{BeatKind, BeatTable};
        let (hello, views) = hello_and_views(&fixtures::capture());
        let (mut replay, mut world) = replay_from_hello(&hello);
        replay.register::<BeatTable>();
        let mut obs = views[0].obs.clone();
        obs.agent.location = None;
        let me = hello.seat as usize;
        for tick in [110, 230, 350] {
            obs.agent.last_action_outcome = Some(serde_json::json!({
                "action_executed": {"action_type": "process"},
                "result": "pending",
                "outcome_tick": tick,
            }));
            let (frame, _) = frames_from_view(&replay, &mut world, &hello, tick, &obs);
            replay.push_frame(frame);
            let table = replay.table::<BeatTable>().unwrap();
            let (beat, _) = table.active(me, tick as f32).unwrap();
            assert_eq!(beat.kind, BeatKind::Process);
            assert_eq!(beat.start, 110.0);
            assert!(
                table
                    .recent(BeatKind::Process, tick as f32, 500.0)
                    .next()
                    .is_none()
            );
        }
        let before = replay.clone();
        obs.agent.last_action_outcome = Some(serde_json::json!({
            "action_executed": {"action_type": "process"},
            "result": "success",
            "outcome_tick": 400,
        }));
        let (frame, _) = frames_from_view(&replay, &mut world, &hello, 400, &obs);
        replay.push_frame(frame);
        assert_eq!(
            replay.table::<BeatTable>().unwrap().active(me, 350.0),
            before.table::<BeatTable>().unwrap().active(me, 350.0)
        );
        let recovered =
            400.0 + BeatKind::Process.seconds() * crate::fx::tick_rate(&replay.episode) + 1.0;
        assert!(
            replay
                .table::<BeatTable>()
                .unwrap()
                .active(me, recovered)
                .is_none()
        );
    }

    #[test]
    fn the_own_repair_target_comes_from_the_executed_action() {
        let (hello, views) = hello_and_views(&fixtures::capture());
        let (replay, mut world) = replay_from_hello(&hello);
        let mut obs = views[0].obs.clone();
        obs.agent.location.as_mut().unwrap().kind = "in_zone".into();
        for target in [serde_json::json!(287), serde_json::json!(null)] {
            obs.agent.last_action_outcome = Some(serde_json::json!({
                "action_submitted": {"action_type": "repair", "target": 999},
                "action_executed": {"action_type": "repair", "target": target},
                "result": "pending",
                "outcome_tick": views[0].tick
            }));
            let (frame, _) = frames_from_view(&replay, &mut world, &hello, views[0].tick, &obs);
            let own = &frame.agents[hello.seat as usize];
            assert_eq!(own.action, "repair");
            assert_eq!(
                own.target,
                target.as_u64().map(|id| format!("structure {id}"))
            );
        }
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
