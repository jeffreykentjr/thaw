//! Presentation-time beat stretching for work and repel actions.
//!
//! A gather resolves in a few ticks, too quick to read. Each resolved
//! Gather, Deposit, Process or Repel becomes a beat that plays over about a
//! second of world time: anticipation, a
//! short hold, the impact with its burst, then the settle. Beats queue per
//! scientist so a run of quick gathers still reads as separate hits, and a
//! beat that would lag its event by more than `MAX_LAG` is dropped instead
//! of drifting behind the replay.
//!
//! The schedule is a derived table over the frames (`BeatTable`), extended
//! as frames arrive, so it depends only on frames at or before each event.
//! The beat is an overlay: it turns and leans the suit and draws effects,
//! and never moves the recorded position. Everything is a function of the
//! replay tick, so pause, seek and a second capture of a tick agree.

use std::any::Any;

use bevy::prelude::*;

use crate::art::actors::verb;
use crate::art::iso_effects::{agent_visible, node_contact};
use crate::art::iso_surface::visible_ground_height;
use crate::art::iso_world::IsoAgent;
use crate::art::regions::{self, Region};
use crate::overlay_fog::FogView;
use crate::palette;
use crate::playback::Playback;
use crate::replay::{AgentFrame, ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, ReplayRes};
use crate::seat::SeatRes;

use super::FxClock;
use super::atlas;
use super::particles::{Decal, FxBuffer, Particle, hash3};
use super::station::{StationAnchors, WindowBoost};

/// Shortest spacing between two beats of one scientist, in world seconds.
const MIN_GAP: f32 = 0.5;
/// A beat that would start this many seconds after its event is dropped.
const MAX_LAG: f32 = 0.5;
/// A process first observed at completion needs room for the immediate handoff.
const PROCESS_RESULT_SECONDS: f32 = 0.5;

/// Beat phases as fractions of its length.
pub const IMPACT: f32 = 0.32;
pub const HOLD_END: f32 = 0.52;
/// Beat effects at the modeled actor size, relative to their authored size.
const BEAT_FX_SCALE: f32 = 1.35;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BeatKind {
    Gather,
    Deposit,
    Process,
    Repel,
}

impl BeatKind {
    fn from_action(action: &str) -> Option<Self> {
        match verb(action) {
            "gather" => Some(BeatKind::Gather),
            "deposit" => Some(BeatKind::Deposit),
            "process" => Some(BeatKind::Process),
            "repel" => Some(BeatKind::Repel),
            _ => None,
        }
    }

    /// The beat's length in world seconds.
    pub fn seconds(self) -> f32 {
        match self {
            BeatKind::Gather => 0.95,
            BeatKind::Deposit => 0.85,
            BeatKind::Process => 1.25,
            BeatKind::Repel => 0.9,
        }
    }
}

#[derive(Clone, Debug, PartialEq)]
pub struct Beat {
    /// The frame that revealed the event: rewinds truncate by it.
    frame_tick: u64,
    /// When the action resolved.
    pub event_tick: u64,
    /// When the beat starts, in ticks.
    pub start: f32,
    /// How long it plays, in ticks at the episode's tick rate.
    pub length: f32,
    pub kind: BeatKind,
    /// The node a gather worked.
    pub node: Option<u64>,
    /// The resource lane for its color: the node's, or the cargo's.
    pub lane: &'static str,
    /// The zone the scientist was in.
    pub zone: Option<u32>,
    /// A gather that throws sparks: the first at its node in `REARM`
    /// seconds. Decided from earlier events only, as the frame arrives.
    pub burst: bool,
    /// A successful completion accompanied by an observed cargo change.
    pub result: bool,
}

/// The shortest time between two spark bursts at one node, in seconds, so
/// a run of quick gathers reads as separate strikes, not a fizz.
const REARM: f32 = 1.5;

#[derive(Clone, Debug, Default, PartialEq)]
struct Watch {
    last_tick: Vec<Option<u64>>,
    action: Vec<String>,
    target: Vec<Option<String>>,
    lane: Vec<&'static str>,
    started: Vec<Option<BeatKind>>,
    carrying: Vec<Vec<String>>,
}

/// Every beat, per scientist, in start order.
#[derive(Clone, Debug, Default)]
pub struct BeatTable {
    beats: Vec<Vec<Beat>>,
    /// Every resolved event, with the scientist who resolved it, before the
    /// beat queue spaces them out: gather sparks and the stack's Process
    /// puff fire on each one.
    events: Vec<(usize, Beat)>,
    watch: ChangeList<Watch>,
}

fn node_id(target: Option<&str>) -> Option<u64> {
    target?.strip_prefix("node ")?.parse().ok()
}

fn nearest_node(map: &MapData, a: &AgentFrame) -> Option<u64> {
    let at = Vec2::new(a.x?, a.y?);
    map.resources
        .iter()
        .filter(|n| Some(n.zone_id) == a.zone)
        .min_by(|p, q| {
            let d =
                |n: &crate::replay::ResourceNode| n.position().map_or(f32::MAX, |p| p.distance(at));
            d(p).total_cmp(&d(q)).then(p.id.cmp(&q.id))
        })
        .map(|n| n.id)
}

fn cargo_lane(carrying: &[String]) -> &'static str {
    let item = carrying.first().map(String::as_str).unwrap_or("");
    match item.split_whitespace().next().unwrap_or("") {
        "heat_cell" | "geothermal_ore" => "thermal",
        "fuel_rod" | "cryo_crystal" => "power",
        "filter_compound" | "xenoflora_sample" => "biofilter",
        _ => "",
    }
}

impl BeatTable {
    /// Every event of `kind` that resolved within `window` ticks before
    /// `tick`, newest first, with its scientist. Frames after `tick` never
    /// count: an event is only known once its frame has arrived.
    pub fn recent(
        &self,
        kind: BeatKind,
        tick: f32,
        window: f32,
    ) -> impl Iterator<Item = (usize, &Beat)> {
        self.events
            .iter()
            .rev()
            .filter(move |(_, b)| b.frame_tick as f32 <= tick)
            .take_while(move |(_, b)| b.frame_tick as f32 >= tick - window - 64.0)
            .filter(move |(_, b)| {
                b.kind == kind
                    && b.event_tick as f32 <= tick
                    && tick - (b.event_tick as f32) < window
            })
            .map(|(k, b)| (*k, b))
    }

    /// The beat playing for `agent` at `tick`, with its progress in [0, 1).
    pub fn active(&self, agent: usize, tick: f32) -> Option<(&Beat, f32)> {
        let beats = self.beats.get(agent)?;
        let i = beats.partition_point(|b| b.start <= tick);
        let beat = beats.get(i.checked_sub(1)?)?;
        let u = (tick - beat.start) / beat.length;
        (u < 1.0).then_some((beat, u))
    }

    /// How much `agent` is at its work at `tick`, 0 to 1: each beat playing
    /// ramps in over `ramp` ticks from its start and out over the last
    /// `ramp` ticks before its end, and the strongest counts, so a run of
    /// queued beats holds at 1 and only the run's ends ease. A function of
    /// the beats started at or before `tick`.
    pub fn work_weight(&self, agent: usize, tick: f32, ramp: f32) -> f32 {
        self.weighted(agent, tick, ramp, ramp)
            .map(|(_, w)| w)
            .fold(0.0, f32::max)
    }

    /// The last few beats started at or before `tick`, each with its own
    /// weight: in over `ramp_in` ticks from its start, out over `ramp_out`
    /// ticks after its end (`work_weight` eases out before the end, with
    /// one ramp both ways), newest first.
    pub fn weighted(
        &self,
        agent: usize,
        tick: f32,
        ramp_in: f32,
        ramp_out: f32,
    ) -> impl Iterator<Item = (&Beat, f32)> {
        let beats = self.beats.get(agent).map_or(&[][..], |b| b.as_slice());
        let i = beats.partition_point(|b| b.start <= tick);
        let (ramp_in, ramp_out) = (ramp_in.max(1e-3), ramp_out.max(1e-3));
        // The same ramp both ways keeps `work_weight`'s ease inside the beat.
        let inside = (ramp_in - ramp_out).abs() < 1e-6;
        beats[..i].iter().rev().take(4).map(move |b| {
            let end = b.start + b.length;
            let out = if inside {
                (end - tick) / ramp_out
            } else {
                1.0 - (tick - end) / ramp_out
            };
            let w = ((tick - b.start) / ramp_in).min(out).clamp(0.0, 1.0);
            (b, w)
        })
    }

    #[cfg(test)]
    fn all(&self, agent: usize) -> &[Beat] {
        &self.beats[agent]
    }
}

impl DerivedTable for BeatTable {
    fn push(&mut self, episode: &EpisodeInfo, map: &MapData, frame: &Frame) {
        let rate = super::tick_rate(episode);
        let prev = self.watch.last().cloned().unwrap_or_default();
        let mut now = Watch::default();
        if self.beats.len() < frame.agents.len() {
            self.beats.resize_with(frame.agents.len(), Vec::new);
        }
        for (k, a) in frame.agents.iter().enumerate() {
            let before = prev.last_tick.get(k).copied().flatten();
            let resolved = a.last_tick.filter(|&t| Some(t) != before);
            let started = prev.started.get(k).copied().flatten();
            let last_kind = a.last.as_deref().and_then(BeatKind::from_action);
            if let (Some(at), Some(last)) = (resolved, a.last.as_deref())
                && let Some(kind) = BeatKind::from_action(last)
                && (kind == BeatKind::Repel
                    || matches!(a.last_result.as_deref(), Some("success" | "started")))
            {
                // The target of the resolved action is the one the previous
                // frame showed while it ran, else the current one.
                let prev_action = prev.action.get(k).map(String::as_str).unwrap_or("");
                let target = if BeatKind::from_action(prev_action) == Some(kind) {
                    prev.target.get(k).cloned().flatten()
                } else {
                    a.target.clone()
                };
                // A frame can show the gather's result with no target left
                // on the action; the node is then the nearest in its zone.
                let node = (kind == BeatKind::Gather)
                    .then(|| node_id(target.as_deref()).or_else(|| nearest_node(map, a)))
                    .flatten();
                let lane = match (kind, node) {
                    (BeatKind::Gather, Some(id)) => map
                        .resources
                        .iter()
                        .find(|n| n.id == id)
                        .map(|n| palette::resource_lane(&n.resource_type))
                        .unwrap_or(""),
                    _ => {
                        let carried = prev.lane.get(k).copied().unwrap_or("");
                        if carried.is_empty() {
                            cargo_lane(&a.carrying)
                        } else {
                            carried
                        }
                    }
                };
                let result = a.last_result.as_deref() == Some("success")
                    && prev
                        .carrying
                        .get(k)
                        .is_some_and(|items| items != &a.carrying);
                let burst = kind == BeatKind::Gather
                    && node.is_some()
                    && !self.events.iter().rev().any(|(_, b)| {
                        b.burst
                            && b.node == node
                            && (at as f32 - b.event_tick as f32) < REARM * rate
                    });
                self.events.push((
                    k,
                    Beat {
                        frame_tick: frame.tick,
                        event_tick: at,
                        start: at as f32,
                        length: kind.seconds() * rate,
                        kind,
                        node,
                        lane,
                        zone: a.zone,
                        burst,
                        result,
                    },
                ));
                let beats = &mut self.beats[k];
                let earliest = beats.last().map_or(f32::MIN, |b: &Beat| {
                    b.start + (MIN_GAP * rate).max(b.length * 0.6)
                });
                let start = (at as f32).max(earliest);
                // A long gather or process has already posed at its observed
                // start. Its completion still emits result effects, but must
                // not queue another long pose that hides the next handoff.
                let completion = a.last_result.as_deref() == Some("success")
                    && started == Some(kind)
                    && matches!(kind, BeatKind::Gather | BeatKind::Process);
                if !completion && start - at as f32 <= MAX_LAG * rate {
                    let length = if kind == BeatKind::Process
                        && a.last_result.as_deref() == Some("success")
                    {
                        PROCESS_RESULT_SECONDS * rate
                    } else {
                        kind.seconds() * rate
                    };
                    beats.push(Beat {
                        frame_tick: frame.tick,
                        event_tick: at,
                        start,
                        length,
                        kind,
                        node,
                        lane,
                        zone: a.zone,
                        burst,
                        result,
                    });
                }
            }
            now.last_tick.push(a.last_tick.or(before));
            now.action.push(a.action.clone());
            now.target.push(a.target.clone());
            now.lane.push(cargo_lane(&a.carrying));
            now.carrying.push(a.carrying.clone());
            now.started.push(
                if resolved.is_some() && a.last_result.as_deref() == Some("started") {
                    last_kind.filter(|k| matches!(k, BeatKind::Gather | BeatKind::Process))
                } else if resolved.is_some()
                    && last_kind == started
                    && a.last_result.as_deref() == Some("success")
                {
                    None
                } else {
                    started.filter(|&k| BeatKind::from_action(&a.action) == Some(k))
                },
            );
        }
        self.watch.set(frame.tick, now);
    }

    fn truncate_from(&mut self, tick: u64) {
        let keep = self.events.partition_point(|(_, b)| b.frame_tick < tick);
        self.events.truncate(keep);
        for beats in &mut self.beats {
            let keep = beats.partition_point(|b| b.frame_tick < tick);
            beats.truncate(keep);
        }
        self.watch.truncate_from(tick);
    }

    fn clear(&mut self) {
        *self = BeatTable::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register_table(mut replay: ResMut<ReplayRes>) {
    replay.register::<BeatTable>();
}

fn ease_out(x: f32) -> f32 {
    1.0 - (1.0 - x.clamp(0.0, 1.0)).powi(3)
}

fn ease_in(x: f32) -> f32 {
    x.clamp(0.0, 1.0).powi(2)
}

/// The suit's pose offset at beat progress `u`: forward lean (radians),
/// vertical squash (scale factor) and a small hop (world units).
pub fn pose(kind: BeatKind, u: f32) -> (f32, f32, f32) {
    // The whole suit leans only a little: with the torso bend on top, a
    // gather stays within about 20 degrees of spine pitch, feet planted.
    let lean_back = match kind {
        BeatKind::Repel => -0.2,
        BeatKind::Gather => -0.06,
        _ => -0.1,
    };
    let lunge = match kind {
        BeatKind::Gather => 0.06,
        BeatKind::Repel => 0.2,
        BeatKind::Deposit => 0.18,
        BeatKind::Process => 0.12,
    };
    if u < IMPACT {
        // Anticipation: gather back and down.
        let a = ease_out(u / IMPACT);
        (lean_back * a, 1.0 - 0.07 * a, 0.0)
    } else if u < IMPACT + 0.06 {
        // The snap: fast into the lunge, stretching up.
        let a = ease_in((u - IMPACT) / 0.06);
        (lean_back + (lunge - lean_back) * a, 0.93 + 0.13 * a, 0.0)
    } else if u < HOLD_END {
        (
            lunge,
            1.06 - 0.06 * ((u - IMPACT - 0.06) / (HOLD_END - IMPACT - 0.06)),
            0.0,
        )
    } else {
        // Settle back to the recorded pose.
        let a = ease_out((u - HOLD_END) / (1.0 - HOLD_END));
        (lunge * (1.0 - a), 1.0, 0.0)
    }
}

pub(crate) fn lane_rgb(lane: &str) -> LinearRgba {
    match lane {
        "thermal" => LinearRgba::rgb(1.0, 0.42, 0.10),
        "power" => LinearRgba::rgb(0.30, 0.78, 1.0),
        "biofilter" => LinearRgba::rgb(0.35, 1.0, 0.50),
        _ => LinearRgba::rgb(0.85, 0.90, 1.0),
    }
}

/// The original deposit door point, or the panel a process operates.
fn station_anchor(anchors: &StationAnchors, kind: BeatKind) -> Option<Vec3> {
    match kind {
        BeatKind::Process => anchors.work_panel(),
        _ => anchors.door,
    }
}

/// A replacement resource's target, with the same visible transform in
/// either camera and in the per-event world spark effect.
fn replacement_work_site(
    replay: &ReplayRes,
    node: &crate::replay::ResourceNode,
    seam: Vec2,
    tick: f32,
    known: &[Region],
) -> Option<Vec3> {
    if replay
        .try_frame(tick)
        .is_some_and(|frame| !crate::art::presentation::resource_stocked(frame, node.id))
    {
        return None;
    }
    let ground = |p| visible_ground_height(p, known, replay);
    let origin = replay.node_position(node).unwrap_or(seam);
    let from = Vec3::new(origin.x, ground(origin) + crate::ego::EYE_HEIGHT, origin.y);
    crate::art::presentation::resource_contact(replay, node, tick, from, ground)
        .or_else(|| Some(Vec3::new(seam.x, ground(seam) + 1.2, seam.y)))
}

/// One observed work surface for poses, first-person equipment and effects.
/// A replacement asset's authored contacts take precedence over bundled sites.
/// The same visible ground and exported asset transform place every point.
#[allow(clippy::too_many_arguments)]
pub fn observed_work_site(
    replay: &ReplayRes,
    fog: &FogView,
    anchors: &StationAnchors,
    beat: &Beat,
    tick: f32,
    eye: Vec3,
    ego: bool,
) -> Option<Vec3> {
    if beat.frame_tick as f32 > tick {
        return None;
    }
    match beat.kind {
        BeatKind::Gather => {
            let (node, p) = node_contact(beat.node?, replay, fog)?;
            if crate::art::presentation::replaces_resource(&node.resource_type) {
                let known = crate::art::presentation::known_resource_regions(replay, fog);
                return replacement_work_site(replay, node, p, tick, &known);
            }
            // Bundled scenes keep their existing view-specific fallback until
            // the gathering approach can pass all original framing limits.
            if ego {
                Some(crate::ego::gather_face(replay, Some(fog), beat, p, eye))
            } else {
                let known: Vec<Region> = regions::regions(replay)
                    .into_iter()
                    .filter(|r| regions::region_known(fog, r.zone))
                    .collect();
                Some(Vec3::new(
                    p.x,
                    visible_ground_height(p, &known, replay) + 1.2,
                    p.y,
                ))
            }
        }
        BeatKind::Deposit | BeatKind::Process => {
            let outpost = replay.map.zones.iter().find(|z| z.is_outpost)?;
            if beat.zone != Some(outpost.id) || !regions::region_known(fog, outpost.id) {
                return None;
            }
            anchors.work_panel()
        }
        BeatKind::Repel => None,
    }
}

/// Where a beat's impact lands, in world space, if this view may show it.
fn impact_point(
    beat: &Beat,
    at: Vec3,
    replay: &ReplayRes,
    fog: &FogView,
    known: &[Region],
    frame: &Frame,
    anchors: &StationAnchors,
) -> Option<Vec3> {
    match beat.kind {
        BeatKind::Gather => {
            let (node, p) = node_contact(beat.node?, replay, fog)?;
            if crate::art::presentation::replaces_resource(&node.resource_type) {
                observed_work_site(
                    replay,
                    fog,
                    anchors,
                    beat,
                    frame.tick as f32,
                    at + Vec3::Y * crate::ego::EYE_HEIGHT,
                    false,
                )
            } else {
                Some(Vec3::new(
                    p.x,
                    visible_ground_height(p, known, replay) + 1.2,
                    p.y,
                ))
            }
        }
        BeatKind::Deposit | BeatKind::Process => {
            let outpost = replay.map.zones.iter().find(|zone| zone.is_outpost);
            if outpost.is_some_and(|o| beat.zone == Some(o.id)) {
                station_anchor(anchors, beat.kind)
            } else {
                Some(at + Vec3::new(3.0, 2.5, 3.0))
            }
        }
        BeatKind::Repel => {
            let p = Vec2::new(at.x, at.z);
            let target = frame
                .fauna
                .iter()
                .filter(|f| !fog.fauna_hidden(f.id) && f.zone == beat.zone)
                .min_by(|a, b| {
                    Vec2::new(a.x, a.y)
                        .distance_squared(p)
                        .total_cmp(&Vec2::new(b.x, b.y).distance_squared(p))
                })?;
            let q = Vec2::new(target.x, target.y);
            let (lift, body) = fauna_body(&target.kind);
            let center = Vec3::new(q.x, visible_ground_height(q, known, replay) + lift, q.y);
            // Land the hit on the body's near side, not inside the mesh.
            Some(center + (at + Vec3::Y * 5.0 - center).normalize_or_zero() * body)
        }
    }
}

/// A creature's body center over the ground and its radius, world units,
/// for landing a repel on its near side.
pub fn fauna_body(kind: &str) -> (f32, f32) {
    if kind == "leviathan" {
        (
            crate::art::iso_world::LEVIATHAN_HOVER,
            16.0 * crate::art::iso_world::LEVIATHAN_SIZE,
        )
    } else {
        (5.0, 4.0)
    }
}

/// The first-person view the beats play for, if the camera is in it: the
/// scientist whose eye it is, and the frame's shape for the view-model.
#[derive(bevy::ecs::system::SystemParam)]
pub(super) struct EgoView<'w, 's> {
    rig: Option<Res<'w, crate::camera::CameraRig>>,
    fog: crate::ego::EyeFog<'w>,
    focus: Option<Res<'w, crate::focus::Focus>>,
    window: Query<'w, 's, &'static Window, With<bevy::window::PrimaryWindow>>,
}

impl EgoView<'_, '_> {
    /// The scientist whose eye the camera is, in first person.
    fn scientist(&self, replay: &crate::replay::Replay) -> Option<usize> {
        self.rig.as_ref().filter(|r| r.mode.is_ego()).map(|_| {
            let focus = self
                .focus
                .as_deref()
                .copied()
                .unwrap_or(crate::focus::Focus::Team);
            crate::ego::ego_scientist(replay, focus)
        })
    }

    fn aspect(&self) -> f32 {
        self.window
            .single()
            .map_or(16.0 / 9.0, |w| w.width().max(1.0) / w.height().max(1.0))
    }

    fn vfov(&self) -> f32 {
        crate::ego::vertical_fov(self.aspect())
    }
}

/// Beat effects in first person, relative to their authored size: the eye
/// is a few units from the work, not a camera pulled back over it.
const EGO_FX_SCALE: f32 = 0.6;
/// The own gather's sparks in first person: a burst of the isometric
/// shape at about half its reach (in units of this "scientist height"),
/// so it plays round the node in view rather than across the frame.
const EGO_GATHER_SU: f32 = 10.0;
/// A deposit away from the station lands this far ahead of the eye.
const EGO_AHEAD: f32 = 10.0;

/// Where a beat's impact lands in first person: as `impact_point`, with
/// a creature hit on its side toward the eye, and a deposit or process
/// away from the station on the ground ahead of the eye instead of beside
/// the hidden body.
#[allow(clippy::too_many_arguments)]
fn ego_impact_point(
    beat: &Beat,
    eye: Transform,
    replay: &ReplayRes,
    fog: &FogView,
    known: &[Region],
    frame: &Frame,
    anchors: &StationAnchors,
) -> Option<Vec3> {
    match beat.kind {
        BeatKind::Deposit | BeatKind::Process => {
            let outpost = replay.map.zones.iter().find(|zone| zone.is_outpost);
            if outpost.is_some_and(|o| beat.zone == Some(o.id)) {
                if beat.kind == BeatKind::Deposit {
                    return station_anchor(anchors, beat.kind);
                }
                return observed_work_site(
                    replay,
                    fog,
                    anchors,
                    beat,
                    frame.tick as f32,
                    eye.translation,
                    true,
                );
            }
            let ahead = Vec2::new(eye.forward().x, eye.forward().z).normalize_or_zero();
            let p = Vec2::new(eye.translation.x, eye.translation.z) + ahead * EGO_AHEAD;
            Some(Vec3::new(
                p.x,
                visible_ground_height(p, known, replay) + 2.5,
                p.y,
            ))
        }
        BeatKind::Repel => impact_point(
            beat,
            eye.translation - Vec3::Y * 5.0,
            replay,
            fog,
            known,
            frame,
            anchors,
        ),
        // The near face of the node's site the glove works in first person.
        BeatKind::Gather => crate::ego::work_site(
            replay,
            Some(fog),
            Some(anchors),
            beat,
            frame.tick as f32,
            eye.translation,
        ),
    }
}

/// Amber work sparks (#FFB35C) and the ice ring color (#8FE3FF), in linear
/// light. Particle glows stay in the 1.5-5 range where the look's bloom
/// threshold picks them up.
pub(super) const AMBER: LinearRgba = LinearRgba::rgb(1.0, 0.451, 0.107);
pub(crate) const ICE: LinearRgba = LinearRgba::rgb(0.275, 0.768, 1.0);
/// The ochre path dust token (#8F8169), lifted by 1.3 like the steam so it
/// lands on its token after tonemapping.
pub(super) const OCHRE_DUST: LinearRgba = LinearRgba::rgb(0.358, 0.286, 0.183);
/// Snow dust, for footsteps and strikes on ice.
pub(super) const SNOW_DUST: LinearRgba = LinearRgba::new(0.86, 0.88, 0.92, 0.55);

/// One strong beat per event (art bible section 8): the pose carries the
/// anticipation, and the impact is a single effect family.
fn emit(buffer: &mut FxBuffer, beat: &Beat, agent: usize, u: f32, hand: Vec3, target: Vec3) {
    let length = beat.kind.seconds();
    let seed = beat.event_tick as u32 ^ (agent as u32).wrapping_mul(0x51ed_270b);
    // Seconds since the impact; negative before it.
    let since = (u - IMPACT) * length;
    match beat.kind {
        BeatKind::Gather => {
            // The pose carries the gather; its sparks and dust fire on
            // every gather event (`gather_bursts`), not only on the ones
            // the beat queue keeps.
        }
        BeatKind::Deposit => {
            if since < 0.0 {
                // The cargo arcs from the pack to the door, then one ring.
                let a = ease_in(u / IMPACT);
                let from = hand + Vec3::Y * 2.0;
                let mid = (from + target) * 0.5 + Vec3::Y * (6.0 + from.distance(target) * 0.25);
                let p = from.lerp(mid, a).lerp(mid.lerp(target, a), a);
                let color = lane_rgb(beat.lane);
                buffer.particles.push(
                    Particle::new(p, 2.4, color.with_alpha(1.0) * 1.2, atlas::chip(seed))
                        .spin(a * 5.0),
                );
            } else {
                ring(buffer, since, target, ICE, 3.0, 16.0);
            }
        }
        BeatKind::Process => {
            // The windows brighten (`station::boost_windows`); the stack's
            // puff fires on every Process event (`station::process_puffs`).
        }
        BeatKind::Repel => {
            if since >= 0.0 {
                // A pulse travels from the scientist to the animal and
                // breaks into sparks on its near side.
                let travel = (since / 0.18).clamp(0.0, 1.0);
                let dir = target - hand;
                for i in 0..5 {
                    let back = (travel - i as f32 * 0.06).clamp(0.0, 1.0);
                    let p = hand.lerp(target, back);
                    let fade = (1.0 - since / 0.5).clamp(0.0, 1.0) * (1.0 - i as f32 * 0.15);
                    buffer.particles.push(
                        Particle::new(p, 2.2, (ICE * 3.5).with_alpha(fade), atlas::STREAK)
                            .glow(1.0)
                            .stretched(dir, 7.0),
                    );
                }
                sparks(buffer, seed, since - 0.18, target, ICE * 3.0, 10, 1.2);
            }
        }
    }
}

fn ring(buffer: &mut FxBuffer, since: f32, at: Vec3, color: LinearRgba, from: f32, to: f32) {
    const LIFE: f32 = 0.45;
    if !(0.0..LIFE).contains(&since) {
        return;
    }
    let age = since / LIFE;
    let radius = from + (to - from) * ease_out(age);
    buffer.decals.push(Decal {
        glow: 1.0,
        lift: 0.5,
        ..Decal::new(
            Vec2::new(at.x, at.z),
            radius,
            (color * 3.0).with_alpha(1.0 - age),
            atlas::SHOCK_RING,
        )
    });
}

/// Hot sparks that streak outward and fade.
fn sparks(
    buffer: &mut FxBuffer,
    seed: u32,
    since: f32,
    at: Vec3,
    color: LinearRgba,
    count: u32,
    scale: f32,
) {
    const LIFE: f32 = 0.3;
    if !(0.0..LIFE).contains(&since) {
        return;
    }
    let age = since / LIFE;
    for i in 0..count {
        let life = LIFE * (0.6 + 0.4 * hash3(seed, i, 11));
        if since >= life {
            continue;
        }
        let angle = hash3(seed, i, 12) * std::f32::consts::TAU;
        let speed = (18.0 + 22.0 * hash3(seed, i, 13)) * scale;
        let v = Vec3::new(
            angle.cos() * speed,
            (10.0 + 16.0 * hash3(seed, i, 14)) * scale,
            angle.sin() * speed,
        );
        let p = at + v * since + Vec3::Y * (-20.0 * since * since);
        let vel = v + Vec3::Y * (-40.0 * since);
        buffer.particles.push(
            Particle::new(p, 1.6 * scale, color.with_alpha(1.0 - age), atlas::STREAK)
                .glow(1.0)
                .stretched(vel, 3.6 * scale * (1.0 - age * 0.5)),
        );
    }
}

/// Soft puffs of steam or smoke rising from `at`.
/// A low ring of dust kicked out along the ground.
pub fn dust_ring(
    buffer: &mut FxBuffer,
    seed: u32,
    since: f32,
    at: Vec3,
    count: u32,
    scale: f32,
    color: LinearRgba,
) {
    const LIFE: f32 = 0.7;
    if !(0.0..LIFE).contains(&since) {
        return;
    }
    let age = since / LIFE;
    for i in 0..count {
        let angle = (i as f32 + hash3(seed, i, 41)) / count as f32 * std::f32::consts::TAU;
        let p = at
            + Vec3::new(angle.cos(), 0.0, angle.sin()) * (2.0 + 6.0 * ease_out(age)) * scale
            + Vec3::Y * (1.0 + 1.5 * age);
        buffer.particles.push(
            Particle::new(
                p,
                (3.5 + 4.0 * age) * scale,
                color.with_alpha(color.alpha * (1.0 - age)),
                atlas::dust(age),
            )
            .spin(angle),
        );
    }
}

/// The lean a beat applied to a suit's root last frame, and the rotation it
/// left there, so the next frame can take the lean back off.
#[derive(Component, Clone, Copy)]
pub(super) struct BeatPose {
    lean: Quat,
    rotation: Quat,
}

impl Default for BeatPose {
    fn default() -> Self {
        BeatPose {
            lean: Quat::IDENTITY,
            rotation: Quat::from_xyzw(f32::NAN, 0.0, 0.0, 0.0),
        }
    }
}

/// Play every scientist's current beat: pose the suit, aim its reach and
/// emit the beat's effects. Runs after `update_world` has placed and turned
/// the suits (the turn toward the work is the body heading's, so it eases).
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn play_beats(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
    mut commands: Commands,
    mut poses: ResMut<super::bones::BeatPoses>,
    mut reaches: ResMut<super::bones::Reaches>,
    mut targets: Option<ResMut<super::bones::BeatTargets>>,
    anchors: Res<StationAnchors>,
    mut windows: ResMut<WindowBoost>,
    mut roots: Query<(Entity, &IsoAgent, &mut Transform, Option<&mut BeatPose>)>,
    ego: EgoView,
) {
    poses.0.clear();
    poses.0.resize(replay.episode.agent_count, None);
    reaches.0.clear();
    reaches.0.resize(replay.episode.agent_count, None);
    if let Some(targets) = targets.as_deref_mut() {
        targets.0.clear();
        targets.0.resize(replay.episode.agent_count, None);
    }
    windows.0 = 1.0;
    if clock.fast {
        return;
    }
    let Some(table) = replay.table::<BeatTable>() else {
        return;
    };
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let known: Vec<Region> = regions::regions(&replay)
        .into_iter()
        .filter(|r| regions::region_known(&fog, r.zone))
        .collect();
    // A long process does not queue a second pose when it completes. Its
    // observed output still answers at the station, independently of the pose.
    let outpost = replay.map.zones.iter().find(|z| z.is_outpost).map(|z| z.id);
    if anchors.stack_top.is_some() && outpost.is_some_and(|zone| regions::region_known(&fog, zone))
    {
        for (k, event) in table.recent(BeatKind::Process, pb.tick, 1.25 * clock.rate) {
            if event.result
                && event.zone == outpost
                && agent_visible(k, seat, &fog, replay.agent_position(k, pb.tick))
            {
                windows.0 = windows.0.max(super::station::process_boost(
                    (pb.tick - event.event_tick as f32) / clock.rate,
                ));
            }
        }
    }
    let eye_of = ego.scientist(&replay);
    for (root, agent, mut t, pose_state) in &mut roots {
        let k = agent.index();
        // Undo last frame's lean unless `update_world` has since set the
        // heading itself, so the lean never accumulates.
        let mut written = pose_state.as_deref().copied().unwrap_or_default();
        if t.rotation == written.rotation {
            t.rotation *= written.lean.inverse();
        }
        written = BeatPose::default();
        let played = (|| {
            let (beat, u) = table.active(k, pb.tick)?;
            let p = replay.agent_position(k, pb.tick)?;
            let render = crate::agents::visual_position(&replay, &fog, k, pb.tick, p);
            if !agent_visible(k, seat, &fog, Some(render)) {
                return None;
            }
            let foot = Vec3::new(
                render.x,
                visible_ground_height(render, &known, &replay),
                render.y,
            );
            // The squash below touches only y; x is the actor scale this frame.
            let scale = t.scale.x;
            let hand = foot + Vec3::Y * 0.9 * scale;
            // In first person the body is hidden: the effects start at the
            // view-model's tool tip and land at the work site in view.
            let eye = (eye_of == Some(k))
                .then(|| {
                    crate::ego::eye_pose(
                        &replay,
                        Some(&fog),
                        ego.fog.history(Some(&fog)),
                        Some(&anchors),
                        k,
                        pb.tick,
                        clock.t,
                    )
                })
                .flatten();
            let target = match eye {
                Some(eye) => ego_impact_point(beat, eye, &replay, &fog, &known, frame, &anchors),
                None => impact_point(beat, foot, &replay, &fog, &known, frame, &anchors),
            }?;
            let hand = eye.map_or(hand, |eye| {
                let local = crate::ego::view_model_reach(
                    beat.kind,
                    u,
                    crate::ego::view_model_raise(&replay, k, pb.tick, u),
                    crate::ego::work_settled(&replay, k, pb.tick),
                    ego.vfov(),
                    ego.aspect(),
                    eye,
                    Some(target),
                );
                eye.transform_point(local.transform_point(crate::ego::contact_point(beat.kind)))
            });
            // The operating lamp answers visible work at a known station.
            // It does not claim output; completion effects require cargo change.
            if beat.kind == BeatKind::Process
                && anchors.stack_top.is_some()
                && beat.zone == outpost
                && outpost.is_some_and(|zone| regions::region_known(&fog, zone))
            {
                let since = u * beat.kind.seconds();
                windows.0 = windows.0.max(super::station::process_boost(since));
            }
            let first = buffer.particles.len();
            emit(&mut buffer, beat, k, u, hand, target);
            // Effects grow with the actors as the camera pulls back; in
            // first person they are sized for the eye.
            let grow = if eye.is_some() {
                EGO_FX_SCALE
            } else {
                BEAT_FX_SCALE * scale / crate::art::iso_world::SCIENTIST_ROOT_SCALE
            };
            for p in &mut buffer.particles[first..] {
                p.size *= grow;
            }
            if eye.is_some() && beat.kind == BeatKind::Gather {
                // The own gather's sparks, timed to the beat's impact
                // (`gather_bursts` leaves the eye's own scientist out),
                // at the eye's scale.
                let since = (u - IMPACT) * beat.kind.seconds();
                let seed = beat.event_tick as u32 ^ (k as u32).wrapping_mul(0x51ed_270b);
                gather_burst_at(&mut buffer, seed, since, target, 1.0, EGO_GATHER_SU);
            }
            // A scientist already walking on keeps its stride: the pose
            // only plays while it stands at the work.
            let walking = frame
                .agents
                .get(k)
                .is_some_and(|a| verb(&a.action) == "move");
            (!walking).then_some((beat.kind, beat.event_tick, u, target, eye.is_some()))
        })();
        if let Some((kind, event_tick, u, target, eye)) = played {
            if let Some(slot) = targets.as_deref_mut().and_then(|t| t.0.get_mut(k)) {
                *slot = Some((kind, event_tick, target));
            }
            if let Some(slot) = poses.0.get_mut(k) {
                *slot = Some((kind, u));
            }
            // The hands go to the work, peaking at the impact. The eye's
            // own suit is not drawn, so it does not reach.
            if !eye
                && crate::art::motion_plan::reaches(kind)
                && let Some(slot) = reaches.0.get_mut(k)
            {
                *slot = Some(super::bones::Reach {
                    kind,
                    target,
                    weight: crate::art::motion_plan::reach_weight(u),
                    cargo: crate::art::motion_plan::cargo_to_hand(kind, u),
                });
            }
            // The squash is not applied: a non-uniform scale on the suit
            // root shears the skinned rig under it.
            let (lean, _squash, hop) = pose(kind, u);
            t.translation.y += hop;
            written.lean = Quat::from_rotation_x(lean);
            t.rotation *= written.lean;
        }
        written.rotation = t.rotation;
        match pose_state {
            Some(mut state) => *state = written,
            None => {
                commands.entity(root).insert(written);
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn frame(tick: u64, last_tick: Option<u64>, last: &str) -> Frame {
        Frame {
            tick,
            agents: vec![AgentFrame {
                x: Some(0.0),
                y: Some(0.0),
                action: "gather".into(),
                target: Some("node 3".into()),
                last: Some(last.into()),
                last_result: Some("success".into()),
                last_tick,
                ..default()
            }],
            ..default()
        }
    }

    #[test]
    fn a_work_surface_is_not_known_before_its_observed_event_frame() {
        let map = MapData {
            resources: vec![
                serde_json::from_str(
                    r#"{"id":3,"zone_id":0,"resource_type":"custom_sample","x":30,"y":10}"#,
                )
                .unwrap(),
            ],
            ..default()
        };
        let mut table = BeatTable::default();
        table.push(
            &EpisodeInfo::default(),
            &map,
            &frame(104, Some(100), "gather"),
        );
        let replay = ReplayRes(crate::replay::Replay { map, ..default() });
        let event = &table.events[0].1;
        let site = |tick| {
            observed_work_site(
                &replay,
                &FogView::default(),
                &StationAnchors::default(),
                event,
                tick,
                Vec3::ZERO,
                true,
            )
        };
        assert_eq!(site(103.0), None);
        assert!(site(104.0).is_some());
    }

    #[test]
    fn process_result_effects_require_an_observed_cargo_change() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut table = BeatTable::default();
        let mut before = frame(10, None, "");
        before.agents[0].carrying = vec!["cryo_crystal x1".into()];
        table.push(&info, &map, &before);
        let mut receipt = before.clone();
        receipt.tick = 11;
        receipt.agents[0].last_tick = Some(11);
        receipt.agents[0].last = Some("process".into());
        table.push(&info, &map, &receipt);
        assert!(!table.events.last().unwrap().1.result);
        let mut completed = receipt.clone();
        completed.tick = 12;
        completed.agents[0].last_tick = Some(12);
        completed.agents[0].carrying = vec!["fuel_rod x1".into()];
        table.push(&info, &map, &completed);
        assert!(table.events.last().unwrap().1.result);
    }

    #[test]
    fn a_missed_process_start_still_leaves_room_for_the_deposit() {
        let mut table = BeatTable::default();
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut process = frame(205, Some(205), "process");
        process.agents[0].action = "idle".into();
        let mut deposit = frame(206, Some(206), "deposit");
        deposit.agents[0].action = "idle".into();
        table.push(&info, &map, &process);
        table.push(&info, &map, &deposit);
        let beats = table.all(0);
        assert_eq!(
            beats.len(),
            2,
            "both completion and handoff must be visible"
        );
        assert_eq!(beats[1].kind, BeatKind::Deposit);
        assert!(beats[1].start - 206.0 <= MAX_LAG * crate::fx::DEFAULT_TICK_RATE);
        assert_eq!(table.active(0, 205.0).unwrap().0.kind, BeatKind::Process);
        assert_eq!(
            table.active(0, beats[1].start).unwrap().0.kind,
            BeatKind::Deposit
        );
    }

    #[test]
    fn process_completion_does_not_hide_the_following_deposit() {
        let mut table = BeatTable::default();
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut started = frame(115, Some(115), "process");
        started.agents[0].action = "process".into();
        started.agents[0].last_result = Some("started".into());
        table.push(&info, &map, &started);
        let mut pending = started.clone();
        pending.tick = 116;
        pending.agents[0].last_tick = Some(116);
        pending.agents[0].last_result = Some("pending".into());
        table.push(&info, &map, &pending);
        let mut complete = frame(205, Some(205), "process");
        complete.agents[0].action = "idle".into();
        table.push(&info, &map, &complete);
        let mut deposit = frame(206, Some(206), "deposit");
        deposit.agents[0].action = "idle".into();
        table.push(&info, &map, &deposit);
        assert_eq!(table.all(0).len(), 2);
        assert_eq!(table.active(0, 206.0).unwrap().0.kind, BeatKind::Deposit);
        assert_eq!(
            table
                .events
                .iter()
                .filter(|(_, b)| b.kind == BeatKind::Process)
                .count(),
            2,
            "both actual process events still reach result effects"
        );
        table.truncate_from(205);
        table.push(&info, &map, &complete);
        table.push(&info, &map, &deposit);
        assert_eq!(table.all(0).len(), 2, "rewind restores the start history");
        assert_eq!(table.active(0, 206.0).unwrap().0.kind, BeatKind::Deposit);
    }

    #[test]
    fn quick_gathers_queue_into_separate_beats() {
        let mut table = BeatTable::default();
        let info = EpisodeInfo::default();
        let map = MapData::default();
        for i in 0..6u64 {
            table.push(
                &info,
                &map,
                &frame(100 + i * 16, Some(100 + i * 16), "gather"),
            );
        }
        let beats = table.all(0);
        assert!(beats.len() >= 2, "at least two beats survive the queue");
        for pair in beats.windows(2) {
            assert!(pair[1].start - pair[0].start >= MIN_GAP * crate::fx::DEFAULT_TICK_RATE - 1e-3);
        }
        // No beat lags its event beyond the cap.
        assert!(
            beats
                .iter()
                .all(|b| b.start - b.event_tick as f32 <= MAX_LAG * crate::fx::DEFAULT_TICK_RATE)
        );
        assert_eq!(beats[0].node, Some(3));
    }

    #[test]
    fn a_node_rearms_its_sparks_only_after_a_pause() {
        let mut table = BeatTable::default();
        let info = EpisodeInfo::default();
        let map = MapData::default();
        // Gathers every 16 ticks for 4 s at 60 ticks a second.
        for i in 0..15u64 {
            let t = 100 + i * 16;
            table.push(&info, &map, &frame(t, Some(t), "gather"));
        }
        let bursts: Vec<u64> = table
            .events
            .iter()
            .filter(|(_, b)| b.burst)
            .map(|(_, b)| b.event_tick)
            .collect();
        assert_eq!(bursts, vec![100, 196, 292]);
    }

    #[test]
    fn a_rewind_forgets_later_beats() {
        let mut table = BeatTable::default();
        let info = EpisodeInfo::default();
        let map = MapData::default();
        table.push(&info, &map, &frame(100, Some(100), "deposit"));
        table.push(&info, &map, &frame(400, Some(400), "deposit"));
        assert_eq!(table.all(0).len(), 2);
        table.truncate_from(400);
        assert_eq!(table.all(0).len(), 1);
        table.push(&info, &map, &frame(400, Some(400), "deposit"));
        assert_eq!(table.all(0).len(), 2);
    }

    #[test]
    fn an_unchanged_result_is_not_a_new_beat() {
        let mut table = BeatTable::default();
        let info = EpisodeInfo::default();
        let map = MapData::default();
        table.push(&info, &map, &frame(100, Some(90), "deposit"));
        table.push(&info, &map, &frame(110, Some(90), "deposit"));
        assert_eq!(table.all(0).len(), 1);
        assert!(table.active(0, 95.0).is_some());
        assert!(table.active(0, 89.0).is_none());
        assert!(
            table
                .active(
                    0,
                    90.0 + BeatKind::Deposit.seconds() * crate::fx::DEFAULT_TICK_RATE
                )
                .is_none()
        );
    }

    #[test]
    fn the_pose_starts_and_ends_at_rest() {
        for kind in [
            BeatKind::Gather,
            BeatKind::Deposit,
            BeatKind::Process,
            BeatKind::Repel,
        ] {
            let (lean, squash, hop) = pose(kind, 0.0);
            assert!(lean.abs() < 1e-4 && (squash - 1.0).abs() < 1e-4 && hop.abs() < 1e-4);
            let (lean, squash, hop) = pose(kind, 0.9999);
            assert!(lean.abs() < 1e-3 && (squash - 1.0).abs() < 1e-3 && hop.abs() < 1e-3);
        }
    }
}

/// A beat at a tick looks the same however many frames ran before it.
#[cfg(test)]
mod capture_determinism {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;
    use crate::art::iso_world::IsoAgent;
    use crate::replay::{AgentFrame, Replay, ResourceNode};

    fn world(tick: f32) -> (World, Entity) {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.map.resources.push(
            serde_json::from_str::<ResourceNode>(
                r#"{"id": 3, "zone_id": 0, "resource_type": "cryo_crystal", "x": 30.0, "y": 10.0}"#,
            )
            .unwrap(),
        );
        for t in [100u64, 104, 108, 140, 180] {
            replay.frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(0),
                    action: "gather".into(),
                    target: Some("node 3".into()),
                    last: Some("gather".into()),
                    last_result: Some("success".into()),
                    last_tick: Some(t.min(104)),
                    ..default()
                }],
                ..default()
            });
        }
        replay.register::<BeatTable>();
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(super::super::FxClock {
            t: tick / crate::fx::DEFAULT_TICK_RATE,
            rate: crate::fx::DEFAULT_TICK_RATE,
            fast: false,
            sun: Vec3::Y,
            pull_back: 1.0,
        });
        world.insert_resource(FxBuffer::default());
        world.insert_resource(super::super::bones::BeatPoses::default());
        world.insert_resource(super::super::bones::Reaches::default());
        world.insert_resource(super::super::bones::IdlePoses::default());
        world.insert_resource(StationAnchors::default());
        world.insert_resource(WindowBoost::default());
        let suit = world
            .spawn((
                IsoAgent::for_test(0),
                Transform::from_scale(Vec3::splat(crate::art::iso_world::SCIENTIST_ROOT_SCALE)),
            ))
            .id();
        (world, suit)
    }

    fn state(world: &mut World, suit: Entity) -> Vec<u32> {
        // `update_world` places the suit and `scale_actors` sizes it every
        // frame before the beat plays.
        {
            let mut t = world.get_mut::<Transform>(suit).unwrap();
            t.translation = Vec3::ZERO;
            t.scale = Vec3::splat(crate::art::iso_world::SCIENTIST_ROOT_SCALE);
        }
        world.resource_mut::<FxBuffer>().particles.clear();
        world.run_system_once(play_beats).unwrap();
        let t = *world.get::<Transform>(suit).unwrap();
        let mut out: Vec<u32> = t
            .translation
            .to_array()
            .into_iter()
            .chain(t.rotation.to_array())
            .chain(t.scale.to_array())
            .map(f32::to_bits)
            .collect();
        for p in &world.resource::<FxBuffer>().particles {
            for v in [p.pos.x, p.pos.y, p.pos.z, p.size.x, p.size.y, p.color.alpha] {
                out.push(v.to_bits());
            }
        }
        out
    }

    #[test]
    fn a_gather_burst_is_a_function_of_time_since_the_event() {
        let run = |since: f32| {
            let mut buffer = FxBuffer::default();
            gather_burst(&mut buffer, 7, since, Vec3::ZERO, 1.0);
            buffer
                .particles
                .iter()
                .flat_map(|p| [p.pos.x, p.pos.y, p.pos.z, p.color.alpha])
                .map(f32::to_bits)
                .collect::<Vec<_>>()
        };
        assert_eq!(run(0.2), run(0.2));
        assert!(run(0.2).len() >= 8 * 4, "sparks in the air at 200 ms");
        assert!(run(0.31).is_empty(), "nothing left after 300 ms");
        assert!(run(-0.01).is_empty());
    }

    #[test]
    fn a_beat_ignores_warm_up_frames() {
        // Mid-beat: the suit is posed.
        let tick = 104.0 + 0.4 * BeatKind::Gather.seconds() * crate::fx::DEFAULT_TICK_RATE;
        let (mut one, suit) = world(tick);
        let once = state(&mut one, suit);

        let (mut many, suit) = world(tick);
        for _ in 0..40 {
            state(&mut many, suit);
        }
        assert_eq!(state(&mut many, suit), once);
    }

    #[test]
    fn a_posed_beat_records_where_it_lands_for_the_motion_log() {
        let tick = 104.0 + 0.4 * BeatKind::Gather.seconds() * crate::fx::DEFAULT_TICK_RATE;
        let (mut posed, suit) = world(tick);
        posed.insert_resource(super::super::bones::BeatTargets::default());
        state(&mut posed, suit);
        let targets = &posed.resource::<super::super::bones::BeatTargets>().0;
        let Some((kind, event_tick, at)) = targets[0] else {
            panic!("no target recorded: {targets:?}");
        };
        assert_eq!((kind, event_tick), (BeatKind::Gather, 100));
        // The gather lands on node 3, at (30, 10) on the map.
        assert!(Vec2::new(at.x - 30.0, at.z - 10.0).length() < 1.0, "{at}");
        // Past the beat nothing is recorded.
        let (mut late, suit) = world(400.0);
        late.insert_resource(super::super::bones::BeatTargets::default());
        state(&mut late, suit);
        assert_eq!(
            late.resource::<super::super::bones::BeatTargets>().0[0],
            None
        );
    }
}

/// One gather's burst, `since` seconds after it resolved (art bible section
/// 8): 8-10 amber #FFB35C sparks thrown from the node 0.4-0.6 su on a slight
/// upward arc with an ease-out velocity, each a short streak along its
/// flight, living 300 ms and fading over the last 150 ms, and one soft
/// ochre dust puff at the node.
pub fn gather_burst(buffer: &mut FxBuffer, seed: u32, since: f32, node: Vec3, fade: f32) {
    gather_burst_at(buffer, seed, since, node, fade, 18.6);
}

/// `gather_burst` with its sizes and reach in units of `su` (18.6, the
/// scientist's height, in the isometric cameras).
fn gather_burst_at(buffer: &mut FxBuffer, seed: u32, since: f32, node: Vec3, fade: f32, su: f32) {
    const LIFE: f32 = 0.3;
    const FADE: f32 = 0.15;
    if !(0.0..LIFE).contains(&since) {
        return;
    }
    let count = 8 + (hash3(seed, 0, 99) * 3.0) as u32;
    let flight = since / LIFE;
    let alpha = (1.0 - ((since - (LIFE - FADE)) / FADE).clamp(0.0, 1.0)) * fade;
    let base = node + Vec3::Y * 0.3 * su;
    for i in 0..count {
        let angle = (i as f32 + hash3(seed, i, 1) * 0.8) / count as f32 * std::f32::consts::TAU;
        let reach = (0.4 + 0.2 * hash3(seed, i, 2)) * su;
        let out = ease_out(flight) * reach;
        let rise = (0.25 + 0.2 * hash3(seed, i, 3)) * su;
        let lift = rise * (flight * std::f32::consts::PI).sin();
        let p = base + Vec3::new(angle.cos() * out, lift, angle.sin() * out);
        // The flight direction: outward slowing with the ease-out, rising
        // then falling with the arc.
        let speed = 3.0 * (1.0 - flight).powi(2) * reach;
        let climb = rise * std::f32::consts::PI * (flight * std::f32::consts::PI).cos();
        let heading = Vec3::new(angle.cos() * speed, climb, angle.sin() * speed);
        let width = (0.04 + 0.02 * hash3(seed, i, 4)) * su;
        let length = width * (1.5 + 2.5 * (1.0 - flight));
        buffer.particles.push(
            Particle::new(p, width, (AMBER * 4.0).with_alpha(alpha), atlas::STREAK)
                .stretched(heading, length)
                .glow(1.0),
        );
    }
    const DUST: f32 = 0.45;
    if since < DUST {
        let age = since / DUST;
        for i in 0..4 {
            let angle = hash3(seed, i, 21) * std::f32::consts::TAU;
            let p = node
                + Vec3::new(angle.cos(), 0.0, angle.sin()) * (0.1 + 0.25 * age) * su
                + Vec3::Y * (0.15 + 0.2 * age) * su;
            buffer.particles.push(
                Particle::new(
                    p,
                    0.5 * su * (0.8 + 0.4 * age),
                    OCHRE_DUST.with_alpha(0.35 * (1.0 - age) * fade),
                    atlas::dust(age),
                )
                .spin(angle),
            );
        }
    }
}

/// How long an older burst at a node takes to clear once a newer strike
/// lands there.
const RETIRE: f32 = 0.1;

/// The strikes to draw from gather events, newest first, as (node, event
/// tick, scientist): scientists who struck the same node on the same tick
/// make one strike, the lowest index giving its seed. Each strike carries
/// the tick of the next newer strike at its node, if there is one.
fn strikes(events: &[(u64, u64, usize)]) -> Vec<(u64, u64, usize, Option<u64>)> {
    let mut out: Vec<(u64, u64, usize, Option<u64>)> = Vec::new();
    for &(node, tick, k) in events {
        if let Some(same) = out.iter_mut().find(|s| s.0 == node && s.1 == tick) {
            same.2 = same.2.min(k);
            continue;
        }
        let newer = out
            .iter()
            .filter(|s| s.0 == node && s.1 > tick)
            .map(|s| s.1)
            .min();
        out.push((node, tick, k, newer));
    }
    out
}

/// Sparks and dust for each gather strike a visible scientist resolved
/// within the last 450 ms, at a node this view has in sight. One burst per
/// strike: a newer strike at the same node retires the older burst over
/// `RETIRE`, so quick repeated gathers never pile into a standing cloud.
pub(super) fn gather_bursts(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
    ego: EgoView,
) {
    if clock.fast {
        return;
    }
    let Some(table) = replay.table::<BeatTable>() else {
        return;
    };
    let eye_of = ego.scientist(&replay);
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let known: Vec<Region> = regions::regions(&replay)
        .into_iter()
        .filter(|r| regions::region_known(&fog, r.zone))
        .collect();
    let window = 0.45 * clock.rate;
    let mut seen = Vec::new();
    for (k, event) in table.recent(BeatKind::Gather, pb.tick, window) {
        // The eye's own gathers play their sparks from the beat.
        if !event.burst || eye_of == Some(k) {
            continue;
        }
        let here = replay.agent_position(k, pb.tick);
        if !agent_visible(k, seat, &fog, here) {
            continue;
        }
        if let Some(id) = event
            .node
            .filter(|&id| node_contact(id, &replay, &fog).is_some())
        {
            seen.push((id, event.event_tick, k));
        }
    }
    for (id, tick, k, newer) in strikes(&seen) {
        let Some((resource, p)) = node_contact(id, &replay, &fog) else {
            continue;
        };
        let node = if crate::art::presentation::replaces_resource(&resource.resource_type) {
            let Some(target) = replacement_work_site(&replay, resource, p, pb.tick, &known) else {
                continue;
            };
            target
        } else {
            Vec3::new(p.x, visible_ground_height(p, &known, &replay), p.y)
        };
        let since = (pb.tick - tick as f32) / clock.rate;
        let fade = newer.map_or(1.0, |n| {
            1.0 - ((pb.tick - n as f32) / clock.rate / RETIRE).clamp(0.0, 1.0)
        });
        if fade <= 0.0 {
            continue;
        }
        let seed = tick as u32 ^ (k as u32).wrapping_mul(0x51ed_270b);
        gather_burst(&mut buffer, seed, since, node, fade);
    }
}

#[cfg(test)]
mod strike_tests {
    use super::*;

    #[test]
    fn scientists_striking_one_node_together_make_one_burst() {
        let s = strikes(&[(13, 1205, 1), (13, 1205, 0), (13, 1189, 0), (13, 1189, 1)]);
        assert_eq!(s, vec![(13, 1205, 0, None), (13, 1189, 0, Some(1205))]);
    }

    #[test]
    fn a_newer_strike_retires_only_its_own_node() {
        let s = strikes(&[(13, 1221, 0), (9, 1210, 1), (13, 1205, 0), (9, 1190, 1)]);
        assert_eq!(
            s,
            vec![
                (13, 1221, 0, None),
                (9, 1210, 1, None),
                (13, 1205, 0, Some(1221)),
                (9, 1190, 1, Some(1210)),
            ]
        );
    }

    #[test]
    fn a_retired_burst_fades_rather_than_pops() {
        let alpha = |fade: f32| {
            let mut buffer = FxBuffer::default();
            gather_burst(&mut buffer, 7, 0.2, Vec3::ZERO, fade);
            buffer
                .particles
                .iter()
                .map(|p| p.color.alpha)
                .fold(0.0, f32::max)
        };
        assert!(alpha(0.5) > 0.0 && alpha(0.5) < alpha(1.0));
        assert_eq!(alpha(0.0), 0.0);
    }
}

/// A beat never throws a suit part away from its scientist, and never gives
/// the skinned rig a non-uniform scale.
#[cfg(test)]
mod suit_stays_whole {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;
    use crate::art::iso_world::{IsoAgent, SCIENTIST_ROOT_SCALE};
    use crate::fx::bones::{BeatBone, BeatPoses, Bone, pose_bones};
    use crate::replay::{AgentFrame, FaunaFrame, Replay, ResourceNode};

    const EVENT: u64 = 104;

    fn world(last: &str, tick: f32) -> World {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.map.resources.push(
            serde_json::from_str::<ResourceNode>(
                r#"{"id": 3, "zone_id": 0, "resource_type": "cryo_crystal", "x": 30.0, "y": 10.0}"#,
            )
            .unwrap(),
        );
        for t in [100u64, EVENT, 140, 260] {
            replay.frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(0),
                    action: last.into(),
                    target: Some("node 3".into()),
                    last: Some(last.into()),
                    last_result: Some("success".into()),
                    last_tick: Some(t.min(EVENT)),
                    ..default()
                }],
                fauna: vec![FaunaFrame {
                    id: 1,
                    kind: "stalker".into(),
                    x: 25.0,
                    y: 0.0,
                    zone: Some(0),
                    state: "hunting".into(),
                    ..default()
                }],
                ..default()
            });
        }
        replay.register::<BeatTable>();
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(super::super::FxClock {
            t: tick / crate::fx::DEFAULT_TICK_RATE,
            rate: crate::fx::DEFAULT_TICK_RATE,
            fast: false,
            sun: Vec3::Y,
            pull_back: 1.0,
        });
        world.insert_resource(FxBuffer::default());
        world.insert_resource(BeatPoses::default());
        world.insert_resource(crate::fx::bones::Reaches::default());
        world.insert_resource(crate::fx::bones::IdlePoses::default());
        world.insert_resource(StationAnchors::default());
        world.insert_resource(WindowBoost::default());
        world
    }

    /// The suit root, an armature at the export's scale of 100, the torso
    /// and right arm bones, and a head part hung from the torso.
    fn rig(world: &mut World) -> (Entity, [Entity; 2], Entity) {
        let root = world
            .spawn((
                IsoAgent::for_test(0),
                Transform::from_scale(Vec3::splat(SCIENTIST_ROOT_SCALE)),
            ))
            .id();
        let armature = world
            .spawn((Transform::from_scale(Vec3::splat(100.0)), ChildOf(root)))
            .id();
        let torso = world
            .spawn((
                Transform::from_xyz(0.0, 0.01, 0.0),
                ChildOf(armature),
                BeatBone::for_test(0, Bone::Torso),
            ))
            .id();
        let arm = world
            .spawn((
                Transform::from_xyz(0.003, 0.004, 0.0),
                ChildOf(torso),
                BeatBone::for_test(0, Bone::UpperArmR),
            ))
            .id();
        let head = world
            .spawn((Transform::from_xyz(0.0, 0.006, 0.0), ChildOf(torso)))
            .id();
        (root, [torso, arm], head)
    }

    fn frame(world: &mut World, root: Entity, bones: [Entity; 2]) {
        // `update_world` places the suit, `scale_actors` sizes it and the
        // clip writes the bones' pose, every frame.
        {
            let mut t = world.get_mut::<Transform>(root).unwrap();
            t.translation = Vec3::ZERO;
            t.scale = Vec3::splat(SCIENTIST_ROOT_SCALE);
        }
        for b in bones {
            world.get_mut::<Transform>(b).unwrap().rotation = Quat::IDENTITY;
        }
        world.resource_mut::<FxBuffer>().particles.clear();
        world.run_system_once(play_beats).unwrap();
        world.run_system_once(pose_bones).unwrap();
    }

    /// An entity's world transform, composed up its parents.
    fn global(world: &World, mut e: Entity) -> GlobalTransform {
        let mut g = GlobalTransform::from(*world.get::<Transform>(e).unwrap());
        while let Some(parent) = world.get::<ChildOf>(e) {
            e = parent.parent();
            g = GlobalTransform::from(*world.get::<Transform>(e).unwrap()) * g;
        }
        g
    }

    #[test]
    fn every_part_stays_on_the_scientist_through_each_beat() {
        // The head sits about 0.016 armature units up: 11.7 world units.
        let rest = 0.016 * 100.0 * SCIENTIST_ROOT_SCALE;
        for last in ["gather", "deposit", "process", "repel"] {
            let kind = BeatKind::from_action(last).unwrap();
            let steps = 24;
            let mut w = world(last, EVENT as f32);
            let (root, bones, head) = rig(&mut w);
            let mut posed = false;
            for i in 0..=steps {
                let tick = EVENT as f32
                    + kind.seconds() * crate::fx::DEFAULT_TICK_RATE * i as f32 / steps as f32;
                w.resource_mut::<Playback>().tick = tick;
                w.resource_mut::<super::super::FxClock>().t = tick / crate::fx::DEFAULT_TICK_RATE;
                frame(&mut w, root, bones);
                posed |= w
                    .resource::<BeatPoses>()
                    .0
                    .first()
                    .copied()
                    .flatten()
                    .is_some();
                let g = global(&w, head);
                let (scale, _, at) = g.to_scale_rotation_translation();
                assert!(
                    at.length() < rest + 4.0,
                    "{last} at {tick}: the head is {:.1} units from the scientist",
                    at.length()
                );
                let spread = scale.max_element() / scale.min_element();
                assert!(
                    spread < 1.001,
                    "{last} at {tick}: non-uniform scale {scale}"
                );
            }
            assert!(posed, "{last}: the beat posed the suit");
        }
    }
}

/// In first person the own beats play at the work, not on the hidden body.
#[cfg(test)]
mod first_person {
    use bevy::ecs::system::RunSystemOnce;
    use bevy::window::PrimaryWindow;

    use super::*;
    use crate::camera::{CameraMode, CameraRig};
    use crate::focus::Focus;
    use crate::replay::{Replay, ResourceNode};

    const EVENT: u64 = 104;
    /// The node's work point: the node itself (no site art in the test map).
    const NODE: Vec2 = Vec2::new(30.0, 10.0);

    fn world(last: &str, mode: CameraMode, tick: f32) -> World {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.map.resources.push(
            serde_json::from_str::<ResourceNode>(
                r#"{"id": 3, "zone_id": 0, "resource_type": "cryo_crystal", "x": 30.0, "y": 10.0}"#,
            )
            .unwrap(),
        );
        for t in [100u64, EVENT, 140, 260] {
            replay.frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(0),
                    action: "noop".into(),
                    target: Some("node 3".into()),
                    last: Some(last.into()),
                    last_result: Some("success".into()),
                    last_tick: Some(t.min(EVENT)),
                    carrying: vec!["cryo_crystal x1".into()],
                    ..default()
                }],
                ..default()
            });
        }
        replay.register::<BeatTable>();
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(super::super::FxClock {
            t: tick / crate::fx::DEFAULT_TICK_RATE,
            rate: crate::fx::DEFAULT_TICK_RATE,
            fast: false,
            sun: Vec3::Y,
            pull_back: 1.0,
        });
        world.insert_resource(FxBuffer::default());
        world.insert_resource(super::super::bones::BeatPoses::default());
        world.insert_resource(super::super::bones::Reaches::default());
        world.insert_resource(StationAnchors::default());
        world.insert_resource(WindowBoost::default());
        world.insert_resource(CameraRig::new(mode, 1.0, true));
        world.insert_resource(Focus::Scientist(0));
        world.spawn((Window::default(), PrimaryWindow));
        world.spawn((
            IsoAgent::for_test(0),
            Transform::from_scale(Vec3::splat(crate::art::iso_world::SCIENTIST_ROOT_SCALE)),
        ));
        world
    }

    /// Every particle position the beat systems emit.
    fn emitted(world: &mut World) -> Vec<Vec3> {
        world.resource_mut::<FxBuffer>().particles.clear();
        world.run_system_once(play_beats).unwrap();
        world.run_system_once(gather_bursts).unwrap();
        world
            .resource::<FxBuffer>()
            .particles
            .iter()
            .map(|p| p.pos)
            .collect()
    }

    fn at_progress(kind: BeatKind, u: f32) -> f32 {
        EVENT as f32 + u * kind.seconds() * crate::fx::DEFAULT_TICK_RATE
    }

    /// A gather's sparks fly round the node in first person as in the
    /// follow camera, once each: the beat plays them for the eye's own
    /// scientist and the event bursts leave it out.
    #[test]
    fn own_gather_sparks_fly_at_the_node() {
        // Just after the impact: sparks in the air.
        let tick = at_progress(BeatKind::Gather, IMPACT + 0.12);
        let ego = emitted(&mut world("gather", CameraMode::Ego, tick));
        assert!(ego.len() >= 8, "sparks in first person: {}", ego.len());
        for p in &ego {
            let off = Vec2::new(p.x, p.z) - NODE;
            assert!(off.length() < 12.0, "a spark {off} from the node");
        }
        // The follow camera's burst fires on the event, at the node too.
        let tick = EVENT as f32 + 0.15 * crate::fx::DEFAULT_TICK_RATE;
        let follow = emitted(&mut world("gather", CameraMode::Follow, tick));
        assert!(follow.len() >= 8);
        assert!(
            follow
                .iter()
                .all(|p| (Vec2::new(p.x, p.z) - NODE).length() < 20.0)
        );
        // In first person the event's burst does not play a second time.
        let ego = emitted(&mut world("gather", CameraMode::Ego, tick));
        assert!(ego.is_empty(), "no event burst before the beat's impact");
    }

    /// A deposit away from the station: in first person the cargo leaves
    /// from the view-model at the eye toward a point ahead in view, not
    /// from the hidden body's hand by its feet.
    #[test]
    fn own_deposit_starts_at_the_view_model() {
        // At the beat's start the cargo sits 2 units over where it leaves
        // (the first frame, at tick 100, shows the first deposit).
        let tick = 100.0;
        let follow = emitted(&mut world("deposit", CameraMode::Follow, tick));
        let mut w = world("deposit", CameraMode::Ego, tick);
        let ego = emitted(&mut w);
        assert_eq!((follow.len(), ego.len()), (1, 1));
        assert!(
            Vec2::new(follow[0].x, follow[0].z).length() < 1.0,
            "follow: from the suit's hand {}",
            follow[0]
        );
        let replay = w.resource::<ReplayRes>();
        let eye = crate::ego::eye_pose(
            replay,
            Some(&FogView::default()),
            crate::ego::FogHistory::Off,
            None,
            0,
            tick,
            tick / 60.0,
        )
        .unwrap();
        let aspect = 1280.0 / 720.0;
        let local = crate::ego::view_model_pose(
            BeatKind::Deposit,
            0.0,
            crate::ego::vertical_fov(aspect),
            aspect,
        );
        // A deposit leaves from the glove, which holds the cargo.
        let tip = eye
            .transform_point(local.transform_point(crate::ego::contact_point(BeatKind::Deposit)));
        assert!(
            (ego[0] - (tip + Vec3::Y * 2.0)).length() < 1e-3,
            "first person: from the view-model {} not {tip}",
            ego[0]
        );
        // The landing point is ahead of the eye, not beside the feet.
        let tick = 100.0 + (IMPACT - 0.01) * BeatKind::Deposit.seconds() * 60.0;
        let landing = emitted(&mut world("deposit", CameraMode::Ego, tick))[0];
        assert!(Vec2::new(landing.x, landing.z).length() > 6.0, "{landing}");
    }
}
