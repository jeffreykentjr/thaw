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
//! Observed long work holds at its contact until completion or interruption.
//! Pending observations can establish the work when its start was missed.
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
use super::contact::{ContactMaterial, GatherSupport, GatherSurface};
use super::particles::{Decal, FxBuffer, Particle, hash3};
use super::station::{StationAnchors, WindowBoost};

/// Shortest spacing between two beats of one scientist, in world seconds.
const MIN_GAP: f32 = 0.5;
/// A beat that would start this many seconds after its event is dropped.
const MAX_LAG: f32 = 0.5;
/// A process first observed at completion needs room for the immediate handoff.
const PROCESS_RESULT_SECONDS: f32 = 0.5;

use super::bones::EASE_STEPS;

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
    /// Scientist whose observed work created this beat and its work bay.
    pub agent: usize,
    /// The frame that revealed the event: rewinds truncate by it.
    frame_tick: u64,
    /// Seat gestures begin to affect queries only once their receipt is known.
    /// Spectator beats retain their historical event-based timing.
    observed_from_frame: bool,
    /// A crewmate's signal the player's view showed landing.
    crew_signal: bool,
    /// The action finished and succeeded.
    landed: bool,
    /// The owner of an observed gather's public support, never a spectator.
    observer: Option<usize>,
    /// When the action resolved.
    pub event_tick: u64,
    /// When the beat starts, in ticks.
    pub start: f32,
    /// How long it plays, in ticks at the episode's tick rate.
    pub length: f32,
    pub kind: BeatKind,
    /// The node a gather worked.
    pub node: Option<u64>,
    /// The physical work points known when an own gather began.
    pub surface: Option<GatherSurface>,
    /// The resource lane for its color: the node's, or the cargo's.
    pub lane: &'static str,
    /// Occupied slot handed over from the pack in the preceding observation.
    pub(crate) handoff: Option<usize>,
    /// The zone the scientist was in.
    pub zone: Option<u32>,
    /// A gather that throws sparks: the first at its node in `REARM`
    /// seconds. Decided from earlier events only, as the frame arrives.
    pub burst: bool,
    /// A successful completion accompanied by an observed cargo change.
    pub result: bool,
}

impl Beat {
    /// A scientist switch must not erase a visible pulse that this
    /// controller has already seen start, and a crewmate's signal seen
    /// landing is drawn beside the player's own. Ordinary seat and fog
    /// limits still apply to every other action.
    fn visible_to(
        &self,
        seat: Option<usize>,
        controlled: &[u32],
        fog: &FogView,
        point: Vec2,
    ) -> bool {
        let continuing = self.kind == BeatKind::Repel
            && self.observed_from_frame
            && (self.crew_signal || controlled.contains(&(self.agent as u32)));
        agent_visible(self.agent, seat.filter(|_| !continuing), fog, Some(point))
    }

    /// The first frame in which this beat's observed interval is available.
    pub(crate) fn observed_tick(&self) -> u64 {
        self.frame_tick
    }

    pub(crate) fn observed_gather(&self) -> bool {
        self.observed_from_frame && self.kind == BeatKind::Gather
    }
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
    work: Vec<Option<usize>>,
    zone: Vec<Option<u32>>,
    carrying: Vec<Vec<String>>,
    own: Vec<bool>,
    inventory_complete: Vec<bool>,
    support: Vec<Option<GatherSupport>>,
}

#[derive(Clone, Debug)]
struct WorkSpan {
    beat: Beat,
    /// The first frame that observed completion, interruption or a new target.
    /// A later end must not change an earlier prefix's pose or work weight.
    end: Option<WorkEnd>,
}

#[derive(Clone, Copy, Debug)]
struct WorkEnd {
    tick: u64,
    completed: bool,
}

impl WorkSpan {
    fn progress(&self, tick: f32) -> Option<f32> {
        if tick < self.beat.start || tick < self.beat.frame_tick as f32 {
            return None;
        }
        let elapsed = (tick - self.beat.start) / self.beat.length;
        let held = elapsed.min(HOLD_END);
        let u = match self.end.filter(|end| end.tick as f32 <= tick) {
            Some(end) => {
                let at_end = ((end.tick as f32 - self.beat.start) / self.beat.length).min(HOLD_END);
                let recovery = (tick - end.tick as f32) / self.beat.length;
                if end.completed {
                    at_end + recovery
                } else {
                    // Release an interrupted reach from its observed pose.
                    // Advancing through impact here would finish canceled work.
                    let reverse = at_end - recovery;
                    if reverse <= 0.0 {
                        return None;
                    }
                    reverse
                }
            }
            None => held,
        };
        (u < 1.0).then_some(u)
    }

    fn weight(&self, tick: f32, ramp_in: f32, ramp_out: f32) -> f32 {
        if tick < self.beat.frame_tick as f32 {
            return 0.0;
        }
        let incoming = (tick - self.beat.start) / ramp_in;
        let outgoing = self
            .end
            .filter(|end| end.tick as f32 <= tick)
            .map_or(1.0, |end| 1.0 - (tick - end.tick as f32) / ramp_out);
        incoming.min(outgoing).clamp(0.0, 1.0)
    }
}

/// Every beat, per scientist, in start order.
#[derive(Clone, Debug, Default)]
pub struct BeatTable {
    beats: Vec<Vec<Beat>>,
    work: Vec<Vec<WorkSpan>>,
    /// Every resolved event, with the scientist who resolved it, before the
    /// beat queue spaces them out: gather sparks and the stack's Process
    /// puff fire on each one.
    events: Vec<(usize, Beat)>,
    contacts: Vec<GatherContact>,
    watch: ChangeList<Watch>,
}

#[cfg(all(test, not(target_arch = "wasm32")))]
pub(crate) fn pose_fixture_landmarks(table: &BeatTable, agent: usize) -> Vec<(f32, String)> {
    let mut result = Vec::new();
    for beat in table.beats.get(agent).into_iter().flatten() {
        for (phase, label) in [
            (0.0, "entry"),
            (IMPACT, "impact"),
            (HOLD_END, "hold"),
            (1.0, "release"),
        ] {
            result.push((
                beat.start + beat.length * phase,
                format!("finite {:?} {label}", beat.kind),
            ));
        }
    }
    for work in table.work.get(agent).into_iter().flatten() {
        let beat = &work.beat;
        result.push((
            beat.start.max(beat.frame_tick as f32),
            format!("observed {:?} entry", beat.kind),
        ));
        result.push((
            beat.start + beat.length * IMPACT,
            format!("observed {:?} impact", beat.kind),
        ));
        result.push((
            beat.start + beat.length * HOLD_END,
            format!("observed {:?} hold", beat.kind),
        ));
        if let Some(end) = work.end {
            let at_end = ((end.tick as f32 - beat.start) / beat.length).min(HOLD_END);
            let recovery = if end.completed { 1.0 - at_end } else { at_end };
            result.push((
                end.tick as f32,
                format!("observed {:?} release begins", beat.kind),
            ));
            result.push((
                end.tick as f32 + beat.length * recovery,
                format!("observed {:?} release ends", beat.kind),
            ));
        }
    }
    result
}

/// One successful own gather at its displayed hand contact. Identity and
/// material come from its executed receipt, never a later action target.
#[derive(Clone, Debug, PartialEq)]
pub struct GatherContact {
    pub agent: usize,
    pub tick: f32,
    pub observed_tick: u64,
    pub material: ContactMaterial,
    pub at: Option<Vec2>,
    pub beat: Beat,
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

/// A deposit removes one whole stack. A second change could be spoilage or
/// another action between observations, so leave the model unspecified then.
fn handed_over(prev: &Watch, k: usize, actor: &AgentFrame) -> Option<usize> {
    let own = *prev.own.get(k)?;
    if own != actor.own_action_observed
        || (own && !(actor.own_inventory_complete && *prev.inventory_complete.get(k)?))
        || actor.last_result.as_deref() != Some("success")
    {
        return None;
    }
    removed_stack(prev.carrying.get(k)?, &actor.carrying)
}

/// A delivery or direct handoff takes exactly one intact stack.
pub(crate) fn removed_stack(before: &[String], after: &[String]) -> Option<usize> {
    if before.len() != after.len() + 1 {
        return None;
    }
    // Take the outermost tub if several identical stacks could have left.
    (0..before.len())
        .rev()
        .find(|&i| before[..i] == after[..i] && before[i + 1..] == after[i..])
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
    fn add_contact(
        &mut self,
        agent: usize,
        tick: f32,
        material: ContactMaterial,
        support: Option<&GatherSupport>,
        mut beat: Beat,
        rate: f32,
    ) {
        let Some(surface) = beat.surface else {
            return;
        };
        if !support.is_some_and(|support| support.permits(beat.node)) {
            return;
        }
        if self
            .contacts
            .iter()
            .any(|c| c.agent == agent && c.beat.event_tick == beat.event_tick)
        {
            return;
        }
        beat.burst = !self
            .contacts
            .iter()
            .any(|c| c.beat.node == beat.node && tick - c.tick < REARM * rate);
        self.contacts.push(GatherContact {
            agent,
            tick,
            observed_tick: beat.frame_tick,
            material,
            at: Some(surface.at),
            beat,
        });
    }

    /// Whether the gather an agent finished at `event_tick` has a hand contact
    /// to show and sound.
    pub fn has_contact(&self, agent: usize, event_tick: u64) -> bool {
        self.gather_contacts(f32::NEG_INFINITY, f32::INFINITY)
            .any(|c| c.agent == agent && c.beat.event_tick == event_tick)
    }

    /// Contacts crossed by ordinary playback. Empty on pause or a backward
    /// interval; each contact is first known at its authorizing frame.
    pub fn gather_contacts(
        &self,
        after: f32,
        through: f32,
    ) -> impl Iterator<Item = &GatherContact> {
        self.contacts.iter().filter(move |contact| {
            through > after
                && contact.tick > after
                && contact.tick <= through
                && contact.observed_tick as f32 <= through
                && self
                    .watch
                    .at(contact.tick.floor() as u64)
                    .and_then(|w| w.support.get(contact.agent))
                    .and_then(Option::as_ref)
                    .is_some_and(|support| support.permits(contact.beat.node))
                && self
                    .active_pose(contact.agent, contact.tick)
                    .is_some_and(|(beat, _)| {
                        beat.kind == BeatKind::Gather
                            && beat.start == contact.beat.start
                            && beat.node == contact.beat.node
                    })
                && self
                    .watch
                    .at(contact.tick.floor() as u64)
                    .and_then(|w| w.action.get(contact.agent))
                    .is_none_or(|action| verb(action) != "move")
        })
    }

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
        let (beat, u) = self.active_pose(agent, tick)?;
        // Once the successful boundary is crossed, pose metadata comes from
        // the same public fact used by extraction effects and audio. Before
        // it, keep the pending reach and its original progress unchanged.
        let contact = beat
            .observed_from_frame
            .then(|| {
                self.gather_contacts(f32::NEG_INFINITY, tick).find(|c| {
                    c.agent == agent && c.beat.start == beat.start && c.beat.node == beat.node
                })
            })
            .flatten();
        Some((contact.map_or(beat, |c| &c.beat), u))
    }

    /// First-person hands cannot reach a previous station or resource after
    /// travel or defensive work has preempted their queued start. Keep the
    /// historical whole-body spectator schedule separate from this local reach.
    pub(crate) fn first_person_active(&self, agent: usize, tick: f32) -> Option<(&Beat, f32)> {
        self.active(agent, tick)
            .filter(|(beat, _)| !self.queued_preempted(agent, beat, tick))
    }

    pub(crate) fn first_person_weighted(
        &self,
        agent: usize,
        tick: f32,
        ramp_in: f32,
        ramp_out: f32,
    ) -> impl Iterator<Item = (&Beat, f32)> {
        self.weighted(agent, tick, ramp_in, ramp_out)
            .filter(move |(beat, _)| !self.queued_preempted(agent, beat, tick))
    }

    /// A queued gesture cannot begin after observed travel or different work
    /// has replaced its event. Consult only changes available at the playhead;
    /// the result effects retain the original successful event at its own site.
    fn queued_preempted(&self, agent: usize, beat: &Beat, tick: f32) -> bool {
        if beat.kind == BeatKind::Repel {
            return false;
        }
        let through = tick.min(beat.start);
        let changes = self.watch.changes();
        let first = changes.partition_point(|(at, _)| *at <= beat.frame_tick);
        changes[first..]
            .iter()
            .take_while(|(at, _)| *at as f32 <= through)
            .any(|(_, watch)| {
                watch
                    .action
                    .get(agent)
                    .is_some_and(|action| matches!(verb(action), "move" | "repel"))
            })
    }

    /// When the hand of `agent` is on the gather that the frame at
    /// `frame_tick` revealed, if it still has to reach for it.
    pub(crate) fn gather_impact(&self, agent: usize, frame_tick: u64) -> Option<f32> {
        let beats = self.beats.get(agent)?;
        let first = beats.partition_point(|b| b.frame_tick < frame_tick);
        beats[first..]
            .iter()
            .take_while(|b| b.frame_tick == frame_tick)
            .find(|b| b.kind == BeatKind::Gather)
            .map(|b| b.start + IMPACT * b.length)
    }

    fn active_pose(&self, agent: usize, tick: f32) -> Option<(&Beat, f32)> {
        let beats = self.beats.get(agent).map_or(&[][..], |b| b.as_slice());
        let i = beats.partition_point(|b| b.start <= tick);
        let finite = beats[..i]
            .iter()
            .rev()
            .find(|beat| !beat.observed_from_frame || beat.frame_tick as f32 <= tick)
            .and_then(|beat| {
                let u = (tick - beat.start) / beat.length;
                (u < 1.0).then_some((beat, u))
            });
        let spans = self.work.get(agent).map_or(&[][..], |w| w.as_slice());
        let i = spans.partition_point(|w| w.beat.start <= tick);
        let working = i.checked_sub(1).and_then(|i| {
            let span = &spans[i];
            span.progress(tick).map(|u| (&span.beat, u))
        });
        match (finite, working) {
            (Some(f), Some(w)) => Some(if f.0.start > w.0.start { f } else { w }),
            (f, w) => f.or(w),
        }
    }

    /// Signals `agent` sent before the beat playing at `tick` began that are
    /// still flying or breaking on their target.
    fn earlier_signals(&self, agent: usize, tick: f32) -> impl Iterator<Item = (&Beat, f32)> {
        let current = self.active_pose(agent, tick).map(|(beat, _)| beat.start);
        let beats = self.beats.get(agent).map_or(&[][..], |b| b.as_slice());
        let i = beats.partition_point(|b| b.start <= tick);
        beats[..i].iter().rev().take(4).filter_map(move |beat| {
            let u = (tick - beat.start) / beat.length;
            (beat.kind == BeatKind::Repel
                && u < 1.0
                && current.is_some_and(|start| beat.start < start)
                && (!beat.observed_from_frame || beat.frame_tick as f32 <= tick))
                .then_some((beat, u))
        })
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
        let spans = self.work.get(agent).map_or(&[][..], |w| w.as_slice());
        let work_i = spans.partition_point(|w| w.beat.start <= tick);
        let mut work = spans[..work_i]
            .iter()
            .rev()
            .take(4)
            .map(move |w| (&w.beat, w.weight(tick, ramp_in, ramp_out)))
            .peekable();
        // The same ramp both ways keeps finite work's ease inside the beat.
        let inside = (ramp_in - ramp_out).abs() < 1e-6;
        let mut finite = beats[..i]
            .iter()
            .rev()
            .filter(move |b| !b.observed_from_frame || b.frame_tick as f32 <= tick)
            .take(4)
            .map(move |b| {
                let end = b.start + b.length;
                let out = if inside {
                    (end - tick) / ramp_out
                } else {
                    1.0 - (tick - end) / ramp_out
                };
                let w = ((tick - b.start) / ramp_in).min(out).clamp(0.0, 1.0);
                (b, w)
            })
            .peekable();
        std::iter::from_fn(move || match (finite.peek(), work.peek()) {
            (Some(f), Some(w)) if f.0.start > w.0.start => finite.next(),
            (_, Some(_)) => work.next(),
            _ => finite.next(),
        })
        .take(4)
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
            self.work.resize_with(frame.agents.len(), Vec::new);
        }
        for (k, a) in frame.agents.iter().enumerate() {
            let before = prev.last_tick.get(k).copied().flatten();
            let resolved = a
                .last_tick
                .filter(|&t| Some(t) != before && (!a.own_action_observed || t <= frame.tick));
            let started = prev.started.get(k).copied().flatten();
            let last_kind = a.last.as_deref().and_then(BeatKind::from_action);
            let work_kind = BeatKind::from_action(&a.action)
                .filter(|k| matches!(k, BeatKind::Gather | BeatKind::Process));
            let ongoing = a.own_work_pending
                && work_kind.is_some()
                && work_kind == last_kind
                && a.last_tick.is_some()
                && matches!(
                    a.last_result.as_deref(),
                    Some("started" | "pending" | "in_progress")
                );
            let mut work = prev.work.get(k).copied().flatten();
            let mut completed_work = None;
            if let Some(index) = work {
                let same_target = prev.target.get(k).cloned().flatten() == a.target;
                let same_zone = prev.zone.get(k).copied().flatten() == a.zone;
                if !ongoing || work_kind != started || !same_target || !same_zone {
                    let completed = resolved.is_some()
                        && last_kind == started
                        && a.last_result.as_deref() == Some("success")
                        && (!a.own_action_observed
                            || last_kind != Some(BeatKind::Gather)
                            || a.gather_receipt.as_ref().is_some_and(|r| {
                                r.node.is_some()
                                    && r.node == self.work[k][index].beat.node
                                    && self.work[k][index].beat.surface.is_some()
                            }));
                    self.work[k][index].end = Some(WorkEnd {
                        tick: frame.tick,
                        completed,
                    });
                    completed_work = completed.then_some(index);
                    work = None;
                }
            }
            let begin_work = ongoing && work.is_none();
            let event_kind = resolved.and(last_kind).filter(|&kind| {
                kind == BeatKind::Repel
                    || matches!(a.last_result.as_deref(), Some("success" | "started"))
            });
            if let Some(kind) = event_kind.or(work_kind.filter(|_| begin_work)) {
                let at = if event_kind.is_some() {
                    resolved.unwrap()
                } else {
                    frame.tick
                };
                // The target of the resolved action is the one the previous
                // frame showed while it ran, else the current one.
                let prev_action = prev.action.get(k).map(String::as_str).unwrap_or("");
                let target = if !begin_work
                    && event_kind.is_some()
                    && BeatKind::from_action(prev_action) == Some(kind)
                {
                    prev.target.get(k).cloned().flatten()
                } else {
                    a.target.clone()
                };
                let own_gather = a.own_action_observed && kind == BeatKind::Gather;
                // A frame can show the gather's result with no target left
                // on the action; the node is then the nearest in its zone.
                let node = if own_gather {
                    a.gather_receipt.as_ref().and_then(|r| r.node)
                } else {
                    (kind == BeatKind::Gather)
                        .then(|| node_id(target.as_deref()).or_else(|| nearest_node(map, a)))
                        .flatten()
                };
                let handoff = if kind == BeatKind::Deposit {
                    handed_over(&prev, k, a)
                } else {
                    None
                };
                let lane = if kind == BeatKind::Deposit {
                    handoff.map_or("", |i| cargo_lane(&prev.carrying[k][i..]))
                } else if own_gather {
                    match a.gather_receipt.as_ref().map(|r| r.material) {
                        Some(ContactMaterial::Crystal) => "power",
                        Some(ContactMaterial::Ore) => "thermal",
                        Some(ContactMaterial::Biological) => "biofilter",
                        _ => "",
                    }
                } else {
                    match (kind, node) {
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
                    }
                };
                let result = a.last_result.as_deref() == Some("success")
                    && prev
                        .carrying
                        .get(k)
                        .is_some_and(|items| items != &a.carrying);
                let material = a
                    .gather_receipt
                    .as_ref()
                    .map_or(ContactMaterial::Generic, |r| {
                        let before = prev
                            .own
                            .get(k)
                            .copied()
                            .unwrap_or(false)
                            .then(|| prev.carrying.get(k).map(Vec::as_slice))
                            .flatten();
                        if r.node.is_some()
                            && a.own_inventory_complete
                            && prev.inventory_complete.get(k).copied().unwrap_or(false)
                        {
                            r.material.with_gain(before, &a.carrying)
                        } else {
                            ContactMaterial::Generic
                        }
                    });
                let result = if own_gather {
                    material != ContactMaterial::Generic
                } else {
                    result
                };
                let burst = event_kind.is_some()
                    && kind == BeatKind::Gather
                    && node.is_some()
                    && !self.events.iter().rev().any(|(_, b)| {
                        b.burst
                            && b.node == node
                            && (at as f32 - b.event_tick as f32) < REARM * rate
                    });
                let observed = Beat {
                    agent: k,
                    frame_tick: frame.tick,
                    observed_from_frame: a.own_action_observed || a.signal_observed,
                    crew_signal: a.signal_observed,
                    landed: a.last_result.as_deref() == Some("success"),
                    observer: own_gather.then_some(k),
                    event_tick: at,
                    start: at as f32,
                    length: kind.seconds() * rate,
                    kind,
                    node,
                    surface: own_gather
                        .then(|| a.gather_receipt.as_ref()?.surface)
                        .flatten(),
                    lane,
                    handoff,
                    zone: a.zone,
                    burst,
                    result,
                };
                if event_kind.is_some() {
                    self.events.push((k, observed.clone()));
                }
                if begin_work {
                    let mut beat = observed.clone();
                    beat.start = (at as f32).max(frame.tick as f32);
                    let spans = &mut self.work[k];
                    work = Some(spans.len());
                    spans.push(WorkSpan { beat, end: None });
                }
                let earliest = self.beats[k].last().map_or(f32::MIN, |b: &Beat| {
                    b.start + (MIN_GAP * rate).max(b.length * 0.6)
                });
                let authorized = if own_gather {
                    frame.tick as f32
                } else {
                    at as f32
                };
                let mut start = authorized.max(at as f32).max(earliest);
                if a.signal_observed {
                    // The crewmate has been signaling for a while. Send the
                    // pulse as it lands, not after another raise of the arm.
                    start = (at as f32 - IMPACT * kind.seconds() * rate).max(earliest);
                }
                // A long gather or process has already posed at its observed
                // start. Its completion still emits result effects, but must
                // not queue another long pose that hides the next handoff.
                let completion = a.last_result.as_deref() == Some("success")
                    && started == Some(kind)
                    && matches!(kind, BeatKind::Gather | BeatKind::Process)
                    && (!own_gather || completed_work.is_some());
                let successful_contact = own_gather
                    && event_kind.is_some()
                    && a.last_result.as_deref() == Some("success")
                    && at <= frame.tick;
                if successful_contact && let Some(index) = completed_work {
                    let mut beat = self.work[k][index].beat.clone();
                    beat.event_tick = at;
                    beat.frame_tick = frame.tick;
                    beat.result = result;
                    let tick = (beat.start + IMPACT * beat.length).max(frame.tick as f32);
                    self.add_contact(k, tick, material, a.own_gather_support.as_ref(), beat, rate);
                }
                if event_kind.is_some()
                    && !ongoing
                    && !completion
                    && start - authorized <= MAX_LAG * rate
                {
                    let length = if kind == BeatKind::Process
                        && a.last_result.as_deref() == Some("success")
                    {
                        PROCESS_RESULT_SECONDS * rate
                    } else {
                        kind.seconds() * rate
                    };
                    let beat = Beat {
                        agent: k,
                        frame_tick: frame.tick,
                        observed_from_frame: a.own_action_observed || a.signal_observed,
                        crew_signal: a.signal_observed,
                        landed: a.last_result.as_deref() == Some("success"),
                        observer: observed.observer,
                        event_tick: at,
                        start,
                        length,
                        kind,
                        node,
                        surface: observed.surface,
                        lane,
                        handoff,
                        zone: a.zone,
                        burst,
                        result,
                    };
                    self.beats[k].push(beat.clone());
                    if successful_contact {
                        self.add_contact(
                            k,
                            start + IMPACT * length,
                            material,
                            a.own_gather_support.as_ref(),
                            beat,
                            rate,
                        );
                    }
                }
            }
            now.last_tick.push(
                a.last_tick
                    .filter(|&t| !a.own_action_observed || t <= frame.tick)
                    .or(before),
            );
            now.action.push(a.action.clone());
            now.target.push(a.target.clone());
            now.lane.push(cargo_lane(&a.carrying));
            now.carrying.push(a.carrying.clone());
            now.own.push(a.own_action_observed);
            now.inventory_complete.push(a.own_inventory_complete);
            now.support.push(
                a.own_action_observed
                    .then(|| a.own_gather_support.clone())
                    .flatten(),
            );
            now.work.push(work);
            now.zone.push(a.zone);
            now.started.push(if work.is_some() {
                work_kind
            } else if resolved.is_some() && a.last_result.as_deref() == Some("started") {
                last_kind.filter(|k| matches!(k, BeatKind::Gather | BeatKind::Process))
            } else if resolved.is_some()
                && last_kind == started
                && a.last_result.as_deref() == Some("success")
            {
                None
            } else {
                started.filter(|&k| BeatKind::from_action(&a.action) == Some(k))
            });
        }
        self.watch.set(frame.tick, now);
    }

    fn truncate_from(&mut self, tick: u64) {
        self.contacts.retain(|contact| contact.observed_tick < tick);
        let keep = self.events.partition_point(|(_, b)| b.frame_tick < tick);
        self.events.truncate(keep);
        for beats in &mut self.beats {
            let keep = beats.partition_point(|b| b.frame_tick < tick);
            beats.truncate(keep);
        }
        for spans in &mut self.work {
            let keep = spans.partition_point(|w| w.beat.frame_tick < tick);
            spans.truncate(keep);
            for span in spans {
                if span.end.is_some_and(|end| end.tick >= tick) {
                    span.end = None;
                }
            }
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

/// Capture existing public surface resolvers once, against the observation's
/// layout and terrain. Stored points have no later-map dependency.
pub(crate) fn gather_surface(
    replay: &ReplayRes,
    fog: &FogView,
    id: u64,
    tick: f32,
    eye: Vec3,
    heading: Vec2,
) -> Option<GatherSurface> {
    let (node, at) = node_contact(id, replay, fog)?;
    let known = crate::art::presentation::known_resource_regions(replay, fog);
    let beat = Beat {
        agent: 0,
        frame_tick: tick as u64,
        observed_from_frame: false,
        crew_signal: false,
        landed: false,
        observer: None,
        event_tick: tick as u64,
        start: tick,
        length: 1.0,
        kind: BeatKind::Gather,
        node: Some(id),
        surface: None,
        lane: "",
        handoff: None,
        zone: Some(node.zone_id),
        burst: false,
        result: false,
    };
    let world = observed_work_site(
        replay,
        fog,
        &StationAnchors::default(),
        &beat,
        tick,
        eye,
        false,
    )?;
    let from = eye + Vec3::Y * visible_ground_height(Vec2::new(eye.x, eye.z), &known, replay);
    let eye = observed_work_site(
        replay,
        fog,
        &StationAnchors::default(),
        &beat,
        tick,
        from,
        true,
    )?;
    let (eye, approach) = if !crate::art::presentation::replaces_resource(&node.resource_type) {
        crate::ego::gather_surface_approach(replay, Some(fog), node, from.xz(), heading, tick)
            .map_or((eye, None), |(surface, approach)| (surface, Some(approach)))
    } else {
        (eye, None)
    };
    // The map uses the face nearest the scientist, independent of the helmet
    // heading. Keep custom assets on their own authored contact points.
    let world = if approach.is_some() {
        let ground = |p| visible_ground_height(p, &known, replay);
        crate::art::work_surface::resource_from(replay, node, ground, from.xz())
            .map_or(world, |point| {
                crate::art::work_surface::at_growth(replay, node, tick, ground, point)
            })
    } else {
        world
    };
    (at.is_finite() && world.is_finite() && eye.is_finite()).then_some(GatherSurface {
        at,
        world,
        eye,
        approach,
    })
}

pub(crate) fn frozen_gather_site(
    replay: &crate::replay::Replay,
    beat: &Beat,
    fog: Option<&FogView>,
    tick: f32,
    ego: bool,
) -> Option<Vec3> {
    let support = beat
        .observer
        .and_then(|agent| replay.try_frame(tick)?.agents.get(agent))
        .filter(|agent| agent.own_action_observed && verb(&agent.action) != "move")
        .and_then(|agent| agent.own_gather_support.as_ref());
    if beat.frame_tick as f32 > tick
        || !support.is_some_and(|support| support.permits(beat.node))
        || fog.is_some_and(|fog| {
            fog.on
                && beat
                    .node
                    .and_then(|id| fog.node(id))
                    .is_none_or(|n| n.state != crate::overlay_fog::FogState::InView)
        })
    {
        return None;
    }
    beat.surface
        .map(|surface| if ego { surface.eye } else { surface.world })
}

/// Run the real particle consumer without opening a renderer or device.
#[cfg(test)]
pub(crate) fn contact_test_particles(
    replay: crate::replay::Replay,
    tick: f32,
    agent: usize,
    ego: bool,
) -> Vec<Vec3> {
    contact_test_particles_with_fog(replay, tick, agent, ego, &FogView::default())
}

#[cfg(test)]
pub(crate) fn contact_test_particles_with_fog(
    replay: crate::replay::Replay,
    tick: f32,
    agent: usize,
    ego: bool,
    fog: &FogView,
) -> Vec<Vec3> {
    use bevy::ecs::system::RunSystemOnce;
    let mut world = World::new();
    world.insert_resource(ReplayRes(replay));
    world.insert_resource(Playback {
        tick,
        playing: false,
        speed_idx: 3,
        following: false,
    });
    world.insert_resource(fog.clone());
    world.insert_resource(super::FxClock {
        t: tick / 60.0,
        rate: 60.0,
        fast: false,
        sun: Vec3::Y,
        pull_back: 1.0,
    });
    world.insert_resource(FxBuffer::default());
    world.insert_resource(StationAnchors::default());
    if ego {
        world.insert_resource(crate::camera::CameraRig::new(
            crate::camera::CameraMode::Ego,
            1.0,
            true,
        ));
        world.insert_resource(crate::focus::Focus::Scientist(agent));
    }
    world.run_system_once(gather_bursts).unwrap();
    world
        .resource::<FxBuffer>()
        .particles
        .iter()
        .map(|p| p.pos)
        .collect()
}

#[cfg(test)]
pub(crate) fn contact_test_sites(
    replay: &ReplayRes,
    beat: &Beat,
    tick: f32,
) -> (Option<Vec2>, Option<Vec3>, Option<Vec3>) {
    contact_test_sites_with_fog(replay, beat, tick, &FogView::default())
}

#[cfg(test)]
pub(crate) fn contact_test_sites_with_fog(
    replay: &ReplayRes,
    beat: &Beat,
    tick: f32,
    fog: &FogView,
) -> (Option<Vec2>, Option<Vec3>, Option<Vec3>) {
    let anchors = StationAnchors::default();
    let aim = crate::ego::beat_site(
        replay,
        crate::ego::EgoInputs {
            fog: Some(fog),
            anchors: Some(&anchors),
        },
        beat,
        tick,
        Vec2::ZERO,
    );
    let eye = crate::ego::work_site(
        replay,
        Some(fog),
        Some(&anchors),
        beat,
        tick,
        Vec3::Y * crate::ego::EYE_HEIGHT,
    );
    let known = regions::regions(replay);
    let world = impact_point(
        beat,
        Vec3::ZERO,
        replay,
        fog,
        &known,
        replay.frame(tick),
        &anchors,
    );
    (aim, eye, world)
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
            if beat.observed_gather() {
                return frozen_gather_site(replay, beat, Some(fog), tick, ego);
            }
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
            crate::art::station_layout::inputs(replay)
                .filter(|layout| layout.zone == outpost.id)
                .map(|layout| layout.bays[beat.agent % 4].contact)
                .or_else(|| anchors.work_panel())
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
            if beat.observed_gather() {
                return frozen_gather_site(replay, beat, Some(fog), frame.tick as f32, false);
            }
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
                if let Some(layout) = crate::art::station_layout::inputs(replay)
                    && regions::region_known(fog, layout.zone)
                {
                    let front = if beat.kind == BeatKind::Deposit {
                        CRATE_FRONT
                    } else {
                        GLOVE_FRONT
                    };
                    let bay = &layout.bays[beat.agent % 4];
                    return Some(bay.contact + bay.outward.extend(0.0).xzy() * front);
                }
                station_anchor(anchors, beat.kind)
            } else {
                Some(at + Vec3::new(3.0, 2.5, 3.0))
            }
        }
        BeatKind::Repel => {
            let p = Vec2::new(at.x, at.z);
            let target = signal_target(replay, beat, frame, fog, p)?;
            let mut q = Vec2::new(target.x, target.y);
            if !fog.on || fog.hidden_fauna.is_empty() {
                q += crate::art::places::offset(replay, target.id, q, frame.tick as f32);
            }
            let ground = Vec3::new(q.x, visible_ground_height(q, known, replay), q.y);
            Some(fauna_contact(&target.kind, ground, at + Vec3::Y * 5.0))
        }
    }
}

/// The animal a signal was sent at, now or where it was last seen. A leviathan
/// can leave as a signal lands or while one is still on its way to it. A signal
/// that had not left the hand by then has nothing to hit.
fn signal_target<'a>(
    replay: &'a crate::replay::Replay,
    beat: &Beat,
    frame: &'a Frame,
    fog: &FogView,
    from: Vec2,
) -> Option<&'a crate::replay::FaunaFrame> {
    let nearest = |frame: &'a Frame| {
        frame
            .fauna
            .iter()
            .filter(|f| !fog.fauna_hidden(f.id) && f.zone == beat.zone)
            .min_by(|a, b| {
                Vec2::new(a.x, a.y)
                    .distance_squared(from)
                    .total_cmp(&Vec2::new(b.x, b.y).distance_squared(from))
            })
    };
    let frames = &replay.frames;
    let sent = frames.partition_point(|f| f.tick < beat.frame_tick);
    let now = frames.partition_point(|f| f.tick <= frame.tick);
    let before = sent.checked_sub(1).and_then(|i| frames.get(i));
    let ended = before.zip(frames.get(sent)).filter(|_| beat.landed);
    let driven_off = ended.and_then(|(before, after)| {
        before.fauna.iter().find(|f| {
            f.zone == beat.zone
                && !fog.fauna_hidden(f.id)
                && after
                    .events
                    .iter()
                    .any(|e| crate::art::beasts::repel_matches(e, f, before.tick, after.tick))
        })
    });
    let id = driven_off
        .or_else(|| nearest(frames.get(sent)?))
        .or_else(|| nearest(frame))?
        .id;
    let seen = |frame: &'a Frame| frame.fauna.iter().find(|f| f.id == id);
    seen(frame).or_else(|| {
        let last = frames[..now].iter().rposition(|f| seen(f).is_some())?;
        let left = frames.get(last + 1)?.tick as f32;
        let in_flight = beat.start + IMPACT * beat.length <= left;
        (driven_off.is_some() || in_flight).then(|| seen(&frames[last]))?
    })
}

/// How far the fingertips, and the crate in the hand, reach past the point the
/// hand is sent to, in world units. They meet a panel, not the palm.
pub(super) const GLOVE_FRONT: f32 = 1.3;
pub(super) const CRATE_FRONT: f32 = 2.3;

/// A pulse meets the mantle. The larger clearance used by the camera
/// includes the fins and would stop the pulse in open air. At the center
/// of the rig the mantle is about 16 model units wide on each side and
/// 10 below the origin. Allow two more units for the moving underside.
pub fn fauna_contact(kind: &str, ground: Vec3, source: Vec3) -> Vec3 {
    let (lift, radius) = fauna_body(kind);
    let center = ground + Vec3::Y * lift;
    let axes = if kind == "leviathan" {
        Vec3::new(16.0, 12.0, 24.0) * crate::art::iso_world::LEVIATHAN_MODEL_SCALE
    } else {
        Vec3::splat(radius)
    };
    // Point on the ellipsoid whose outward normal faces the scientist.
    center + axes * (axes * (source - center)).normalize_or_zero()
}

/// Center above ground and conservative clearance in world units.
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
    look: Option<Res<'w, crate::ego::EgoLook>>,
    probe: Option<Res<'w, crate::ego::EgoAt>>,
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

    fn eye(
        &self,
        replay: &ReplayRes,
        fog: &FogView,
        anchors: &StationAnchors,
        k: usize,
        tick: f32,
        seconds: f32,
    ) -> Option<Transform> {
        crate::ego::presented_eye_pose(
            replay,
            Some(fog),
            self.fog.history(Some(fog)),
            Some(anchors),
            k,
            tick,
            seconds,
            self.aspect(),
            self.window.single().map_or(720.0, |window| window.height()),
            self.probe.as_deref(),
            self.look.as_deref(),
        )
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
                if let Some(layout) = crate::art::station_layout::inputs(replay)
                    && regions::region_known(fog, layout.zone)
                {
                    return Some(layout.bays[beat.agent % 4].contact);
                }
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
                // A canister seen leaving the pack goes to the door in the
                // suit's hand (`bones::reach_arms`). A second piece flying
                // beside it would start inside the body.
                if beat.handoff.is_some() {
                    return;
                }
                // Goods not seen on the pack arc to the door, then one ring.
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

pub(super) fn ring(
    buffer: &mut FxBuffer,
    since: f32,
    at: Vec3,
    color: LinearRgba,
    from: f32,
    to: f32,
) {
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
pub(super) fn sparks(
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

/// Save both headings. Repeatedly undoing a pose with the inverse rotation
/// rounds the result differently depending on the number of warm-up frames.
#[derive(Component, Clone, Copy)]
pub(super) struct BeatPose {
    base: Quat,
    rotation: Quat,
}

/// The whole suit's lean for a beat at progress `u`, toward the work at
/// `target`. The squash is not applied: a non-uniform scale on the suit root
/// shears the skinned rig under it.
fn lean_toward(kind: BeatKind, u: f32, suit: &Transform, target: Vec3) -> Quat {
    let (lean, _squash, _hop) = pose(kind, u);
    if !matches!(kind, BeatKind::Gather | BeatKind::Deposit) {
        return Quat::from_rotation_x(lean);
    }
    // Shift weight toward the actual work point as the hands arrive.
    // Keep a rear target from spinning the suit through half a turn.
    let local = suit.rotation.inverse() * (target - suit.translation);
    let toward = Vec3::new(local.x, 0., local.z).normalize_or_zero();
    let face = local.x.atan2(local.z.max(0.1)).clamp(-0.8, 0.8);
    let weight = crate::art::motion_plan::reach_weight(u);
    if matches!(kind, BeatKind::Gather) {
        // On one knee already: a lean about the feet would lift it.
        return Quat::from_rotation_y(face * weight);
    }
    Quat::from_scaled_axis(Vec3::Y.cross(toward) * (0.20 * weight))
        * Quat::from_rotation_y(face * weight)
        * Quat::from_rotation_x(lean * (1. - weight))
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
    poses
        .0
        .resize(replay.episode.agent_count, [None; EASE_STEPS]);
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
    let player_hand = seat.as_ref().is_some_and(|seat| !seat.0.read_only);
    let controlled = seat
        .as_ref()
        .and_then(|s| s.0.hello.as_ref()?.controller.as_ref())
        .map_or(&[][..], |controller| controller.scientists.as_slice());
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
        // Keep a new heading from update_world. Otherwise restore the exact
        // heading the suit had before the previous frame's lean.
        if let Some(previous) = pose_state.as_deref()
            && t.rotation == previous.rotation
        {
            t.rotation = previous.base;
        }
        let base = t.rotation;
        // The rig's height is never squashed, so x is the actor scale.
        let scale = t.scale.x;
        // Emit a beat's effects and tell where it lands.
        let mut play = |beat: &Beat, u: f32| {
            let p = replay.agent_position(k, pb.tick)?;
            let render = crate::agents::visual_position(&replay, &fog, k, pb.tick, p);
            if !beat.visible_to(seat, controlled, &fog, render) {
                return None;
            }
            let foot = Vec3::new(
                render.x,
                visible_ground_height(render, &known, &replay),
                render.y,
            );
            let hand = foot + Vec3::Y * 0.9 * scale;
            // In first person the body is hidden: the effects start at the
            // view-model's tool tip and land at the work site in view.
            let eye = (eye_of == Some(k))
                .then(|| ego.eye(&replay, &fog, &anchors, k, pb.tick, clock.t))
                .flatten();
            let target = match eye {
                Some(eye) => ego_impact_point(beat, eye, &replay, &fog, &known, frame, &anchors),
                None => impact_point(beat, foot, &replay, &fog, &known, frame, &anchors),
            }?;
            let hand = eye.map_or(hand, |eye| {
                let local = if player_hand {
                    crate::ego::view_model_reach_player(
                        beat.kind,
                        u,
                        crate::ego::view_model_raise(&replay, k, pb.tick, u),
                        crate::ego::work_settled(&replay, k, pb.tick),
                        ego.vfov(),
                        ego.aspect(),
                        eye,
                        Some(target),
                    )
                } else {
                    crate::ego::view_model_reach(
                        beat.kind,
                        u,
                        crate::ego::view_model_raise(&replay, k, pb.tick, u),
                        crate::ego::work_settled(&replay, k, pb.tick),
                        ego.vfov(),
                        ego.aspect(),
                        eye,
                        Some(target),
                    )
                };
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
            if eye.is_some() && beat.kind == BeatKind::Deposit && u < IMPACT {
                // The glove itself carries the goods to the door.
                buffer.particles.truncate(first);
            }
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
            if eye.is_some() && beat.kind == BeatKind::Gather && !beat.observed_from_frame {
                // The own gather's sparks, timed to the beat's impact
                // (`gather_bursts` leaves the eye's own scientist out),
                // at the eye's scale.
                let since = (u - IMPACT) * beat.kind.seconds();
                let seed = beat.event_tick as u32 ^ (k as u32).wrapping_mul(0x51ed_270b);
                gather_burst_at(
                    &mut buffer,
                    seed,
                    since,
                    target,
                    1.0,
                    EGO_GATHER_SU,
                    Struck::of(beat.lane),
                );
            }
            Some((target, eye.is_some()))
        };
        for (beat, u) in table.earlier_signals(k, pb.tick) {
            play(beat, u);
        }
        let played = table
            .active(k, pb.tick)
            .and_then(|(beat, u)| play(beat, u).map(|at| (beat, at)));
        // The suit is posed as at the moment it is drawn at, which is just
        // before a jump while it fades out.
        let now = crate::art::presence::shown(&replay, k, pb.tick).map_or(pb.tick, |s| s.tick);
        let first = crate::art::presence::since(&replay, k, now);
        // The beat posed at `tick` and where it lands. A scientist already
        // walking on keeps its stride: the pose only plays while it stands.
        let gesture = |tick: f32| {
            let (beat, u) = table.active(k, tick)?;
            let frame = replay.try_frame(tick)?;
            if frame
                .agents
                .get(k)
                .is_some_and(|a| verb(&a.action) == "move")
            {
                return None;
            }
            if let Some((active, (target, _))) = played
                && active.start == beat.start
                && active.kind == beat.kind
            {
                return Some((beat, u, target));
            }
            let p = replay.agent_position(k, tick)?;
            let render = crate::agents::visual_position(&replay, &fog, k, tick, p);
            if !beat.visible_to(seat, controlled, &fog, render) {
                return None;
            }
            let ground = visible_ground_height(render, &known, &replay);
            let foot = Vec3::new(render.x, ground, render.y);
            let target = impact_point(beat, foot, &replay, &fog, &known, frame, &anchors)?;
            Some((beat, u, target))
        };
        let step = super::bones::EASE_SECONDS * clock.rate / EASE_STEPS as f32;
        // Twice the ease: a gesture seen in the first half may have begun in
        // the second.
        let past: [_; 2 * EASE_STEPS] =
            std::array::from_fn(|i| gesture((now - i as f32 * step).max(first)));
        let recent = &past[..EASE_STEPS];
        if let Some(slot) = poses.0.get_mut(k) {
            *slot = std::array::from_fn(|i| recent[i].map(|(beat, u, _)| (beat.kind, u)));
        }
        if let Some((beat, _, target)) = recent[0]
            && let Some(slot) = targets.as_deref_mut().and_then(|t| t.0.get_mut(k))
        {
            *slot = Some((beat.kind, beat.event_tick, target));
        }
        // The hands go to the work, peaking at the impact, and let go of it
        // over a moment when it is cut short. The eye's own suit is not
        // drawn, so it does not reach.
        if eye_of != Some(k)
            && let Some(slot) = reaches.0.get_mut(k)
        {
            for (i, (beat, u, target)) in recent.iter().enumerate().filter_map(|(i, g)| {
                let (beat, u, target) = (*g)?;
                crate::art::motion_plan::reaches(beat.kind).then_some((i, (beat, u, target)))
            }) {
                // How long it had been seen by then: work first seen partway
                // through eases in too.
                let seen = past[i..i + EASE_STEPS]
                    .iter()
                    .flatten()
                    .filter(|(b, ..)| b.start == beat.start && b.kind == beat.kind)
                    .count() as f32
                    / EASE_STEPS as f32;
                let seen = seen * seen * (3.0 - 2.0 * seen);
                let weight = crate::art::motion_plan::reach_weight(u)
                    * seen
                    * (1.0 - i as f32 / EASE_STEPS as f32);
                if slot.is_none_or(|reach: super::bones::Reach| weight > reach.weight) {
                    *slot = Some(super::bones::Reach {
                        kind: beat.kind,
                        target,
                        weight,
                        cargo: beat.handoff.filter(|_| i == 0).map(|slot| {
                            (
                                slot,
                                seen * crate::art::motion_plan::cargo_to_hand(beat.kind, u),
                            )
                        }),
                        lift: 0.0,
                    });
                }
            }
        }
        // A builder holds the scaffold's rail and works on it with the right
        // hand, which comes down with each strike's sparks (`work_beats`).
        if eye_of != Some(k)
            && let Some(slot) = reaches.0.get_mut(k)
            && slot.is_none()
        {
            let ahead = crate::art::motion_plan::may_look_ahead(&fog);
            let at = |i: usize| {
                let tick = (now - i as f32 * step).max(first);
                if !crate::art::iso_world::building(&replay, k, tick, ahead) {
                    return None;
                }
                let p = replay.agent_position(k, tick)?;
                let from = crate::agents::visual_position(&replay, &fog, k, tick, p);
                crate::art::presentation::builders_hold(&replay, k, tick, from)
            };
            let held: [_; EASE_STEPS] = std::array::from_fn(at);
            if let Some((hold, height)) = held.iter().flatten().next().copied() {
                let seen = held.iter().flatten().count() as f32 / EASE_STEPS as f32;
                let ground = visible_ground_height(hold, &known, &replay);
                *slot = Some(super::bones::Reach {
                    kind: BeatKind::Gather,
                    target: Vec3::new(hold.x, ground + height, hold.y),
                    weight: seen * seen * (3.0 - 2.0 * seen),
                    cargo: None,
                    lift: strike_lift(clock.t),
                });
            }
        }
        if recent.iter().any(Option::is_some) {
            let mut mean = Vec4::ZERO;
            for gesture in recent {
                let lean = gesture.map_or(Quat::IDENTITY, |(beat, u, target)| {
                    lean_toward(beat.kind, u, &t, target)
                });
                mean += Vec4::from(lean);
            }
            t.rotation *= Quat::from_vec4(mean).normalize();
        }
        let written = BeatPose {
            base,
            rotation: t.rotation,
        };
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

    /// The knee and both feet stay on the ground: a gather only turns the
    /// suit toward its work.
    #[test]
    fn a_gather_leans_no_whole_suit() {
        for i in 0..=50 {
            for target in [Vec3::new(4.0, 1.0, 8.0), Vec3::new(-6.0, 0.0, 3.0)] {
                let turn = lean_toward(
                    BeatKind::Gather,
                    i as f32 / 50.0,
                    &Transform::default(),
                    target,
                );
                assert!((turn * Vec3::Y).distance(Vec3::Y) < 1e-5, "{i} {target}");
            }
        }
    }

    #[test]
    fn a_crewmates_landed_signal_flies_at_once_and_is_drawn() {
        let mut fog = FogView::default();
        let mut table = BeatTable::default();
        let mut landed = frame(100, Some(100), "repel");
        landed.agents[0].signal_observed = true;
        table.push(&EpisodeInfo::default(), &MapData::default(), &landed);
        assert!(table.active(0, 99.0).is_none(), "not before it is seen");
        let (pulse, u) = table.active(0, 100.0).unwrap();
        assert!((u - IMPACT).abs() < 0.01, "{u}");
        assert!(pulse.visible_to(Some(2), &[2], &fog, Vec2::ZERO));
        fog.on = true;
        fog.dimmed_agents.insert(0);
        assert!(!pulse.visible_to(Some(2), &[2], &fog, Vec2::ZERO));
    }

    #[test]
    fn a_signal_in_flight_keeps_its_leviathan_when_it_leaves() {
        let animal = |id, kind: &str, x| crate::replay::FaunaFrame {
            id,
            kind: kind.into(),
            x,
            zone: Some(3),
            ..default()
        };
        let mut sent = frame(100, Some(100), "repel");
        sent.agents[0].zone = Some(3);
        sent.agents[0].signal_observed = true;
        sent.fauna = vec![animal(7, "leviathan", 40.0), animal(8, "grazer", -90.0)];
        let mut moved = sent.clone();
        moved.tick = 104;
        moved.fauna[0].x = 44.0;
        let mut gone = moved.clone();
        gone.tick = 108;
        gone.fauna.remove(0);
        let mut replay = crate::replay::Replay::default();
        replay.register::<BeatTable>();
        for frame in [sent, moved, gone] {
            replay.push_frame(frame);
        }
        let beat = &replay.table::<BeatTable>().unwrap().all(0)[0];
        for (tick, x) in [(100.0, 40.0), (105.0, 44.0), (109.0, 44.0)] {
            let now = replay.try_frame(tick).unwrap();
            let target = signal_target(&replay, beat, now, &FogView::default(), Vec2::ZERO);
            assert_eq!(target.map(|f| (f.id, f.x)), Some((7, x)), "tick {tick}");
        }
    }

    #[test]
    fn a_signal_not_yet_sent_when_the_leviathan_leaves_hits_nothing() {
        let leviathan = crate::replay::FaunaFrame {
            id: 7,
            kind: "leviathan".into(),
            zone: Some(3),
            ..default()
        };
        // The player starts again, and the crew drives it off meanwhile.
        for began in [104, 108] {
            let mut replay = crate::replay::Replay::default();
            replay.register::<BeatTable>();
            for tick in [100, 104, 108] {
                let mut f = frame(tick, (tick >= began).then_some(began), "repel");
                f.agents[0].zone = Some(3);
                f.agents[0].last_result = Some("pending".into());
                if tick < 108 {
                    f.fauna = vec![leviathan.clone()];
                } else {
                    f.events = vec![crate::replay::EventFrame {
                        text: String::new(),
                        kind: Some("leviathan_repelled".into()),
                        effect: None,
                        tick: Some(108),
                        zones: vec![3],
                        fauna: None,
                    }];
                }
                replay.push_frame(f);
            }
            let beat = &replay.table::<BeatTable>().unwrap().all(0)[0];
            let target = |tick| {
                let now = replay.try_frame(tick).unwrap();
                signal_target(&replay, beat, now, &FogView::default(), Vec2::ZERO)
            };
            assert!(began == 108 || target(105.0).is_some());
            assert!(target(109.0).is_none(), "began at {began}");
        }
    }

    #[test]
    fn the_last_signal_aims_where_the_leviathan_was() {
        let leviathan = crate::replay::FaunaFrame {
            id: 7,
            kind: "leviathan".into(),
            x: 40.0,
            zone: Some(3),
            ..default()
        };
        let mut before = frame(99, None, "");
        before.fauna = vec![leviathan];
        let mut after = frame(100, Some(100), "repel");
        after.agents[0].zone = Some(3);
        after.events = vec![crate::replay::EventFrame {
            text: String::new(),
            kind: Some("leviathan_repelled".into()),
            effect: None,
            tick: Some(100),
            zones: vec![3],
            fauna: None,
        }];
        let mut replay = crate::replay::Replay::default();
        replay.register::<BeatTable>();
        replay.push_frame(before);
        replay.push_frame(after);
        let aim = |replay: crate::replay::Replay| {
            let replay = ReplayRes(replay);
            let beat = replay.table::<BeatTable>().unwrap().all(0)[0].clone();
            let now = replay.try_frame(101.0).unwrap();
            let anchors = StationAnchors::default();
            impact_point(
                &beat,
                Vec3::ZERO,
                &replay,
                &FogView::default(),
                &[],
                now,
                &anchors,
            )
        };
        assert!(aim(replay.clone()).unwrap().x > 10.0);
        replay.frames[1].events.clear();
        assert!(aim(replay).is_none(), "it left on its own");
    }

    #[test]
    fn changing_scientists_keeps_only_owned_visible_pulses() {
        let mut fog = FogView::default();
        let mut table = BeatTable::default();
        let mut first = frame(100, Some(100), "repel");
        first.agents[0].action = "repel".into();
        first.agents[0].own_action_observed = true;
        first.agents[0].last_result = Some("pending".into());
        table.push(&EpisodeInfo::default(), &MapData::default(), &first);
        let (pulse, _) = table.active(0, 100.0).unwrap();
        assert!(pulse.visible_to(Some(2), &[0, 2], &fog, Vec2::ZERO));
        assert!(!pulse.visible_to(Some(2), &[2], &fog, Vec2::ZERO));
        let mut unknown = pulse.clone();
        unknown.observed_from_frame = false;
        assert!(!unknown.visible_to(Some(2), &[0, 2], &fog, Vec2::ZERO));
        fog.on = true;
        fog.dimmed_agents.insert(0);
        assert!(!pulse.visible_to(Some(2), &[0, 2], &fog, Vec2::ZERO));
    }

    #[test]
    fn paired_signals_reach_distinct_points_on_the_mantle() {
        let ground = Vec3::new(47.0, 4.5, 179.0);
        let source = |side| ground + Vec3::new(side, 5.0, side);
        let left = fauna_contact("leviathan", ground, source(-5.0));
        let right = fauna_contact("leviathan", ground, source(5.0));
        let depth = ground.y + crate::art::iso_world::LEVIATHAN_HOVER - left.y;
        assert!((7.0..10.0).contains(&depth));
        assert!(left.x < ground.x && right.x > ground.x);
        assert!(left.distance(right) > 4.0);
    }

    #[test]
    fn queued_work_cannot_start_after_departure_or_repel() {
        let bytes = include_bytes!("../../tests/art_fixtures/art_fauna.thawrec");
        let mut replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        replay.register::<BeatTable>();
        let table = replay.table::<BeatTable>().unwrap();
        for (tick, kind) in [(2718.6, BeatKind::Process), (2757.84, BeatKind::Gather)] {
            let stale = table
                .all(1)
                .iter()
                .find(|b| b.kind == kind && (b.start + IMPACT * b.length - tick).abs() < 0.01)
                .unwrap();
            assert!(table.queued_preempted(1, stale, tick));
            assert!(
                table
                    .first_person_active(1, tick)
                    .is_none_or(|(b, _)| b.kind != kind)
            );
            assert!(
                !table
                    .first_person_weighted(1, tick, 20.0, 20.0)
                    .any(|(b, _)| b == stale)
            );
            let mut prefix = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
            prefix.frames.retain(|f| f.tick as f32 <= tick);
            prefix.register::<BeatTable>();
            assert_eq!(
                table.first_person_active(1, tick),
                prefix
                    .table::<BeatTable>()
                    .unwrap()
                    .first_person_active(1, tick)
            );
        }
        assert!(
            table.events.iter().any(|(agent, b)| *agent == 1
                && b.kind == BeatKind::Process
                && b.event_tick == 2685),
            "canceling a stale pose must retain the actual processing result"
        );
    }

    #[test]
    fn a_future_departure_cannot_cancel_an_earlier_queue_query() {
        let bytes = include_bytes!("../../tests/art_fixtures/art_fauna.thawrec");
        let mut replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        replay.register::<BeatTable>();
        let table = replay.table::<BeatTable>().unwrap();
        let beat = table
            .all(1)
            .iter()
            .find(|b| {
                b.kind == BeatKind::Process && (b.start + IMPACT * b.length - 2718.6).abs() < 0.01
            })
            .unwrap();
        assert!(!table.queued_preempted(1, beat, 2685.0));
        assert!(table.queued_preempted(1, beat, 2689.0));
        let mut prefix = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        prefix.frames.retain(|f| f.tick <= 2685);
        prefix.register::<BeatTable>();
        assert_eq!(
            table.first_person_active(1, 2685.0),
            prefix
                .table::<BeatTable>()
                .unwrap()
                .first_person_active(1, 2685.0)
        );
    }

    #[test]
    fn a_late_seat_handoff_preserves_the_earlier_work_and_camera_prefix() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut table = BeatTable::default();
        let mut pending = frame(100, Some(100), "process");
        pending.agents[0].own_action_observed = true;
        pending.agents[0].own_work_pending = true;
        pending.agents[0].action = "process".into();
        pending.agents[0].last_result = Some("pending".into());
        table.push(&info, &map, &pending);
        let mut done = frame(300, Some(300), "process");
        done.agents[0].own_action_observed = true;
        done.agents[0].action = "idle".into();
        table.push(&info, &map, &done);
        let prefix = table.clone();
        assert_eq!(prefix.active(0, 305.0).unwrap().0.kind, BeatKind::Process);

        let mut deposit = frame(310, Some(301), "deposit");
        deposit.agents[0].own_action_observed = true;
        deposit.agents[0].action = "idle".into();
        table.push(&info, &map, &deposit);
        for half_tick in 600..620 {
            let tick = half_tick as f32 * 0.5;
            assert_eq!(prefix.active(0, tick), table.active(0, tick));
            assert_eq!(
                prefix.weighted(0, tick, 7.0, 13.0).collect::<Vec<_>>(),
                table.weighted(0, tick, 7.0, 13.0).collect::<Vec<_>>()
            );
            assert_eq!(
                prefix.work_weight(0, tick, 10.0),
                table.work_weight(0, tick, 10.0)
            );
        }
        assert_eq!(table.active(0, 310.0).unwrap().0.kind, BeatKind::Deposit);
        table.truncate_from(310);
        assert_eq!(prefix.active(0, 305.0), table.active(0, 305.0));
    }

    #[test]
    fn finite_seat_receipts_wait_for_observation_without_changing_spectator_timing() {
        for action in ["gather", "process", "deposit", "repel"] {
            let info = EpisodeInfo::default();
            let map = MapData::default();
            let mut receipt = frame(310, Some(301), action);
            receipt.agents[0].action = "idle".into();
            let mut spectator = BeatTable::default();
            spectator.push(&info, &map, &receipt);
            assert!(spectator.active(0, 305.0).is_some());

            receipt.agents[0].own_action_observed = true;
            let mut seat = BeatTable::default();
            seat.push(&info, &map, &receipt);
            assert!(seat.active(0, 305.0).is_none());
            assert_eq!(seat.weighted(0, 305.0, 5.0, 10.0).count(), 0);
            assert_eq!(seat.work_weight(0, 305.0, 10.0), 0.0);
            assert!(seat.active(0, 310.0).is_some());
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
        assert!(table.work[0].is_empty());
        assert_eq!(table.all(0).len(), 2);
        assert_eq!(table.active(0, 116.0).unwrap().0.kind, BeatKind::Process);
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
        assert!(table.work[0].is_empty());
        assert_eq!(table.all(0).len(), 2, "rewind restores the start history");
        assert_eq!(table.active(0, 206.0).unwrap().0.kind, BeatKind::Deposit);
    }

    #[test]
    fn pending_work_holds_contact_without_inventing_a_completion() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        for kind in [BeatKind::Gather, BeatKind::Process] {
            let mut table = BeatTable::default();
            let action = if kind == BeatKind::Gather {
                "gather"
            } else {
                "process"
            };
            let mut observed = frame(100, Some(100), action);
            observed.agents[0].own_work_pending = true;
            observed.agents[0].action = action.into();
            observed.agents[0].last_result = Some("pending".into());
            observed.agents[0].carrying = vec!["cryo_crystal x1".into()];
            table.push(&info, &map, &observed);
            for tick in 101..300 {
                observed.tick = tick;
                observed.agents[0].last_tick = Some(tick);
                table.push(&info, &map, &observed);
                let (beat, u) = table.active(0, tick as f32).unwrap();
                assert_eq!(
                    beat.event_tick, 100,
                    "pending updates must not restart the gesture"
                );
                assert_eq!(beat.kind, kind);
                assert!(u <= HOLD_END);
            }
            assert_eq!(table.work[0].len(), 1);
            assert!(
                table.events.is_empty(),
                "pending is no successful extraction or output"
            );
            assert_eq!(table.active(0, 299.0).unwrap().1, HOLD_END);
            assert_eq!(table.work_weight(0, 299.0, 10.0), 1.0);

            observed.tick = 300;
            observed.agents[0].last_tick = Some(300);
            observed.agents[0].action = "idle".into();
            observed.agents[0].last_result = Some("success".into());
            observed.agents[0].carrying = vec!["fuel_rod x1".into()];
            table.push(&info, &map, &observed);
            assert_eq!(table.events.len(), 1);
            assert!(table.events[0].1.result);
            assert_eq!(table.active(0, 300.0).unwrap().1, HOLD_END);
            assert!(table.active(0, 310.0).unwrap().1 > HOLD_END);
            assert!(table.active(0, 400.0).is_none());
            assert!(
                table.all(0).is_empty(),
                "completion must not restart the full work pose"
            );

            let mut deposit = frame(301, Some(301), "deposit");
            deposit.agents[0].action = "idle".into();
            table.push(&info, &map, &deposit);
            assert_eq!(table.active(0, 301.0).unwrap().0.kind, BeatKind::Deposit);
        }
    }

    #[test]
    fn later_work_outcomes_preserve_prefix_poses_and_rewind() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut table = BeatTable::default();
        let mut pending = frame(110, Some(100), "process");
        pending.agents[0].own_work_pending = true;
        pending.agents[0].action = "process".into();
        pending.agents[0].last_result = Some("pending".into());
        table.push(&info, &map, &pending);
        let prefix = table.clone();
        assert!(
            table.active(0, 109.0).is_none(),
            "a late first observation cannot create past work"
        );

        let mut complete = pending.clone();
        complete.tick = 300;
        complete.agents[0].last_tick = Some(300);
        complete.agents[0].last_result = Some("success".into());
        complete.agents[0].action = "idle".into();
        table.push(&info, &map, &complete);
        for half_tick in 200..600 {
            let tick = half_tick as f32 * 0.5;
            assert_eq!(prefix.active(0, tick), table.active(0, tick));
            assert_eq!(
                prefix.work_weight(0, tick, 10.0),
                table.work_weight(0, tick, 10.0)
            );
            assert_eq!(
                prefix.weighted(0, tick, 5.0, 20.0).collect::<Vec<_>>(),
                table.weighted(0, tick, 5.0, 20.0).collect::<Vec<_>>()
            );
        }
        table.truncate_from(300);
        assert_eq!(prefix.active(0, 350.0), table.active(0, 350.0));
        assert!(table.work[0][0].end.is_none());
        table.push(&info, &map, &complete);
        assert!(table.active(0, 400.0).is_none());
        assert_eq!(table.events.len(), 1);
    }

    #[test]
    fn interrupted_work_recovers_and_a_new_target_uses_its_own_surface() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut table = BeatTable::default();
        let mut pending = frame(100, Some(100), "gather");
        pending.agents[0].own_work_pending = true;
        pending.agents[0].last_result = Some("pending".into());
        table.push(&info, &map, &pending);
        let mut another = pending.clone();
        another.tick = 150;
        another.agents[0].last_tick = Some(150);
        another.agents[0].target = Some("node 4".into());
        table.push(&info, &map, &another);
        assert_eq!(table.active(0, 151.0).unwrap().0.node, Some(4));
        assert_eq!(table.work[0][0].end.unwrap().tick, 150);
        let mut started = another.clone();
        started.tick = 160;
        started.agents[0].last_tick = Some(160);
        started.agents[0].last_result = Some("started".into());
        started.agents[0].target = Some("node 5".into());
        table.push(&info, &map, &started);
        assert_eq!(table.active(0, 161.0).unwrap().0.node, Some(5));
        let mut canceled = started.clone();
        canceled.tick = 200;
        canceled.agents[0].last_tick = Some(200);
        canceled.agents[0].last_result = Some("canceled".into());
        canceled.agents[0].action = "idle".into();
        table.push(&info, &map, &canceled);
        assert!(table.active(0, 200.0).is_some());
        assert!(table.active(0, 300.0).is_none());
        assert_eq!(table.work_weight(0, 220.0, 10.0), 0.0);
        assert_eq!(
            table.events.len(),
            1,
            "only the observed start emits an event"
        );
        assert!(
            !table.events[0].1.result,
            "cancellation must not produce output effects"
        );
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
    fn a_late_start_receipt_does_not_restart_pending_work() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut table = BeatTable::default();
        let mut observed = frame(100, Some(100), "process");
        observed.agents[0].own_work_pending = true;
        observed.agents[0].action = "process".into();
        observed.agents[0].last_result = Some("pending".into());
        table.push(&info, &map, &observed);
        observed.tick = 110;
        observed.agents[0].last_tick = Some(110);
        observed.agents[0].last_result = Some("started".into());
        table.push(&info, &map, &observed);
        assert_eq!(table.work[0].len(), 1);
        assert!(table.all(0).is_empty());
        assert_eq!(table.active(0, 111.0).unwrap().0.start, 100.0);
    }

    #[test]
    fn early_interruption_releases_without_reaching_the_impact() {
        let info = EpisodeInfo::default();
        let map = MapData::default();
        let mut table = BeatTable::default();
        let mut observed = frame(100, Some(100), "gather");
        observed.agents[0].own_work_pending = true;
        observed.agents[0].last_result = Some("pending".into());
        table.push(&info, &map, &observed);
        let before = table.active(0, 109.0).unwrap().1;
        observed.tick = 110;
        observed.agents[0].last_tick = Some(110);
        observed.agents[0].last_result = Some("canceled".into());
        observed.agents[0].action = "idle".into();
        table.push(&info, &map, &observed);
        let at_end = table.active(0, 110.0).unwrap().1;
        assert!(at_end > before && at_end < IMPACT);
        for tick in 111..120 {
            assert!(table.active(0, tick as f32).unwrap().1 < at_end);
        }
        assert!(table.active(0, 120.0).is_none());
        assert!(table.events.is_empty());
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

    /// The largest change in one tick of the root's turn, the right arm's
    /// bend and the reach, over ticks 100 to 180.
    fn largest_steps(world: &mut World, suit: Entity) -> [f32; 3] {
        use super::super::bones::{BeatPoses, Bone, Reaches, eased_bend};
        let mut most = [0f32; 3];
        let mut last: Option<(Quat, f32, f32)> = None;
        for tick in 100..=180 {
            world.resource_mut::<Playback>().tick = tick as f32;
            world.get_mut::<Transform>(suit).unwrap().rotation = Quat::IDENTITY;
            state(world, suit);
            let now = (
                world.get::<Transform>(suit).unwrap().rotation,
                eased_bend(&world.resource::<BeatPoses>().0[0], Bone::UpperArmR),
                world.resource::<Reaches>().0[0].map_or(0.0, |r| r.weight),
            );
            if let Some(was) = last {
                most[0] = most[0].max(was.0.angle_between(now.0));
                most[1] = most[1].max((was.1 - now.1).abs());
                most[2] = most[2].max((was.2 - now.2).abs());
            }
            last = Some(now);
        }
        most
    }

    /// Give the test world a frame each tick, from (action, last action, its
    /// tick) at each tick, with a leviathan in the zone.
    fn act(world: &mut World, at: impl Fn(u64) -> (&'static str, &'static str, u64)) {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.map = world.resource::<ReplayRes>().map.clone();
        replay.register::<BeatTable>();
        for tick in 90..=190 {
            let (action, last, last_tick) = at(tick);
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(0),
                    action: action.into(),
                    target: Some("node 3".into()),
                    last: Some(last.into()),
                    last_result: Some("success".into()),
                    last_tick: Some(last_tick),
                    ..default()
                }],
                fauna: vec![crate::replay::FaunaFrame {
                    id: 1,
                    kind: "leviathan".into(),
                    zone: Some(0),
                    x: 20.0,
                    y: 5.0,
                    ..default()
                }],
                ..default()
            });
        }
        world.insert_resource(ReplayRes(replay));
    }

    #[test]
    fn a_gesture_cut_short_by_a_walk_lets_go_smoothly() {
        for (action, cut) in [("gather", 125), ("repel", 125), ("process", 130)] {
            let (mut w, suit) = world(100.0);
            act(&mut w, |tick| {
                let doing = if tick < cut { action } else { "move" };
                (doing, action, if tick < 104 { 90 } else { 104 })
            });
            let [turn, bend, reach] = largest_steps(&mut w, suit);
            // Turning back from the work, up to 0.8 rad, in nine ticks.
            assert!(turn < 0.12, "{action}: the suit tips {turn} in a tick");
            assert!(bend < 0.35, "{action}: the arm bends {bend} in a tick");
            assert!(reach < 0.25, "{action}: the reach moves {reach} in a tick");
        }
    }

    #[test]
    fn work_first_seen_partway_through_starts_smoothly() {
        for action in ["gather", "deposit", "process"] {
            let (mut w, suit) = world(100.0);
            // It finished at 104, but the view shows "move" until 116.
            act(&mut w, |tick| {
                let doing = if tick < 116 { "move" } else { "noop" };
                (doing, action, if tick < 104 { 90 } else { 104 })
            });
            let [turn, _, reach] = largest_steps(&mut w, suit);
            assert!(turn < 0.12, "{action}: the suit tips {turn} in a tick");
            assert!(reach < 0.25, "{action}: the reach moves {reach} in a tick");
        }
    }

    #[test]
    fn a_signal_already_sent_flies_on_under_the_next_gesture() {
        let (mut w, suit) = world(100.0);
        act(&mut w, |tick| {
            (
                "repel",
                "repel",
                if tick < 104 {
                    90
                } else if tick < 140 {
                    104
                } else {
                    140
                },
            )
        });
        let replay = w.resource::<ReplayRes>();
        let table = replay.table::<BeatTable>().unwrap();
        let beats = table.all(0).to_vec();
        let (first, next) = beats
            .iter()
            .zip(&beats[1..])
            .find(|(a, b)| b.start < a.start + a.length)
            .expect("two signals overlap");
        let tick = next.start + 1.0;
        let earlier: Vec<_> = table
            .earlier_signals(0, tick)
            .map(|(b, _)| b.start)
            .collect();
        assert_eq!(earlier, vec![first.start]);
        assert_eq!(
            table.earlier_signals(0, first.start + first.length).count(),
            0
        );
        w.resource_mut::<Playback>().tick = tick;
        state(&mut w, suit);
        assert!(!w.resource::<FxBuffer>().particles.is_empty());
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
#[cfg(test)]
pub fn gather_burst(buffer: &mut FxBuffer, seed: u32, since: f32, node: Vec3, fade: f32) {
    gather_burst_at(buffer, seed, since, node, fade, 18.6, Struck::Ore);
}

/// What a gather strikes, for its burst: ore throws hot sparks and rock
/// chips, crystal throws pale shards and glints, and flora gives up a
/// soft puff of spores with no spark at all.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Struck {
    Ore,
    Crystal,
    Flora,
}

impl Struck {
    /// From a resource type or a cargo lane.
    pub fn of(kind: &str) -> Self {
        match kind {
            "cryo_crystal" | "power" => Struck::Crystal,
            "xenoflora_sample" | "biofilter" => Struck::Flora,
            _ => Struck::Ore,
        }
    }
}

/// Lit crystal (#AECDCD) and the fungus cap (#CB8840), lifted for the
/// tonemapper like the dust tokens.
const SHARD: LinearRgba = LinearRgba::rgb(0.55, 0.82, 0.86);
const SPORE: LinearRgba = LinearRgba::rgb(0.78, 0.33, 0.07);
const ROCK_CHIP: LinearRgba = LinearRgba::rgb(0.30, 0.26, 0.21);

/// Chips thrown from a strike: a few tumbling pieces on short arcs.
#[allow(clippy::too_many_arguments)]
fn chips(
    buffer: &mut FxBuffer,
    seed: u32,
    flight: f32,
    alpha: f32,
    base: Vec3,
    su: f32,
    color: LinearRgba,
    count: u32,
) {
    for i in 0..count {
        let angle = hash3(seed, i, 61) * std::f32::consts::TAU;
        let reach = (0.25 + 0.3 * hash3(seed, i, 62)) * su;
        let out = ease_out(flight) * reach;
        let lift = (0.3 + 0.25 * hash3(seed, i, 63)) * su * (flight * std::f32::consts::PI).sin();
        buffer.particles.push(
            Particle::new(
                base + Vec3::new(angle.cos() * out, lift, angle.sin() * out),
                (0.07 + 0.05 * hash3(seed, i, 64)) * su,
                color.with_alpha(alpha),
                atlas::chip(seed.wrapping_add(i)),
            )
            .spin(flight * (4.0 + 6.0 * hash3(seed, i, 65))),
        );
    }
}

/// `gather_burst` with its sizes and reach in units of `su` (18.6, the
/// scientist's height, in the isometric cameras).
fn gather_burst_at(
    buffer: &mut FxBuffer,
    seed: u32,
    since: f32,
    node: Vec3,
    fade: f32,
    su: f32,
    struck: Struck,
) {
    const LIFE: f32 = 0.3;
    const FADE: f32 = 0.15;
    if !(0.0..LIFE).contains(&since) {
        return;
    }
    let count = 8 + (hash3(seed, 0, 99) * 3.0) as u32;
    let flight = since / LIFE;
    let alpha = (1.0 - ((since - (LIFE - FADE)) / FADE).clamp(0.0, 1.0)) * fade;
    let base = node + Vec3::Y * 0.3 * su;
    match struck {
        Struck::Ore => chips(buffer, seed, flight, alpha, base, su, ROCK_CHIP, 4),
        Struck::Crystal => {
            // Pale shards and a few glints off the facets; snow, not dust.
            chips(buffer, seed, flight, alpha, base, su, SHARD * 1.3, 7);
            for i in 0..5 {
                let angle = hash3(seed, i, 71) * std::f32::consts::TAU;
                let out = ease_out(flight) * (0.2 + 0.3 * hash3(seed, i, 72)) * su;
                let p = base + Vec3::new(angle.cos() * out, 0.2 * su * flight, angle.sin() * out);
                buffer.particles.push(
                    Particle::new(p, 0.16 * su, (ICE * 3.0).with_alpha(alpha), atlas::GLINT)
                        .glow(1.0),
                );
            }
            for i in 0..4 {
                let angle = hash3(seed, i, 73) * std::f32::consts::TAU;
                let p = node
                    + Vec3::new(angle.cos(), 0.0, angle.sin()) * (0.1 + 0.25 * flight) * su
                    + Vec3::Y * (0.15 + 0.2 * flight) * su;
                buffer.particles.push(
                    Particle::new(
                        p,
                        0.45 * su * (0.8 + 0.4 * flight),
                        SNOW_DUST.with_alpha(0.4 * (1.0 - flight) * fade),
                        atlas::dust(flight),
                    )
                    .spin(angle),
                );
            }
            return;
        }
        Struck::Flora => {
            // A soft orange puff of spores that lifts and drifts.
            for i in 0..9 {
                let angle = hash3(seed, i, 81) * std::f32::consts::TAU;
                let out = ease_out(flight) * (0.15 + 0.3 * hash3(seed, i, 82)) * su;
                let p = base
                    + Vec3::new(
                        angle.cos() * out,
                        (0.1 + 0.5 * flight) * su,
                        angle.sin() * out,
                    );
                buffer.particles.push(
                    Particle::new(
                        p,
                        (0.22 + 0.25 * flight) * su * (0.6 + 0.6 * hash3(seed, i, 83)),
                        SPORE.with_alpha(0.7 * alpha * (1.0 - 0.5 * flight)),
                        atlas::dust(flight),
                    )
                    .spin(angle),
                );
            }
            chips(buffer, seed, flight, alpha, base, su, SPORE * 1.2, 4);
            return;
        }
    }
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
#[allow(clippy::too_many_arguments)]
pub(super) fn gather_bursts(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
    ego: EgoView,
    anchors: Res<StationAnchors>,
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
    // Own successful contacts share the pose/audio schedule. Pending work
    // and a later current target cannot produce extraction effects.
    for contact in table.gather_contacts(pb.tick - window, pb.tick) {
        let k = contact.agent;
        if !contact.beat.burst
            || !contact.beat.result
            || !agent_visible(k, seat, &fog, replay.agent_position(k, pb.tick))
        {
            continue;
        }
        let Some(frame) = replay.try_frame(pb.tick) else {
            continue;
        };
        let Some(p) = replay.agent_position(k, pb.tick) else {
            continue;
        };
        let foot = Vec3::new(p.x, visible_ground_height(p, &known, &replay), p.y);
        let eye = (eye_of == Some(k))
            .then(|| ego.eye(&replay, &fog, &anchors, k, pb.tick, clock.t))
            .flatten();
        let target = match eye {
            Some(eye) => {
                ego_impact_point(&contact.beat, eye, &replay, &fog, &known, frame, &anchors)
            }
            None => impact_point(&contact.beat, foot, &replay, &fog, &known, frame, &anchors),
        };
        if let Some(target) = target {
            let seed = contact.beat.event_tick as u32 ^ (k as u32).wrapping_mul(0x51ed_270b);
            let since = (pb.tick - contact.tick) / clock.rate;
            gather_burst_at(
                &mut buffer,
                seed,
                since,
                target,
                1.0,
                if eye.is_some() { EGO_GATHER_SU } else { 18.6 },
                Struck::of(contact.beat.lane),
            );
        }
    }
    let mut seen = Vec::new();
    for (k, event) in table.recent(BeatKind::Gather, pb.tick, window) {
        // The eye's own gathers play their sparks from the beat.
        if !event.burst || eye_of == Some(k) || event.observed_from_frame {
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
        gather_burst_at(
            &mut buffer,
            seed,
            since,
            node,
            fade,
            18.6,
            Struck::of(&resource.resource_type),
        );
    }
}

/// Seconds between the strikes of a build or a repair.
pub const WORK_PERIOD: f32 = 0.7;
/// The strike lands this long into each period: the anticipation.
const WORK_WINDUP: f32 = 0.12;

/// How high a builder's right hand is over the rail, suit meters: on it as
/// the strike lands, drawn up after it and brought down faster.
fn strike_lift(t: f32) -> f32 {
    let u = ((t - WORK_WINDUP) / WORK_PERIOD).rem_euclid(1.0);
    let smooth = |x: f32| x * x * (3.0 - 2.0 * x);
    0.3 * if u < 0.65 {
        smooth(u / 0.65)
    } else {
        1.0 - smooth((u - 0.65) / 0.35)
    }
}

/// Where a scientist's build or repair lands in this view: the action's
/// installation if visible, else a recorded point or a step ahead.
pub(crate) fn work_site(
    replay: &ReplayRes,
    view: &crate::worldstate::View,
    fog: &FogView,
    k: usize,
    agent: &AgentFrame,
    here: Vec2,
    tick: f32,
) -> Vec2 {
    let recorded = view
        .open(tick)
        .and_then(|extras| extras.agents.get(k))
        .and_then(|extra| extra.target);
    if verb(&agent.action) == "build" {
        let kind = crate::adapter::snake_case(agent.target.as_deref().unwrap_or("field_station"));
        return crate::art::presentation::build_position(replay, recorded, here, &kind);
    }
    let named = replay
        .try_frame(tick)
        .and_then(|frame| crate::art::presentation::repair_site(replay, frame, fog, agent))
        .map(|s| {
            crate::art::presentation::structure_position(replay, Vec2::new(s.x, s.y), &s.kind)
        });
    named.or(recorded).unwrap_or(here + Vec2::new(6.0, 4.0))
}

/// The work beat of Build and Repair: while the action runs, one strike
/// every `WORK_PERIOD`, each a short windup, then sparks at the work with
/// a kick of dust (build, amber) or a ring on the ground (repair, ice).
/// The rhythm is the replay clock's, so pause and seek land on the same
/// strike.
pub(super) fn work_beats(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast {
        return;
    }
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let view = crate::worldstate::View::new(&replay, seat_frames.as_deref(), &fog);
    let mut known: Option<Vec<Region>> = None;
    for (k, agent) in frame.agents.iter().enumerate() {
        let work = verb(&agent.action);
        if work != "build" && work != "repair" {
            continue;
        }
        let here = replay.agent_position(k, pb.tick);
        if !agent_visible(k, seat, &fog, here) {
            continue;
        }
        let Some(here) = here else {
            continue;
        };
        let known = known.get_or_insert_with(|| {
            regions::regions(&replay)
                .into_iter()
                .filter(|r| regions::region_known(&fog, r.zone))
                .collect()
        });
        let at = work_site(&replay, &view, &fog, k, agent, here, pb.tick);
        let ground = Vec3::new(at.x, visible_ground_height(at, known, &replay), at.y);
        let strike = (clock.t / WORK_PERIOD).floor();
        let since = clock.t - strike * WORK_PERIOD - WORK_WINDUP;
        let seed = (strike as u32).wrapping_mul(0x2545_f491) ^ (k as u32).wrapping_mul(0x51ed_270b);
        // The strike wanders over the work, so it reads as fitting parts.
        let reach = Vec3::new(
            (hash3(seed, 0, 1) - 0.5) * 3.0,
            (0.25 + 0.5 * hash3(seed, 0, 2)) * 18.6 * 0.5,
            (hash3(seed, 0, 3) - 0.5) * 3.0,
        );
        if work == "build" {
            sparks(
                &mut buffer,
                seed,
                since,
                ground + reach,
                AMBER * 4.0,
                9,
                0.8,
            );
            dust_ring(
                &mut buffer,
                seed,
                since,
                ground,
                7,
                0.9,
                OCHRE_DUST.with_alpha(0.45),
            );
        } else {
            sparks(&mut buffer, seed, since, ground + reach, ICE * 3.5, 7, 0.7);
            ring(&mut buffer, since, ground, ICE, 2.0, 9.0);
        }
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
                    .is_some_and(|gestures| gestures[0].is_some());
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

    /// A deposit away from the station: the follow camera's cargo leaves
    /// the suit's hand. In first person the glove itself carries the goods,
    /// so nothing flies, and the ring lands ahead of the eye.
    #[test]
    fn own_deposit_flies_nothing_and_lands_in_view() {
        // The first frame, at tick 100, shows the first deposit.
        let follow = emitted(&mut world("deposit", CameraMode::Follow, 100.0));
        assert_eq!(follow.len(), 1);
        assert!(
            Vec2::new(follow[0].x, follow[0].z).length() < 1.0,
            "follow: from the suit's hand {}",
            follow[0]
        );
        let at = |u: f32| {
            let tick = 100.0 + u * BeatKind::Deposit.seconds() * 60.0;
            emitted(&mut world("deposit", CameraMode::Ego, tick))
        };
        for u in [0.0, IMPACT * 0.5, IMPACT - 0.01] {
            assert!(at(u).is_empty(), "cargo in the air at {u}");
        }
        // The landing point is ahead of the eye, not beside the feet.
        let tick = 100.0 + (IMPACT + 0.05) * BeatKind::Deposit.seconds() * 60.0;
        let mut w = world("deposit", CameraMode::Ego, tick);
        assert!(emitted(&mut w).is_empty());
        let rings = &w.resource::<FxBuffer>().decals;
        assert_eq!(rings.len(), 1);
        assert!(rings[0].center.length() > 6.0, "{}", rings[0].center);
    }

    /// The suit carries its own canister to the door, so no second piece
    /// flies out through its body beside it.
    #[test]
    fn a_canister_in_the_hand_is_the_only_one() {
        let mut w = world("deposit", CameraMode::Follow, 140.0);
        {
            // A new replay, for its beats to be read from these frames.
            let mut old = w.resource_mut::<ReplayRes>();
            let mut replay = Replay::default();
            replay.episode.agent_count = 1;
            replay.frames = std::mem::take(&mut old.0.frames);
            let frames = &mut replay.frames;
            for frame in frames.iter_mut() {
                frame.agents[0].last = Some("noop".into());
            }
            // Handed over between the second frame and the third.
            for frame in &mut frames[2..] {
                frame.agents[0].last = Some("deposit".into());
                frame.agents[0].last_tick = Some(140);
                frame.agents[0].carrying.clear();
            }
            replay.register::<BeatTable>();
            old.0 = replay;
        }
        for u in [0.05, IMPACT * 0.5, IMPACT - 0.01] {
            w.resource_mut::<Playback>().tick = 140.0 + u * BeatKind::Deposit.seconds() * 60.0;
            assert!(emitted(&mut w).is_empty(), "a second piece at {u}");
            let reach = w.resource::<super::super::bones::Reaches>().0[0];
            assert!(reach.is_some_and(|r| r.cargo.is_some()), "in hand at {u}");
        }
    }
}

#[cfg(test)]
mod presented_eye_tests {
    use super::*;

    #[test]
    fn renderer_and_emitter_share_the_presented_eye() {
        // Run alone because the fixture uses the real isometric ground.
        if std::env::var_os("THAW_PRESENTED_EYE_CHILD").is_none() {
            let output = std::process::Command::new(std::env::current_exe().unwrap())
                .args([
                    "--exact",
                    "fx::beats::presented_eye_tests::renderer_and_emitter_share_the_presented_eye",
                    "--nocapture",
                ])
                .env("THAW_PRESENTED_EYE_CHILD", "1")
                .output()
                .unwrap();
            print!("{}", String::from_utf8_lossy(&output.stdout));
            eprint!("{}", String::from_utf8_lossy(&output.stderr));
            assert!(output.status.success());
            return;
        }
        crate::palette::set_isometric(true);
        let bytes = include_bytes!("../../tests/art_fixtures/art_fauna.thawrec");
        let mut replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        replay.register::<BeatTable>();
        replay.register::<crate::ego::EyeMemo>();
        // Pick the first visible repel's actual impact, just after the pulse starts.
        let beat = replay.table::<BeatTable>().unwrap().beats[1]
            .iter()
            .find(|b| b.kind == BeatKind::Repel)
            .unwrap();
        let tick = beat.start + beat.length * IMPACT + 0.01;
        let (_, u) = replay
            .table::<BeatTable>()
            .unwrap()
            .active(1, tick)
            .unwrap();
        let travel = ((u - IMPACT) * BeatKind::Repel.seconds() / 0.18).clamp(0.0, 1.0);
        assert!((0.0..0.24).contains(&travel));
        for (width, height) in [(1280, 720), (900, 650)] {
            let mut app = App::new();
            app.add_plugins(MinimalPlugins)
                .init_resource::<Assets<StandardMaterial>>()
                .insert_resource(ReplayRes(replay.clone()))
                .insert_resource(crate::camera::CameraRig::new(
                    crate::camera::CameraMode::Ego,
                    1.0,
                    true,
                ))
                .insert_resource(crate::focus::Focus::Scientist(1))
                .insert_resource(Playback {
                    tick,
                    playing: false,
                    speed_idx: 3,
                    following: false,
                })
                .insert_resource(FxClock {
                    t: tick / 60.0,
                    ..default()
                })
                .init_resource::<FogView>()
                .init_resource::<FxBuffer>()
                .init_resource::<crate::fx::bones::BeatPoses>()
                .init_resource::<crate::fx::bones::Reaches>()
                .init_resource::<StationAnchors>()
                .init_resource::<WindowBoost>()
                .init_resource::<crate::ego::ViewModelContact>()
                .add_systems(
                    Update,
                    (
                        crate::ego::fit_ego_camera,
                        crate::ego::pose_view_model,
                        play_beats,
                    )
                        .chain(),
                );
            app.world_mut().spawn((
                Window {
                    resolution: bevy::window::WindowResolution::new(width, height),
                    ..default()
                },
                bevy::window::PrimaryWindow,
            ));
            let camera = app
                .world_mut()
                .spawn((
                    crate::camera::IsoCamera,
                    Projection::default(),
                    Transform::default(),
                ))
                .id();
            let model = app
                .world_mut()
                .spawn((
                    crate::ego::ViewModel,
                    Transform::default(),
                    Visibility::Hidden,
                ))
                .id();
            app.world_mut().spawn((
                IsoAgent::for_test(1),
                Transform::from_scale(Vec3::splat(crate::art::iso_world::SCIENTIST_ROOT_SCALE)),
            ));
            for tick in [tick, 2792.0, 2824.0] {
                app.world_mut().resource_mut::<Playback>().tick = tick;
                app.world_mut().resource_mut::<FxClock>().t = tick / 60.0;
                let active_u = app
                    .world()
                    .resource::<ReplayRes>()
                    .table::<BeatTable>()
                    .unwrap()
                    .active(1, tick)
                    .unwrap()
                    .1;
                let pulse_travel =
                    ((active_u - IMPACT) * BeatKind::Repel.seconds() / 0.18).clamp(0.0, 1.0);
                assert!(
                    (0.0..0.24).contains(&pulse_travel),
                    "sample must retain a streak at its emitter"
                );
                let mut normal = None;
                let mut fixed = None;
                for (label, mouse, probe) in [
                    ("normal", false, false),
                    ("mouse", true, false),
                    ("probe-and-mouse", true, true),
                    ("probe-only", false, true),
                    ("normal-restored", false, false),
                ] {
                    app.insert_resource(crate::ego::EgoLook {
                        enabled: mouse,
                        yaw: 0.52,
                        pitch: -0.2,
                    });
                    if probe {
                        app.insert_resource(crate::ego::EgoAt::parse("0.5,0.5,20,3,10").unwrap());
                    } else {
                        app.world_mut().remove_resource::<crate::ego::EgoAt>();
                    }
                    app.world_mut().resource_mut::<FxBuffer>().particles.clear();
                    app.update();
                    let eye = *app.world().get::<Transform>(camera).unwrap();
                    let pose = *app.world().get::<Transform>(model).unwrap();
                    assert_ne!(
                        *app.world().get::<Visibility>(model).unwrap(),
                        Visibility::Hidden
                    );
                    let tip = eye.transform_point(pose.transform_point(crate::ego::VM_TIP));
                    let log = app
                        .world()
                        .resource::<crate::ego::ViewModelContact>()
                        .0
                        .unwrap();
                    assert_eq!(log.0, BeatKind::Repel);
                    assert!(tip.distance(log.2) < 0.0001);
                    let particles = &app.world().resource::<FxBuffer>().particles;
                    // An earlier signal may still be flying: this one's five
                    // streaks come last, and the fifth is still at its emitter.
                    assert!(matches!(particles.len(), 5 | 10));
                    let gap = particles[particles.len() - 1].pos.distance(tip);
                    println!("{width}x{height} {label} tick{tick} emitter_gap{gap}");
                    assert!(
                        gap < 0.0001,
                        "beam must start at the actual rendered tool tip"
                    );
                    if label == "normal" {
                        normal = Some(eye);
                    }
                    if label == "mouse" {
                        assert_ne!(Some(eye), normal);
                    }
                    if label == "probe-and-mouse" {
                        fixed = Some(eye);
                    }
                    if label == "probe-only" {
                        assert_eq!(Some(eye), fixed, "probe must override mouse look");
                    }
                    if label == "normal-restored" {
                        assert_eq!(
                            Some(eye),
                            normal,
                            "probe and look must not contaminate the cached eye"
                        );
                    }
                }
            }
            let mut hidden = FogView {
                on: true,
                focus: Some(1),
                ..default()
            };
            hidden.hidden_fauna = replay
                .frames
                .iter()
                .flat_map(|f| f.fauna.iter().map(|f| f.id))
                .collect();
            app.insert_resource(hidden);
            app.world_mut().resource_mut::<FxBuffer>().particles.clear();
            app.update();
            assert!(
                app.world()
                    .resource::<crate::ego::ViewModelContact>()
                    .0
                    .is_none()
            );
            assert!(app.world().resource::<FxBuffer>().particles.is_empty());
        }
    }
}
