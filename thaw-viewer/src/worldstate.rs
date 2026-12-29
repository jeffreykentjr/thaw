//! World state the spectator stream carries beyond the model frame.
//!
//! `replay::Frame` keeps what the HUD and the overlays read. The stream
//! also carries weather, pollution, route slowdowns, corruption stages,
//! quarantine, subsystem health and each action's target position, which
//! the world rendering draws. They are kept here, beside the frames, as a
//! track of changes: a recording at stride 1 repeats most of them every
//! tick, so an entry is written only when something differs.
//!
//! The track holds spectator truth. A restricted view never reads it
//! directly: `View` answers each question through the fog (a zone must be
//! in view right now) and, in a human seat, from the seat's own
//! observation (`SeatFrame`) instead. `History` is a derived table built
//! from the model frames, so it holds only what the view's own frames
//! showed and works the same for a seat.

use std::any::Any;
use std::cell::RefCell;
use std::collections::BTreeMap;
use std::rc::Rc;
use std::sync::Arc;

use bevy::prelude::*;
use thaw_protocol::spectator::SpectatorFrame;

use crate::focus::Focus;
use crate::overlay_fog::{FogState, FogView, fog_layer_at};
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay};
use crate::seat::SeatFrames;
use crate::seat::model::SeatFrame;

/// How far a scientist's corruption has gone, as the stream names it.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Stage {
    #[default]
    Clean,
    Mimic,
    Sabotage,
    Assimilated,
}

impl Stage {
    fn parse(text: &str) -> Self {
        match text {
            "mimic" => Stage::Mimic,
            "sabotage" => Stage::Sabotage,
            "assimilated" => Stage::Assimilated,
            _ => Stage::Clean,
        }
    }

    /// 0 clean, 1 assimilated.
    pub fn rank(self) -> f32 {
        match self {
            Stage::Clean => 0.0,
            Stage::Mimic => 1.0 / 3.0,
            Stage::Sabotage => 2.0 / 3.0,
            Stage::Assimilated => 1.0,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct ZoneExtra {
    /// Extraction pollution, 0 to 1.
    pub pollution: f32,
    pub weather: bool,
    /// Energy each scientist in the zone loses per tick to the weather.
    pub weather_drain: f32,
    pub leviathan: bool,
    pub noise: f32,
}

#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct RouteExtra {
    /// Movement multiplier while a storm slows the route (below 1).
    pub speed: Option<f32>,
    pub slow_until: Option<u64>,
    pub thaw: f32,
}

#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct AgentExtra {
    /// Where the current action's target is.
    pub target: Option<Vec2>,
    /// On a route: its id and the progress along it.
    pub route: Option<(u32, f32)>,
    pub stage: Stage,
    pub stage_progress: f32,
    pub quarantined_until: Option<u64>,
    pub max_energy: f32,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Subsystem {
    pub health: f32,
    pub operational: bool,
}

impl Default for Subsystem {
    fn default() -> Self {
        Subsystem {
            health: 100.0,
            operational: true,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct BaseExtra {
    pub contamination: f32,
    pub thermal: Subsystem,
    pub power: Subsystem,
    pub biofilter: Subsystem,
    pub slots_total: u32,
    pub slots_occupied: u32,
    pub processing_ok: bool,
    /// Stored and required heat cells, fuel rods and filter compound.
    pub depot: Option<[(u32, u32); 3]>,
}

/// One frame's extra state.
#[derive(Debug, Clone, PartialEq, Default)]
pub struct WorldExtras {
    pub zones: BTreeMap<u32, ZoneExtra>,
    pub routes: BTreeMap<u32, RouteExtra>,
    /// Indexed by agent id.
    pub agents: Vec<AgentExtra>,
    /// Custom repair material per structure, where one is set.
    pub repair_items: BTreeMap<u32, String>,
    pub base: BaseExtra,
}

impl WorldExtras {
    pub fn from_spectator(f: &SpectatorFrame) -> Self {
        let mut agents = vec![AgentExtra::default(); f.agents.len()];
        for a in &f.agents {
            let k = a.agent_id as usize;
            if k >= agents.len() {
                agents.resize(k + 1, AgentExtra::default());
            }
            agents[k] = AgentExtra {
                target: a.action_target_position.map(|p| Vec2::new(p.x, p.y)),
                route: a.location.route_id.zip(a.location.progress),
                stage: a
                    .corruption_stage
                    .as_deref()
                    .map_or(Stage::Clean, Stage::parse),
                stage_progress: a.corruption_progress.unwrap_or(0.0),
                quarantined_until: a.quarantined_until,
                max_energy: a.max_energy,
            };
        }
        let sub = |s: &thaw_protocol::wire::SubsystemStatus| Subsystem {
            health: s.health,
            operational: s.operational,
        };
        WorldExtras {
            zones: f
                .zones
                .iter()
                .map(|z| {
                    (
                        z.zone_id,
                        ZoneExtra {
                            pollution: z.extraction_pollution.unwrap_or(0.0),
                            weather: z.weather_active.unwrap_or(false),
                            weather_drain: z.weather_energy_drain_per_tick.unwrap_or(0.0),
                            leviathan: z.has_leviathan,
                            noise: z.noise_level,
                        },
                    )
                })
                .collect(),
            routes: f
                .routes
                .iter()
                .map(|r| {
                    (
                        r.route_id,
                        RouteExtra {
                            speed: r.movement_speed_multiplier,
                            slow_until: r.slowdown_ends_at_tick,
                            thaw: r.thaw_level,
                        },
                    )
                })
                .collect(),
            agents,
            repair_items: f
                .structures
                .iter()
                .filter_map(|s| Some((s.structure_id, s.repair_material_item.clone()?)))
                .collect(),
            base: BaseExtra {
                contamination: f.base.contamination_level,
                thermal: sub(&f.base.thermal),
                power: sub(&f.base.power),
                biofilter: sub(&f.base.biofilter),
                slots_total: f.base.processing_station.total_slots,
                slots_occupied: f.base.processing_station.occupied_slots,
                processing_ok: f.base.processing_station.operational,
                depot: f.base.extraction_depot.as_ref().map(|d| {
                    [
                        (d.heat_cells.stored, d.heat_cells.required),
                        (d.fuel_rods.stored, d.fuel_rods.required),
                        (d.filter_compound.stored, d.filter_compound.required),
                    ]
                }),
            },
        }
    }
}

/// The extras over time, as their changes.
#[derive(Debug, Clone, Default)]
pub struct WorldTrack {
    entries: Vec<(u64, Arc<WorldExtras>)>,
}

impl WorldTrack {
    /// Record the extras at `tick`. A tick at or before the last one cuts
    /// the later entries first, as `Replay::push_frame` does.
    pub fn push(&mut self, tick: u64, extras: WorldExtras) {
        let keep = self.entries.partition_point(|(t, _)| *t < tick);
        self.entries.truncate(keep);
        if self
            .entries
            .last()
            .is_some_and(|(_, last)| **last == extras)
        {
            return;
        }
        self.entries.push((tick, Arc::new(extras)));
    }

    /// The extras in force at `tick`.
    pub fn at(&self, tick: f32) -> Option<&WorldExtras> {
        let i = self.entries.partition_point(|(t, _)| *t as f32 <= tick);
        i.checked_sub(1).map(|i| &*self.entries[i].1)
    }
}

/// Flood and structure history from the model frames, for effects that
/// rise, recede or mark a change: when each zone and route last turned
/// flooded or dry, and each structure's health over time.
///
/// A structure missing from a frame is not recorded as gone: the sim never
/// removes one, and a seat's frames list only the structures in its
/// perception range, so absence means only "not observed". A structure
/// keeps its last observed state while out of sight, and its first
/// sighting counts as a build only when a build action this view saw backs
/// it.
#[derive(Debug, Clone, Default)]
pub struct History {
    flooded_zones: BTreeMap<u32, ChangeList<bool>>,
    flooded_routes: BTreeMap<u32, ChangeList<bool>>,
    /// Each structure's observed state, health step and whether it works.
    structures: BTreeMap<u32, ChangeList<(u8, bool)>>,
    /// Whether each frame listed the structure.
    observed: BTreeMap<u32, ChangeList<bool>>,
    /// The tick a structure was seen to be built, where a build backs it.
    built: BTreeMap<u32, u64>,
    /// Where the scientists this view saw building stood, by frame tick.
    builders: BTreeMap<u64, Vec<Builder>>,
    /// Every frame tick pushed, ascending.
    ticks: Vec<u64>,
    /// Ticks a pollution cleanup event landed, by zone, ascending.
    cleanups: BTreeMap<u32, Vec<u64>>,
}

/// Position tolerance for an unambiguous build at the worker's feet.
/// Nearby construction without an observed target is not evidence.
const BUILD_REACH: f32 = 0.01;
/// Ticks a teammate's unnamed build is watched before what then stands
/// there counts as its work. The shortest build takes twice as long.
const WATCHED_BUILD: u64 = 30;

/// A state and the tick it began.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Since<T> {
    pub value: T,
    pub tick: u64,
    /// Whether an earlier, different state was recorded: false for the
    /// state the recording opened with, which has no visible start.
    pub changed: bool,
}

fn since<T: PartialEq + Copy>(list: &ChangeList<T>, tick: f32) -> Option<Since<T>> {
    let tick = tick.max(0.0) as u64;
    let value = *list.at(tick)?;
    let at = list.since(tick)?;
    Some(Since {
        value,
        tick: at,
        changed: list
            .changes()
            .first()
            .is_some_and(|(first, _)| *first != at),
    })
}

/// Structure health in tenths, so a slow drain does not write every tick.
fn health_step(hp: f32) -> u8 {
    (hp.clamp(0.0, 1.0) * 10.0).round() as u8
}

impl History {
    pub fn zone_flood(&self, zone: u32, tick: f32) -> Option<Since<bool>> {
        since(self.flooded_zones.get(&zone)?, tick)
    }

    pub fn route_flood(&self, route: u32, tick: f32) -> Option<Since<bool>> {
        since(self.flooded_routes.get(&route)?, tick)
    }

    /// A structure's last observed state at `tick`: its health step and
    /// whether it works, or None before this view first observed it.
    pub fn structure(&self, id: u32, tick: f32) -> Option<Since<(u8, bool)>> {
        since(self.structures.get(&id)?, tick)
    }

    /// The tick of the latest cleanup event over `zone` at or before
    /// `tick`: the event itself, never a guess from a falling level, since
    /// pollution also decays by itself.
    pub fn cleanup(&self, zone: u32, tick: f32) -> Option<u64> {
        let ticks = self.cleanups.get(&zone)?;
        ticks.iter().rev().find(|t| (**t as f32) <= tick).copied()
    }

    /// The tick the structure was seen to go up: its first sighting, when a
    /// scientist this view saw building stood beside it then or in the
    /// frame before. A structure that only came into sight has none.
    pub fn structure_built(&self, id: u32) -> Option<u64> {
        self.built.get(&id).copied()
    }

    /// The structure's observed state just before the one in force at
    /// `tick`, when this view also observed it in the frame before that
    /// change: a change seen happening, not one found on coming back.
    pub fn structure_before(&self, id: u32, tick: f32) -> Option<(u8, bool)> {
        let now = self.structure(id, tick)?;
        let prev = self.frame_before(now.tick)?;
        if self.observed.get(&id)?.at(prev) != Some(&true) {
            return None;
        }
        self.structures.get(&id)?.at(prev).copied()
    }

    /// The tick of the frame before the one at `tick`.
    fn frame_before(&self, tick: u64) -> Option<u64> {
        let i = self.ticks.partition_point(|t| *t < tick);
        i.checked_sub(1).map(|i| self.ticks[i])
    }
}

/// A scientist this view saw building, and since when without a break.
#[derive(Debug, Clone)]
struct Builder {
    agent: usize,
    /// What it raises, when the view was told.
    kind: Option<String>,
    at: Vec2,
    since: u64,
}

impl Builder {
    /// Whether a structure first seen at `at` on `tick` is this one's work.
    /// A teammate's order does not say what goes up. Then only a build this
    /// view has watched for a while counts, since a builder can also come
    /// into sight beside something that already stood there.
    fn raised(&self, structure: &crate::replay::StructureFrame, at: Vec2, tick: u64) -> bool {
        self.at.distance(at) <= BUILD_REACH
            && match &self.kind {
                Some(kind) => *kind == structure.kind,
                None => tick.saturating_sub(self.since) >= WATCHED_BUILD,
            }
    }
}

impl DerivedTable for History {
    fn push(&mut self, _episode: &EpisodeInfo, _map: &MapData, frame: &Frame) {
        if let Some(zones) = &frame.zones {
            for z in zones {
                self.flooded_zones
                    .entry(z.id)
                    .or_default()
                    .set(frame.tick, z.terrain == "flooded");
            }
        }
        if let Some(routes) = &frame.routes {
            for r in routes {
                self.flooded_routes
                    .entry(r.id)
                    .or_default()
                    .set(frame.tick, r.terrain == "flooded");
            }
        }
        for event in &frame.events {
            if event.effect.as_deref() != Some("pollution_cleanup") {
                continue;
            }
            let tick = event.tick.unwrap_or(frame.tick);
            for zone in &event.zones {
                let ticks = self.cleanups.entry(*zone).or_default();
                if ticks.last().is_none_or(|last| *last < tick) {
                    ticks.push(tick);
                }
            }
        }
        let prev = self.ticks.last().copied().filter(|t| *t < frame.tick);
        if self.ticks.last() == Some(&frame.tick) {
            self.ticks.pop();
        }
        self.ticks.push(frame.tick);
        let earlier = prev.and_then(|t| self.builders.get(&t));
        let builders: Vec<Builder> = frame
            .agents
            .iter()
            .enumerate()
            .filter(|(_, a)| crate::art::actors::verb(&a.action) == "build")
            .filter_map(|(agent, a)| {
                let kind = a
                    .target
                    .as_deref()
                    .or_else(|| a.action.strip_prefix("build "))
                    .map(crate::adapter::snake_case);
                let at = Vec2::new(a.x?, a.y?);
                let since = earlier
                    .into_iter()
                    .flatten()
                    .find(|b| b.agent == agent && b.at.distance(at) <= BUILD_REACH)
                    .map_or(frame.tick, |b| b.since);
                at.is_finite().then_some(Builder {
                    agent,
                    kind,
                    at,
                    since,
                })
            })
            .collect();
        if builders.is_empty() {
            self.builders.remove(&frame.tick);
        } else {
            self.builders.insert(frame.tick, builders);
        }
        for (id, list) in &mut self.observed {
            if !frame.structures.iter().any(|s| s.id == *id) {
                list.set(frame.tick, false);
            }
        }
        for s in &frame.structures {
            let first = !self.structures.contains_key(&s.id);
            self.structures
                .entry(s.id)
                .or_default()
                .set(frame.tick, (health_step(s.hp), s.op));
            self.observed.entry(s.id).or_default().set(frame.tick, true);
            let at = Vec2::new(s.x, s.y);
            let backed = [prev, Some(frame.tick)]
                .into_iter()
                .flatten()
                .filter_map(|t| self.builders.get(&t))
                .flatten()
                .any(|b| b.raised(s, at, frame.tick));
            if first && prev.is_some() && backed {
                self.built.insert(s.id, frame.tick);
            }
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for list in self.flooded_zones.values_mut() {
            list.truncate_from(tick);
        }
        for list in self.flooded_routes.values_mut() {
            list.truncate_from(tick);
        }
        for list in self.structures.values_mut() {
            list.truncate_from(tick);
        }
        self.structures.retain(|_, list| !list.is_empty());
        for list in self.observed.values_mut() {
            list.truncate_from(tick);
        }
        self.observed.retain(|_, list| !list.is_empty());
        self.built.retain(|_, t| *t < tick);
        self.builders.retain(|t, _| *t < tick);
        self.ticks.retain(|t| *t < tick);
        for ticks in self.cleanups.values_mut() {
            ticks.retain(|t| *t < tick);
        }
    }

    fn clear(&mut self) {
        *self = History::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

/// Register the history table on the model (idempotent).
pub fn register_history(mut replay: ResMut<crate::replay::ReplayRes>) {
    if replay.table::<History>().is_none() {
        replay.register::<History>();
    }
}

/// What this view may draw of the extra state at one tick.
pub struct View<'a> {
    replay: &'a Replay,
    seat: Option<&'a SeatFrames>,
    fog: &'a FogView,
    /// Fog views at past frame ticks, for questions about what this view
    /// saw then.
    past: RefCell<Vec<(u64, Rc<FogView>)>>,
}

/// The seat frame observed at or before `tick`; none before the first.
fn seat_frame(frames: &SeatFrames, tick: f32) -> Option<&SeatFrame> {
    let i = frames.0.partition_point(|f| f.tick as f32 <= tick);
    i.checked_sub(1).map(|i| &frames.0[i])
}

fn seat_sees(frame: &SeatFrame, zone: u32) -> bool {
    !frame.fogged || frame.zones.get(&zone) == Some(&FogState::InView)
}

impl<'a> View<'a> {
    pub fn new(replay: &'a Replay, seat: Option<&'a SeatFrames>, fog: &'a FogView) -> Self {
        // A seat session has seat frames; an empty resource is a replay.
        View {
            replay,
            seat: seat.filter(|frames| !frames.0.is_empty()),
            fog,
            past: RefCell::new(Vec::new()),
        }
    }

    /// The zone is in this view's sight right now.
    pub fn zone_in_view(&self, zone: u32) -> bool {
        !self.fog.on || self.fog.zones.get(&zone) == Some(&FogState::InView)
    }

    /// The fog this view had at `tick`: none for an open view, the seat's
    /// own fog in a seat, and the fog layer at that frame otherwise.
    pub fn fog_at(&self, tick: f32) -> Rc<FogView> {
        if !self.fog.on {
            return Rc::new(FogView::default());
        }
        if let Some(frames) = self.seat {
            return Rc::new(match seat_frame(frames, tick) {
                Some(_) => frames.fog_view(tick, self.fog.focus.unwrap_or(0)),
                // Before its first observation a seat saw nothing.
                None => FogView {
                    on: true,
                    focus: self.fog.focus,
                    ..default()
                },
            });
        }
        let key = self.replay.try_frame(tick).map_or(0, |f| f.tick);
        if let Some((_, fog)) = self.past.borrow().iter().find(|(t, _)| *t == key) {
            return fog.clone();
        }
        let focus = self.fog.focus.map_or(Focus::Team, Focus::Scientist);
        let fog = Rc::new(fog_layer_at(self.replay, tick, focus));
        self.past.borrow_mut().push((key, fog.clone()));
        fog
    }

    /// Whether this view had `zone` in sight at `tick`.
    pub fn zone_seen_at(&self, zone: u32, tick: f32) -> bool {
        if !self.fog.on {
            return true;
        }
        if let Some(frames) = self.seat {
            return seat_frame(frames, tick).is_some_and(|f| seat_sees(f, zone));
        }
        let fog = self.fog_at(tick);
        !fog.on || fog.zones.get(&zone) == Some(&FogState::InView)
    }

    /// Whether this view watched `zone` change at `tick`: in sight at that
    /// frame and at the one before it, so a change found on coming back
    /// into sight (or one a seat's memory took up late) is not shown as
    /// happening.
    pub fn change_seen(&self, zone: u32, tick: f32) -> bool {
        if !self.fog.on {
            return true;
        }
        let before = self
            .replay
            .frames
            .iter()
            .rev()
            .find(|f| (f.tick as f32) < tick)
            .map(|f| f.tick as f32);
        self.zone_seen_at(zone, tick) && before.is_some_and(|t| self.zone_seen_at(zone, t))
    }

    /// The whole-world extras, only for a view with no fog at all. Cues
    /// about scientists and the station (corruption, subsystem health) are
    /// spectator truth that no observation carries in this form.
    pub fn open(&self, tick: f32) -> Option<&'a WorldExtras> {
        if self.fog.on || self.seat.is_some() {
            return None;
        }
        self.replay.world.at(tick)
    }

    fn zone(&self, zone: u32, tick: f32) -> Option<ZoneExtra> {
        if !self.zone_in_view(zone) || self.seat.is_some() {
            return None;
        }
        self.replay.world.at(tick)?.zones.get(&zone).copied()
    }

    /// Pollution this view sees in `zone` at `tick`, 0 when none or unseen.
    pub fn pollution(&self, zone: u32, tick: f32) -> f32 {
        if !self.zone_in_view(zone) {
            return 0.0;
        }
        match self.seat {
            Some(frames) => frames
                .at(tick)
                .and_then(|f| f.pollution.get(&zone))
                .copied()
                .unwrap_or(0.0),
            None => self.zone(zone, tick).map_or(0.0, |z| z.pollution),
        }
        .clamp(0.0, 1.0)
    }

    /// The pollution this view observed in `zone` at a past `tick`, or
    /// None when the zone was out of its sight then. A trend needs both
    /// ends observed: a zone first sighted dirty has no trend yet.
    pub fn pollution_seen(&self, zone: u32, tick: f32) -> Option<f32> {
        if !self.zone_seen_at(zone, tick) {
            return None;
        }
        let level = match self.seat {
            Some(frames) => seat_frame(frames, tick)?
                .pollution
                .get(&zone)
                .copied()
                .unwrap_or(0.0),
            None => self
                .replay
                .world
                .at(tick)
                .and_then(|w| w.zones.get(&zone))
                .map_or(0.0, |z| z.pollution),
        };
        Some(level.clamp(0.0, 1.0))
    }

    /// Whether weather is over `zone` at `tick`, as this view sees it.
    pub fn weather(&self, zone: u32, tick: f32) -> bool {
        if !self.zone_in_view(zone) {
            return false;
        }
        match self.seat {
            Some(frames) => frames.at(tick).is_some_and(|f| f.weather.contains(&zone)),
            None => self.zone(zone, tick).is_some_and(|z| z.weather),
        }
    }

    /// The weather this view observed over `zone` at a past `tick`, or
    /// None when the zone was out of its sight then.
    fn weather_seen(&self, zone: u32, tick: f32) -> Option<bool> {
        if !self.zone_seen_at(zone, tick) {
            return None;
        }
        Some(match self.seat {
            Some(frames) => seat_frame(frames, tick)?.weather.contains(&zone),
            None => self
                .replay
                .world
                .at(tick)
                .and_then(|w| w.zones.get(&zone))
                .is_some_and(|z| z.weather),
        })
    }

    /// How built up the weather over `zone` is, 0 to 1: the share of the
    /// last `RAMP` ticks it was active, so a storm closes in and clears
    /// over a moment and the value is a pure function of the tick. A tick
    /// the view did not observe the zone counts as the present state, so
    /// a storm first sighted is simply there.
    pub fn weather_strength(&self, zone: u32, tick: f32) -> f32 {
        if !self.zone_in_view(zone) {
            return 0.0;
        }
        ramp(tick, self.weather(zone, tick), |t| {
            self.weather_seen(zone, t)
        })
    }

    /// How far `zone`'s observed activity stands above what its observed thaw
    /// alone gives: a biosphere surge, 0 to 1. None when unobserved then.
    fn surge_seen(&self, zone: u32, tick: f32) -> Option<f32> {
        if !self.zone_seen_at(zone, tick) {
            return None;
        }
        let i = self
            .replay
            .frames
            .partition_point(|f| f.tick as f32 <= tick)
            .checked_sub(1)?;
        let seen = self.replay.frames[i]
            .zones
            .iter()
            .flatten()
            .find(|z| z.id == zone)?;
        Some(surging(seen.bio, seen.thaw))
    }

    /// The surge in `zone` as this view sees it, 0 to 1, building and fading
    /// over the `RAMP` ticks behind the playhead.
    pub fn surge(&self, zone: u32, tick: f32) -> f32 {
        if !self.zone_in_view(zone) {
            return 0.0;
        }
        const STEPS: usize = 6;
        let now = self.surge_seen(zone, tick).unwrap_or(0.0);
        (0..STEPS)
            .map(|i| {
                let t = (tick - RAMP * i as f32 / (STEPS - 1) as f32).max(0.0);
                self.surge_seen(zone, t).unwrap_or(now)
            })
            .sum::<f32>()
            / STEPS as f32
    }

    /// The movement multiplier of a slowed route in view, below 1. A seat
    /// reads its own observation of the route.
    pub fn route_slow(&self, route: u32, ends_in_view: bool, tick: f32) -> Option<f32> {
        if self.seat.is_none() && !ends_in_view {
            return None;
        }
        match self.seat {
            Some(frames) => {
                let frame = frames.at(tick)?;
                frame
                    .routes_seen
                    .contains(&route)
                    .then(|| frame.route_slow.get(&route).copied())
                    .flatten()
            }
            None => self.replay.world.at(tick)?.routes.get(&route)?.speed,
        }
        .filter(|m| *m < 0.999)
    }

    /// A route this view saw slowed (Some(true)) or clear at a past tick.
    fn route_slow_seen(&self, route: u32, ends_in_view: bool, tick: f32) -> Option<bool> {
        if let Some(frames) = self.seat {
            // The seat observes the route while it is in its observation.
            let frame = seat_frame(frames, tick)?;
            if !frame.routes_seen.contains(&route) {
                return None;
            }
            return Some(frame.route_slow.get(&route).is_some_and(|m| *m < 0.999));
        }
        Some(self.route_slow(route, ends_in_view, tick).is_some())
    }

    pub fn route_slow_strength(&self, route: u32, ends_in_view: bool, tick: f32) -> f32 {
        if self.seat.is_some_and(|frames| {
            frames
                .at(tick)
                .is_none_or(|frame| !frame.routes_seen.contains(&route))
        }) {
            return 0.0;
        }
        if self.seat.is_none() && !ends_in_view {
            return 0.0;
        }
        let now = self.route_slow(route, ends_in_view, tick).is_some();
        ramp(tick, now, |t| self.route_slow_seen(route, ends_in_view, t))
    }

    /// A leviathan in `zone` and its noise level, as this view sees it.
    pub fn zone_presence(&self, zone: u32, tick: f32) -> (bool, f32) {
        if let Some(frames) = self.seat {
            if !self.zone_in_view(zone) {
                return (false, 0.0);
            }
            return frames
                .at(tick)
                .and_then(|f| f.presence.get(&zone))
                .copied()
                .unwrap_or((false, 0.0));
        }
        self.zone(zone, tick)
            .map_or((false, 0.0), |z| (z.leviathan, z.noise))
    }

    /// Whether scientist `k` is quarantined at `tick`. Quarantine is
    /// public (every observation carries it), so a fogged view reads it
    /// too; a seat reads its own observation.
    pub fn quarantined(&self, k: usize, tick: f32) -> bool {
        let until = match self.seat {
            Some(frames) => frames
                .at(tick)
                .and_then(|f| f.quarantined.get(&(k as u32)))
                .copied(),
            None => self
                .replay
                .world
                .at(tick)
                .and_then(|w| w.agents.get(k))
                .and_then(|a| a.quarantined_until),
        };
        until.is_some_and(|until| (until as f32) > tick)
    }

    /// Whether the station's thermal system works at `tick`: public
    /// station state. A seat reads its own observation; a source without
    /// it counts as working.
    pub fn thermal_up(&self, tick: f32) -> bool {
        match self.seat {
            Some(frames) => frames.at(tick).and_then(|f| f.thermal_ok).unwrap_or(true),
            None => self
                .replay
                .world
                .at(tick)
                .is_none_or(|extras| extras.base.thermal.operational),
        }
    }
}

/// Ticks a weather cue takes to build and to clear.
pub const RAMP: f32 = 90.0;

/// How much more active a zone is than its thaw explains, or 0.
pub(crate) fn surging(activity: f32, thaw: f32) -> f32 {
    let extra = activity - thaw_activity(thaw);
    if extra > 0.03 { extra.min(1.0) } else { 0.0 }
}

/// The activity a thaw level gives by itself, as the simulator computes it
/// (`thaw_activity` in thaw-sim's simulation.rs).
pub(crate) fn thaw_activity(thaw: f32) -> f32 {
    if thaw >= 0.7 {
        ((thaw - 0.7) / 0.3).min(1.0)
    } else if thaw >= 0.3 {
        (thaw - 0.3) * 0.1
    } else {
        0.0
    }
}

/// The eased share of the last `RAMP` ticks a cue was active. A sample the
/// view did not observe counts as `now`.
fn ramp(tick: f32, now: bool, active: impl Fn(f32) -> Option<bool>) -> f32 {
    const STEPS: usize = 6;
    let hits = (0..STEPS)
        .filter(|i| {
            let t = (tick - RAMP * *i as f32 / (STEPS - 1) as f32).max(0.0);
            if *i == 0 {
                now
            } else {
                active(t).unwrap_or(now)
            }
        })
        .count();
    let share = hits as f32 / STEPS as f32;
    share * share * (3.0 - 2.0 * share)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{RouteFrame, StructureFrame, ZoneFrame};

    fn extras(pollution: f32, weather: bool) -> WorldExtras {
        let mut e = WorldExtras::default();
        e.zones.insert(
            1,
            ZoneExtra {
                pollution,
                weather,
                ..default()
            },
        );
        e
    }

    #[test]
    fn the_track_keeps_changes_and_follows_rewinds() {
        let mut track = WorldTrack::default();
        track.push(1, extras(0.0, false));
        track.push(2, extras(0.0, false));
        track.push(3, extras(0.3, true));
        assert_eq!(track.entries.len(), 2, "an unchanged frame adds nothing");
        assert_eq!(track.at(2.5).unwrap().zones[&1].pollution, 0.0);
        assert_eq!(track.at(3.0).unwrap().zones[&1].pollution, 0.3);
        assert!(track.at(0.0).is_none());
        // A restore back to tick 2 drops the lost future.
        track.push(2, extras(0.1, false));
        assert_eq!(track.at(9.0).unwrap().zones[&1].pollution, 0.1);
    }

    fn replay_with_weather() -> Replay {
        let mut replay = Replay::default();
        replay.world.push(0, extras(0.0, false));
        replay.world.push(100, extras(0.5, true));
        replay.world.push(400, extras(0.2, false));
        replay
    }

    #[test]
    fn a_restricted_view_reads_only_zones_in_sight() {
        let replay = replay_with_weather();
        let open = FogView::default();
        let view = View::new(&replay, None, &open);
        assert!(view.weather(1, 200.0));
        assert_eq!(view.pollution(1, 200.0), 0.5);
        assert!(view.open(200.0).is_some());

        let mut fog = FogView {
            on: true,
            focus: Some(0),
            ..default()
        };
        fog.zones.insert(1, FogState::Remembered);
        let view = View::new(&replay, None, &fog);
        assert!(!view.weather(1, 200.0));
        assert_eq!(view.pollution(1, 200.0), 0.0);
        assert_eq!(view.weather_strength(1, 200.0), 0.0);
        assert!(view.open(200.0).is_none(), "no whole-world cues under fog");

        fog.zones.insert(1, FogState::InView);
        let view = View::new(&replay, None, &fog);
        assert!(view.weather(1, 200.0));
    }

    #[test]
    fn a_seat_reads_its_own_observation_not_the_track() {
        let replay = replay_with_weather();
        let fog = FogView::default();
        let mut frames = SeatFrames::default();
        frames.push(crate::seat::model::SeatFrame {
            tick: 150,
            ..default()
        });
        let view = View::new(&replay, Some(&frames), &fog);
        assert!(!view.weather(1, 200.0), "the seat did not observe weather");
        assert_eq!(view.pollution(1, 200.0), 0.0);
        assert!(view.open(200.0).is_none());

        let mut seen = crate::seat::model::SeatFrame {
            tick: 180,
            ..default()
        };
        seen.weather.insert(1);
        seen.pollution.insert(1, 0.4);
        frames.push(seen);
        let view = View::new(&replay, Some(&frames), &fog);
        assert!(view.weather(1, 200.0));
        assert_eq!(view.pollution(1, 200.0), 0.4);
    }

    #[test]
    fn weather_builds_and_clears_as_a_function_of_the_tick() {
        let replay = replay_with_weather();
        let fog = FogView::default();
        let view = View::new(&replay, None, &fog);
        assert_eq!(view.weather_strength(1, 90.0), 0.0);
        let rising = view.weather_strength(1, 130.0);
        assert!(0.0 < rising && rising < 1.0);
        assert_eq!(view.weather_strength(1, 300.0), 1.0);
        let clearing = view.weather_strength(1, 440.0);
        assert!(0.0 < clearing && clearing < 1.0);
        assert_eq!(view.weather_strength(1, 600.0), 0.0);
        assert_eq!(view.weather_strength(1, 130.0), rising);
    }

    #[test]
    fn history_marks_when_floods_and_damage_began() {
        let mut replay = Replay::default();
        replay.register::<History>();
        let frame = |tick, terrain: &str, hp: Option<f32>| Frame {
            tick,
            zones: Some(vec![ZoneFrame {
                id: 5,
                terrain: terrain.into(),
                thaw: 0.0,
                bio: 0.0,
            }]),
            routes: Some(vec![RouteFrame {
                id: 2,
                terrain: terrain.into(),
                ok: terrain != "flooded",
            }]),
            structures: hp
                .map(|hp| StructureFrame {
                    id: 15,
                    kind: "comm_relay".into(),
                    x: 0.0,
                    y: 0.0,
                    hp,
                    op: true,
                })
                .into_iter()
                .collect(),
            ..default()
        };
        replay.push_frame(frame(1, "frozen", None));
        replay.push_frame(frame(10, "flooded", Some(1.0)));
        replay.push_frame(frame(20, "flooded", Some(0.4)));
        replay.push_frame(frame(30, "frozen", Some(0.4)));
        let history = replay.table::<History>().unwrap();
        let opening = history.zone_flood(5, 5.0).unwrap();
        assert!(!opening.value && !opening.changed);
        let flood = history.zone_flood(5, 25.0).unwrap();
        assert!(flood.value && flood.changed);
        assert_eq!(flood.tick, 10);
        assert_eq!(history.route_flood(2, 35.0).unwrap().tick, 30);
        let hit = history.structure(15, 25.0).unwrap();
        assert_eq!((hit.value, hit.tick), ((4, true), 20));
        assert_eq!(history.structure_before(15, 25.0), Some((10, true)));
        assert_eq!(history.structure(15, 5.0), None);
        // A rewind forgets the lost future.
        replay.push_frame(frame(15, "flooded", Some(1.0)));
        let history = replay.table::<History>().unwrap();
        assert_eq!(history.structure(15, 25.0).unwrap().value, (10, true));
    }

    fn structure_frame(tick: u64, structures: &[(u32, f32)], builder: Option<Vec2>) -> Frame {
        Frame {
            tick,
            agents: builder
                .map(|p| crate::replay::AgentFrame {
                    x: Some(p.x),
                    y: Some(p.y),
                    action: "build field_station".into(),
                    ..default()
                })
                .into_iter()
                .collect(),
            structures: structures
                .iter()
                .map(|(id, hp)| StructureFrame {
                    id: *id,
                    kind: "field_station".into(),
                    x: 100.0,
                    y: 0.0,
                    hp: *hp,
                    op: true,
                })
                .collect(),
            ..default()
        }
    }

    #[test]
    fn a_structure_coming_back_into_range_is_not_built_or_hit() {
        // A seat's frames list only structures in its range: the station
        // is seen whole at tick 10, out of range at 20 to 40 while it is
        // damaged, and seen again at 50. Nobody built it and the seat did
        // not watch the blow.
        let mut replay = Replay::default();
        replay.register::<History>();
        replay.push_frame(structure_frame(0, &[], None));
        replay.push_frame(structure_frame(10, &[(7, 1.0)], None));
        replay.push_frame(structure_frame(20, &[], None));
        replay.push_frame(structure_frame(40, &[], None));
        replay.push_frame(structure_frame(50, &[(7, 0.4)], None));
        let history = replay.table::<History>().unwrap();
        assert_eq!(
            history.structure_built(7),
            None,
            "first sighting is no build"
        );
        let out = history.structure(7, 30.0).unwrap();
        assert_eq!(out.value, (10, true), "kept at its last observed state");
        let back = history.structure(7, 50.0).unwrap();
        assert_eq!((back.value, back.tick), ((4, true), 50));
        assert_eq!(
            history.structure_before(7, 50.0),
            None,
            "the change happened out of sight"
        );
        // A structure first sighted beside nobody, mid-recording.
        replay.push_frame(structure_frame(60, &[(7, 0.4), (8, 1.0)], None));
        let history = replay.table::<History>().unwrap();
        assert_eq!(history.structure_built(8), None);
    }

    /// A player's view names the kind as the game does.
    #[test]
    fn a_player_sees_a_building_finish() {
        for (target, built) in [
            (Some("FieldStation"), Some(20)),
            (None, None),
            (Some("CommRelay"), None),
        ] {
            let mut replay = Replay::default();
            replay.register::<History>();
            replay.push_frame(structure_frame(0, &[], None));
            let mut building = structure_frame(10, &[], Some(Vec2::new(100.0, 0.0)));
            for a in &mut building.agents {
                a.action = "build".into();
                a.target = target.map(Into::into);
            }
            replay.push_frame(building);
            replay.push_frame(structure_frame(20, &[(9, 1.0)], None));
            let history = replay.table::<History>().unwrap();
            assert_eq!(history.structure_built(9), built, "{target:?}");
        }
    }

    #[test]
    fn a_watched_build_and_a_watched_blow_count() {
        let mut replay = Replay::default();
        replay.register::<History>();
        let builder = Some(Vec2::new(100.0, 0.0));
        replay.push_frame(structure_frame(0, &[], None));
        replay.push_frame(structure_frame(10, &[], builder));
        replay.push_frame(structure_frame(20, &[(9, 1.0)], None));
        replay.push_frame(structure_frame(30, &[(9, 0.5)], None));
        let history = replay.table::<History>().unwrap();
        assert_eq!(history.structure_built(9), Some(20));
        assert_eq!(history.structure_before(9, 30.0), Some((10, true)));
        // A builder far away backs nothing.
        let mut far = Replay::default();
        far.register::<History>();
        far.push_frame(structure_frame(0, &[], None));
        far.push_frame(structure_frame(10, &[], Some(Vec2::new(-300.0, 0.0))));
        far.push_frame(structure_frame(20, &[(9, 1.0)], None));
        assert_eq!(far.table::<History>().unwrap().structure_built(9), None);
        // A rewind before the build forgets it.
        replay.push_frame(structure_frame(15, &[], None));
        assert_eq!(replay.table::<History>().unwrap().structure_built(9), None);
    }

    #[test]
    fn a_seat_first_sighting_has_no_pollution_trend_or_weather_ramp() {
        let replay = Replay::default();
        let mut fog = FogView {
            on: true,
            focus: Some(0),
            ..default()
        };
        fog.zones.insert(1, FogState::InView);
        let seen = |tick: u64, pollution: Option<f32>, weather: bool| {
            let mut f = crate::seat::model::SeatFrame {
                tick,
                fogged: true,
                ..default()
            };
            if let Some(p) = pollution {
                f.zones.insert(1, FogState::InView);
                f.pollution.insert(1, p);
                if weather {
                    f.weather.insert(1);
                }
            } else {
                f.zones.insert(1, FogState::Remembered);
            }
            f
        };
        let mut frames = SeatFrames::default();
        frames.push(seen(0, None, false));
        frames.push(seen(100, None, false));
        frames.push(seen(200, Some(0.6), true));
        let view = View::new(&replay, Some(&frames), &fog);
        assert_eq!(view.pollution(1, 200.0), 0.6);
        assert_eq!(
            view.pollution_seen(1, 140.0),
            None,
            "the seat did not see the zone 60 ticks ago"
        );
        assert_eq!(view.pollution_seen(1, 200.0), Some(0.6));
        assert_eq!(
            view.weather_strength(1, 200.0),
            1.0,
            "a storm first sighted is simply there"
        );
        // Watched from before: the trend and the ramp are real.
        frames.push(seen(260, Some(0.6), true));
        frames.push(seen(300, Some(0.0), false));
        let view = View::new(&replay, Some(&frames), &fog);
        assert_eq!(view.pollution_seen(1, 240.0), Some(0.6));
        let clearing = view.weather_strength(1, 320.0);
        assert!(0.0 < clearing && clearing < 1.0, "{clearing}");
    }

    #[test]
    fn a_seat_reads_routes_presence_quarantine_and_heat_from_its_observation() {
        let mut replay = Replay::default();
        let mut track = WorldExtras::default();
        track.zones.insert(
            1,
            ZoneExtra {
                leviathan: true,
                noise: 9.0,
                ..default()
            },
        );
        replay.world.push(0, track);
        let fog = FogView::default();
        let mut frame = crate::seat::model::SeatFrame {
            tick: 10,
            ..default()
        };
        let mut frames = SeatFrames::default();
        frames.push(frame.clone());
        let view = View::new(&replay, Some(&frames), &fog);
        assert_eq!(view.zone_presence(1, 20.0), (false, 0.0), "not the track");
        assert!(view.route_slow(4, true, 20.0).is_none());
        assert!(!view.quarantined(2, 20.0));
        assert!(view.thermal_up(20.0));
        frame.presence.insert(1, (true, 3.0));
        frame.routes_seen.insert(4);
        frame.route_slow.insert(4, 0.5);
        frame.quarantined.insert(2, 90);
        frame.thermal_ok = Some(false);
        frames.push(frame);
        let view = View::new(&replay, Some(&frames), &fog);
        assert_eq!(view.zone_presence(1, 20.0), (true, 3.0));
        assert_eq!(view.route_slow(4, true, 20.0), Some(0.5));
        assert!(view.quarantined(2, 20.0));
        assert!(!view.quarantined(2, 95.0));
        assert!(!view.thermal_up(20.0));
    }

    /// A teammate's build vanished in one frame, scaffold and all.
    #[test]
    fn a_teammates_build_watched_to_its_end_is_seen_to_finish() {
        let spot = Vec2::new(100.0, 0.0);
        let built = |from: u64| {
            let mut replay = Replay::default();
            replay.register::<History>();
            for tick in (from..160).step_by(5) {
                let mut frame = structure_frame(tick, &[], Some(spot));
                frame.agents[0].action = "build".into();
                replay.push_frame(frame);
            }
            replay.push_frame(structure_frame(160, &[(9, 1.0)], None));
            replay.table::<History>().unwrap().structure_built(9)
        };
        assert_eq!(built(100), Some(160));
        assert_eq!(built(150), None, "came into sight beside it");
    }

    #[test]
    fn a_nearby_builder_cannot_turn_first_sighting_into_construction() {
        for (position, action) in [
            (Vec2::new(96.0, 3.0), "build field_station"),
            (Vec2::new(100.0, 0.0), "build comm_relay"),
            (Vec2::new(100.0, 0.0), "building"),
        ] {
            let mut replay = Replay::default();
            replay.register::<History>();
            let mut before = structure_frame(10, &[], Some(position));
            before.agents[0].action = action.into();
            replay.push_frame(before);
            replay.push_frame(structure_frame(20, &[(9, 1.0)], None));
            assert_eq!(
                replay.table::<History>().unwrap().structure_built(9),
                None,
                "{action}"
            );
        }
    }

    #[test]
    fn a_route_observed_between_hidden_endpoints_still_shows_its_slowdown() {
        let replay = Replay::default();
        let fog = FogView {
            on: true,
            ..default()
        };
        let mut observed = SeatFrame {
            tick: 10,
            fogged: true,
            ..default()
        };
        observed.routes_seen.insert(4);
        observed.route_slow.insert(4, 0.5);
        let frames = SeatFrames(vec![
            observed,
            SeatFrame {
                tick: 20,
                fogged: true,
                ..default()
            },
        ]);
        let view = View::new(&replay, Some(&frames), &fog);
        assert_eq!(
            view.route_slow_strength(4, false, 20.0),
            0.0,
            "no lingering cue outside observation"
        );
        assert_eq!(view.route_slow(4, false, 10.0), Some(0.5));
        assert!(view.route_slow_strength(4, false, 10.0) > 0.0);
        assert_eq!(
            view.route_slow(4, false, 9.0),
            None,
            "no future observation"
        );
        assert_eq!(view.route_slow(5, false, 10.0), None, "unobserved route");
    }

    #[test]
    fn a_seat_never_reads_the_first_future_view_or_fakes_a_first_change() {
        let replay = Replay::default();
        let fog = FogView {
            on: true,
            ..default()
        };
        let mut observed = SeatFrame {
            tick: 10,
            fogged: true,
            thermal_ok: Some(false),
            ..default()
        };
        observed.zones.insert(1, FogState::InView);
        let frames = SeatFrames(vec![observed]);
        assert!(frames.at(9.0).is_none());
        assert!(frames.fog_view(9.0, 0).on);
        let view = View::new(&replay, Some(&frames), &fog);
        assert!(view.thermal_up(9.0));
        assert!(!view.thermal_up(10.0));
        assert!(!view.change_seen(1, 10.0));
    }

    #[test]
    fn only_the_cleanup_event_counts_as_a_cleanup() {
        // The recorded pollution_cleanup_event_dev episode: the level
        // drops at tick 8 with the event, and again at ticks 11 and 25
        // with none. Only the first is a cleanup.
        let bytes = include_bytes!("../tests/art_fixtures/art_pollution_cleanup.thawrec");
        let mut replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        replay.register::<History>();
        let history = replay.table::<History>().unwrap();
        assert_eq!(history.cleanup(0, 7.0), None);
        assert_eq!(history.cleanup(0, 8.0), Some(8));
        assert_eq!(history.cleanup(0, 30.0), Some(8), "no later cleanup");
        assert_eq!(history.cleanup(1, 30.0), None, "only the event's zone");
        let level = |tick: u64| replay.world.at(tick as f32).unwrap().zones[&0].pollution;
        assert!(level(7) > level(8) + 0.1, "the event lowers the level");
        assert!(
            level(24) > level(25) + 0.1,
            "and it falls again with no event"
        );
    }
}
