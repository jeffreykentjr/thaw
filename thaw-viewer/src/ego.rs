//! The first-person camera (`--camera ego`, `?camera=ego`): a perspective
//! camera at the followed scientist's eye, looking where it walks or works.
//!
//! Everything here is a function of the replay tick (and of `FxClock`,
//! which is the replay tick in world seconds), never of wall time or a
//! random draw, so a still or a clip is the same on every run. The pose
//! reads only what the view already holds: the followed scientist's own
//! positions and actions up to the playhead, the public map, and the
//! ground the view may draw (`visible_ground_height` over the regions this
//! view knows). It never samples a later tick, so a seat's camera cannot
//! turn before its scientist has.
//!
//! The isometric cameras are untouched: every system here returns at once
//! unless the rig is in `CameraMode::Ego`.

use std::collections::{BTreeMap, HashMap};

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::window::PrimaryWindow;

use crate::art::actors::verb;
use crate::camera::{CameraMode, CameraRig, IsoCamera};
use crate::focus::Focus;
use crate::fx::beats::{Beat, BeatKind, BeatTable};
use crate::fx::station::StationAnchors;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};

/// The eye above the ground contact: the helmet visor of an 18.6-unit
/// scientist (`fx::readability::SCIENTIST_HEIGHT`).
pub const EYE_HEIGHT: f32 = 16.5;
/// Horizontal field of view, degrees. The vertical one follows the window's
/// aspect.
pub const HFOV_DEG: f32 = 75.0;
/// Near and far planes, world units. The far plane sits past anything the
/// world draws, so the aerial fog, not a clip, ends the view.
pub const NEAR: f32 = 0.5;
pub const FAR: f32 = 12_000.0;
/// The eye looks this far below the horizon, degrees.
pub const PITCH_DEG: f32 = 8.0;
/// The walking direction is the move over this many past ticks (the same
/// no-lookahead sample the scientist's body turns by in a seat).
const STEP_TICKS: f32 = 2.0;
/// Below this ground distance over `STEP_TICKS` the scientist stands still.
const WALK_EPS: f32 = 0.02;
/// The eye turns toward the held heading at most `TURN_DEG_PER_SECOND`,
/// speeding up and slowing down at `TURN_ACCEL` degrees a second squared,
/// so a turn eases in and settles instead of starting and stopping at full
/// rate: a right angle takes about 1.1 seconds, a reversal 2. With the
/// look toward the work (`LOOK_DEG_PER_SECOND`) the view stays within the
/// 120 degrees a second of a comfortable smooth turn in shipped
/// first-person games (docs/play/reference_bar.md). The look is integrated
/// in steps of `TURN_STEP_SECONDS` (`eye_look`). At 60 ticks a second a step
/// is 2 ticks; at the 2 ticks a second of a dataset episode a step is a
/// fifteenth of a tick, so the eye has turned to its work within a few
/// ticks.
const TURN_DEG_PER_SECOND: f32 = 110.0;
const TURN_ACCEL: f32 = 360.0;
const TURN_STEP_SECONDS: f32 = 2.0 / 60.0;
/// The look toward the work eases the same way at up to this rate, so with
/// a full turn the view moves at most about 120 degrees a second.
const LOOK_DEG_PER_SECOND: f32 = 45.0;
/// During a repel the look toward the work moves at up to this rate. Its
/// faster acceleration acquires a creature that came into view a third of
/// a second before the beam, while easing the start and stop of the look.
const PITCH_DEG_PER_SECOND: f32 = 270.0;
/// Enough acceleration to acquire a 45-degree pitch change in about 0.3
/// seconds, including braking, without an instantaneous change of rate.
const REPEL_PITCH_ACCEL: f32 = 2160.0;
/// A suit turns at this constant rate (`body_heading`), and its turn is
/// integrated over this window.
const BODY_TURN_DEG_PER_SECOND: f32 = 270.0;
const BODY_TURN_SECONDS: f32 = 96.0 / 60.0;
/// The eye's push clear of the station, built structures and creatures
/// eases over this many world seconds (`eye_ground`).
const CLEAR_EASE_SECONDS: f32 = 0.4;
/// Terrain under the moving eye eases over this many world seconds. This
/// keeps a clearance glide over the station's uneven ground from shaking
/// the camera vertically, without filtering the work dip or walk bob.
const GROUND_EASE_SECONDS: f32 = 0.2;
/// The eye's look runs from fixed anchors this many world seconds apart,
/// and blends from one run to the next across each interval (`eye_look`).
const ANCHOR_SECONDS: f32 = 8.0;

/// The most the anchor blend adds to the turn, degrees a second, when its
/// two runs differ by at most half a turn: half a turn times the
/// smoothstep's steepest slope over the interval. Runs that settle a whole
/// turn apart can make it sweep that turn (docs/play/reference_bar.md,
/// "Open item").
#[cfg(test)]
fn blend_rate_max() -> f32 {
    180.0 * 1.5 / ANCHOR_SECONDS
}
/// A look this close to its target, in degrees, with its rate spent, rests
/// on the target exactly (`History::advance`).
const SETTLE_DEG: f32 = 1e-3;
/// With no heading at a tick (standing, nothing worked), the last one holds:
/// look back up to `HOLD_TICKS`, every `HOLD_STEP` ticks.
const HOLD_TICKS: f32 = 1800.0;
const HOLD_STEP: f32 = 6.0;
/// A worked node or zone closer than this gives no heading (the scientist
/// stands on it).
const FACE_MIN: f32 = 3.0;
/// The walk bob: height in world units at a full walk, and steps a second.
const BOB_HEIGHT: f32 = 0.22;
const BOB_STEPS_HZ: f32 = 1.9;
/// Ground speed, units a tick, of a full walk for the bob.
const BOB_FULL_SPEED: f32 = 0.08;

/// The render layer the overlay camera looks at in first person. Nothing is
/// drawn on it, so every world-anchored 2D mark (zone marks, labels,
/// bubbles, trails, fog discs, edge markers) leaves the frame while the UI,
/// which render layers do not filter, stays.
pub const OVERLAY_OFF_LAYER: usize = 23;

/// Human camera input is local UI state. Capture and replay retain their
/// automatic, tick-derived eye unless a live playable seat enables this.
#[derive(Resource, Default)]
pub struct EgoLook {
    pub enabled: bool,
    pub yaw: f32,
    pub pitch: f32,
}

pub fn mouse_look(
    rig: Res<CameraRig>,
    buttons: Res<ButtonInput<MouseButton>>,
    keys: Res<ButtonInput<KeyCode>>,
    motion: Res<bevy::input::mouse::AccumulatedMouseMotion>,
    mut look: ResMut<EgoLook>,
) {
    if !look.enabled || rig.mode != CameraMode::Ego {
        return;
    }
    if keys.just_pressed(KeyCode::Home) {
        look.yaw = 0.0;
        look.pitch = 0.0;
    }
    if buttons.pressed(MouseButton::Middle) {
        look.yaw = (look.yaw - motion.delta.x * 0.003).rem_euclid(std::f32::consts::TAU);
        look.pitch = (look.pitch - motion.delta.y * 0.003).clamp(-1.25, 1.25);
    }
}

/// A fixed eye for probes and reviews (`--ego-at FX,FY,DEG[,LIFT[,PITCH]]`,
/// native): it stands at a fraction of the detailed terrain's rectangle
/// (`iso_world::terrain_bounds`; 0,0 is its low corner, 1,1 its high one)
/// and looks along a heading in degrees on the map (0 is +x, 90 is +y),
/// with no walk bob. `LIFT` raises the eye that many units over its usual
/// height and `PITCH` replaces the usual pitch below the horizon, for
/// inspecting the world from above. It places the eye only; what the view
/// draws is the same as at any other eye.
#[derive(Resource, Clone, Copy, Debug, PartialEq)]
pub struct EgoAt {
    pub frac: Vec2,
    pub heading_deg: f32,
    pub lift: f32,
    pub pitch_deg: f32,
}

impl EgoAt {
    /// Native only, like the flag.
    #[cfg(any(test, not(target_arch = "wasm32")))]
    pub fn parse(s: &str) -> Result<Self, String> {
        let bad = || format!("--ego-at takes FX,FY,DEG[,LIFT[,PITCH]], not {s}");
        let v: Vec<f32> = s
            .split(',')
            .map(|x| x.trim().parse::<f32>())
            .collect::<Result<_, _>>()
            .map_err(|_| bad())?;
        if !(3..=5).contains(&v.len()) || v.iter().any(|x| !x.is_finite()) {
            return Err(bad());
        }
        Ok(EgoAt {
            frac: Vec2::new(v[0], v[1]),
            heading_deg: v[2],
            lift: v.get(3).copied().unwrap_or(0.0),
            pitch_deg: v.get(4).copied().unwrap_or(PITCH_DEG),
        })
    }

    /// Where the eye stands on the map.
    pub fn ground(&self, map: &crate::replay::MapData) -> Vec2 {
        let (lo, hi) = crate::art::iso_world::terrain_bounds(map);
        lo + (hi - lo) * self.frac
    }

    pub fn heading(&self) -> Vec2 {
        Vec2::from_angle(self.heading_deg.to_radians())
    }
}

/// The scientist the first-person camera rides: the focused one, else the
/// first. A focus past the recording's scientists (`--follow 2` on a team of
/// two) rides the first too, as the follow camera falls back to the team:
/// otherwise the eye would have no position and keep whatever transform the
/// camera had, a perspective camera at the isometric pose.
pub fn ego_scientist(replay: &Replay, focus: Focus) -> usize {
    let k = focus.scientist().unwrap_or(0);
    if replay.frames.first().is_none_or(|f| k < f.agents.len()) {
        k
    } else {
        0
    }
}

/// Actions that work something the eye turns to face. Waiting, idling,
/// messaging and moving work nothing.
const WORK_ACTIONS: [&str; 5] = ["gather", "process", "deposit", "repel", "build"];

/// Where a scientist's action points it, when it works something: a node it
/// gathers from, a zone it works in. A move, a wait or a message has no
/// work target, and neither has work at the station from beside it: the
/// eye would stare into the dome a few units away, so it keeps its last
/// heading instead.
fn work_target(replay: &Replay, k: usize, tick: f32) -> Option<Vec2> {
    let a = replay.try_frame(tick)?.agents.get(k)?;
    if !WORK_ACTIONS.iter().any(|w| a.action.starts_with(w)) {
        return None;
    }
    let target = a.target.as_deref();
    if let Some(id) = target
        .and_then(|t| t.strip_prefix("node "))
        .and_then(|n| n.parse::<u64>().ok())
    {
        let node = replay.map.resources.iter().find(|n| n.id == id)?;
        return replay.node_position(node);
    }
    let zone = target
        .and_then(|t| t.strip_prefix("zone "))
        .and_then(|z| z.parse::<u32>().ok())
        .or(a.zone)?;
    let zone = replay.map.zones.iter().find(|z| z.id == zone)?;
    let at = Vec2::new(zone.x, zone.y);
    let beside_station = zone.is_outpost
        && replay
            .agent_position(k, tick)
            .is_some_and(|p| p.distance(at) < STATION_REACH);
    (!beside_station).then_some(at)
}

/// A repair faces its exact observed structure, never a guessed zone target.
/// Its eye can stand outside the structure even when the recorded actor is
/// at its center, so aiming must use the eye's eased historical spot.
fn repair_target(replay: &Replay, view: EgoInputs, k: usize, tick: f32) -> Option<Vec2> {
    let frame = replay.try_frame(tick)?;
    let actor = frame.agents.get(k)?;
    if verb(&actor.action) != "repair" {
        return None;
    }
    let id = actor
        .target
        .as_deref()?
        .strip_prefix("structure ")?
        .parse::<u32>()
        .ok()?;
    let structure = frame.structures.iter().find(|s| s.id == id)?;
    let at = Vec2::new(structure.x, structure.y);
    let empty = FogView::default();
    (at.is_finite()
        && crate::art::presentation::structure_shown(replay, view.fog.unwrap_or(&empty), at))
    .then_some(at)
}

/// The heading at `tick`, if the scientist has one there: the way it walked
/// over the last `STEP_TICKS`, else toward the work its beat plays at
/// (`beat_site`), else toward what its action works. The walk is along the
/// eased body path (`art::motion_plan`). With `ahead` (a spectator's suit,
/// never the eye) it reads the path `HEADING_LEAD_SECONDS` later, so the
/// suit leads into a turn.
pub fn raw_heading(
    replay: &Replay,
    view: EgoInputs,
    k: usize,
    tick: f32,
    ahead: bool,
) -> Option<Vec2> {
    raw_heading_from(replay, view, k, tick, ahead, None)
}

/// The history supplies its already sampled eye, avoiding a second history
/// evaluation while it computes the targets of a step.
fn raw_heading_from(
    replay: &Replay,
    view: EgoInputs,
    k: usize,
    tick: f32,
    ahead: bool,
    sampled_eye: Option<Vec2>,
) -> Option<Vec2> {
    use crate::art::motion_plan;
    let p = replay.agent_position(k, tick)?;
    if let Some(layout) = crate::art::station_layout::inputs(replay).filter(|layout| {
        layout.joint_work_stance()
            && view
                .fog
                .is_none_or(|fog| crate::art::regions::region_known(fog, layout.zone))
    }) && replay
        .try_frame(tick)
        .and_then(|frame| frame.agents.get(k))
        .is_some_and(|actor| {
            (actor.zone == Some(layout.zone)
                && matches!(verb(&actor.action), "process" | "deposit"))
                || (verb(&actor.action) == "move"
                    && actor.target.as_deref() == Some(&format!("zone {}", layout.zone)))
        })
    {
        // A causal body may still finish its preceding walk after the
        // observed work starts. The currently observed camp destination also
        // acquires its owned bay throughout the approach. Waiting until the
        // last few hardware widths leaves too little time for the existing
        // bounded turn integrator to acquire a bay behind the arriving actor.
        let bay = layout.bays[k % 4];
        let approaching = replay
            .try_frame(tick)?
            .agents
            .get(k)?
            .action
            .starts_with("move");
        // The destination has a measured exterior stance and facing. Acquire
        // that facing while approaching, rather than tracking a close bench
        // from the opposite side and reversing again at arrival.
        let from = if approaching {
            bay.approach
        } else {
            sampled_eye.unwrap_or_else(|| observed_apron(replay, view.fog, k, p))
        };
        return (layout.bays[k % 4].task_focus.xz() - from).try_normalize();
    }
    let lead = if ahead {
        motion_plan::HEADING_LEAD_SECONDS * crate::fx::tick_rate(&replay.episode)
    } else {
        0.0
    };
    let at = tick + lead;
    let now = motion_plan::position(replay, k, at, ahead).unwrap_or(p);
    let before = motion_plan::position(replay, k, (at - STEP_TICKS).max(0.0), ahead).unwrap_or(now);
    let walked = now - before;
    if walked.length() > WALK_EPS {
        let walking = walked.normalize();
        return Some(walking);
    }
    if verb(&replay.try_frame(tick)?.agents.get(k)?.action) == "repair" {
        let target = repair_target(replay, view, k, tick)?;
        let eye = match sampled_eye {
            Some(eye) => eye,
            None => {
                let (placed, _) = eye_spot(replay, view.fog, k, tick)?;
                let fog = match view.fog {
                    Some(f) if f.on => FogHistory::Current(f),
                    _ => FogHistory::Off,
                };
                placed
                    + with_history(replay, None, fog, view.anchors, k, |h| {
                        let push = h.eased_push(tick);
                        h.retain_near(tick);
                        push
                    })
            }
        };
        let to = target - eye;
        return (to.length() > FACE_MIN).then(|| to.normalize());
    }
    // The eye stands where the suit is drawn: on the station's apron there.
    let from = observed_apron(replay, view.fog, k, p);
    if let Some((beat, _)) = work_beat(replay, k, tick)
        && let Some(site) = beat_site(replay, view, beat, tick, from)
    {
        let to = site - from;
        if to.length() > FACE_MIN {
            return Some(to.normalize());
        }
    }
    let to = work_target(replay, k, tick)? - p;
    (to.length() > FACE_MIN).then(|| to.normalize())
}

/// What the eye's heading reads besides the replay: the view's fog (a
/// repel faces only a creature it shows) and the station kit's anchors
/// (work at the station faces the door or the stack). Both default to
/// none: every creature counts and the station's middle stands in.
#[derive(Clone, Copy, Default)]
pub struct EgoInputs<'a> {
    pub fog: Option<&'a FogView>,
    pub anchors: Option<&'a StationAnchors>,
}

/// The work beat scientist `k` plays at `tick` while it stands at the work,
/// with its progress in [0, 1): the beat queue's (`fx::beats`), a function
/// of frames at or before `tick`. None while it walks on (its pose stops
/// there too).
pub fn work_beat(replay: &Replay, k: usize, tick: f32) -> Option<(&Beat, f32)> {
    let (beat, u) = replay.table::<BeatTable>()?.active(k, tick)?;
    let walking = replay
        .try_frame(tick)?
        .agents
        .get(k)
        .is_some_and(|a| verb(&a.action) == "move");
    (!walking).then_some((beat, u))
}

/// Where on the map a beat works, for the eye to face: the node a gather
/// works (its public contact point), the station a deposit or process at
/// the station works, and the nearest creature in its zone that this view
/// sees for a repel. None for work away from these (a deposit elsewhere).
/// Reads the view's own beat, map and frame at `tick` only.
pub fn beat_site(
    replay: &Replay,
    view: EgoInputs,
    beat: &Beat,
    tick: f32,
    from: Vec2,
) -> Option<Vec2> {
    match beat.kind {
        BeatKind::Gather => {
            if beat.observed_gather() {
                crate::fx::beats::frozen_gather_site(replay, beat, view.fog, tick, true)?;
                return beat.surface.map(|surface| surface.at);
            }
            let id = beat.node?;
            let node = replay.map.resources.iter().find(|n| n.id == id)?;
            crate::art::iso_effects::node_work_point(replay, node)
        }
        BeatKind::Deposit | BeatKind::Process => {
            let outpost = replay.map.zones.iter().find(|z| z.is_outpost)?;
            if beat.zone != Some(outpost.id) {
                return None;
            }
            if let Some(layout) = crate::art::station_layout::inputs(replay)
                && layout.zone == outpost.id
                && view
                    .fog
                    .is_none_or(|fog| crate::art::regions::region_known(fog, outpost.id))
            {
                return Some(layout.bays[beat.agent % 4].contact.xz());
            }
            if let Some(service) = view.anchors.and_then(|a| a.service)
                && let Some(contact) = service.contact(beat.kind)
                && view
                    .fog
                    .is_none_or(|fog| crate::art::regions::region_known(fog, outpost.id))
            {
                return Some(Vec2::new(contact.x, contact.z));
            }
            // The station's own anchor for the work (the airlock door, the
            // condenser stack): facing the station's middle from its apron
            // would fill the frame with the dome a few units away.
            let anchor = view.anchors.and_then(|a| {
                if beat.kind == BeatKind::Process {
                    a.stack_top
                } else {
                    a.door
                }
            });
            Some(anchor.map_or(Vec2::new(outpost.x, outpost.y), |a| Vec2::new(a.x, a.z)))
        }
        BeatKind::Repel => replay
            .try_frame(tick)?
            .fauna
            .iter()
            .filter(|f| view.fog.is_none_or(|fog| !fog.fauna_hidden(f.id)) && f.zone == beat.zone)
            .map(|f| Vec2::new(f.x, f.y))
            .min_by(|a, b| {
                a.distance_squared(from)
                    .total_cmp(&b.distance_squared(from))
            }),
    }
}

/// The heading held at `tick`: the newest raw heading at or before it, else
/// toward the middle of the map, else along +x.
pub fn held_heading(replay: &Replay, view: EgoInputs, k: usize, tick: f32, ahead: bool) -> Vec2 {
    let steps = (HOLD_TICKS / HOLD_STEP) as usize;
    for j in 0..=steps {
        let t = tick - j as f32 * HOLD_STEP;
        if t < 0.0 && j > 0 {
            break;
        }
        if let Some(h) = raw_heading(replay, view, k, t.max(0.0), ahead) {
            return h;
        }
    }
    let p = replay.agent_position(k, tick).unwrap_or(Vec2::ZERO);
    start_heading(replay, view.fog, k, p)
}

/// The heading before a scientist has walked or worked: out from the
/// station when it stands at one (an episode starts there, and toward the
/// middle of the map the eye would look into the dome a few units away),
/// else toward the middle of the map, else along +x. Public map layout and
/// the scientist's own position only. At the station a scientist stands on
/// its service apron (`agents::apron_position`, public layout), so that is
/// where the eye looks out from.
fn start_heading(replay: &Replay, fog: Option<&FogView>, k: usize, p: Vec2) -> Vec2 {
    let p = observed_apron(replay, fog, k, p);
    let station = replay
        .map
        .zones
        .iter()
        .filter(|z| z.is_outpost)
        .map(|z| Vec2::new(z.x, z.y))
        .min_by(|a, b| a.distance(p).total_cmp(&b.distance(p)));
    if let Some(s) = station.filter(|s| (FACE_MIN..STATION_REACH).contains(&s.distance(p))) {
        return (p - s).normalize();
    }
    map_middle(replay)
        .map(|m| m - p)
        .and_then(|d| d.try_normalize())
        .unwrap_or(Vec2::X)
}

fn observed_apron(replay: &Replay, fog: Option<&FogView>, k: usize, p: Vec2) -> Vec2 {
    let known = crate::art::station_layout::inputs(replay)
        .is_none_or(|layout| fog.is_none_or(|f| crate::art::regions::region_known(f, layout.zone)));
    if known {
        crate::agents::apron_position(replay, k, p)
    } else {
        crate::agents::compact_apron_position(replay, k, p)
    }
}

/// A scientist this close to a station (world units on the map) stands at
/// it for `start_heading`.
const STATION_REACH: f32 = 60.0;

fn map_middle(replay: &Replay) -> Option<Vec2> {
    let zones = &replay.map.zones;
    if zones.is_empty() {
        return None;
    }
    let sum: Vec2 = zones.iter().map(|z| Vec2::new(z.x, z.y)).sum();
    Some(sum / zones.len() as f32)
}

/// One step of the eased turn: the turn rate (degrees a second) after `dt`
/// seconds of closing `error` degrees, moving toward the rate that stops
/// on the target without overshooting it (no faster than `top`), and
/// changing by at most `TURN_ACCEL * dt`.
fn eased_rate(error: f32, rate: f32, dt: f32, top: f32) -> f32 {
    eased_rate_with_accel(error, rate, dt, top, TURN_ACCEL)
}

fn eased_rate_with_accel(error: f32, rate: f32, dt: f32, top: f32, accel: f32) -> f32 {
    // The fastest rate held for `dt` that can still stop by the target.
    let half = accel * dt * 0.5;
    let stop = (2.0 * accel * error.abs() + half * half).sqrt() - half;
    let want = error.signum() * stop.min(top).min(error.abs() / dt);
    rate + (want - rate).clamp(-accel * dt, accel * dt)
}

/// The camera's heading on the ground at `tick` (a unit vector in map
/// coordinates): it eases toward the held heading (`eased_rate`), so a
/// scientist that turns back on its path turns the view round smoothly
/// instead of flipping it in a frame. A pure function of the
/// replay up to `tick`. With no view (`heading_in` takes one), every
/// creature in the frame counts for a repel.
#[cfg(test)]
pub fn heading(replay: &Replay, k: usize, tick: f32) -> Vec2 {
    heading_in(replay, EgoInputs::default(), k, tick)
}

/// `heading` for a view: a repel faces only a creature its fog shows, and
/// work at the station faces the station's anchor for it. The view's fog
/// at the playhead stands in for every step before it. A seat's fog hides
/// no creature (its frames hold only the creatures it sees), so for a seat
/// this is the camera's heading; the seat's minimap draws it.
pub fn heading_in(replay: &Replay, view: EgoInputs, k: usize, tick: f32) -> Vec2 {
    let history = match view.fog {
        Some(f) if f.on => FogHistory::Current(f),
        _ => FogHistory::Off,
    };
    eye_look(replay, None, history, view.anchors, k, tick).heading
}

/// Where the eye's history reads the view's fog at a past tick. Each step
/// of the history uses the fog of its own tick, so what the eye did then
/// depends only on what the view knew then, never on what it knows at the
/// playhead.
#[derive(Clone, Copy)]
pub enum FogHistory<'a> {
    /// No fog: a spectator's full view.
    Off,
    /// The seat's own fog, from its seat frames.
    Seat(&'a crate::seat::SeatFrames, usize),
    /// A spectator's fog layer (the team's, or one scientist's), computed
    /// by the fog overlay (`FogLayerAt`).
    Layer(fn(&Replay, f32, Focus) -> FogView, Focus),
    /// The playhead's fog for every tick (`heading_in`).
    Current(&'a FogView),
}

impl FogHistory<'_> {
    /// The view's fog at `tick`.
    pub(crate) fn at(&self, replay: &Replay, tick: f32) -> Option<FogView> {
        match *self {
            FogHistory::Off => None,
            FogHistory::Seat(frames, seat) => Some(frames.fog_view(tick, seat)),
            FogHistory::Layer(at, focus) => Some(at(replay, tick, focus)),
            FogHistory::Current(fog) => Some(fog.clone()),
        }
    }

    /// Which history this is, for the memo.
    fn mode(&self) -> FogMode {
        match *self {
            FogHistory::Off => FogMode::Off,
            FogHistory::Seat(_, seat) => FogMode::Seat(seat),
            FogHistory::Layer(_, focus) => FogMode::Layer(focus.scientist()),
            FogHistory::Current(fog) => FogMode::Current(fog.focus),
        }
    }
}

/// The fog overlay's fog at any tick, for a spectator eye's history
/// (`FogHistory::Layer`). The fog overlay inserts it; the seat has none.
#[derive(Resource, Clone, Copy)]
pub struct FogLayerAt(pub fn(&Replay, f32, Focus) -> FogView);

/// What the first-person eye needs to read the view's fog at past ticks:
/// the seat's frames in a seat, else the fog overlay's layer.
#[derive(bevy::ecs::system::SystemParam)]
pub struct EyeFog<'w> {
    seat: Option<Res<'w, crate::seat::SeatRes>>,
    frames: Option<Res<'w, crate::seat::SeatFrames>>,
    layer: Option<Res<'w, FogLayerAt>>,
}

impl EyeFog<'_> {
    /// The history for a view whose fog at the playhead is `fog`.
    pub fn history(&self, fog: Option<&FogView>) -> FogHistory<'_> {
        if let (Some(seat), Some(frames)) = (&self.seat, &self.frames)
            && let Some(k) = seat.seat()
        {
            return FogHistory::Seat(frames, k as usize);
        }
        match (fog.filter(|f| f.on), &self.layer) {
            (Some(f), Some(layer)) => {
                FogHistory::Layer(layer.0, f.focus.map_or(Focus::Team, Focus::Scientist))
            }
            _ => FogHistory::Off,
        }
    }
}

/// The kind of a `FogHistory`, which keys the memo.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum FogMode {
    Off,
    Seat(usize),
    Layer(Option<usize>),
    Current(Option<usize>),
}

/// The eye's look after a step of its history: its heading, the held
/// heading it turns toward, its pitch, and its turn rates (degrees a
/// second; x turns the heading counterclockwise, y the pitch).
#[derive(Clone, Copy, Debug, PartialEq)]
struct Look {
    heading: Vec2,
    /// The heading's angle in degrees, counted on without wrapping, so a
    /// blend between two runs never jumps across the half turn.
    angle: f32,
    target: Vec2,
    pitch: f32,
    rate: Vec2,
}

/// What a step reads: the raw heading (if any), the pitch at the work, and
/// whether a repel plays.
type Targets = (Option<Vec2>, f32, bool);

/// One eye's history near the playhead (`EyeMemo`): the push clear of the
/// station, structures and creatures at each step's tick, each step's
/// targets, and the looks of the runs that start at the last two anchors
/// (`eye_look`), each from its anchor's step.
#[derive(Clone, Default)]
struct Track {
    grid: Grid,
    /// Current fog applies one snapshot to every historical sample. Changing
    /// it invalidates the cached clearance and look, even at the same tick.
    current_fog: Option<FogView>,
    pushes: BTreeMap<i64, Vec2>,
    heights: BTreeMap<i64, f32>,
    targets: BTreeMap<i64, Targets>,
    runs: BTreeMap<i64, Vec<Look>>,
    /// When the memo last used it, to forget the least used.
    used: u64,
}

impl Track {
    /// Keep only the steps that frames before `settled` decide: a push or
    /// target reads the frames round its step's tick, and a look after a
    /// step reads that step's targets.
    fn keep_settled(&mut self, settled: Option<f32>) {
        let Some(settled) = settled else {
            self.pushes.clear();
            self.heights.clear();
            self.targets.clear();
            self.runs.clear();
            return;
        };
        // Steps whose tick is below `settled`; the ticks rise with the step.
        let below = (settled / self.grid.step).ceil() as i64;
        self.pushes.retain(|i, _| *i < below);
        self.heights.retain(|i, _| *i < below);
        self.targets.retain(|i, _| *i < below);
        for (start, looks) in &mut self.runs {
            // The first look is the anchor's; look j follows step start + j - 1.
            looks.truncate((below - start).max(0) as usize + 1);
        }
    }

    /// Forget what lies outside the runs in use, so memory stays bounded
    /// however long the episode.
    fn keep_near(&mut self, runs: &[i64], last: i64) {
        let first = runs.iter().copied().min().unwrap_or(last)
            - self.grid.ease_steps()
            - self.grid.ground_steps();
        self.pushes.retain(|i, _| (first..=last).contains(i));
        self.heights.retain(|i, _| (first..=last).contains(i));
        self.targets.retain(|i, _| (first..=last).contains(i));
        self.runs.retain(|start, _| runs.contains(start));
    }
}

/// The tick before which every step's inputs are final: the frame before
/// the last. A frame can still reveal an action that resolved after the
/// frame before it (`fx::beats`), and positions between the last two
/// frames are interpolated toward the last.
fn settled_tick(ticks: &[u64]) -> Option<f32> {
    ticks.len().checked_sub(2).map(|i| ticks[i] as f32)
}

/// How many eye histories the memo keeps (scientist, fog, anchors, look):
/// switching the followed scientist or the fog keeps a few, and the least
/// used goes first.
const MEMO_KEYS: usize = 4;

/// The eye's history, kept so each frame extends it by a step instead of
/// replaying it. A function of the frames only: the memo holds a step once
/// a frame after its tick has arrived (so nothing it read can still
/// change), forgets steps a replaced or rewound frame could change, and is
/// emptied when the model is replaced. A view without the memo registered
/// computes the same history every call.
#[derive(Default)]
pub struct EyeMemo {
    ticks: Vec<u64>,
    tracks: std::sync::Mutex<(u64, HashMap<MemoKey, Track>)>,
}

/// One eye's history: the scientist, the fog it is computed under, the
/// station anchors its station work faces (bit patterns), and whether it
/// carries the look at the work (the camera) or only the heading.
type MemoKey = (usize, FogMode, [u32; 12], bool, u64, u64, u32);

impl crate::replay::DerivedTable for EyeMemo {
    fn push(
        &mut self,
        _: &crate::replay::EpisodeInfo,
        _: &crate::replay::MapData,
        frame: &crate::replay::Frame,
    ) {
        self.ticks.push(frame.tick);
    }

    fn truncate_from(&mut self, tick: u64) {
        let keep = self.ticks.partition_point(|t| *t < tick);
        self.ticks.truncate(keep);
        let settled = settled_tick(&self.ticks);
        let tracks = self.tracks.get_mut().unwrap_or_else(|e| e.into_inner());
        for track in tracks.1.values_mut() {
            track.keep_settled(settled);
        }
    }

    fn clear(&mut self) {
        self.ticks.clear();
        self.tracks
            .get_mut()
            .unwrap_or_else(|e| e.into_inner())
            .1
            .clear();
    }

    fn clone_box(&self) -> Box<dyn crate::replay::DerivedTable> {
        let tracks = self
            .tracks
            .lock()
            .unwrap_or_else(|e| e.into_inner())
            .clone();
        Box::new(EyeMemo {
            ticks: self.ticks.clone(),
            tracks: std::sync::Mutex::new(tracks),
        })
    }

    fn as_any(&self) -> &dyn std::any::Any {
        self
    }
}

/// Keep the eye's history with the model (`EyeMemo`).
pub fn register_memo(mut replay: ResMut<ReplayRes>) {
    replay.register::<EyeMemo>();
}

fn anchor_bits(anchors: Option<&StationAnchors>) -> [u32; 12] {
    let bits = |v: Option<Vec3>| v.map_or([u32::MAX; 3], |v| v.to_array().map(f32::to_bits));
    let (door, stack) = anchors.map_or((None, None), |a| (a.door, a.stack_top));
    let [a, b, c] = bits(door);
    let [d, e, f] = bits(stack);
    let service = anchors.and_then(|a| a.service);
    let [g, h, i] = bits(service.map(|s| s.deposit));
    let [j, k, l] = bits(service.map(|s| s.process));
    [a, b, c, d, e, f, g, h, i, j, k, l]
}

/// The step grid: step `i` starts at tick `i * step`, from the replay's
/// first step.
#[derive(Clone, Copy, Default, PartialEq)]
struct Grid {
    step: f32,
    first: i64,
    hz: f32,
}

impl Grid {
    fn of(replay: &Replay) -> Self {
        let hz = crate::fx::tick_rate(&replay.episode);
        let step = TURN_STEP_SECONDS * hz;
        let first = (replay.first_tick() / step).floor() as i64;
        Grid { step, first, hz }
    }

    fn tick(&self, i: i64) -> f32 {
        i as f32 * self.step
    }

    /// The step `tick` falls in, and how far into it, in ticks.
    fn locate(&self, tick: f32) -> (i64, f32) {
        let i = ((tick / self.step).floor() as i64).max(self.first);
        (i, (tick - self.tick(i)).max(0.0))
    }

    /// Steps in a run's anchor interval (`ANCHOR_SECONDS`).
    fn anchor_steps(&self) -> i64 {
        (ANCHOR_SECONDS / TURN_STEP_SECONDS).round() as i64
    }

    /// Steps in the clearance's ease, plus one.
    fn ease_steps(&self) -> i64 {
        (CLEAR_EASE_SECONDS / TURN_STEP_SECONDS).ceil() as i64 + 1
    }

    fn ground_steps(&self) -> i64 {
        (GROUND_EASE_SECONDS / TURN_STEP_SECONDS).ceil() as i64 + 1
    }
}

/// An eye's history, filled as far as a call needs: from the memo when
/// the replay has one, else for this call only.
struct History<'a> {
    replay: &'a Replay,
    pitched: Option<&'a ReplayRes>,
    fog: FogHistory<'a>,
    anchors: Option<&'a StationAnchors>,
    k: usize,
    aspect: f32,
    grid: Grid,
    track: Track,
    /// The fog last read, by the frame tick it is for: steps between two
    /// frames share it.
    last_fog: Option<(f32, Option<FogView>)>,
}

impl History<'_> {
    fn retain_near(&mut self, tick: f32) {
        let (i, _) = self.grid.locate(tick);
        let n = self.grid.anchor_steps();
        let block = i.div_euclid(n);
        let current = ((block - 1) * n).max(self.grid.first);
        let earlier = ((block - 2) * n).max(self.grid.first);
        self.track.keep_near(&[earlier, current], i + 1);
    }

    fn fog_at(&mut self, tick: f32) -> Option<FogView> {
        let frame = self.replay.try_frame(tick).map_or(tick, |f| f.tick as f32);
        if let Some((at, fog)) = &self.last_fog
            && *at == frame
        {
            return fog.clone();
        }
        let fog = self.fog.at(self.replay, tick);
        self.last_fog = Some((frame, fog.clone()));
        fog
    }

    fn push(&mut self, i: i64) -> Vec2 {
        let i = i.max(self.grid.first);
        if let Some(push) = self.track.pushes.get(&i) {
            return *push;
        }
        let t = self.grid.tick(i).max(0.0);
        let fog = self.fog_at(t);
        let push = eye_spot(self.replay, fog.as_ref(), self.k, t)
            .map_or(Vec2::ZERO, |(at, clear)| clear - at);
        self.track.pushes.insert(i, push);
        push
    }

    /// The averaged push at `tick` (`eye_ground`): over the steps in the
    /// last `CLEAR_EASE_SECONDS`, weighted by a tent that is zero at both
    /// ends of the span, so the average moves continuously with the tick.
    /// Before the first step the push holds its earliest value.
    fn eased_push(&mut self, tick: f32) -> Vec2 {
        let span = CLEAR_EASE_SECONDS * self.grid.hz;
        let (last, _) = self.grid.locate(tick);
        let mut sum = Vec2::ZERO;
        let mut weight = 0.0;
        for back_steps in 0.. {
            let i = last - back_steps;
            let back = tick - self.grid.tick(i);
            if back >= span {
                break;
            }
            let w = back.min(span - back);
            if w > 0.0 {
                sum += self.push(i) * w;
                weight += w;
            }
        }
        if weight > 0.0 {
            sum / weight
        } else {
            self.push(last)
        }
    }

    /// Terrain under the eye's cleared spot at a historical step. The fog
    /// and clearance are those of that step, before any sideways avoidance.
    fn ground_height(&mut self, i: i64) -> f32 {
        let i = i.max(self.grid.first);
        if let Some(height) = self.track.heights.get(&i) {
            return *height;
        }
        let t = self.grid.tick(i).max(0.0);
        let fog = self.fog_at(t);
        let height = match (self.pitched, self.replay.agent_position(self.k, t)) {
            (Some(replay), Some(p)) => {
                let empty = FogView::default();
                let placed = crate::agents::unpushed_position(
                    replay,
                    fog.as_ref().unwrap_or(&empty),
                    self.k,
                    t,
                    p,
                    false,
                );
                let at = placed + self.eased_push(t);
                ground(replay, fog.as_ref(), at)
            }
            _ => 0.0,
        };
        self.track.heights.insert(i, height);
        height
    }

    /// A causal average of the last few terrain heights with a smooth
    /// bell whose value and slope vanish at the window's ends.
    fn eased_ground(&mut self, tick: f32) -> f32 {
        let span = GROUND_EASE_SECONDS * self.grid.hz;
        let (last, _) = self.grid.locate(tick);
        let (mut sum, mut weight) = (0.0, 0.0);
        for back_steps in 0.. {
            let i = last - back_steps;
            let back = tick - self.grid.tick(i);
            if back >= span {
                break;
            }
            let u = back / span;
            let w = u * u * (1.0 - u) * (1.0 - u);
            if w > 0.0 {
                sum += self.ground_height(i) * w;
                weight += w;
            }
        }
        if weight > 0.0 {
            sum / weight
        } else {
            self.ground_height(last)
        }
    }

    /// The targets of step `i`, each read under the fog of its own tick.
    fn targets(&mut self, i: i64) -> Targets {
        if let Some(t) = self.track.targets.get(&i) {
            return *t;
        }
        let t = self.grid.tick(i).max(0.0);
        let fog = self.fog_at(t);
        let view = EgoInputs {
            fog: fog.as_ref(),
            anchors: self.anchors,
        };
        let eye = self.replay.agent_position(self.k, t).map(|p| {
            let empty = FogView::default();
            let placed = crate::agents::unpushed_position(
                self.replay,
                fog.as_ref().unwrap_or(&empty),
                self.k,
                t,
                p,
                false,
            );
            placed + self.eased_push(t)
        });
        let raw = raw_heading_from(self.replay, view, self.k, t, false, eye);
        let targets = match (self.pitched, eye) {
            (Some(replay), Some(at)) => {
                // Heading and pitch share the eye rendered at this step.
                let from = Vec3::new(at.x, self.eased_ground(t) + EYE_HEIGHT, at.y);
                let (down, repel) = work_look(
                    replay,
                    fog.as_ref(),
                    self.anchors,
                    self.k,
                    t,
                    from,
                    self.aspect,
                );
                (raw, down, repel)
            }
            _ => (raw, PITCH_DEG, false),
        };
        self.track.targets.insert(i, targets);
        targets
    }

    /// The look of the run from anchor step `start`, at the start of step
    /// `i`. A run starts at rest, facing the held heading and looking at its
    /// first step's pitch.
    fn look(&mut self, start: i64, i: i64) -> Look {
        if !self.track.runs.contains_key(&start) {
            let t = self.grid.tick(start).max(0.0);
            let fog = self.fog_at(t);
            let view = EgoInputs {
                fog: fog.as_ref(),
                anchors: self.anchors,
            };
            let (raw, pitch, _) = self.targets(start);
            let h = raw.unwrap_or_else(|| held_heading(self.replay, view, self.k, t, false));
            self.track.runs.insert(
                start,
                vec![Look {
                    heading: h,
                    angle: h.to_angle().to_degrees(),
                    target: h,
                    pitch,
                    rate: Vec2::ZERO,
                }],
            );
        }
        let want = (i - start).max(0) as usize;
        loop {
            let looks = &self.track.runs[&start];
            if looks.len() > want {
                return looks[want];
            }
            let j = looks.len() - 1;
            let before = looks[j];
            let next = self.advance(start + j as i64, before, self.grid.step);
            if let Some(looks) = self.track.runs.get_mut(&start) {
                looks.push(next);
            }
        }
    }

    /// `look` moved `ticks` into step `i`. The rate is set for the whole
    /// step, so inside a step the view turns evenly with the tick. A look
    /// within a hair of its targets with its rate spent comes to rest on
    /// them exactly, so runs started at different anchors become the same
    /// run once the eye has settled.
    fn advance(&mut self, i: i64, look: Look, ticks: f32) -> Look {
        let (raw, down, repel) = self.targets(i);
        let target = raw.unwrap_or(look.target);
        let dt = self.grid.step / self.grid.hz;
        let error = Vec2::new(
            signed_turn(look.heading, target, look.rate.x).to_degrees(),
            down - look.pitch,
        );
        let mut rate = look.rate;
        rate.x = eased_rate(error.x, rate.x, dt, TURN_DEG_PER_SECOND);
        rate.y = if repel || rate.y.abs() > LOOK_DEG_PER_SECOND {
            eased_rate_with_accel(
                error.y,
                rate.y,
                dt,
                if repel {
                    PITCH_DEG_PER_SECOND
                } else {
                    LOOK_DEG_PER_SECOND
                },
                REPEL_PITCH_ACCEL,
            )
        } else {
            eased_rate(error.y, rate.y, dt, LOOK_DEG_PER_SECOND)
        };
        let moved = rate * ticks / self.grid.hz;
        let angle = look.angle + moved.x;
        let mut next = Look {
            heading: Vec2::from_angle(angle.to_radians()),
            angle,
            target,
            pitch: look.pitch + moved.y,
            rate,
        };
        if ticks >= self.grid.step {
            let spent = TURN_ACCEL * dt;
            let off = signed_turn(next.heading, target, 0.0).to_degrees();
            if off.abs() < SETTLE_DEG && next.rate.x.abs() <= spent {
                next.heading = target;
                next.angle += off;
                next.rate.x = 0.0;
            }
            if (down - next.pitch).abs() < SETTLE_DEG && next.rate.y.abs() <= spent {
                next.pitch = down;
                next.rate.y = 0.0;
            }
        }
        next
    }

    /// The look of the run from `start` at `tick`.
    fn run_at(&mut self, start: i64, tick: f32) -> Look {
        let (i, into) = self.grid.locate(tick);
        let start = start.min(i);
        let look = self.look(start, i);
        self.advance(i, look, into)
    }
}

/// The eye's look at `tick` (heading, and with `pitched` its pitch toward
/// the work): the heading eases toward the held heading at up to
/// `TURN_DEG_PER_SECOND`, the pitch toward the work at up to
/// `LOOK_DEG_PER_SECOND` (`eased_rate`), so a turn and a look down at the
/// work together stay near the comfortable rate; while a repel plays the
/// pitch moves at up to `PITCH_DEG_PER_SECOND` with faster acceleration
/// (`PITCH_DEG_PER_SECOND` says why).
///
/// The look is integrated in steps of `TURN_STEP_SECONDS` on a fixed grid,
/// in runs that start at rest at fixed anchors every `ANCHOR_SECONDS`. A
/// tick in the interval after anchor `b` blends, by a smoothstep across the
/// interval, from the run that started at anchor `b - 2` to the one that
/// started at `b - 1`, so the view is continuous at every anchor. A run
/// reaches the same look as an earlier one once the eye has settled on its
/// targets (`History::advance`), which takes a few seconds of steady
/// targets, so the blend is usually between equal looks. While the targets
/// never let the eye settle the two runs can differ, and the blend can add
/// up to `blend_rate_max` to the turn, or sweep a whole turn when the runs
/// settle one apart (an open item in docs/play/reference_bar.md). A seek
/// integrates at most three anchor intervals of history, however long the
/// episode. A pure function
/// of frames at or before `tick` (and the frame after it that positions
/// interpolate toward), whatever was asked before.
fn eye_look(
    replay: &Replay,
    pitched: Option<&ReplayRes>,
    fog: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
) -> Look {
    eye_look_with_aspect(replay, pitched, fog, anchors, k, tick, 16. / 9.)
}

fn eye_look_with_aspect(
    replay: &Replay,
    pitched: Option<&ReplayRes>,
    fog: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    aspect: f32,
) -> Look {
    with_history_aspect(replay, pitched, fog, anchors, k, aspect, |h| {
        let (i, _) = h.grid.locate(tick);
        let n = h.grid.anchor_steps();
        let block = i.div_euclid(n);
        let current = ((block - 1) * n).max(h.grid.first);
        let earlier = ((block - 2) * n).max(h.grid.first);
        let start = h.grid.tick(block * n);
        let span = h.grid.tick(n) - h.grid.tick(0);
        let look = h.run_at(current, tick);
        let out = if current != earlier {
            let before = h.run_at(earlier, tick);
            // The runs' angles differ by whole turns as they started; the
            // difference at the interval's start, taken the short way round,
            // fixes which, and from there it changes continuously.
            let (a0, b0) = (h.run_at(current, start), h.run_at(earlier, start));
            let turns = ((a0.angle - b0.angle) / 360.0).round() * 360.0;
            let w = ((tick - start) / span).clamp(0.0, 1.0);
            let w = w * w * (3.0 - 2.0 * w);
            let angle = before.angle + (look.angle - turns - before.angle) * w;
            Look {
                heading: Vec2::from_angle(angle.to_radians()),
                angle,
                pitch: before.pitch + (look.pitch - before.pitch) * w,
                ..look
            }
        } else {
            look
        };
        h.retain_near(tick);
        out
    })
}

/// Run `f` on scientist `k`'s eye history, taking it from the replay's
/// `EyeMemo` and putting back the steps that settled frames decide
/// (`settled_tick`).
fn with_history<R>(
    replay: &Replay,
    pitched: Option<&ReplayRes>,
    fog: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    f: impl FnOnce(&mut History) -> R,
) -> R {
    with_history_aspect(replay, pitched, fog, anchors, k, 16. / 9., f)
}

fn with_history_aspect<R>(
    replay: &Replay,
    pitched: Option<&ReplayRes>,
    fog: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    aspect: f32,
    f: impl FnOnce(&mut History) -> R,
) -> R {
    let key: MemoKey = (
        k,
        fog.mode(),
        anchor_bits(anchors),
        pitched.is_some(),
        crate::art::installed_terrain::revision(replay),
        crate::art::station_layout::revision(replay),
        aspect.to_bits(),
    );
    let grid = Grid::of(replay);
    let memo = replay.table::<EyeMemo>();
    let current_fog = match fog {
        FogHistory::Current(current) => Some(current),
        _ => None,
    };
    // Taken out of the memo while in use (no copy), and put back after.
    let track = memo
        .and_then(|m| {
            m.tracks
                .lock()
                .unwrap_or_else(|e| e.into_inner())
                .1
                .remove(&key)
        })
        .filter(|t| t.grid == grid && t.current_fog.as_ref() == current_fog)
        .unwrap_or_else(|| Track {
            grid,
            current_fog: current_fog.cloned(),
            ..default()
        });
    let mut history = History {
        replay,
        pitched,
        fog,
        anchors,
        k,
        aspect,
        grid,
        track,
        last_fog: None,
    };
    let out = f(&mut history);
    if let Some(memo) = memo {
        let mut track = history.track;
        track.keep_settled(settled_tick(&memo.ticks));
        let mut tracks = memo.tracks.lock().unwrap_or_else(|e| e.into_inner());
        let (clock, map) = &mut *tracks;
        *clock += 1;
        track.used = *clock;
        map.insert(key, track);
        while map.len() > MEMO_KEYS {
            let Some(oldest) = map.iter().min_by_key(|(_, t)| t.used).map(|(k, _)| *k) else {
                break;
            };
            map.remove(&oldest);
        }
    }
    out
}

/// The heading of scientist `k`'s suit at `tick`: toward the same held
/// heading as the eye, turning at `BODY_TURN_DEG_PER_SECOND` without the
/// eye's ease, so a walking suit faces along its path; with `ahead`
/// (`art::motion_plan::may_look_ahead`) a spectator's suit leads into its
/// turns. The eye's own suit is not drawn in first person.
pub fn body_heading(replay: &Replay, view: EgoInputs, k: usize, tick: f32, ahead: bool) -> Vec2 {
    let hz = crate::fx::tick_rate(&replay.episode);
    let step = TURN_STEP_SECONDS * hz;
    let first = (((tick - BODY_TURN_SECONDS * hz) / step).floor() * step).max(0.0);
    let mut h = held_heading(replay, view, k, first, ahead);
    let mut target = h;
    let mut s = first;
    let rate = BODY_TURN_DEG_PER_SECOND / hz;
    // Each step turns toward the heading held at its start, so the suit
    // moves continuously with the tick inside a step as well as across one.
    while s < tick {
        let next = (s + step).min(tick);
        if let Some(raw) = raw_heading(replay, view, k, s, ahead) {
            target = raw;
        }
        h = turn_toward(h, target, (rate * (next - s)).to_radians());
        s = next;
    }
    h
}

/// `from` turned toward `to` by at most `max` radians. A reversal turns
/// counterclockwise.
fn turn_toward(from: Vec2, to: Vec2, max: f32) -> Vec2 {
    let angle = signed_turn(from, to, 0.0);
    Vec2::from_angle(angle.clamp(-max, max))
        .rotate(from)
        .try_normalize()
        .unwrap_or(to)
}

/// The signed angle (radians, counterclockwise positive) to turn `from`
/// onto `to`. A reversal keeps turning the way the view already turns, and
/// from rest turns counterclockwise.
fn signed_turn(from: Vec2, to: Vec2, rate: f32) -> f32 {
    let angle = from.perp_dot(to).atan2(from.dot(to));
    if angle.abs() >= std::f32::consts::PI - 1e-4 {
        if rate < 0.0 {
            -std::f32::consts::PI
        } else {
            std::f32::consts::PI
        }
    } else {
        angle
    }
}

/// How much the scientist is walking at `tick`, 0 to 1, from the eased
/// body's ground speed over the last `STEP_TICKS`.
fn walk_amount(replay: &Replay, k: usize, tick: f32) -> f32 {
    use crate::art::motion_plan::position;
    let (Some(p), Some(before)) = (
        position(replay, k, tick, false),
        position(replay, k, (tick - STEP_TICKS).max(0.0), false),
    ) else {
        return 0.0;
    };
    let speed = p.distance(before) / STEP_TICKS;
    let t = (speed / BOB_FULL_SPEED).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// The vertical walk bob at world time `seconds` for a walk amount.
pub fn bob(walk: f32, seconds: f32) -> f32 {
    let phase = std::f32::consts::TAU * BOB_STEPS_HZ * seconds;
    walk * BOB_HEIGHT * phase.sin()
}

/// The eye's transform from where it stands (`eye`, world space), its
/// heading on the map (x, y as the world's x, z) and the pitch below the
/// horizon in degrees.
pub fn eye_transform(eye: Vec3, heading: Vec2, pitch_deg: f32) -> Transform {
    let h = heading.try_normalize().unwrap_or(Vec2::X);
    let (s, c) = pitch_deg.to_radians().sin_cos();
    let look = Vec3::new(h.x * c, -s, h.y * c);
    Transform::from_translation(eye).looking_to(look, Vec3::Y)
}

/// The vertical field of view, radians, that gives `HFOV_DEG` across a
/// viewport of this aspect (width over height).
pub fn vertical_fov(aspect: f32) -> f32 {
    let half = (HFOV_DEG.to_radians() * 0.5).tan() / aspect.max(0.1);
    2.0 * half.atan()
}

/// The ground under a point as this view draws it.
fn ground(replay: &ReplayRes, fog: Option<&FogView>, p: Vec2) -> f32 {
    if !crate::palette::isometric() {
        return 0.0;
    }
    let known: Vec<_> = crate::art::regions::regions(replay)
        .into_iter()
        .filter(|r| fog.is_none_or(|f| crate::art::regions::region_known(f, r.zone)))
        .collect();
    crate::art::iso_surface::visible_ground_height(p, &known, replay)
}

/// Place the first-person camera: at the scientist's eye over the ground as
/// drawn, looking along its heading a little below the horizon, with a
/// small walk bob. Runs where `fit_iso_camera` runs, which it replaces.
#[allow(clippy::too_many_arguments)]
pub fn fit_ego_camera(
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Option<Res<Playback>>,
    focus: Option<Res<Focus>>,
    fog: Option<Res<FogView>>,
    clock: Option<Res<crate::fx::FxClock>>,
    probe: Option<Res<EgoAt>>,
    look: Option<Res<EgoLook>>,
    anchors: Option<Res<StationAnchors>>,
    eye_fog: EyeFog,
    window: Single<&Window, With<PrimaryWindow>>,
    mut cameras: Query<(&mut Projection, &mut Transform), With<IsoCamera>>,
) {
    if rig.mode != CameraMode::Ego {
        return;
    }
    let Ok((mut projection, mut transform)) = cameras.single_mut() else {
        return;
    };
    let aspect = window.width().max(1.0) / window.height().max(1.0);
    let fov = vertical_fov(aspect);
    match projection.as_mut() {
        Projection::Perspective(p) => {
            if p.fov != fov || p.near != NEAR || p.far != FAR {
                p.fov = fov;
                p.near = NEAR;
                p.far = FAR;
            }
        }
        other => {
            *other = Projection::Perspective(PerspectiveProjection {
                fov,
                near: NEAR,
                far: FAR,
                aspect_ratio: aspect,
                ..default()
            });
        }
    }
    if let Some(probe) = probe {
        let at = clear_of_drawn_station(&replay, probe.ground(&replay.map));
        #[cfg(not(target_arch = "wasm32"))]
        if std::env::var_os("THAW_EGO_DEBUG").is_some() {
            eprintln!("ego probe at {} from {}", at, probe.ground(&replay.map));
        }
        let eye = Vec3::new(
            at.x,
            ground(&replay, fog.as_deref(), at) + EYE_HEIGHT + probe.lift,
            at.y,
        );
        *transform = eye_transform(eye, probe.heading(), probe.pitch_deg);
        return;
    }
    let tick = pb.as_ref().map_or(0.0, |p| p.tick);
    let k = ego_scientist(&replay, focus.map_or(Focus::Team, |f| *f));
    let seconds = clock.map_or(tick / crate::fx::DEFAULT_TICK_RATE, |c| c.t);
    if let Some(eye) = eye_pose_with_aspect(
        &replay,
        fog.as_deref(),
        eye_fog.history(fog.as_deref()),
        anchors.as_deref(),
        k,
        tick,
        seconds,
        aspect,
    ) {
        *transform = eye;
        if let Some(look) = look.filter(|look| look.enabled) {
            transform.rotation = Quat::from_rotation_y(look.yaw)
                * transform.rotation
                * Quat::from_rotation_x(look.pitch);
        }
    }
}

/// The first-person eye of scientist `k` at `tick`: at its drawn position
/// over the ground as drawn, with the walk bob at world time `seconds`,
/// along its eased heading, pitched toward its work while a work beat
/// plays (`eye_look`). A pure function of the view's replay up to `tick`,
/// so the effects that start at the eye (`fx::beats`) and the camera agree.
pub fn eye_pose(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    history: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    seconds: f32,
) -> Option<Transform> {
    eye_pose_with_aspect(replay, fog, history, anchors, k, tick, seconds, 16. / 9.)
}

#[allow(clippy::too_many_arguments)]
fn eye_pose_with_aspect(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    history: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    seconds: f32,
    aspect: f32,
) -> Option<Transform> {
    let at = eye_ground(replay, fog, history, anchors, k, tick)?;
    let terrain_height = with_history(replay, Some(replay), history, anchors, k, |h| {
        h.eased_ground(tick)
    });
    // The step in to the work: one offset, applied here only, after the
    // eased eye.
    let work = work_offset(replay, fog, anchors, k, tick, at);
    let loaded = crate::art::station_layout::inputs(replay).is_some_and(|layout| {
        fog.is_none_or(|fog| crate::art::regions::region_known(fog, layout.zone))
    });
    let work_height = if loaded {
        loaded_work_height(replay, history, anchors, k, tick)
    } else if work.step == Vec2::ZERO {
        0.0
    } else {
        ground(replay, fog, at + work.step) - ground(replay, fog, at)
    };
    let at = at + work.step;
    let eye = Vec3::new(
        at.x,
        terrain_height + work_height + EYE_HEIGHT - work.drop
            + bob(walk_amount(replay, k, tick), seconds),
        at.y,
    );
    let look = eye_look_with_aspect(replay, Some(replay), history, anchors, k, tick, aspect);
    Some(eye_transform(eye, work.turn(look.heading), look.pitch))
}

/// A work step can cross the lip of an actual raised pad. Its instantaneous
/// height difference must not bypass the eye's causal ground easing. Keep
/// the same fixed presentation grid and smooth bell as terrain height, with
/// at most eight historical samples and their own observed fog.
fn loaded_work_height(
    replay: &ReplayRes,
    history: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
) -> f32 {
    let hz = crate::fx::tick_rate(&replay.episode);
    let span = GROUND_EASE_SECONDS * hz;
    let step = TURN_STEP_SECONDS * hz;
    let last = (tick / step).floor();
    let mut sum = 0.0;
    let mut weight = 0.0;
    for back in 0..=7 {
        let at_tick = (last - back as f32) * step;
        let age = tick - at_tick;
        if age <= 0.0 || age >= span || at_tick < 0.0 {
            continue;
        }
        let fog = history.at(replay, at_tick);
        let Some(at) = eye_ground(replay, fog.as_ref(), history, anchors, k, at_tick) else {
            continue;
        };
        let work = work_offset(replay, fog.as_ref(), anchors, k, at_tick, at);
        let delta = ground(replay, fog.as_ref(), at + work.step) - ground(replay, fog.as_ref(), at);
        let u = age / span;
        let w = u * u * (1.0 - u) * (1.0 - u);
        sum += delta * w;
        weight += w;
    }
    if weight > 0.0 { sum / weight } else { 0.0 }
}

/// Where the eye wants to stand at `tick`: the scientist's placed spot,
/// and that spot pushed clear of creatures the view sees, built structures
/// and the station.
fn eye_spot(replay: &Replay, fog: Option<&FogView>, k: usize, tick: f32) -> Option<(Vec2, Vec2)> {
    let empty = FogView::default();
    let p = replay.agent_position(k, tick)?;
    // The eye takes no avoidance step of its own (`art::avoidance`): its
    // body is not drawn, a sidestep would only swing the view, and the eye
    // keeps clear of what it sees with its own push.
    let at = crate::agents::unpushed_position(replay, fog.unwrap_or(&empty), k, tick, p, false);
    let clear = clear_of_creatures(replay, fog, tick, at);
    let clear = clear_of_structures(replay, fog, tick, clear);
    let clear = if fog.is_some_and(|fog| {
        crate::art::station_layout::inputs(replay)
            .is_some_and(|layout| !crate::art::regions::region_known(fog, layout.zone))
    }) {
        clear_of_station(&replay.map, clear)
    } else {
        clear_of_drawn_station(replay, clear)
    };
    Some((at, clear))
}

/// Where the eye stands on the ground at `tick`: the scientist's placed
/// spot, moved by the push clear of the station, built structures and
/// creatures the view sees (`eye_spot`), averaged over the last
/// `CLEAR_EASE_SECONDS`. Each push alone moves a point out of a part,
/// structure or creature by its nearest side, so a scientist crossing the
/// station swapped the side the eye stood on at once (the eye jumped about
/// 90 units in a frame). Averaged, the eye glides across, starting and
/// stopping gently, and may pass closer than the clearance while it does.
/// Each past push is taken under the fog of its own tick, so a creature
/// moves the seat's eye only while the seat sees it, and one coming into
/// view eases the eye aside instead of jumping it.
fn eye_ground(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    history: FogHistory,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
) -> Option<Vec2> {
    let empty = FogView::default();
    let p = replay.agent_position(k, tick)?;
    let here = crate::agents::unpushed_position(replay, fog.unwrap_or(&empty), k, tick, p, false);
    let push = with_history(replay, Some(replay), history, anchors, k, |h| {
        h.eased_push(tick)
    });
    Some(here + push)
}

/// While a deposit plays at the station's door, the eye steps in so the
/// glove can reach it (a process keeps the eye as it is): to a spot
/// `STAND_REACH` on the ground from the door, chosen so the eye neither stands on nor looks
/// through an authored site (`work_blocked`), as near straight back along
/// its look as allows, bending by `BEND` to the door's panel. A gather
/// keeps the eye where it stands and dips it by `GATHER_DIP`, its look left
/// to the heading, which already faces the node; at the door the look
/// turns toward the work, by at most `WORK_TURN_MAX`.
/// The step eases in over `APPROACH_IN` from a beat's start, so the glove
/// reaches the work by the impact, holds while the scientist's action is
/// still work, and eases back over `APPROACH_OUT` once it is not. Each
/// recent beat pulls toward its own work by its own weight, so the eye
/// moves on smoothly between them. A beat that starts while the scientist
/// walks, and a repel, keep the eye where it is. The eye comes this close
/// to the station's door when it deposits or processes: the station's
/// clearance is for walking past, not for work at the door.
const STAND_REACH: f32 = 5.5;
const LEAN_MAX: f32 = 24.0;
/// How far the eye drops while working: a dip toward a node, a bend to the
/// door's panel.
const GATHER_DIP: f32 = 3.0;
const BEND: f32 = 4.0;
const APPROACH_IN: f32 = 0.45;
/// The most the look turns from the scientist's heading toward its work,
/// degrees: within the eye's turn limit over the step's ease.
const WORK_TURN_MAX: f32 = 30.0;
const APPROACH_OUT: f32 = 0.7;
/// The eye keeps this far off an authored site's footprint, and the line
/// to the work may cross one only this close to the work itself (the work
/// point can be on the site).
const SITE_MARGIN: f32 = 1.5;
const SITE_NEAR_WORK: f32 = 3.0;

/// The eye's step in to the work at a tick (`work_offset`): a move on the
/// ground, a drop, and the way to the work it turns to, by `weight`.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct WorkOffset {
    pub step: Vec2,
    pub drop: f32,
    pub face: Option<Vec2>,
    pub weight: f32,
}

impl WorkOffset {
    /// `heading` turned toward the work by the step's weight, by at most
    /// `WORK_TURN_MAX` degrees.
    pub fn turn(&self, heading: Vec2) -> Vec2 {
        match self.face {
            Some(face) if self.weight > 0.0 => {
                let angle = heading.angle_to(face);
                let most = WORK_TURN_MAX.to_radians();
                Vec2::from_angle(angle.clamp(-most, most) * self.weight).rotate(heading)
            }
            _ => heading,
        }
    }
}

/// Whether scientist `k`'s action at `tick` is a move.
fn moving_at(replay: &Replay, k: usize, tick: f32) -> bool {
    replay
        .try_frame(tick)
        .and_then(|f| f.agents.get(k))
        .is_some_and(|a| verb(&a.action) == "move")
}

/// Whether scientist `k`'s action at `tick` is the work of a beat of
/// `kind`: a gather for a gather, and at the station a deposit or a process
/// for either (the station takes deposits through its process slots).
fn working_at(replay: &Replay, k: usize, tick: f32, kind: BeatKind) -> bool {
    replay
        .try_frame(tick)
        .and_then(|f| f.agents.get(k))
        .is_some_and(|a| {
            matches!(
                (verb(&a.action), kind),
                ("gather", BeatKind::Gather)
                    | ("deposit" | "process", BeatKind::Deposit | BeatKind::Process)
            )
        })
}

/// Whether a spot on the ground is on an authored work site the eye must
/// not stand in: a geothermal site's scan rocks, or a cryo outcrop as first
/// person draws it. A function of the public map only.
fn work_blocked(replay: &Replay, p: Vec2) -> bool {
    crate::art::iso_geothermal_site::on_rocks(replay, p, SITE_MARGIN)
        || crate::art::iso_resource_site::eye_footprints(replay)
            .iter()
            .any(|&(c, r)| p.distance(c) < r + SITE_MARGIN)
}

/// Where to stand `stand` from `site` on the ground to work it: the first
/// spot, turning out from straight back along the way the eye looks
/// (`look`) in steps of a sixteenth of a turn, that is clear of the
/// authored sites with a clear line to the work; else straight back. So
/// the eye mostly keeps looking the way it does and turns only to see past
/// a site.
fn work_stand(replay: &Replay, site: Vec2, look: Vec2, stand: f32) -> Vec2 {
    let back = -look.try_normalize().unwrap_or(Vec2::Y);
    let clear = |spot: Vec2| {
        !work_blocked(replay, spot)
            && (1..8).all(|i| {
                let q = spot.lerp(site, i as f32 / 8.0);
                q.distance(site) < SITE_NEAR_WORK || !work_blocked(replay, q)
            })
    };
    for i in 0..=8 {
        for sign in [1.0, -1.0] {
            let turn = Vec2::from_angle(sign * i as f32 * std::f32::consts::TAU / 16.0);
            let spot = site + turn.rotate(back) * stand;
            if clear(spot) {
                return spot;
            }
        }
    }
    site + back * stand
}

/// The recent beats pulling the eye in at `tick`, with their weights: each
/// eases in over `APPROACH_IN` from its start, holds while the scientist's
/// action is still work, and eases out over `APPROACH_OUT` after its end or
/// the work's, whichever is later (a smootherstep both ways). A beat begun
/// on the move pulls nothing.
fn work_pulls(replay: &Replay, k: usize, tick: f32, service: bool) -> Vec<(&Beat, f32)> {
    let Some(table) = replay.table::<BeatTable>() else {
        return Vec::new();
    };
    let hz = crate::fx::tick_rate(&replay.episode);
    let (ramp_in, ramp_out) = (APPROACH_IN * hz, APPROACH_OUT * hz);
    let loaded_bays = crate::art::station_layout::inputs(replay);
    table
        .weighted(k, tick, ramp_in, f32::MAX)
        .enumerate()
        .filter(|(_, (beat, _))| {
            (matches!(beat.kind, BeatKind::Gather | BeatKind::Deposit)
                || (service && beat.kind == BeatKind::Process))
                && !moving_at(replay, k, beat.start)
        })
        .map(|(i, (beat, w_in))| {
            let end = beat.start + beat.length;
            // The newest beat holds while the action is still its work:
            // the latest tick, back to its end, the action was work of its
            // kind. Loaded bays retain an outgoing station-work hold while
            // its successor acquires that same contact. The compact station
            // keeps the original newest-beat policy. Only actual work frames
            // inside the release window can extend a hold.
            let owned_station = loaded_bays.as_ref().is_some_and(|layout| {
                beat.zone == Some(layout.zone)
                    && matches!(beat.kind, BeatKind::Process | BeatKind::Deposit)
            });
            let mut held = if owned_station {
                observed_station_end(replay, beat, tick).unwrap_or(end)
            } else {
                end
            };
            let mut t = tick.floor();
            while !owned_station && i == 0 && t > end && tick - t <= ramp_out {
                if working_at(replay, k, t, beat.kind) {
                    held = t.max(end);
                    break;
                }
                t -= 1.0;
            }
            let w_out = (1.0 - (tick - held) / ramp_out).clamp(0.0, 1.0);
            let w = w_in.min(w_out);
            (beat, w * w * w * (w * (w * 6.0 - 15.0) + 10.0))
        })
        .filter(|(_, w)| *w > 0.0)
        .collect()
}

/// The observed interval belonging to this station beat. An outgoing
/// process holds through its own completion, never through a later process
/// after departure. Only frames and receipts already observed at `tick`
/// count; a result-only gesture retains its finite schedule.
fn observed_station_end(replay: &Replay, beat: &Beat, tick: f32) -> Option<f32> {
    let mut started = false;
    for frame in replay
        .frames
        .iter()
        .filter(|f| f.tick >= beat.observed_tick())
        .take_while(|f| f.tick as f32 <= tick)
    {
        let agent = frame.agents.get(beat.agent)?;
        let action = verb(&agent.action);
        if matches!(agent.last_result.as_deref(), Some("canceled" | "failed"))
            && agent.last.as_deref().is_some_and(|last| {
                verb(last)
                    == if beat.kind == BeatKind::Process {
                        "process"
                    } else {
                        "deposit"
                    }
            })
            && let Some(at) = agent.last_tick
            && at >= beat.event_tick
            && at <= frame.tick
        {
            return Some(at as f32);
        }
        if beat.kind == BeatKind::Process {
            if action == "process" {
                started = true;
            } else if started {
                return Some(frame.tick as f32);
            }
        } else if action == "move" {
            return Some(frame.tick as f32);
        }
    }
    started.then_some(tick)
}

/// How settled the eye's step in is for scientist `k` at `tick`, 0 to 1:
/// the glove reaches the work only as the eye arrives. Outside a beat, for
/// a repel (which does not step in) and for a beat begun on the move, it
/// counts as settled.
pub fn work_settled(replay: &Replay, k: usize, tick: f32) -> f32 {
    let Some((beat, _)) = replay.table::<BeatTable>().and_then(|t| t.active(k, tick)) else {
        return 1.0;
    };
    let loaded_bays = crate::art::station_layout::inputs(replay).is_some();
    if beat.kind == BeatKind::Repel
        || (beat.kind == BeatKind::Process && !loaded_bays)
        || moving_at(replay, k, beat.start)
    {
        return 1.0;
    }
    work_pulls(replay, k, tick, loaded_bays)
        .into_iter()
        .map(|(_, w)| w)
        .fold(0.0, f32::max)
}

/// The eye's step in to the work while scientist `k` works at `tick`, from
/// where it would stand (`at`). A pure function of the view's beats, map,
/// frame and drawn ground up to `tick`.
pub fn work_offset(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    at: Vec2,
) -> WorkOffset {
    let eye = Vec3::new(at.x, ground(replay, fog, at) + EYE_HEIGHT, at.y);
    let look = heading_in(replay, EgoInputs { fog, anchors }, k, tick);
    let (mut pull, mut drop, mut face) = (Vec2::ZERO, 0.0_f32, Vec2::ZERO);
    let (mut total, mut most) = (0.0_f32, 0.0_f32);
    let service = anchors.and_then(|a| a.service);
    let layout = crate::art::station_layout::inputs(replay)
        .filter(|layout| fog.is_none_or(|fog| crate::art::regions::region_known(fog, layout.zone)));
    for (beat, w) in work_pulls(replay, k, tick, service.is_some() || layout.is_some()) {
        let Some(site) = work_site(replay, fog, anchors, beat, tick, eye) else {
            continue;
        };
        let site = Vec2::new(site.x, site.z);
        let station_work = matches!(beat.kind, BeatKind::Deposit | BeatKind::Process);
        let loaded_stand = layout
            .as_ref()
            .filter(|layout| station_work && beat.zone == Some(layout.zone))
            .and_then(|layout| {
                if layout.joint_work_stance() {
                    // The body already acquires the measured exterior stance.
                    // Do not move its eye onto the platform independently.
                    (at.distance(layout.bays[k % 4].approach) <= LEAN_MAX
                        && layout.clear_at(at, 4.0))
                    .then_some(at)
                } else {
                    layout.work_stand(k, at, STAND_REACH, LEAN_MAX)
                }
            });
        let service_stand = service
            .filter(|_| matches!(beat.kind, BeatKind::Deposit | BeatKind::Process))
            .and_then(|s| service_stand(replay, at, site, s.outward));
        if station_work
            && ((layout.is_some() && loaded_stand.is_none())
                || (layout.is_none() && service.is_some() && service_stand.is_none()))
        {
            continue;
        }
        // A gather keeps the eye where it stands and only dips toward the
        // node; the look turns to it and the reach does the rest. Work at
        // the station's door steps in to it.
        let (spot, down) = match beat.kind {
            BeatKind::Gather => (at, GATHER_DIP),
            _ => (
                loaded_stand
                    .or(service_stand)
                    .unwrap_or_else(|| work_stand(replay, site, look, STAND_REACH)),
                BEND,
            ),
        };
        let step = (spot - at).clamp_length_max(LEAN_MAX);
        pull += step * w;
        drop += down * w;
        // The way to the work from where the step settles. A gather's look
        // is the heading's own: it already faces the node, and turning past
        // it would outrun the eye's turn limit.
        if beat.kind != BeatKind::Gather {
            face += (site - spot).normalize_or_zero() * w;
        }
        total += w;
        most = most.max(w);
    }
    if total <= 0.0 {
        return WorkOffset::default();
    }
    WorkOffset {
        step: pull / total * most,
        drop: drop / total * most,
        face: face.try_normalize(),
        weight: most,
    }
}

/// Optional service work approaches the outward face only. A scientist on
/// the opposite apron cannot take a straight presentation step through the
/// habitat or another station module. Walking still follows the public map.
fn service_stand(replay: &Replay, at: Vec2, site: Vec2, outward: Vec3) -> Option<Vec2> {
    let center = replay.map.zones.iter().find(|z| z.is_outpost)?;
    let center = Vec2::new(center.x, center.y);
    let spot = site + Vec2::new(outward.x, outward.z) * STAND_REACH;
    if spot.distance(at) > LEAN_MAX || work_blocked(replay, spot) {
        return None;
    }
    // Sample more finely than the station's smallest solid footprint, with
    // a half-unit eye margin. The existing model oracle covers these bounds.
    let count = (at.distance(spot) / 0.25).ceil().max(1.0) as usize;
    let clear = (0..=count).all(|i| {
        let q = at.lerp(spot, i as f32 / count as f32) - center;
        q.length() >= STATION_HAB + 0.5
            && STATION_SOLIDS.iter().all(|&(lo, hi)| {
                let lo = Vec2::from_array(lo) - Vec2::splat(0.5);
                let hi = Vec2::from_array(hi) + Vec2::splat(0.5);
                q.x < lo.x || q.x > hi.x || q.y < lo.y || q.y > hi.y
            })
    });
    clear.then_some(spot)
}

/// The station's solid parts on the ground (`thaw_station.glb`, placed at
/// the outpost's center without a turn): each part's footprint as a box,
/// minimum and maximum corner in world x and z from the center, covering
/// everything of it more than 3 units tall. In order: the north and west
/// huts, the stack, the tanks, the mast and frame. The hab's drum is
/// `STATION_HAB` round the center. A test checks them against the model.
const STATION_SOLIDS: [([f32; 2], [f32; 2]); 5] = [
    ([42.0, -64.0], [76.0, -36.0]),
    ([-66.0, -50.0], [-32.0, -24.0]),
    // Cover the westward mast and retain its old service apron so moving
    // scenery does not reroute the recorded first-person eye.
    ([-38.0, -44.0], [-14.0, -32.0]),
    ([32.0, -28.0], [58.0, -6.0]),
    ([10.0, 28.0], [38.0, 52.0]),
];
/// The hab's drum and pad: a disk of this radius round the center.
const STATION_HAB: f32 = 21.0;
/// The eye keeps this far (world units, on the ground) from the station's
/// parts, and this far from the hab's drum, so a scientist on the apron
/// does not look out with a tank, a hut or the hab's wall filling the
/// frame. The eye stands up to this far from the scientist's own spot
/// there (its body is not drawn in first person).
pub const STATION_EYE_CLEAR: f32 = 24.0;
pub const STATION_HAB_CLEAR: f32 = 12.0;

/// Move a point on the ground out of the station's solid parts and the
/// clearance round them, by the least distance: a function of the point
/// and the public station layout only. Points farther away do not move.
pub fn clear_of_station(map: &crate::replay::MapData, at: Vec2) -> Vec2 {
    let Some(center) = map
        .zones
        .iter()
        .filter(|z| z.is_outpost)
        .map(|z| Vec2::new(z.x, z.y))
        .min_by(|a, b| a.distance(at).total_cmp(&b.distance(at)))
    else {
        return at;
    };
    let mut q = at - center;
    if q.length() > 140.0 {
        return at;
    }
    // A few passes settle a point pushed from one part toward another.
    for _ in 0..6 {
        let mut moved = false;
        let hab = STATION_HAB + STATION_HAB_CLEAR;
        if q.length() < hab {
            q = q.try_normalize().unwrap_or(Vec2::NEG_Y) * hab;
            moved = true;
        }
        for (lo, hi) in STATION_SOLIDS {
            let (lo, hi) = (Vec2::from_array(lo), Vec2::from_array(hi));
            let mid = (lo + hi) * 0.5;
            let half = (hi - lo) * 0.5;
            let d = q - mid;
            let outside = (d.abs() - half).max(Vec2::ZERO);
            let gap = outside.length();
            if gap > 0.0 {
                if gap < STATION_EYE_CLEAR - 1e-3 {
                    q += outside * d.signum() / gap * (STATION_EYE_CLEAR - gap);
                    moved = true;
                }
            } else {
                // Inside the box: out through its nearest side.
                let room = half - d.abs();
                if room.x < room.y {
                    q.x = mid.x + d.x.signum() * (half.x + STATION_EYE_CLEAR);
                } else {
                    q.y = mid.y + d.y.signum() * (half.y + STATION_EYE_CLEAR);
                }
                moved = true;
            }
        }
        if !moved {
            break;
        }
    }
    // Between two parts closer than twice the clearance the passes can
    // trade the point back and forth: then walk it out from the center.
    let out = q.try_normalize().unwrap_or(Vec2::NEG_Y);
    while !station_clear(q) {
        q += out * 2.0;
    }
    center + q
}

/// Optional loaded layouts use their actual tall triangles. The bundled
/// station retains its established clearance and reference camera behavior.
pub(crate) fn clear_of_drawn_station(replay: &Replay, at: Vec2) -> Vec2 {
    crate::art::station_layout::inputs(replay).map_or_else(
        || clear_of_station(&replay.map, at),
        |layout| layout.clear(at, 4.0),
    )
}

/// The eye keeps this far (world units, on the ground) from a leviathan
/// the view can see. The leviathan spans about a hundred units wing to wing
/// and holds low over the zone it attacks, so a scientist under it would
/// otherwise look up into its hull from inside arm's reach, with the near
/// plane cutting it. From here the eye sees the whole animal, as the
/// station clearance keeps the eye off the tanks.
pub const LEVIATHAN_EYE_CLEAR: f32 = 48.0;

/// Move a point on the ground out of the clearance round every leviathan
/// the view can see, by the least distance. Only creatures the view draws
/// count: with fog, a creature hidden from the view never moves the eye,
/// and positions come from the frame at the tick (no blend toward a later
/// frame); without fog, the blended positions the animals are drawn at.
/// Points farther away do not move.
pub fn clear_of_creatures(replay: &Replay, fog: Option<&FogView>, tick: f32, at: Vec2) -> Vec2 {
    let leviathan = |kind: &str| crate::fauna::shape_kind(kind) == "leviathan";
    let places: Vec<Vec2> = match fog.filter(|f| f.on) {
        None => replay
            .fauna_at(tick)
            .into_iter()
            .filter(|(f, _)| leviathan(&f.kind))
            .map(|(_, p)| p)
            .collect(),
        Some(fog) => replay
            .try_frame(tick)
            .map(|frame| {
                frame
                    .fauna
                    .iter()
                    .filter(|f| leviathan(&f.kind) && !fog.fauna_hidden(f.id))
                    .map(|f| Vec2::new(f.x, f.y))
                    .collect()
            })
            .unwrap_or_default(),
    };
    let disks: Vec<(Vec2, f32)> = places
        .into_iter()
        .map(|c| (c, LEVIATHAN_EYE_CLEAR))
        .collect();
    push_out(at, &disks)
}

/// The eye keeps this far (world units, on the ground) past a built
/// structure's half width: a builder stands where it builds, so its eye
/// would otherwise sit inside the field station or relay it just raised.
pub const STRUCTURE_EYE_CLEAR: f32 = 4.0;

/// Move a point on the ground out of every built structure the view draws
/// (`presentation::structure_shown`, the frame at the tick), to its half
/// width plus `STRUCTURE_EYE_CLEAR`, by the least distance, as
/// `clear_of_station` does for the station. Points farther away do not move.
pub fn clear_of_structures(replay: &Replay, fog: Option<&FogView>, tick: f32, at: Vec2) -> Vec2 {
    let empty = FogView::default();
    let fog = fog.unwrap_or(&empty);
    let Some(frame) = replay.try_frame(tick) else {
        return at;
    };
    let places: Vec<(Vec2, f32)> = frame
        .structures
        .iter()
        .map(|s| (Vec2::new(s.x, s.y), s.kind.as_str()))
        .filter(|(c, _)| crate::art::presentation::structure_shown(replay, fog, *c))
        .map(|(c, kind)| {
            (
                c,
                crate::art::presentation::structure_half_width(kind) + STRUCTURE_EYE_CLEAR,
            )
        })
        .collect();
    push_out(at, &places)
}

/// Move `at` out of every disk (center, radius) by the least distance, in a
/// few passes for disks that overlap. Straight over a center it leaves
/// toward the map's south, a fixed choice.
fn push_out(at: Vec2, disks: &[(Vec2, f32)]) -> Vec2 {
    let mut q = at;
    for _ in 0..4 {
        let mut moved = false;
        for &(c, radius) in disks {
            let d = q - c;
            if d.length() < radius - 1e-3 {
                q = c + d.try_normalize().unwrap_or(Vec2::NEG_Y) * radius;
                moved = true;
            }
        }
        if !moved {
            break;
        }
    }
    q
}

/// Whether `q` (from the station's center) keeps the eye's clearance from
/// every part.
fn station_clear(q: Vec2) -> bool {
    q.length() >= STATION_HAB + STATION_HAB_CLEAR - 0.01
        && STATION_SOLIDS.iter().all(|&(lo, hi)| {
            let outside = (Vec2::from_array(lo) - q)
                .max(q - Vec2::from_array(hi))
                .max(Vec2::ZERO);
            outside.length() >= STATION_EYE_CLEAR - 0.01
        })
}

/// While a work beat plays the eye looks down (or up) at the work, as far
/// as `WORK_PITCH_MAX` below the horizon and `WORK_PITCH_MIN` above it; a
/// repel may look up as far as `REPEL_PITCH_MIN`, at a leviathan hovering
/// over the zone: no further, so the horizon stays in frame and the eye
/// sees the animal against the land rather than its underside alone.
const WORK_PITCH_MAX: f32 = 40.0;
const WORK_PITCH_MIN: f32 = -6.0;
const REPEL_PITCH_MIN: f32 = -30.0;
/// The look toward the work eases in and out over this many world seconds
/// at the ends of a run of beats.
const WORK_EASE_SECONDS: f32 = 0.2;

/// The pitch the eye looks at the work with at `tick` (`raw_work_pitch`),
/// and whether a repel is playing, for `eased_look`.
fn work_look(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    eye: Vec3,
    aspect: f32,
) -> (f32, bool) {
    let repel = replay
        .table::<BeatTable>()
        .and_then(|table| table.active(k, tick))
        .is_some_and(|(beat, _)| beat.kind == BeatKind::Repel);
    (
        raw_work_pitch_with_aspect(replay, fog, anchors, k, tick, eye, aspect),
        repel,
    )
}

/// The eye's pitch toward the work at `tick`, degrees below the horizon:
/// `PITCH_DEG`, eased toward the work site of the beat playing
/// (`work_site`) by the beat queue's work weight, so a run of quick beats
/// holds the look and the eye rises again as the last one settles.
#[cfg(test)]
fn raw_work_pitch(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    eye: Vec3,
) -> f32 {
    raw_work_pitch_with_aspect(replay, fog, anchors, k, tick, eye, 16. / 9.)
}

fn raw_work_pitch_with_aspect(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    eye: Vec3,
    aspect: f32,
) -> f32 {
    let Some(table) = replay.table::<BeatTable>() else {
        return PITCH_DEG;
    };
    let ramp = WORK_EASE_SECONDS * crate::fx::tick_rate(&replay.episode);
    let layout = crate::art::station_layout::inputs(replay)
        .filter(|layout| fog.is_none_or(|fog| crate::art::regions::region_known(fog, layout.zone)));
    let pulls = if layout.is_some() {
        work_pulls(replay, k, tick, true)
    } else {
        Vec::new()
    };
    // A spectator's finite process gesture can finish before the observed
    // processing action does. Keep an owned panel readable while that real
    // action still holds, without changing the default beat schedule.
    let held = pulls.iter().find(|(beat, _)| {
        matches!(beat.kind, BeatKind::Process | BeatKind::Deposit)
            && working_at(replay, k, tick, beat.kind)
    });
    let w = table
        .work_weight(k, tick, ramp)
        .max(held.map_or(0.0, |(_, w)| *w));
    if w <= 0.0 {
        return PITCH_DEG;
    }
    let Some(beat) = held
        .map(|(beat, _)| *beat)
        .or_else(|| table.active(k, tick).map(|(beat, _)| beat))
    else {
        return PITCH_DEG;
    };
    let eye = if matches!(beat.kind, BeatKind::Process | BeatKind::Deposit) {
        layout
            .as_ref()
            .and_then(|layout| {
                if layout.joint_work_stance() {
                    Some(eye.xz())
                } else {
                    layout.work_stand(k, eye.xz(), STAND_REACH, LEAN_MAX)
                }
            })
            .map_or(eye, |spot| {
                let approach = pulls
                    .iter()
                    .find(|(b, _)| b.start == beat.start)
                    .map_or(0.0, |(_, w)| *w);
                let step = (spot - eye.xz()).clamp_length_max(LEAN_MAX) * approach;
                eye + Vec3::new(
                    step.x,
                    ground(replay, fog, eye.xz() + step)
                        - ground(replay, fog, eye.xz())
                        - BEND * approach,
                    step.y,
                )
            })
    } else {
        eye
    };
    if matches!(beat.kind, BeatKind::Process | BeatKind::Deposit)
        && let Some(layout) = layout.as_ref().filter(|layout| layout.joint_work_stance())
        && let Some(pitch) = framed_assembly_pitch(
            &layout.bays[k % 4],
            &layout.task_vertices[k % 4],
            eye,
            aspect,
        )
    {
        let w = w * w * (3.0 - 2.0 * w);
        return PITCH_DEG + (pitch.clamp(WORK_PITCH_MIN, WORK_PITCH_MAX) - PITCH_DEG) * w;
    }
    let site = if matches!(beat.kind, BeatKind::Process | BeatKind::Deposit)
        && let Some(layout) = layout.as_ref().filter(|layout| layout.joint_work_stance())
    {
        // The contact remains the physical effect and hand target. Looking
        // at the complete measured upper assembly keeps its housing visible.
        Some(layout.bays[k % 4].task_focus)
    } else if beat.kind == BeatKind::Process
        && crate::art::station_layout::inputs(replay).is_none()
        && anchors.is_none_or(|a| a.service.is_none())
    {
        beat_site(
            replay,
            EgoInputs { fog, anchors },
            beat,
            tick,
            Vec2::new(eye.x, eye.z),
        )
        .map(|site| {
            anchors.and_then(|a| a.stack_top).unwrap_or(Vec3::new(
                site.x,
                ground(replay, fog, site) + 8.0,
                site.y,
            ))
        })
    } else {
        work_site(replay, fog, anchors, beat, tick, eye)
    };
    let Some(site) = site else {
        return PITCH_DEG;
    };
    let across = Vec2::new(site.x - eye.x, site.z - eye.z).length();
    let up_most = if beat.kind == BeatKind::Repel {
        REPEL_PITCH_MIN
    } else {
        WORK_PITCH_MIN
    };
    let down = (eye.y - site.y)
        .atan2(across)
        .to_degrees()
        .clamp(up_most, WORK_PITCH_MAX);
    let w = w * w * (3.0 - 2.0 * w);
    PITCH_DEG + (down - PITCH_DEG) * w
}

/// A complete housing that fits at this shared body/eye stance. A stance
/// too close retains its original upper-task aim; it cannot claim complete
/// framing by cutting the housing or changing the camera's field of view.
fn framed_assembly_pitch(
    bay: &crate::art::station_layout::Bay,
    vertices: &[Vec3],
    eye: Vec3,
    aspect: f32,
) -> Option<f32> {
    let forward = (bay.task_focus.xz() - eye.xz()).try_normalize()?;
    let mut angles = Vec2::new(f32::MAX, f32::MIN);
    for vertex in vertices {
        let depth = (vertex.xz() - eye.xz()).dot(forward);
        if depth <= 0.0 {
            return None;
        }
        let angle = (eye.y - vertex.y).atan2(depth);
        angles.x = angles.x.min(angle);
        angles.y = angles.y.max(angle);
    }
    let half = ((vertical_fov(aspect) * 0.5).tan() * 0.95).atan();
    ((angles.y - angles.x) < half * 2.0).then_some((angles.x + angles.y).to_degrees() * 0.5)
}

/// Where a beat works in the world, for the eye to look at and the glove to
/// touch: the near face of the node's site toward the eye (`gather_face`),
/// the station's door (deposit and process), or the creature's body at its
/// near side toward the eye.
/// None for work away from these. Reads only the view's beat, map, frame
/// and drawn ground.
pub fn work_site(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    beat: &Beat,
    tick: f32,
    eye: Vec3,
) -> Option<Vec3> {
    if beat.observed_gather() {
        return crate::fx::beats::frozen_gather_site(replay, beat, fog, tick, true);
    }
    let site = beat_site(
        replay,
        EgoInputs { fog, anchors },
        beat,
        tick,
        Vec2::new(eye.x, eye.z),
    )?;
    match beat.kind {
        BeatKind::Gather => {
            let replacement = beat
                .node
                .and_then(|id| replay.map.resources.iter().find(|node| node.id == id))
                .is_some_and(|node| {
                    crate::art::presentation::replaces_resource(&node.resource_type)
                });
            if replacement {
                let empty = FogView::default();
                let default_anchors = StationAnchors::default();
                crate::fx::beats::observed_work_site(
                    replay,
                    fog.unwrap_or(&empty),
                    anchors.unwrap_or(&default_anchors),
                    beat,
                    tick,
                    eye,
                    true,
                )
            } else {
                Some(gather_face(replay, fog, beat, site, eye))
            }
        }
        BeatKind::Deposit | BeatKind::Process => {
            let outpost = replay.map.zones.iter().find(|z| z.is_outpost)?;
            if let Some(layout) = crate::art::station_layout::inputs(replay)
                && layout.zone == outpost.id
                && fog.is_none_or(|fog| crate::art::regions::region_known(fog, outpost.id))
            {
                return Some(layout.bays[beat.agent % 4].contact);
            }
            if fog.is_none_or(|fog| crate::art::regions::region_known(fog, outpost.id))
                && let Some(service) = anchors.and_then(|a| a.service)
            {
                return service.contact(beat.kind);
            }
            let anchor = anchors.and_then(|a| a.work_panel());
            Some(anchor.unwrap_or(Vec3::new(site.x, ground(replay, fog, site) + 8.0, site.y)))
        }
        BeatKind::Repel => {
            let fauna = replay
                .try_frame(tick)?
                .fauna
                .iter()
                .find(|f| f.x == site.x && f.y == site.y)?;
            let (lift, body) = crate::fx::beats::fauna_body(&fauna.kind);
            let center = Vec3::new(site.x, ground(replay, fog, site) + lift, site.y);
            Some(center + (eye - center).normalize_or_zero() * body)
        }
    }
}

/// In first person a gather works the face of its node's site nearest the
/// eye, not the seam inside it that the isometric effects use (which lies
/// among a cryo outcrop's spires or within a vent's scan rocks): for a cryo
/// outcrop the edge of its crystal mass toward the eye at `FACE_CRYSTAL`
/// over the ground, for a geothermal site the edge of its rocks at
/// `FACE_ROCK`, and for any other node its work point at `FACE_GROUND`. A
/// function of the public map, the beat and the eye.
const FACE_CRYSTAL: f32 = 3.0;
const FACE_ROCK: f32 = 2.0;
const FACE_GROUND: f32 = 1.2;

pub(crate) fn gather_face(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    beat: &Beat,
    seam: Vec2,
    eye: Vec3,
) -> Vec3 {
    let from = Vec2::new(eye.x, eye.z);
    let node = beat
        .node
        .and_then(|id| replay.map.resources.iter().find(|n| n.id == id));
    let on_ground = |p: Vec2, over: f32| Vec3::new(p.x, ground(replay, fog, p) + over, p.y);
    if let Some((center, radius)) =
        node.and_then(|n| crate::art::iso_resource_site::eye_mass(replay, n))
    {
        let toward = (from - center).try_normalize().unwrap_or(Vec2::Y);
        return on_ground(center + toward * radius, FACE_CRYSTAL);
    }
    if let Some(face) = node
        .filter(|n| n.resource_type == "geothermal_ore")
        .and_then(|n| crate::art::iso_geothermal_site::rock_face(replay, n.zone_id, from))
    {
        return on_ground(face, FACE_ROCK);
    }
    on_ground(seam, FACE_GROUND)
}

/// The seat's own work in first person: the beat scientist `k` plays at
/// `tick` while it stands at the work, when this view may show its action
/// cues (`iso_effects::agent_visible`: in a seat only the seat's own) and,
/// for a repel, sees a creature to repel.
pub fn own_work<'a>(
    replay: &'a Replay,
    fog: &FogView,
    seat: Option<usize>,
    k: usize,
    tick: f32,
) -> Option<(&'a Beat, f32)> {
    let here = replay.agent_position(k, tick)?;
    if !crate::art::iso_effects::agent_visible(k, seat, fog, Some(here)) {
        return None;
    }
    let (beat, u) = work_beat(replay, k, tick)?;
    // A repel with no creature in view has nothing to work at: the
    // isometric suit does not pose for it either.
    if beat.kind == BeatKind::Repel {
        let from = observed_apron(replay, Some(fog), k, here);
        let view = EgoInputs {
            fog: Some(fog),
            anchors: None,
        };
        beat_site(replay, view, beat, tick, from)?;
    }
    Some((beat, u))
}

/// The view-model: the scientist's own gloved hand and tool in the lower
/// right of the first-person frame while it works. A child of the camera,
/// drawn in the world (so a world-only capture shows it), hidden in the
/// isometric cameras, while walking and while idle.
#[derive(Component)]
pub struct ViewModel;

#[derive(Component)]
pub struct AuthoredViewModel;

#[derive(Component)]
pub struct ViewModelSurface {
    root: Entity,
    instrument: bool,
}

/// Parts of the view-model a beat changes: the sleeve takes the suit's
/// role enamel, the tool shows for a gather or a repel, the tip glows at
/// the impact.
#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
pub enum ViewModelPart {
    Sleeve,
    Tool,
    Tip,
}

/// The view-model's distance in front of the eye, world units (an arm's
/// reach of an 18.6-unit scientist), and the screen point its glove rests
/// at, as fractions of the half frame (right, up).
const VM_DEPTH: f32 = 4.2;
const VM_REST: Vec2 = Vec2::new(0.40, -0.50);
/// Below the frame by this fraction of the half height while lowered.
const VM_LOWERED: f32 = 0.85;
/// Where the tool's tip is in the view-model's own space.
pub const VM_TIP: Vec3 = Vec3::new(-0.3, 0.42, -1.9);

/// A role's enamel (the suits' `role enamel` material), linear: surveyor,
/// engineer, biologist, by scientist index as the suits are given out.
pub fn role_enamel(k: usize) -> LinearRgba {
    match k % 3 {
        0 => LinearRgba::rgb(0.72, 0.75, 0.04),
        1 => LinearRgba::rgb(0.75, 0.07, 0.15),
        _ => LinearRgba::rgb(0.10, 0.87, 0.58),
    }
}

fn ease_out(x: f32) -> f32 {
    1.0 - (1.0 - x.clamp(0.0, 1.0)).powi(3)
}

fn ease_in(x: f32) -> f32 {
    x.clamp(0.0, 1.0).powi(2)
}

/// The view-model's pose in the camera's space at beat progress `u`, for a
/// vertical field of view `vfov` (radians) and an aspect (width over
/// height): it rises into the lower right over the first fifth of the
/// beat, winds back to the impact (`fx::beats` phases), strikes forward
/// and down, holds and settles, and sinks out of the frame over the last
/// fifth. A function of the beat's progress only.
#[cfg(test)]
pub fn view_model_pose(kind: BeatKind, u: f32, vfov: f32, aspect: f32) -> Transform {
    view_model_raised(kind, u, beat_raise(u), vfov, aspect)
}

/// How far a single beat raises the view-model at progress `u`: in over
/// its first fifth, out over its last.
fn beat_raise(u: f32) -> f32 {
    ease_out(u / 0.2).min(1.0 - ease_in((u - 0.8) / 0.2))
}

/// `view_model_pose` with the raise given (0 below the frame, 1 in the
/// lower right), for a run of beats that holds the arm up between them.
pub fn view_model_raised(kind: BeatKind, u: f32, raise: f32, vfov: f32, aspect: f32) -> Transform {
    use crate::fx::beats::{HOLD_END, IMPACT};
    let hh = VM_DEPTH * (vfov * 0.5).tan();
    let hw = hh * aspect;
    let (wind, strike, push) = match kind {
        BeatKind::Gather => (0.5, -0.4, 0.5),
        BeatKind::Repel => (0.2, 0.3, 0.7),
        BeatKind::Deposit => (0.15, -0.1, 1.3),
        BeatKind::Process => (0.1, -0.25, 0.8),
    };
    let (pitch, thrust) = if u < IMPACT {
        (wind * ease_out(u / IMPACT), 0.0)
    } else if u < IMPACT + 0.06 {
        let a = ease_in((u - IMPACT) / 0.06);
        (wind + (strike - wind) * a, push * a)
    } else if u < HOLD_END {
        (strike, push)
    } else {
        let a = ease_out((u - HOLD_END) / (1.0 - HOLD_END));
        (strike * (1.0 - a), push * (1.0 - a))
    };
    let at = Vec3::new(
        VM_REST.x * hw,
        (VM_REST.y - (1.0 - raise) * VM_LOWERED) * hh,
        -VM_DEPTH - thrust,
    );
    Transform::from_translation(at)
        .with_rotation(Quat::from_rotation_y(0.3) * Quat::from_rotation_x(0.1 + pitch))
}

/// The most the view-model's tool turns toward the work, radians: a repel
/// aims at its creature, a gather leans toward its node.
const VM_AIM_REPEL: f32 = 0.9;
const VM_AIM_GATHER: f32 = 0.45;

/// `view_model_pose`, with the tool turned toward the work (`target`,
/// world space, seen from `eye`): a repel's by up to `VM_AIM_REPEL`, so the
/// pulse leaves the tool's tip along the tool, a gather's by up to
/// `VM_AIM_GATHER`. A deposit or a process keeps its pose (the glove alone
/// reaches ahead).
pub fn view_model_aimed(
    kind: BeatKind,
    u: f32,
    raise: f32,
    vfov: f32,
    aspect: f32,
    eye: Transform,
    target: Option<Vec3>,
) -> Transform {
    let mut pose = view_model_raised(kind, u, raise, vfov, aspect);
    let most = match kind {
        BeatKind::Repel => VM_AIM_REPEL,
        BeatKind::Gather => VM_AIM_GATHER,
        _ => 0.0,
    };
    let Some(target) = target.filter(|_| most > 0.0) else {
        return pose;
    };
    let local = eye.compute_affine().inverse().transform_point3(target);
    let (Some(want), Some(have)) = (
        (local - pose.translation).try_normalize(),
        (pose.rotation * VM_TIP).try_normalize(),
    ) else {
        return pose;
    };
    let turn = Quat::from_rotation_arc(have, want);
    let (axis, angle) = turn.to_axis_angle();
    pose.rotation = Quat::from_axis_angle(axis, angle.min(most)) * pose.rotation;
    pose
}

/// The arm the view-model hangs from, in the camera's space (world units,
/// x right, y up, -z ahead): the shoulder, a little right of and well below
/// the visor, and the forearm's length from the wrist (the glove's origin)
/// to the elbow. The forearm runs from the wrist along `VM_ARM` in the
/// view-model's own space, as the forearm model is built
/// (`tools/viewer/build_field_instrument.py`, `ARM`).
const VM_SHOULDER: Vec3 = Vec3::new(2.4, -3.2, -0.4);
const VM_FOREARM: f32 = 3.4;
const VM_ARM: Vec3 = Vec3::new(1.1, -0.45, 0.55);
/// The point of the glove that touches the work for a deposit or a process,
/// in the view-model's own space: the front of the fist, where it holds the
/// cargo it hands over and meets the door's panel.
pub const VM_PALM: Vec3 = Vec3::new(-0.2, -0.05, -0.75);

/// The point of the view-model that touches the work in a beat of `kind`:
/// the instrument's tip for a gather or a repel, the glove for the rest.
pub fn contact_point(kind: BeatKind) -> Vec3 {
    if shows_tool(kind) { VM_TIP } else { VM_PALM }
}

/// How far the view-model is raised at `tick` for scientist `k`: a run of
/// beats holds it up and only the run's ends ease (the beat table's work
/// weight over `VM_RAISE_SECONDS`), never less than the beat's own raise.
const VM_RAISE_SECONDS: f32 = 0.18;
pub fn view_model_raise(replay: &Replay, k: usize, tick: f32, u: f32) -> f32 {
    let held = replay.table::<BeatTable>().map_or(0.0, |t| {
        t.work_weight(
            k,
            tick,
            VM_RAISE_SECONDS * crate::fx::tick_rate(&replay.episode),
        )
    });
    ease_out(held).max(beat_raise(u))
}

/// The view-model's pose, reaching for the work: `view_model_aimed`, then,
/// for a gather, a deposit or a process, the glove carried toward the work
/// so the contact point (`contact_point`) lands on `target` at the impact
/// and holds there to the hold's end (`motion_plan::reach_weight`), as far
/// as the eye has settled at the work (`settled`, `work_settled`). The arm
/// is a two-bone chain from `VM_SHOULDER` (`fx::bones::two_bone`): a target
/// a little out of its reach gets the straight arm toward it, and one well
/// past it none, so the glove stays where it rests, aimed at the work. The
/// forearm turns half way toward the solved elbow, so the sleeve trails
/// back to the shoulder. A repel fires from where it stands. A pure
/// function of the beat's progress, the raise, the eye and the target.
#[allow(clippy::too_many_arguments)]
pub fn view_model_reach(
    kind: BeatKind,
    u: f32,
    raise: f32,
    settled: f32,
    vfov: f32,
    aspect: f32,
    eye: Transform,
    target: Option<Vec3>,
) -> Transform {
    let rest = view_model_aimed(kind, u, raise, vfov, aspect, eye, target);
    let r = if crate::art::motion_plan::reaches(kind) {
        crate::art::motion_plan::reach_weight(u) * raise * settled
    } else {
        0.0
    };
    let Some(target) = target.filter(|_| r > 0.0) else {
        return rest;
    };
    let local = eye.compute_affine().inverse().transform_point3(target);
    let contact = contact_point(kind);
    let arm = VM_ARM.normalize();
    let elbow = rest.translation + rest.rotation * arm * VM_FOREARM;
    let reach = (elbow - VM_SHOULDER).length() + VM_FOREARM;
    // Where the wrist must be for the contact to touch, held to the arm's
    // reach, then the elbow the two bones bend to for it.
    let place = |rotation: Quat| {
        let want = local - rotation * contact;
        let from = want - VM_SHOULDER;
        VM_SHOULDER + from.clamp_length_max(reach * 0.999)
    };
    // A target well past the arm's reach keeps the glove where it rests,
    // aimed at the work: framing first, contact second.
    let needed = (local - rest.rotation * contact - VM_SHOULDER).length();
    let r = r * ((reach * 1.3 - needed) / (reach * 0.3)).clamp(0.0, 1.0);
    // Nor does the glove reach for work below or beside the frame, out of
    // the eye's view: it would leave the frame with it.
    let (half_v, half_h) = ((vfov * 0.5).tan(), (vfov * 0.5).tan() * aspect);
    let depth = -local.z;
    let shown = |side: f32, half: f32| {
        ((half - side.abs() / depth.max(1e-3)) / (half * 0.2)).clamp(0.0, 1.0)
    };
    let r = if depth > 0.0 {
        r * shown(local.y, half_v).min(shown(local.x, half_h))
    } else {
        0.0
    };
    if r <= 0.0 {
        return rest;
    }
    let mut rotation = rest.rotation;
    let wrist = place(rotation);
    let (upper, _) = crate::fx::bones::two_bone(VM_SHOULDER, elbow, rest.translation, wrist);
    let solved = VM_SHOULDER + upper * (elbow - VM_SHOULDER);
    if let Some(toward) = (solved - wrist).try_normalize() {
        let swing = Quat::from_rotation_arc(rotation * arm, toward);
        rotation = Quat::IDENTITY.slerp(swing, 0.5) * rotation;
    }
    let wrist = place(rotation);
    Transform::from_translation(rest.translation.lerp(wrist, r))
        .with_rotation(rest.rotation.slerp(rotation, r))
}

/// How far the glove's fingers close at beat progress `u`, 0 open to 1
/// the authored grip: closed on the instrument for a gather or a repel;
/// for a deposit, closed on the cargo until the impact, opened as it lets
/// go, then easing half shut; for a process, open as it reaches, flat on
/// the panel at the impact, then easing half shut.
pub fn finger_curl(kind: BeatKind, u: f32) -> f32 {
    use crate::fx::beats::{HOLD_END, IMPACT};
    let after = |from: f32| {
        if u < IMPACT {
            from
        } else if u < IMPACT + 0.08 {
            from + (0.05 - from) * ease_out((u - IMPACT) / 0.08)
        } else if u < HOLD_END {
            0.05
        } else {
            0.05 + 0.45 * ease_out((u - HOLD_END) / (1.0 - HOLD_END))
        }
    };
    match kind {
        BeatKind::Gather | BeatKind::Repel => 1.0,
        BeatKind::Deposit => after(0.8),
        BeatKind::Process => after(0.2),
    }
}

/// The finger joints' opening at full open, radians, about the glove's own
/// Z axis (the axis the fingers' knuckles line up along): the knuckle
/// hinge lifts a little, the middle joint straightens the curled tip
/// forward, so an open hand is flat; and the thumb swings out.
const FINGER_OPEN: f32 = 0.35;
const FINGER_TIP_OPEN: f32 = 1.4;
const THUMB_OPEN: f32 = 0.5;

/// A hinged part of the glove, with its rest (grip) rotation.
#[derive(Component, Clone, Copy, Debug)]
pub struct GloveJoint {
    pub kind: GloveJointKind,
    rest: Quat,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum GloveJointKind {
    Knuckle,
    Middle,
    Thumb,
}

impl GloveJointKind {
    fn from_name(name: &str) -> Option<Self> {
        if name == "opposing thumb" {
            return Some(Self::Thumb);
        }
        let rest = name.strip_prefix("finger ")?;
        match rest.split_once(' ') {
            None => rest.parse::<u8>().ok().map(|_| Self::Knuckle),
            Some((n, "tip")) => n.parse::<u8>().ok().map(|_| Self::Middle),
            _ => None,
        }
    }

    /// The joint's rotation from its grip shape at `curl` (1 the grip).
    pub fn turn(self, curl: f32) -> Quat {
        let open = 1.0 - curl.clamp(0.0, 1.0);
        match self {
            Self::Knuckle => Quat::from_rotation_z(-FINGER_OPEN * open),
            Self::Middle => Quat::from_rotation_z(-FINGER_TIP_OPEN * open),
            Self::Thumb => Quat::from_rotation_x(THUMB_OPEN * open),
        }
    }
}

/// The cargo the glove carries into a deposit and hands over at the
/// impact. It shows only while the scientist's own frame shows cargo to
/// hand over (`motion_plan::shown_cargo`).
#[derive(Component)]
pub struct HeldCargo;

/// The held cargo's size in the view-model (its model is in meters): a
/// sample cartridge that fills the glove's grip, held along the grip's
/// axis, where the instrument's handle sits for a gather.
const CARGO_SCALE: f32 = 2.2;
const CARGO_IN_HAND: Vec3 = Vec3::new(-0.06, 0.08, -0.38);

/// The cargo's pose in the glove's own space.
fn cargo_in_hand() -> Transform {
    Transform::from_translation(CARGO_IN_HAND)
        .with_rotation(Quat::from_rotation_arc(Vec3::Y, VM_TIP.normalize()))
        .with_scale(Vec3::splat(CARGO_SCALE))
}

/// Where the handed-over cargo is at deposit progress `u`, in the camera's
/// space: in the glove (`glove`, the view-model's pose now) up to the
/// impact, then left where the glove let it go (`released`, the pose at
/// the impact), sinking into the door and shrinking away by the hold's
/// end. None when it is gone.
pub fn cargo_place(u: f32, glove: Transform, released: Transform) -> Option<Transform> {
    use crate::fx::beats::{HOLD_END, IMPACT};
    let held = cargo_in_hand();
    if u < IMPACT {
        return Some(glove * held);
    }
    let a = ((u - IMPACT) / (HOLD_END - IMPACT)).clamp(0.0, 1.0);
    (a < 1.0).then(|| {
        let mut left = released * held;
        left.translation += left.rotation * Vec3::Y * 0.4 * a;
        left.scale *= 1.0 - ease_in(a);
        left
    })
}

/// The view-model's contact this frame, for the motion log
/// (`devtools::log_motion_frame`): the beat's kind, the tick its impact
/// lands on (its start plus `IMPACT` of its length), and the contact point
/// and the work site, in world space.
#[derive(Resource, Default, Clone, Copy, Debug)]
pub struct ViewModelContact(pub Option<(BeatKind, f32, Vec3, Vec3)>);

/// Whether a beat shows the tool (a gather strikes with it, a repel fires
/// it); a deposit or a process works with the glove alone.
pub fn shows_tool(kind: BeatKind) -> bool {
    matches!(kind, BeatKind::Gather | BeatKind::Repel)
}

/// The tool tip's glow at beat progress `u`, 0 to 1: a short flash at the
/// impact, `length` world seconds the beat's length.
pub fn tip_glow(u: f32, length: f32) -> f32 {
    let since = (u - crate::fx::beats::IMPACT) * length;
    (1.0 - (since / 0.15).abs()).clamp(0.0, 1.0)
}

/// Spawn the authored glove and instrument only when the camera enters
/// first person. The world camera lights their ordinary PBR surfaces.
pub fn spawn_view_model(
    mut commands: Commands,
    rig: Res<CameraRig>,
    server: Res<AssetServer>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    cameras: Query<Entity, With<IsoCamera>>,
    existing: Query<(), With<ViewModel>>,
) {
    use bevy::light::{NotShadowCaster, NotShadowReceiver};
    use bevy::world_serialization::WorldAssetRoot;
    if !rig.mode.is_ego() || !existing.is_empty() {
        return;
    }
    let Ok(camera) = cameras.single() else { return };
    let tip = materials.add(StandardMaterial {
        base_color: Color::srgb(0.9, 0.95, 1.0),
        perceptual_roughness: 0.3,
        ..default()
    });
    commands
        .spawn((
            ViewModel,
            AuthoredViewModel,
            Transform::default(),
            Visibility::Hidden,
            ChildOf(camera),
            DespawnOnExit(crate::live::ViewState::Ready),
        ))
        .with_children(|root| {
            root.spawn((
                WorldAssetRoot(server.load("embedded://mesh/thaw_field_forearm.glb#Scene0")),
                Transform::default(),
                Visibility::Inherited,
            ));
            root.spawn((
                WorldAssetRoot(server.load("embedded://mesh/thaw_field_instrument.glb#Scene0")),
                ViewModelPart::Tool,
                Transform::default(),
                Visibility::Inherited,
            ));
            root.spawn((
                Mesh3d(meshes.add(Sphere::new(0.065))),
                MeshMaterial3d(tip),
                ViewModelPart::Tip,
                Transform::from_translation(VM_TIP),
                NotShadowCaster,
                NotShadowReceiver,
            ));
        });
    // The cargo a deposit hands over: placed in the camera's space, in the
    // glove and then at the door (`cargo_place`).
    commands.spawn((
        HeldCargo,
        WorldAssetRoot(server.load("embedded://mesh/thaw_cargo_vessel.glb#Scene0")),
        Transform::default(),
        Visibility::Hidden,
        ChildOf(camera),
        DespawnOnExit(crate::live::ViewState::Ready),
    ));
}

/// Tag the glove's hinged parts (`GloveJoint`) as the forearm model loads,
/// keeping each one's authored grip rotation.
pub fn tag_glove_joints(
    mut commands: Commands,
    fresh: Query<(Entity, &Name, &Transform), Added<Name>>,
    parents: Query<&ChildOf>,
    roots: Query<(), With<ViewModel>>,
) {
    for (entity, name, transform) in &fresh {
        let Some(kind) = GloveJointKind::from_name(name.as_str()) else {
            continue;
        };
        if parents.iter_ancestors(entity).any(|a| roots.contains(a)) {
            commands.entity(entity).insert(GloveJoint {
                kind,
                rest: transform.rotation,
            });
        }
    }
}

/// Tag newly loaded close-view surfaces without touching any world asset.
/// The suit role changes the sleeve pigment; spatial texture stays intact.
pub fn prepare_view_model(
    mut commands: Commands,
    fresh: Query<(Entity, Option<&bevy::gltf::GltfMaterialName>), Added<Mesh3d>>,
    parents: Query<&ChildOf>,
    roots: Query<(), With<ViewModel>>,
    groups: Query<&ViewModelPart>,
) {
    use bevy::light::{NotShadowCaster, NotShadowReceiver};
    for (entity, name) in &fresh {
        // The procedural light at the contact is not a loaded asset.
        if groups.get(entity).is_ok_and(|p| *p == ViewModelPart::Tip) {
            continue;
        }
        let mut parent = entity;
        let mut owned = false;
        let mut instrument = false;
        while let Ok(at) = parents.get(parent) {
            parent = at.parent();
            instrument |= groups.get(parent).is_ok_and(|p| *p == ViewModelPart::Tool);
            if roots.contains(parent) {
                owned = true;
                break;
            }
        }
        if !owned {
            continue;
        }
        let mut mesh = commands.entity(entity);
        mesh.insert((
            NotShadowCaster,
            NotShadowReceiver,
            ViewModelSurface {
                root: parent,
                instrument,
            },
        ));
        if name.is_some_and(|n| n.0 == "insulated role enamel") {
            mesh.insert(ViewModelPart::Sleeve);
        }
    }
}

/// Pose and show the view-model from the own work beat: shown only in
/// first person while the followed scientist works (not walking, not
/// idle, and not while playback runs too fast for effects), posed from the
/// beat's progress, its sleeve in the suit's role enamel. Runs right after
/// `fit_ego_camera`, as a child of the camera it follows the eye.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn pose_view_model(
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Option<Res<Playback>>,
    focus: Option<Res<Focus>>,
    fog: Option<Res<FogView>>,
    seat: Option<Res<crate::seat::SeatRes>>,
    clock: Option<Res<crate::fx::FxClock>>,
    anchors: Option<Res<StationAnchors>>,
    window: Single<&Window, With<PrimaryWindow>>,
    eye: Query<&Transform, (With<IsoCamera>, Without<ViewModel>)>,
    mut roots: Query<
        (
            Entity,
            &mut Transform,
            &mut Visibility,
            Option<&AuthoredViewModel>,
        ),
        (With<ViewModel>, Without<IsoCamera>),
    >,
    surfaces: Query<&ViewModelSurface>,
    mut parts: Query<
        (
            &ViewModelPart,
            Option<&MeshMaterial3d<StandardMaterial>>,
            &mut Visibility,
        ),
        (Without<ViewModel>, Without<HeldCargo>),
    >,
    mut joints: Query<
        (&GloveJoint, &mut Transform),
        (Without<ViewModel>, Without<IsoCamera>, Without<HeldCargo>),
    >,
    mut cargo: Query<
        (&mut Transform, &mut Visibility),
        (
            With<HeldCargo>,
            Without<ViewModel>,
            Without<IsoCamera>,
            Without<ViewModelPart>,
        ),
    >,
    (mut materials, mut contact_log): (
        ResMut<Assets<StandardMaterial>>,
        Option<ResMut<ViewModelContact>>,
    ),
) {
    if let Some(log) = contact_log.as_deref_mut() {
        log.0 = None;
    }
    let Ok((root, mut transform, mut vis, authored)) = roots.single_mut() else {
        return;
    };
    // A cold camera switch must not draw a glowing tip or one asset while
    // the other is still loading. World assets arrive asynchronously.
    if authored.is_some()
        && !(surfaces.iter().any(|s| s.root == root && !s.instrument)
            && surfaces.iter().any(|s| s.root == root && s.instrument))
    {
        *vis = Visibility::Hidden;
        return;
    }
    let tick = pb.as_ref().map_or(0.0, |p| p.tick);
    let k = ego_scientist(&replay, focus.map_or(Focus::Team, |f| *f));
    let empty = FogView::default();
    let fog = fog.as_deref().unwrap_or(&empty);
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let work = (rig.mode.is_ego() && !clock.as_ref().is_some_and(|c| c.fast))
        .then(|| own_work(&replay, fog, seat, k, tick))
        .flatten();
    let Some((beat, u)) = work else {
        if *vis != Visibility::Hidden {
            *vis = Visibility::Hidden;
        }
        for (_, mut cargo_vis) in &mut cargo {
            if *cargo_vis != Visibility::Hidden {
                *cargo_vis = Visibility::Hidden;
            }
        }
        return;
    };
    let aspect = window.width().max(1.0) / window.height().max(1.0);
    let target = eye.single().ok().and_then(|eye| {
        work_site(
            &replay,
            Some(fog),
            anchors.as_deref(),
            beat,
            tick,
            eye.translation,
        )
        .map(|site| (*eye, site))
    });
    let raise = view_model_raise(&replay, k, tick, u);
    let settled = if anchors.as_deref().is_some_and(|a| a.service.is_some())
        && beat.kind == BeatKind::Process
    {
        work_pulls(&replay, k, tick, true)
            .into_iter()
            .map(|(_, w)| w)
            .fold(0.0, f32::max)
    } else {
        work_settled(&replay, k, tick)
    };
    let vfov = vertical_fov(aspect);
    let pose = match target {
        Some((eye, site)) => {
            view_model_reach(beat.kind, u, raise, settled, vfov, aspect, eye, Some(site))
        }
        None => view_model_raised(beat.kind, u, raise, vfov, aspect),
    };
    if *transform != pose {
        *transform = pose;
    }
    if let (Some(log), Some((eye, site))) = (contact_log.as_deref_mut(), target) {
        let at = eye.transform_point(pose.transform_point(contact_point(beat.kind)));
        let impact = beat.start + crate::fx::beats::IMPACT * beat.length;
        log.0 = Some((beat.kind, impact, at, site));
    }
    let curl = finger_curl(beat.kind, u);
    for (joint, mut t) in &mut joints {
        let want = joint.rest * joint.kind.turn(curl);
        if t.rotation != want {
            t.rotation = want;
        }
    }
    // A deposit hands over the cargo the scientist carried into it: before
    // the impact the scientist's own frame shows it; after, the frame just
    // before the impact (an earlier tick) did.
    let carried = beat.kind == BeatKind::Deposit && {
        use crate::fx::beats::IMPACT;
        let at = if u < IMPACT {
            tick
        } else {
            beat.start + (IMPACT - 0.01) * beat.length
        };
        crate::art::motion_plan::shown_cargo(&replay, k, at).is_some_and(|c| !c.is_empty())
    };
    let place = carried
        .then(|| {
            let released = match target {
                Some((eye, site)) => view_model_reach(
                    beat.kind,
                    crate::fx::beats::IMPACT,
                    raise,
                    settled,
                    vfov,
                    aspect,
                    eye,
                    Some(site),
                ),
                None => pose,
            };
            cargo_place(u, pose, released)
        })
        .flatten();
    for (mut t, mut cargo_vis) in &mut cargo {
        let (want_vis, want) = match place {
            Some(at) => (Visibility::Inherited, at),
            None => (Visibility::Hidden, *t),
        };
        if *t != want {
            *t = want;
        }
        if *cargo_vis != want_vis {
            *cargo_vis = want_vis;
        }
    }
    if *vis != Visibility::Inherited {
        *vis = Visibility::Inherited;
    }
    let tool = shows_tool(beat.kind);
    let glow = tip_glow(u, beat.kind.seconds());
    let tint = match beat.kind {
        BeatKind::Repel => crate::fx::beats::ICE,
        _ => crate::fx::beats::lane_rgb(beat.lane),
    };
    for (part, material, mut part_vis) in &mut parts {
        let want = if matches!(part, ViewModelPart::Tool | ViewModelPart::Tip) && !tool {
            Visibility::Hidden
        } else {
            Visibility::Inherited
        };
        if *part_vis != want {
            *part_vis = want;
        }
        let Some(material) = material else { continue };
        let Some(m) = materials.get(&material.0) else {
            continue;
        };
        match part {
            ViewModelPart::Sleeve => {
                let c: Color = role_enamel(k).into();
                if m.base_color != c
                    && let Some(mut m) = materials.get_mut(&material.0)
                {
                    m.base_color = c;
                }
            }
            ViewModelPart::Tip => {
                let e = tint * (0.4 + 6.0 * glow);
                if m.emissive != e
                    && let Some(mut m) = materials.get_mut(&material.0)
                {
                    m.emissive = e;
                }
            }
            ViewModelPart::Tool => {}
        }
    }
}

/// The overlay camera's layers: the usual layer, or in first person a layer
/// nothing is on, so only the UI draws over the world.
///
/// Bevy lays out a `Text2d` only while some camera sees its layer, and a
/// change it skipped is not seen again. So when the view comes back from
/// first person (the seat's view key), every world label is marked changed
/// for `RELAYOUT_FRAMES` frames, until the overlay camera sees them again
/// and lays them out with what they say now.
pub fn overlay_layers(
    rig: Res<CameraRig>,
    mut cameras: Query<&mut RenderLayers, (With<Camera2d>, Without<IsoCamera>)>,
    mut texts: Query<&mut Text2d>,
    mut relayout: Local<u8>,
) {
    let want = if rig.mode.is_ego() {
        RenderLayers::layer(OVERLAY_OFF_LAYER)
    } else {
        RenderLayers::layer(0)
    };
    for mut layers in &mut cameras {
        if *layers != want {
            if !rig.mode.is_ego() {
                *relayout = RELAYOUT_FRAMES;
            }
            *layers = want.clone();
        }
    }
    if *relayout > 0 {
        *relayout -= 1;
        for mut text in &mut texts {
            text.set_changed();
        }
    }
}

/// Frames the world labels are laid out again after first person: the
/// overlay camera's visible set catches up a frame after its layers.
const RELAYOUT_FRAMES: u8 = 3;

/// In first person the followed scientist's own body is not drawn: the eye
/// is inside its helmet. Its shadow goes with it (a known limit).
pub fn hide_own_body(
    rig: Res<CameraRig>,
    focus: Option<Res<Focus>>,
    replay: Option<Res<ReplayRes>>,
    mut agents: Query<(&crate::art::iso_world::IsoAgent, &mut Visibility)>,
) {
    if !rig.mode.is_ego() {
        return;
    }
    let focus = focus.map_or(Focus::Team, |f| *f);
    let k = replay.map_or(focus.scientist().unwrap_or(0), |r| {
        ego_scientist(&r.0, focus)
    });
    for (agent, mut vis) in &mut agents {
        if agent.index() == k && *vis != Visibility::Hidden {
            *vis = Visibility::Hidden;
        }
    }
}

/// A mesh `clear_eye` hid, with the visibility to give back.
#[derive(Component)]
pub struct EyeCleared(Visibility);

/// Meshes wider than this (half extent on the ground, world units) are
/// ground, shelves and water, which the eye stands on, never in.
const CLEAR_MAX_HALF: f32 = 160.0;
/// How close to a mesh's bounds the eye may come before the mesh goes.
const CLEAR_MARGIN: f32 = 1.0;

/// Hide any creature mesh whose bounds the eye is inside (a leviathan
/// holding the zone the scientist stands in): the camera would otherwise
/// draw it from the inside. Only creatures: the station and the props are
/// laid out round the scientists' stands, and their meshes' bounds are far
/// looser than their shapes. A function of the eye and of geometry already
/// on screen, so it shows nothing new. Each mesh gets its own visibility
/// back when the eye leaves it, or when the camera leaves first person.
#[allow(clippy::type_complexity)]
pub fn clear_eye(
    mut commands: Commands,
    rig: Res<CameraRig>,
    camera: Query<&Transform, With<IsoCamera>>,
    mut meshes: Query<
        (
            Entity,
            &GlobalTransform,
            &bevy::camera::primitives::Aabb,
            &mut Visibility,
            Option<&mut EyeCleared>,
        ),
        With<Mesh3d>,
    >,
    parents: Query<&ChildOf>,
    fauna: Query<(), With<crate::art::iso_world::IsoFauna>>,
) {
    let is_fauna = |entity: Entity| parents.iter_ancestors(entity).any(|a| fauna.contains(a));
    let eye = camera
        .single()
        .ok()
        .filter(|_| rig.mode.is_ego())
        .map(|t| t.translation);
    for (entity, at, aabb, mut vis, cleared) in &mut meshes {
        let inside = eye.is_some_and(|eye| {
            let half = Vec3::from(aabb.half_extents) * at.scale().abs();
            if half.x.max(half.z) > CLEAR_MAX_HALF {
                return false;
            }
            let local = at.affine().inverse().transform_point3(eye);
            let gap = (local - Vec3::from(aabb.center)).abs() - Vec3::from(aabb.half_extents);
            let scale = at.scale().abs().max_element().max(1e-4);
            gap.max_element() * scale < CLEAR_MARGIN && is_fauna(entity)
        });
        match (inside, cleared) {
            (true, Some(mut saved)) => {
                // Another system may have set it again this frame.
                if *vis != Visibility::Hidden {
                    saved.0 = *vis;
                    *vis = Visibility::Hidden;
                }
            }
            (true, None) => {
                #[cfg(not(target_arch = "wasm32"))]
                if std::env::var_os("THAW_EGO_DEBUG").is_some() {
                    eprintln!(
                        "ego clears {entity:?} at {} half {:?}",
                        at.translation(),
                        Vec3::from(aabb.half_extents) * at.scale()
                    );
                }
                commands.entity(entity).insert(EyeCleared(*vis));
                *vis = Visibility::Hidden;
            }
            (false, Some(saved)) => {
                if *vis == Visibility::Hidden {
                    *vis = saved.0;
                }
                commands.entity(entity).remove::<EyeCleared>();
            }
            (false, None) => {}
        }
    }
}

/// A teammate within this of the line from the eye to the node it gathers
/// is in the way of the work: about a suit's half width and an arm.
pub const CLEAR_TEAMMATE: f32 = 6.0;
/// A scientist whose ground contact is within this distance of the eye (on
/// the ground) is not drawn while it is: a teammate walking into the eye
/// would otherwise fill the frame from inside its suit.
pub const CLEAR_SCIENTIST: f32 = 4.5;
/// The same for a creature, by kind: about the half width of its body
/// (grazers and stalkers are 1.8 scientists long), and for a leviathan a
/// little inside `LEVIATHAN_EYE_CLEAR`, which keeps the eye out of its
/// reach in the first place: this only catches one the push cannot see
/// (drawn spaced away from its recorded spot).
pub const CLEAR_GRAZER: f32 = 9.0;
pub const CLEAR_STALKER: f32 = 8.0;
pub const CLEAR_LEVIATHAN: f32 = 30.0;

/// Whether a creature standing at `foot` with clearance `radius` is in the
/// way of the eye's look at `site`: within its radius of the line between
/// them on the ground, and between them.
fn between(eye: Vec3, site: Vec3, foot: Vec3, radius: f32) -> bool {
    let (a, b, p) = (eye.xz(), site.xz(), foot.xz());
    let d = b - a;
    let t = (p - a).dot(d) / d.length_squared().max(1e-6);
    (0.0..1.0).contains(&t) && p.distance(a + d * t) < radius
}

fn creature_clearance(kind: &str) -> f32 {
    match crate::fauna::shape_kind(kind) {
        "leviathan" => CLEAR_LEVIATHAN,
        "stalker" => CLEAR_STALKER,
        _ => CLEAR_GRAZER,
    }
}

/// Hide every actor the eye stands inside, and while the eye gathers any
/// creature between it and its work (`ViewModelContact`): a scientist within
/// `CLEAR_SCIENTIST` of the eye on the ground (a teammate crossing the
/// seat's own scientist's path), and a creature within its kind's
/// clearance (a grazer wandering through the eye, a stalker at the strike).
/// It only ever hides: `iso_world::update_world` sets each actor's
/// visibility from the view's knowledge every frame, so an actor the eye
/// leaves is drawn again the next frame exactly as the view allows, and
/// one the view cannot see stays hidden. A function of the eye and of
/// positions already on screen, so it shows nothing new.
#[allow(clippy::type_complexity)]
pub fn clear_eye_of_actors(
    rig: Res<CameraRig>,
    camera: Query<&Transform, With<IsoCamera>>,
    mut agents: Query<
        (&GlobalTransform, &mut Visibility),
        (
            With<crate::art::iso_world::IsoAgent>,
            Without<crate::art::iso_world::IsoFauna>,
        ),
    >,
    models: Query<
        (
            &crate::art::iso_world::IsoFaunaModel,
            &GlobalTransform,
            &Visibility,
            &ChildOf,
        ),
        Without<crate::art::iso_world::IsoAgent>,
    >,
    mut fauna: Query<
        &mut Visibility,
        (
            With<crate::art::iso_world::IsoFauna>,
            Without<crate::art::iso_world::IsoAgent>,
            Without<crate::art::iso_world::IsoFaunaModel>,
        ),
    >,
    contact: Option<Res<ViewModelContact>>,
) {
    if !rig.mode.is_ego() {
        return;
    }
    // While the eye gathers, the line from it to the work.
    let gathering = contact
        .and_then(|c| c.0)
        .filter(|(kind, ..)| *kind == BeatKind::Gather)
        .map(|(_, _, _, site)| site);
    let Ok(eye) = camera.single().map(|t| t.translation) else {
        return;
    };
    let within = |foot: Vec3, radius: f32, tall: f32| {
        Vec2::new(eye.x - foot.x, eye.z - foot.z).length() < radius
            && eye.y > foot.y - 4.0
            && eye.y < foot.y + tall
    };
    for (at, mut vis) in &mut agents {
        let foot = at.translation();
        let in_the_way = gathering.is_some_and(|site| between(eye, site, foot, CLEAR_TEAMMATE));
        if (within(foot, CLEAR_SCIENTIST, EYE_HEIGHT + 8.0) || in_the_way)
            && *vis != Visibility::Hidden
        {
            *vis = Visibility::Hidden;
        }
    }
    for (model, at, model_vis, parent) in &models {
        if *model_vis == Visibility::Hidden {
            continue;
        }
        let Ok(mut vis) = fauna.get_mut(parent.parent()) else {
            continue;
        };
        let radius = creature_clearance(model.kind());
        let foot = at.translation();
        let in_the_way = gathering.is_some_and(|site| between(eye, site, foot, radius));
        if *vis != Visibility::Hidden
            && (within(foot, radius, radius * 2.0 + EYE_HEIGHT) || in_the_way)
        {
            *vis = Visibility::Hidden;
        }
    }
}

/// The void probe (`--ego-void-probe`, native, for
/// `tools/viewer/ego_void_check.sh`): the sky draws pure magenta and the
/// clear color is pure green, with tonemapping, grade, bloom, vignette and
/// dithering off, so a check can tell every pixel the world does not cover
/// from one it does. The world itself draws as always.
#[cfg(not(target_arch = "wasm32"))]
pub struct VoidProbePlugin;

#[cfg(not(target_arch = "wasm32"))]
impl Plugin for VoidProbePlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(ClearColor(Color::srgb(0.0, 1.0, 0.0)))
            .add_systems(PostUpdate, void_probe.before(TransformSystems::Propagate));
    }
}

#[cfg(not(target_arch = "wasm32"))]
fn void_probe(
    mut commands: Commands,
    mut images: ResMut<Assets<Image>>,
    mut sky: Local<Option<Handle<Image>>>,
    cameras: Query<(Entity, &bevy::camera::Exposure), With<IsoCamera>>,
) {
    use bevy::core_pipeline::Skybox;
    use bevy::render::view::{DebandDither, Tonemapping};
    let magenta = sky
        .get_or_insert_with(|| {
            let mut image = Image::new_fill(
                bevy::render::render_resource::Extent3d {
                    width: 1,
                    height: 1,
                    depth_or_array_layers: 6,
                },
                bevy::render::render_resource::TextureDimension::D2,
                &[255, 0, 255, 255],
                bevy::render::render_resource::TextureFormat::Rgba8Unorm,
                bevy::asset::RenderAssetUsages::RENDER_WORLD,
            );
            image.texture_view_descriptor =
                Some(bevy::render::render_resource::TextureViewDescriptor {
                    dimension: Some(bevy::render::render_resource::TextureViewDimension::Cube),
                    ..default()
                });
            images.add(image)
        })
        .clone();
    // Every frame: the look's systems set the grade and exposure each
    // frame, and this runs after them.
    for (camera, exposure) in &cameras {
        let brightness = crate::look::sky_brightness(exposure.ev100);
        commands
            .entity(camera)
            .insert((
                Skybox {
                    image: Some(magenta.clone()),
                    brightness,
                    ..default()
                },
                Tonemapping::None,
                DebandDither::Disabled,
                bevy::render::view::ColorGrading::default(),
            ))
            // The atmosphere would draw over the magenta and the green
            // alike; it draws no geometry, so what the world covers is the
            // same without it.
            .remove::<(
                bevy::post_process::bloom::Bloom,
                bevy::post_process::effect_stack::Vignette,
                bevy::pbr::AtmosphereSettings,
            )>();
    }
}

#[cfg(test)]
#[path = "ego_station_tests.rs"]
mod station_tests;

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, Frame, MapData, Zone};

    fn zone(id: u32, x: f32, y: f32) -> Zone {
        Zone {
            id,
            name: format!("Z{id}"),
            x,
            y,
            is_outpost: false,
            terrain: None,
        }
    }

    /// One scientist walking east for 100 ticks, then standing, then
    /// gathering in zone 2 to its north.
    fn walk() -> Replay {
        let mut frames = Vec::new();
        for t in 0..=300u64 {
            let x = (t.min(100)) as f32 * 0.5;
            let action = if t < 100 {
                "move"
            } else if t < 200 {
                "idle"
            } else {
                "gather"
            };
            let agent = AgentFrame {
                x: Some(x),
                y: Some(0.0),
                action: action.into(),
                target: (t >= 200).then(|| "zone 2".into()),
                ..default()
            };
            frames.push(Frame {
                tick: t,
                agents: vec![agent],
                ..default()
            });
        }
        Replay {
            frames,
            map: MapData {
                zones: vec![zone(1, 0.0, 0.0), zone(2, 50.0, 80.0)],
                ..default()
            },
            ..default()
        }
    }

    /// `--follow 2` on a recording of one scientist rides the first one,
    /// which has a position; it never leaves the eye with none (found in
    /// review: a perspective camera at the isometric pose, mostly ground).
    #[test]
    fn a_focus_past_the_team_rides_the_first_scientist() {
        let r = walk();
        assert_eq!(ego_scientist(&r, Focus::Team), 0);
        assert_eq!(ego_scientist(&r, Focus::Scientist(0)), 0);
        assert_eq!(ego_scientist(&r, Focus::Scientist(2)), 0);
        assert!(
            r.agent_position(ego_scientist(&r, Focus::Scientist(2)), 50.0)
                .is_some()
        );
        let mut two = walk();
        for f in &mut two.frames {
            let a = f.agents[0].clone();
            f.agents.push(a);
        }
        assert_eq!(ego_scientist(&two, Focus::Scientist(1)), 1);
    }

    #[test]
    fn a_fixed_eye_parses_and_stands_on_the_terrain_rectangle() {
        let at = EgoAt::parse("0.25, 1, 90").unwrap();
        assert_eq!(at.frac, Vec2::new(0.25, 1.0));
        assert_eq!((at.lift, at.pitch_deg), (0.0, PITCH_DEG));
        assert!((at.heading() - Vec2::Y).length() < 1e-6);
        let high = EgoAt::parse("0,0,0,300,45").unwrap();
        assert_eq!((high.lift, high.pitch_deg), (300.0, 45.0));
        for bad in ["", "1,2", "a,b,c", "1,2,3,4,5,6", "1,NaN,3"] {
            assert!(EgoAt::parse(bad).is_err(), "{bad} parsed");
        }
        let map = walk().map;
        let (lo, hi) = crate::art::iso_world::terrain_bounds(&map);
        assert_eq!(
            at.ground(&map),
            Vec2::new(lo.x + (hi.x - lo.x) * 0.25, hi.y)
        );
    }

    #[test]
    fn ego_parses_on_the_command_line_and_the_web() {
        assert_eq!(CameraMode::parse("ego"), Ok(CameraMode::Ego));
        assert!(CameraMode::Ego.is_ego());
        assert!(!CameraMode::Scene.is_ego());
        assert!(CameraMode::parse("eye").unwrap_err().contains("ego"));
    }

    #[test]
    fn the_eye_looks_along_its_heading_a_little_below_the_horizon() {
        let eye = Vec3::new(10.0, 20.0, -5.0);
        let t = eye_transform(eye, Vec2::new(0.0, 1.0), PITCH_DEG);
        assert_eq!(t.translation, eye);
        let f = t.forward().as_vec3();
        // Map +y is world +z.
        assert!(f.z > 0.98 && f.x.abs() < 1e-5, "{f}");
        let pitch = (-f.y).asin().to_degrees();
        assert!((pitch - PITCH_DEG).abs() < 1e-3, "{pitch}");
        // Upright: the camera's up has no roll.
        assert!(t.right().as_vec3().y.abs() < 1e-5);
        let east = eye_transform(eye, Vec2::new(3.0, 0.0), 0.0);
        assert!(east.forward().as_vec3().x > 0.999);
    }

    #[test]
    fn the_field_of_view_is_75_degrees_across() {
        let v = vertical_fov(16.0 / 9.0);
        let h = 2.0 * ((v * 0.5).tan() * 16.0 / 9.0).atan();
        assert!((h.to_degrees() - HFOV_DEG).abs() < 1e-3);
        assert!(vertical_fov(1.0) > v);
    }

    #[test]
    fn the_heading_follows_the_walk_then_holds_then_faces_the_work() {
        let r = walk();
        assert!((heading(&r, 0, 80.0) - Vec2::X).length() < 1e-4);
        // Standing after the walk: the last heading holds.
        assert!((heading(&r, 0, 180.0) - Vec2::X).length() < 1e-4);
        // Gathering in zone 2: it turns to face it (up and right of it).
        let to = (Vec2::new(50.0, 80.0) - Vec2::new(50.0, 0.0)).normalize();
        assert!((heading(&r, 0, 290.0) - to).length() < 1e-4);
        // Midway through the turn it is between the two.
        let mid = heading(&r, 0, 210.0);
        assert!(mid.x > 0.05 && mid.y > 0.05, "{mid}");
    }

    /// Before it has walked, a scientist at the station looks out from it,
    /// not into the dome a few units away (found in review: the opening
    /// frame of every first-person episode was the dome's glass).
    #[test]
    fn a_scientist_that_has_not_moved_looks_out_from_the_station() {
        let mut r = walk();
        r.map.zones[0].is_outpost = true;
        for f in &mut r.frames {
            // At the station's center, as every episode starts: it is
            // drawn on the station's service apron, up and to the left.
            f.agents[0].x = Some(0.0);
            f.agents[0].y = Some(0.0);
            f.agents[0].action = "idle".into();
            f.agents[0].target = None;
        }
        let out = Vec2::new(-1.0, 1.0).normalize();
        assert!((heading(&r, 0, 0.0) - out).length() < 1e-4);
        assert!((heading(&r, 0, 250.0) - out).length() < 1e-4);
        // Processing at the station from beside it, it does not turn to
        // stare into the dome.
        for f in r.frames.iter_mut().filter(|f| f.tick >= 100) {
            f.agents[0].action = "process".into();
            f.agents[0].target = Some("station 0 slot 0".into());
            f.agents[0].zone = Some(1);
        }
        assert!((heading(&r, 0, 250.0) - out).length() < 1e-4);
        // Far from any station it looks toward the middle of the map.
        r.map.zones[0].is_outpost = false;
        let middle = Vec2::new(25.0, 40.0).normalize();
        assert!((heading(&r, 0, 0.0) - middle).length() < 1e-4);
    }

    #[test]
    fn the_heading_is_a_pure_function_of_the_tick() {
        let r = walk();
        for tick in [0.0, 37.5, 99.0, 150.25, 205.0, 300.0] {
            assert_eq!(heading(&r, 0, tick), heading(&r, 0, tick));
        }
        // Seeking back and forth lands on the same value.
        let a = heading(&r, 0, 212.0);
        let _ = heading(&r, 0, 30.0);
        assert_eq!(heading(&r, 0, 212.0), a);
    }

    /// A scientist that walks out and straight back turns the view round
    /// over a span of ticks, never in one frame (found in review: the
    /// view flipped 180 degrees between two frames of a clip).
    #[test]
    fn turning_back_turns_the_view_round_smoothly() {
        let mut r = walk();
        for f in r.frames.iter_mut().filter(|f| f.tick > 100) {
            let back = (f.tick - 100).min(100) as f32 * 0.5;
            f.agents[0].x = Some(50.0 - back);
            f.agents[0].action = "move".into();
            f.agents[0].target = None;
        }
        let hz = crate::fx::tick_rate(&r.episode);
        // Degrees a half tick at the turn's top rate, and its most change.
        let top = TURN_DEG_PER_SECOND / hz * 0.5;
        let change = TURN_ACCEL * TURN_STEP_SECONDS * 0.5 / hz;
        let mut last = heading(&r, 0, 90.0);
        assert!((last - Vec2::X).length() < 1e-4);
        let mut last_turn = 0.0;
        let mut t = 90.5;
        while t <= 260.0 {
            let h = heading(&r, 0, t);
            // atan2 rather than `angle_to`, whose acos loses hundredths of
            // a degree.
            let turned = last.perp_dot(h).atan2(last.dot(h)).abs().to_degrees();
            assert!(turned <= top + 1e-3, "tick {t}: {turned}");
            // The turn speeds up and slows down gradually: no step starts
            // or stops it at full rate.
            assert!(
                (turned - last_turn).abs() <= change + 5e-3,
                "tick {t}: {last_turn} then {turned}"
            );
            last = h;
            last_turn = turned;
            t += 0.5;
        }
        assert!((heading(&r, 0, 240.0) + Vec2::X).length() < 1e-3);
    }

    #[test]
    fn the_heading_never_reads_a_later_frame() {
        let r = walk();
        for at in [50u64, 99, 150, 199, 230] {
            let mut changed = walk();
            // Everything after `at` goes somewhere else entirely.
            for f in changed.frames.iter_mut().filter(|f| f.tick > at) {
                f.agents[0].x = Some(-400.0);
                f.agents[0].y = Some(900.0);
                f.agents[0].action = "gather".into();
                f.agents[0].target = Some("zone 1".into());
            }
            let t = at as f32;
            assert_eq!(heading(&r, 0, t), heading(&changed, 0, t), "tick {at}");
            assert_eq!(walk_amount(&r, 0, t), walk_amount(&changed, 0, t));
        }
    }

    /// The systems that set what a first-person view hides, in a bare app:
    /// `hide_own_body` (after the world's fog gates in the real app) and
    /// `clear_eye` (after transforms, before visibility).
    fn honesty_app(mode: CameraMode, focus: Focus) -> App {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(CameraRig::new(mode, 1.0, true))
            .insert_resource(focus)
            .add_systems(Update, (hide_own_body, clear_eye).chain());
        app
    }

    fn agent(app: &mut App, k: usize, vis: Visibility) -> Entity {
        app.world_mut()
            .spawn((crate::art::iso_world::IsoAgent::for_test(k), vis))
            .id()
    }

    fn vis(app: &App, e: Entity) -> Visibility {
        *app.world().get::<Visibility>(e).unwrap()
    }

    /// In first person the own body hides; a teammate the fog gate hid
    /// (out of the seat's view) stays hidden and one in view stays drawn.
    /// Nothing here ever shows what the gates hid. The isometric cameras
    /// keep the own body.
    #[test]
    fn first_person_hides_the_own_body_and_keeps_out_of_view_teammates_hidden() {
        let mut app = honesty_app(CameraMode::Ego, Focus::Scientist(1));
        let seen = agent(&mut app, 0, Visibility::Inherited);
        let own = agent(&mut app, 1, Visibility::Inherited);
        let unseen = agent(&mut app, 2, Visibility::Hidden);
        for _ in 0..3 {
            app.update();
            assert_eq!(vis(&app, seen), Visibility::Inherited);
            assert_eq!(vis(&app, own), Visibility::Hidden);
            assert_eq!(vis(&app, unseen), Visibility::Hidden);
        }
        for mode in [CameraMode::Follow, CameraMode::Full, CameraMode::Scene] {
            let mut app = honesty_app(mode, Focus::Scientist(1));
            let own = agent(&mut app, 1, Visibility::Inherited);
            let unseen = agent(&mut app, 2, Visibility::Hidden);
            app.update();
            assert_eq!(vis(&app, own), Visibility::Inherited, "{mode:?}");
            assert_eq!(vis(&app, unseen), Visibility::Hidden, "{mode:?}");
        }
        // A seat with no focus resource rides scientist 0 and hides it.
        let mut app = honesty_app(CameraMode::Ego, Focus::Team);
        let zero = agent(&mut app, 0, Visibility::Inherited);
        let one = agent(&mut app, 1, Visibility::Inherited);
        app.update();
        assert_eq!(vis(&app, zero), Visibility::Hidden);
        assert_eq!(vis(&app, one), Visibility::Inherited);
    }

    /// `clear_eye` hides a creature mesh the eye stands in and gives back
    /// only the mesh's own visibility when the eye leaves. A creature the
    /// seat cannot see (its root hidden by the fog gate) stays hidden
    /// throughout, and a mesh that is not a creature is never touched.
    /// A teammate the eye stands in hides; one a step away stays drawn,
    /// and one the view had hidden stays hidden. The isometric cameras
    /// never hide one.
    #[test]
    fn a_teammate_walking_into_the_eye_is_not_drawn_from_inside() {
        for mode in [CameraMode::Ego, CameraMode::Follow] {
            let mut app = App::new();
            app.add_plugins(MinimalPlugins)
                .insert_resource(CameraRig::new(mode, 1.0, true))
                .add_systems(Update, clear_eye_of_actors);
            app.world_mut()
                .spawn((IsoCamera, Transform::from_xyz(10.0, 3.0 + EYE_HEIGHT, 20.0)));
            let mut at = |x: f32, vis: Visibility| {
                app.world_mut()
                    .spawn((
                        crate::art::iso_world::IsoAgent::for_test(1),
                        GlobalTransform::from_xyz(x, 3.0, 20.0),
                        vis,
                    ))
                    .id()
            };
            let inside = at(11.0, Visibility::Inherited);
            let apart = at(10.0 + CLEAR_SCIENTIST + 1.0, Visibility::Inherited);
            let unseen = at(10.5, Visibility::Hidden);
            app.update();
            let ego = mode == CameraMode::Ego;
            assert_eq!(
                vis(&app, inside),
                if ego {
                    Visibility::Hidden
                } else {
                    Visibility::Inherited
                }
            );
            assert_eq!(vis(&app, apart), Visibility::Inherited);
            assert_eq!(vis(&app, unseen), Visibility::Hidden);
        }
    }

    #[test]
    fn the_eye_passing_through_a_creature_never_shows_one_the_seat_cannot_see() {
        use bevy::camera::primitives::Aabb;
        let mut app = honesty_app(CameraMode::Ego, Focus::Scientist(0));
        let eye = app
            .world_mut()
            .spawn((IsoCamera, Transform::from_xyz(0.0, 16.5, 0.0)))
            .id();
        let mesh = |root: Entity, app: &mut App| {
            app.world_mut()
                .spawn((
                    Mesh3d(Handle::default()),
                    Aabb::from_min_max(Vec3::splat(-20.0), Vec3::splat(20.0)),
                    GlobalTransform::default(),
                    Visibility::Inherited,
                    ChildOf(root),
                ))
                .id()
        };
        let hidden_root = app
            .world_mut()
            .spawn((
                crate::art::iso_world::IsoFauna::for_test(0),
                Visibility::Hidden,
            ))
            .id();
        let hidden_mesh = mesh(hidden_root, &mut app);
        let shown_root = app
            .world_mut()
            .spawn((
                crate::art::iso_world::IsoFauna::for_test(1),
                Visibility::Inherited,
            ))
            .id();
        let shown_mesh = mesh(shown_root, &mut app);
        let prop_root = app.world_mut().spawn(Visibility::Inherited).id();
        let prop_mesh = mesh(prop_root, &mut app);

        app.update();
        app.update();
        // Inside: both creature meshes clear, the prop stays.
        assert_eq!(vis(&app, hidden_mesh), Visibility::Hidden);
        assert_eq!(vis(&app, shown_mesh), Visibility::Hidden);
        assert_eq!(vis(&app, prop_mesh), Visibility::Inherited);
        assert_eq!(vis(&app, hidden_root), Visibility::Hidden);

        // The eye leaves: each mesh gets its own visibility back, which
        // under a hidden root still draws nothing.
        app.world_mut()
            .get_mut::<Transform>(eye)
            .unwrap()
            .translation = Vec3::new(500.0, 16.5, 0.0);
        app.update();
        app.update();
        assert_eq!(vis(&app, hidden_mesh), Visibility::Inherited);
        assert_eq!(vis(&app, shown_mesh), Visibility::Inherited);
        assert_eq!(vis(&app, hidden_root), Visibility::Hidden);
        assert_eq!(vis(&app, shown_root), Visibility::Inherited);
        assert!(app.world().get::<EyeCleared>(hidden_mesh).is_none());
        // Never anything but hidden or what the mesh had.
        assert!(
            app.world_mut()
                .query::<&Visibility>()
                .iter(app.world())
                .all(|v| *v != Visibility::Visible)
        );
    }

    /// Two scientists, 0 the seat walking east, 1 at `other`.
    fn pair(other: Vec2) -> Replay {
        let mut r = walk();
        for f in &mut r.frames {
            f.agents.push(AgentFrame {
                x: Some(other.x),
                y: Some(other.y),
                action: "idle".into(),
                ..default()
            });
        }
        r.episode.agent_count = 2;
        r
    }

    /// The first-person eye of seat 0 at `tick`, from the real system.
    fn seat_eye(replay: Replay, fog: FogView, tick: f32) -> Transform {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(CameraRig::new(CameraMode::Ego, 1.0, true))
            .insert_resource(Focus::Scientist(0))
            .insert_resource(ReplayRes(replay))
            .insert_resource(fog)
            .insert_resource(Playback {
                tick,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .add_systems(Update, fit_ego_camera);
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        let camera = app
            .world_mut()
            .spawn((
                IsoCamera,
                Projection::Orthographic(OrthographicProjection::default_3d()),
                Transform::default(),
            ))
            .id();
        app.update();
        let world = app.world();
        assert!(matches!(
            world.get::<Projection>(camera).unwrap(),
            Projection::Perspective(_)
        ));
        *world.get::<Transform>(camera).unwrap()
    }

    /// A teammate out of the seat's view does not move the seat's eye, even
    /// standing exactly where the seat stands (where a visible teammate
    /// spreads the two suits apart, and so the eye with them).
    #[test]
    fn a_teammate_out_of_view_never_moves_the_seat_eye() {
        let fog = |dimmed: bool| FogView {
            on: true,
            focus: Some(0),
            dimmed_agents: if dimmed {
                [1].into_iter().collect()
            } else {
                Default::default()
            },
            ..default()
        };
        for tick in [40.0, 100.0, 150.0, 250.0] {
            // Where seat 0 stands at this tick.
            let here = walk().agent_position(0, tick).unwrap();
            let far = seat_eye(pair(Vec2::new(-900.0, 900.0)), fog(true), tick);
            let on_top = seat_eye(pair(here), fog(true), tick);
            assert_eq!(far, on_top, "tick {tick}");
            // The control: in view, the same teammate does move the eye.
            let seen = seat_eye(pair(here), fog(false), tick);
            assert_ne!(seen.translation, on_top.translation, "tick {tick}");
        }
    }

    #[test]
    fn the_bob_rests_when_standing_and_stays_small() {
        let r = walk();
        assert_eq!(walk_amount(&r, 0, 150.0), 0.0);
        assert_eq!(bob(0.0, 1.234), 0.0);
        assert!(walk_amount(&r, 0, 50.0) > 0.99);
        for i in 0..100 {
            assert!(bob(1.0, i as f32 * 0.037).abs() <= BOB_HEIGHT + 1e-6);
        }
    }

    /// A builder standing where it built a field station or a relay looks
    /// out from past its half width plus `STRUCTURE_EYE_CLEAR`; one already
    /// clear does not move; with fog, a structure by no zone in view moves
    /// nothing (the view does not draw it), and one by a zone in view does.
    #[test]
    fn the_eye_keeps_clear_of_built_structures_it_can_see() {
        let built = |kind: &str, at: Vec2| crate::replay::StructureFrame {
            id: 3,
            kind: kind.into(),
            x: at.x,
            y: at.y,
            hp: 1.0,
            op: true,
        };
        let hub = Vec2::new(60.0, 0.0);
        let mut r = walk();
        r.map.zones = vec![zone(4, 60.0, 10.0)];
        for f in &mut r.frames {
            f.structures = vec![
                built("field_station", hub),
                built("comm_relay", Vec2::new(-80.0, 0.0)),
            ];
        }
        let station = crate::art::presentation::structure_half_width("field_station");
        let relay = crate::art::presentation::structure_half_width("comm_relay");
        assert!(station > relay && relay > 2.0);
        for (stand, centre, half) in [
            (hub + Vec2::new(1.0, 0.5), hub, station),
            (Vec2::new(-79.0, 0.0), Vec2::new(-80.0, 0.0), relay),
        ] {
            let cleared = clear_of_structures(&r, None, 1.0, stand);
            assert!(
                (cleared.distance(centre) - (half + STRUCTURE_EYE_CLEAR)).abs() < 1e-3,
                "{stand} ends at {cleared}"
            );
        }
        let far = hub + Vec2::new(0.0, 40.0);
        assert_eq!(clear_of_structures(&r, None, 1.0, far), far);
        let near = hub + Vec2::new(2.0, 0.0);
        let mut fog = FogView {
            on: true,
            ..default()
        };
        fog.zones
            .insert(4, crate::overlay_fog::FogState::Remembered);
        assert_eq!(clear_of_structures(&r, Some(&fog), 1.0, near), near);
        fog.zones.insert(4, crate::overlay_fog::FogState::InView);
        assert!(clear_of_structures(&r, Some(&fog), 1.0, near).distance(hub) > station);
    }

    fn repair_clearance_scene() -> Replay {
        let mut replay = walk();
        let target = Vec2::new(60.0, 10.0);
        replay.map.zones = vec![zone(4, target.x, target.y)];
        for frame in &mut replay.frames {
            frame.agents[0].x = Some(target.x);
            frame.agents[0].y = Some(target.y);
            frame.agents[0].action = "repair".into();
            frame.agents[0].target = Some("structure 287".into());
            frame.structures = vec![crate::replay::StructureFrame {
                id: 287,
                kind: "comm_relay".into(),
                x: target.x,
                y: target.y,
                hp: 0.65,
                op: true,
            }];
            if frame.tick < 100 {
                frame.fauna = vec![crate::replay::FaunaFrame {
                    id: 7,
                    kind: "leviathan".into(),
                    x: 50.0,
                    y: 10.0,
                    ..default()
                }];
            }
        }
        replay
    }

    #[test]
    fn repair_aim_tracks_the_rendered_eye_when_creature_clearance_eases() {
        let replay = ReplayRes(repair_clearance_scene());
        let target = Vec2::new(60.0, 10.0);
        let tick = 103.0;
        let (_, instant) = eye_spot(&replay, None, 0, tick).unwrap();
        let eye = eye_ground(&replay, None, FogHistory::Off, None, 0, tick).unwrap();
        assert!(eye.distance(instant) > 30.0);
        let expected = (target - eye).normalize();
        let raw = raw_heading(&replay, EgoInputs::default(), 0, tick, false).unwrap();
        assert!(raw.distance(expected) < 1e-5);
        let grid = Grid::of(&replay);
        let (i, _) = grid.locate(tick);
        let sampled_tick = grid.tick(i);
        let sampled_eye =
            eye_ground(&replay, None, FogHistory::Off, None, 0, sampled_tick).unwrap();
        let sampled_expected = (target - sampled_eye).normalize();
        for pitched in [None, Some(&replay)] {
            let history_target = with_history(&replay, pitched, FogHistory::Off, None, 0, |h| {
                h.targets(i).0.unwrap()
            });
            assert!(history_target.distance(sampled_expected) < 1e-5);
        }
        let mut prefix = replay.0.clone();
        prefix.frames.truncate(tick as usize + 1);
        assert_eq!(
            raw_heading(&prefix, EgoInputs::default(), 0, tick, false),
            Some(raw)
        );
    }

    #[test]
    fn repair_clearance_memo_respects_current_visibility_changes() {
        let fresh = repair_clearance_scene();
        let mut cached = fresh.clone();
        cached.register::<EyeMemo>();
        let visible = FogView {
            on: true,
            focus: Some(0),
            zones: [(4, crate::overlay_fog::FogState::InView)].into(),
            ..default()
        };
        let mut hidden = visible.clone();
        hidden.hidden_fauna.insert(7);
        let view = |fog| EgoInputs {
            fog: Some(fog),
            anchors: None,
        };
        let visible_aim = raw_heading(&fresh, view(&visible), 0, 50.0, false).unwrap();
        let hidden_aim = raw_heading(&fresh, view(&hidden), 0, 50.0, false).unwrap();
        assert!(visible_aim.distance(hidden_aim) > 0.5);
        for fog in [&visible, &hidden, &visible] {
            assert_eq!(
                raw_heading(&cached, view(fog), 0, 50.0, false),
                raw_heading(&fresh, view(fog), 0, 50.0, false)
            );
            assert_eq!(
                heading_in(&cached, view(fog), 0, 50.0),
                heading_in(&fresh, view(fog), 0, 50.0)
            );
        }
    }

    #[test]
    fn direct_repair_queries_keep_only_the_active_history_window() {
        let mut replay = repair_clearance_scene();
        for tick in 301..=1800 {
            let mut frame = replay.frames.last().unwrap().clone();
            frame.tick = tick;
            replay.frames.push(frame);
        }
        let fresh = replay.clone();
        replay.register::<EyeMemo>();
        let grid = Grid::of(&replay);
        let bound = 3 * grid.anchor_steps() + grid.ease_steps() + grid.ground_steps() + 2;
        for tick in (0..1800).step_by(2) {
            let _ = raw_heading(&replay, EgoInputs::default(), 0, tick as f32, false);
        }
        for tick in [1700.0, 50.0, 1400.0, 103.0, 1700.0] {
            assert_eq!(
                raw_heading(&replay, EgoInputs::default(), 0, tick, false),
                raw_heading(&fresh, EgoInputs::default(), 0, tick, false)
            );
            assert_eq!(heading(&replay, 0, tick), heading(&fresh, 0, tick));
        }
        let memo = replay.table::<EyeMemo>().unwrap();
        for track in memo.tracks.lock().unwrap().1.values() {
            assert!(track.pushes.len() <= bound as usize);
            assert!(track.heights.len() <= bound as usize);
            assert!(track.targets.len() <= bound as usize);
            assert!(track.runs.len() <= 2);
        }
    }

    #[test]
    fn a_repair_at_the_structure_center_faces_it_from_the_cleared_eye() {
        let mut replay = walk();
        let at = Vec2::new(60.0, 10.0);
        replay.map.zones = vec![zone(4, at.x, at.y)];
        for frame in &mut replay.frames {
            let actor = &mut frame.agents[0];
            actor.x = Some(at.x);
            actor.y = Some(at.y);
            actor.action = "repair".into();
            actor.target = Some("structure 287".into());
            actor.zone = Some(4);
            frame.structures = vec![crate::replay::StructureFrame {
                id: 287,
                kind: "comm_relay".into(),
                x: at.x,
                y: at.y,
                hp: 0.65,
                op: true,
            }];
        }
        let view = EgoInputs::default();
        let (_, eye) = eye_spot(&replay, None, 0, 100.0).unwrap();
        let expected = (at - eye).normalize();
        let actual = raw_heading(&replay, view, 0, 100.0, false).unwrap();
        assert!((actual - expected).length() < 1e-6);
        assert!((eye - at).length() > STRUCTURE_EYE_CLEAR);

        let mut fog = FogView {
            on: true,
            ..default()
        };
        fog.zones
            .insert(4, crate::overlay_fog::FogState::Remembered);
        let hidden = EgoInputs {
            fog: Some(&fog),
            anchors: None,
        };
        assert_eq!(raw_heading(&replay, hidden, 0, 100.0, false), None);
        replay.frames[100].structures.clear();
        assert_eq!(raw_heading(&replay, view, 0, 100.0, false), None);
        assert_eq!(repair_target(&replay, view, 0, 99.0), Some(at));
        replay.frames[99].agents[0].target = Some("structure 999".into());
        assert_eq!(raw_heading(&replay, view, 0, 99.0, false), None);
    }

    /// A frame with a leviathan (id 7) at `at`.
    fn with_leviathan(at: Vec2) -> Replay {
        let mut r = walk();
        for f in &mut r.frames {
            f.fauna = vec![crate::replay::FaunaFrame {
                id: 7,
                kind: "leviathan".into(),
                x: at.x,
                y: at.y,
                state: "attacking".into(),
                ..default()
            }];
        }
        r
    }

    /// The eye under a leviathan moves out to `LEVIATHAN_EYE_CLEAR` from
    /// it; an eye already that far does not move; a leviathan the view
    /// cannot see moves nothing; a grazer moves nothing.
    #[test]
    fn the_eye_keeps_clear_of_a_leviathan_it_can_see() {
        let beast = Vec2::new(40.0, 10.0);
        let r = with_leviathan(beast);
        for stand in [
            beast,
            beast + Vec2::new(5.0, -3.0),
            beast + Vec2::new(-30.0, 0.0),
        ] {
            let cleared = clear_of_creatures(&r, None, 1.0, stand);
            assert!(
                (cleared.distance(beast) - LEVIATHAN_EYE_CLEAR).abs() < 1e-3,
                "{stand} ends at {cleared}"
            );
        }
        let far = beast + Vec2::new(0.0, LEVIATHAN_EYE_CLEAR + 1.0);
        assert_eq!(clear_of_creatures(&r, None, 1.0, far), far);
        let mut fog = FogView {
            on: true,
            ..default()
        };
        let near = beast + Vec2::new(5.0, 0.0);
        assert!(clear_of_creatures(&r, Some(&fog), 1.0, near).distance(beast) > 47.0);
        fog.hidden_fauna.insert(7);
        assert_eq!(clear_of_creatures(&r, Some(&fog), 1.0, near), near);
        let mut grazing = with_leviathan(beast);
        for f in &mut grazing.frames {
            f.fauna[0].kind = "grazer".into();
        }
        assert_eq!(clear_of_creatures(&grazing, None, 1.0, near), near);
    }

    /// A creature the eye stands inside is not drawn; one a body length
    /// away is; one the view had hidden stays hidden; the isometric
    /// cameras never hide one.
    #[test]
    fn a_creature_walking_into_the_eye_is_not_drawn_from_inside() {
        for mode in [CameraMode::Ego, CameraMode::Follow] {
            let mut app = App::new();
            app.add_plugins(MinimalPlugins)
                .insert_resource(CameraRig::new(mode, 1.0, true))
                .add_systems(Update, clear_eye_of_actors);
            app.world_mut()
                .spawn((IsoCamera, Transform::from_xyz(0.0, EYE_HEIGHT, 0.0)));
            let mut creature = |x: f32, kind: &str, vis: Visibility| {
                let root = app
                    .world_mut()
                    .spawn((crate::art::iso_world::IsoFauna::for_test(0), vis))
                    .id();
                app.world_mut().spawn((
                    crate::art::iso_world::IsoFaunaModel::for_test(kind),
                    GlobalTransform::from_xyz(x, 0.0, 0.0),
                    Visibility::Inherited,
                    ChildOf(root),
                ));
                root
            };
            let inside = creature(3.0, "grazer", Visibility::Inherited);
            let apart = creature(CLEAR_GRAZER + 6.0, "grazer", Visibility::Inherited);
            let unseen = creature(2.0, "stalker", Visibility::Hidden);
            let hull = creature(CLEAR_LEVIATHAN - 4.0, "leviathan", Visibility::Inherited);
            app.update();
            let ego = mode == CameraMode::Ego;
            let hidden_if_ego = if ego {
                Visibility::Hidden
            } else {
                Visibility::Inherited
            };
            assert_eq!(vis(&app, inside), hidden_if_ego);
            assert_eq!(vis(&app, hull), hidden_if_ego);
            assert_eq!(vis(&app, apart), Visibility::Inherited);
            assert_eq!(vis(&app, unseen), Visibility::Hidden);
        }
    }

    /// While the eye gathers, a creature standing between it and the work
    /// is not drawn; one off to the side, one beyond the work, and any
    /// creature while the eye does other work, are.
    #[test]
    fn a_creature_in_the_way_of_a_gather_is_not_drawn() {
        for kind in [BeatKind::Gather, BeatKind::Deposit, BeatKind::Process] {
            let mut app = App::new();
            app.add_plugins(MinimalPlugins)
                .insert_resource(CameraRig::new(CameraMode::Ego, 1.0, true))
                .insert_resource(ViewModelContact(Some((
                    kind,
                    0.0,
                    Vec3::ZERO,
                    Vec3::new(0.0, 1.0, -40.0),
                ))))
                .add_systems(Update, clear_eye_of_actors);
            app.world_mut()
                .spawn((IsoCamera, Transform::from_xyz(0.0, EYE_HEIGHT, 0.0)));
            let mut creature = |x: f32, z: f32| {
                let root = app
                    .world_mut()
                    .spawn((
                        crate::art::iso_world::IsoFauna::for_test(0),
                        Visibility::Inherited,
                    ))
                    .id();
                app.world_mut().spawn((
                    crate::art::iso_world::IsoFaunaModel::for_test("grazer"),
                    GlobalTransform::from_xyz(x, 0.0, z),
                    Visibility::Inherited,
                    ChildOf(root),
                ));
                root
            };
            let in_way = creature(2.0, -20.0);
            let aside = creature(CLEAR_GRAZER + 5.0, -20.0);
            let beyond = creature(0.0, -60.0);
            app.update();
            let want = if kind == BeatKind::Gather {
                Visibility::Hidden
            } else {
                Visibility::Inherited
            };
            assert_eq!(vis(&app, in_way), want, "{kind:?}");
            assert_eq!(vis(&app, aside), Visibility::Inherited);
            assert_eq!(vis(&app, beyond), Visibility::Inherited);
        }
    }
}

/// The eased look and the eased clearance keep one history from the
/// replay's start, so no tick depends on where an earlier call began, and
/// the history reads only what the view knew at each step.
#[cfg(test)]
mod eye_history {
    use super::*;
    use crate::overlay_fog::fog_layer_at;
    use crate::replay::{AgentFrame, FaunaFrame, Frame, MapData, Zone};

    /// One scientist walking at half a unit a tick, its direction at tick
    /// `t` given by `heading(t)` (degrees).
    fn walking(ticks: u64, heading: impl Fn(u64) -> f32) -> Replay {
        let mut p = Vec2::ZERO;
        let mut frames = Vec::new();
        for t in 0..=ticks {
            frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some(p.x),
                    y: Some(p.y),
                    action: "move".into(),
                    ..default()
                }],
                ..default()
            });
            p += Vec2::from_angle(heading(t).to_radians()) * 0.5;
        }
        Replay {
            frames,
            map: MapData {
                zones: vec![Zone {
                    id: 1,
                    name: "Z1".into(),
                    x: 0.0,
                    y: 0.0,
                    is_outpost: false,
                    terrain: None,
                }],
                ..default()
            },
            ..default()
        }
    }

    fn degrees(a: Vec2, b: Vec2) -> f32 {
        a.perp_dot(b).atan2(a.dot(b)).abs().to_degrees()
    }

    /// The heading every half tick over `ticks` never turns faster than
    /// the cap or changes its turn faster than the ease allows.
    fn assert_eased(r: &Replay, ticks: std::ops::Range<u64>, what: &str) {
        let hz = crate::fx::tick_rate(&r.episode);
        // Seconds between samples, the most the heading turns in one, and
        // the most that can change from one sample to the next.
        let gap = 0.5 / hz;
        let top = (TURN_DEG_PER_SECOND + blend_rate_max()) * gap;
        // The blend's own change of rate is at most half a turn times the
        // smoothstep's curvature, 6 over the interval squared.
        let blend = 180.0 * 6.0 / (ANCHOR_SECONDS * ANCHOR_SECONDS);
        let change = (TURN_ACCEL + blend) * (gap + TURN_STEP_SECONDS) * gap;
        let mut last = heading(r, 0, ticks.start as f32 - 0.5);
        let mut last_turn = degrees(last, heading(r, 0, ticks.start as f32));
        last = heading(r, 0, ticks.start as f32);
        let mut t = ticks.start as f32 + 0.5;
        while t <= ticks.end as f32 {
            let h = heading(r, 0, t);
            let turned = degrees(last, h);
            assert!(turned <= top + 1e-3, "{what}, tick {t}: turned {turned}");
            assert!(
                (turned - last_turn).abs() <= change + 5e-3,
                "{what}, tick {t}: {last_turn} then {turned}"
            );
            last = h;
            last_turn = turned;
            t += 0.5;
        }
    }

    /// Reversing or zigzagging faster than a turn can settle (found in
    /// review: a window that restarted from rest jumped up to 170 degrees
    /// in a frame here).
    #[test]
    fn turns_that_never_settle_stay_eased() {
        for period in [30u64, 60, 90, 120] {
            let mut r = walking(900, |t| if (t / period) % 2 == 0 { 0.0 } else { 180.0 });
            r.register::<EyeMemo>();
            assert_eased(&r, 200..880, &format!("reversing every {period}"));
            let mut r = walking(900, |t| if (t / period) % 2 == 0 { 45.0 } else { -45.0 });
            r.register::<EyeMemo>();
            assert_eased(&r, 200..880, &format!("zigzag every {period}"));
        }
        // At the 2 ticks a second of a dataset episode, turning every tick.
        let mut r = walking(120, |t| (t % 4) as f32 * 90.0);
        r.episode.tick_rate = Some(2.0);
        r.register::<EyeMemo>();
        assert_eased(&r, 10..110, "dataset rate");
    }

    /// The memo only saves work: seeking forward, back and at random gives
    /// what a fresh model computes from the start, and so does a model
    /// that a rewound frame cut short and then extended again.
    #[test]
    fn the_memo_gives_the_same_eye_as_computing_from_the_start() {
        let fresh = walking(600, |t| if (t / 70) % 2 == 0 { 30.0 } else { 200.0 });
        let mut memo = fresh.clone();
        memo.register::<EyeMemo>();
        let fresh = ReplayRes(fresh);
        let memo = ReplayRes(memo);
        for t in [500.0, 120.5, 333.25, 599.0, 10.0, 450.75, 500.0] {
            assert_eq!(
                eye_pose(&memo, None, FogHistory::Off, None, 0, t, t / 60.0),
                eye_pose(&fresh, None, FogHistory::Off, None, 0, t, t / 60.0),
                "tick {t}"
            );
        }
        // Rewind to 300 with a different path, then extend it.
        let mut rewound = memo.0.clone();
        let _ = eye_pose(
            &ReplayRes(rewound.clone()),
            None,
            FogHistory::Off,
            None,
            0,
            590.0,
            0.0,
        );
        let mut other = walking(600, |_| 90.0);
        for f in other.frames.drain(..).filter(|f| f.tick >= 300) {
            rewound.push_frame(f);
        }
        let mut plain = walking(600, |t| if (t / 70) % 2 == 0 { 30.0 } else { 200.0 });
        plain.frames.truncate(300);
        for f in walking(600, |_| 90.0)
            .frames
            .into_iter()
            .filter(|f| f.tick >= 300)
        {
            plain.frames.push(f);
        }
        let rewound = ReplayRes(rewound);
        let plain = ReplayRes(plain);
        for t in [280.0, 310.0, 450.0, 590.0] {
            assert_eq!(
                eye_pose(&rewound, None, FogHistory::Off, None, 0, t, 0.0),
                eye_pose(&plain, None, FogHistory::Off, None, 0, t, 0.0),
                "after the rewind, tick {t}"
            );
        }
    }

    #[test]
    fn rewinding_forgets_terrain_samples_from_the_replaced_frames() {
        let plain = walking(600, |_| 30.0);
        let mut cached = plain.clone();
        cached.register::<EyeMemo>();
        let mut cached = ReplayRes(cached);
        let _ = eye_pose(&cached, None, FogHistory::Off, None, 0, 500.0, 0.0);
        // Distinct old terrain samples make a stale read visible even in
        // this test's flat analysis skin. A rewind must discard them.
        let memo = cached.table::<EyeMemo>().unwrap();
        let mut tracks = memo.tracks.lock().unwrap();
        for track in tracks.1.values_mut() {
            for (step, height) in &mut track.heights {
                if track.grid.tick(*step) >= 300.0 {
                    *height = 100.0;
                }
            }
        }
        drop(tracks);
        for frame in plain.frames.iter().filter(|frame| frame.tick >= 300) {
            cached.push_frame(frame.clone());
        }
        assert_eq!(
            eye_pose(&cached, None, FogHistory::Off, None, 0, 500.0, 0.0),
            eye_pose(
                &ReplayRes(plain),
                None,
                FogHistory::Off,
                None,
                0,
                500.0,
                0.0
            ),
        );
    }

    /// The art fixtures, sampled every tick in first person, never turn
    /// the heading faster than the cap (found in review: a restarting
    /// window jumped tens of degrees a tick on art_fauna).
    #[test]
    fn the_fixtures_turn_within_the_cap() {
        let cases: [(&[u8], u64, u64); 4] = [
            (
                include_bytes!("../tests/art_fixtures/art_fauna.thawrec"),
                1000,
                2900,
            ),
            (
                include_bytes!("../tests/art_fixtures/art_repel.thawrec"),
                100,
                400,
            ),
            (
                include_bytes!("../tests/art_fixtures/art_thaw.thawrec"),
                11500,
                11800,
            ),
            (
                include_bytes!("../tests/art_fixtures/art_pacing.thawrec"),
                700,
                950,
            ),
        ];
        for (bytes, from, to) in cases {
            let mut r = crate::adapter::replay_from_reader(bytes).unwrap();
            r.register::<BeatTable>();
            r.register::<EyeMemo>();
            let r = ReplayRes(r);
            let hz = crate::fx::tick_rate(&r.episode);
            let top = (TURN_DEG_PER_SECOND + blend_rate_max()) / hz;
            for k in 0..r.episode.agent_count.min(2) {
                let yaw = |t: u64| {
                    eye_pose(&r, None, FogHistory::Off, None, k, t as f32, t as f32 / hz)
                        .map(|e| e.forward().as_vec3())
                        .map(|f| Vec2::new(f.x, f.z))
                };
                let mut last = yaw(from);
                for t in from + 1..=to {
                    let now = yaw(t);
                    if let (Some(a), Some(b)) = (last, now) {
                        let turned = degrees(a, b);
                        assert!(turned <= top + 0.05, "scientist {k}, tick {t}: {turned}");
                    }
                    last = now;
                }
            }
        }
    }

    #[test]
    fn the_repel_fixture_speeds_up_and_slows_down_its_pitch() {
        let bytes = include_bytes!("../tests/art_fixtures/art_fauna.thawrec");
        let mut replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        replay.register::<BeatTable>();
        replay.register::<EyeMemo>();
        let replay = ReplayRes(replay);
        let eyes: Vec<_> = (0..300)
            .map(|frame| {
                let tick = 2700.0 + frame as f32 * 2.0;
                eye_pose(&replay, None, FogHistory::Off, None, 1, tick, tick / 60.0).unwrap()
            })
            .collect();
        let pitch = |eye: &Transform| -eye.forward().y.asin().to_degrees();
        for (frame, sample) in eyes.windows(3).enumerate() {
            let acceleration =
                (pitch(&sample[2]) - 2.0 * pitch(&sample[1]) + pitch(&sample[0])).abs() * 900.0;
            assert!(
                acceleration <= REPEL_PITCH_ACCEL + 1.0,
                "tick {}: pitch acceleration {acceleration}",
                2700 + (frame + 1) * 2,
            );
        }
    }

    /// The cost of the eye: per frame in playback (the memo extends a step
    /// a frame), and for a first seek to the end of a long episode with the
    /// fog layer on (a scientist's focus), at 10, 40 and 60 minutes. The
    /// long episodes repeat art_fog's 20 seconds end to end. Not a check:
    /// run with `cargo test --release eye_cost -- --ignored --nocapture`.
    #[test]
    #[ignore]
    fn eye_cost() {
        // This ignored probe runs alone, with the terrain the camera draws.
        crate::palette::set_isometric(true);
        let bytes = include_bytes!("../tests/art_fixtures/art_fog.thawrec");
        let base = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        let history = FogHistory::Layer(fog_layer_at, Focus::Scientist(1));
        for minutes in [10u64, 40, 60] {
            let mut r = base.clone();
            let span = base.last_tick() as u64 - base.first_tick() as u64 + 2;
            let copies = minutes * 3600 / span + 1;
            r.frames.clear();
            for c in 0..copies {
                for f in &base.frames {
                    let mut f = f.clone();
                    f.tick += c * span;
                    r.frames.push(f);
                }
            }
            r.register::<BeatTable>();
            r.register::<crate::derived::FogTable>();
            r.register::<EyeMemo>();
            let r = ReplayRes(r);
            let end = r.last_tick();
            let fog = fog_layer_at(&r, end, Focus::Scientist(1));
            let start = std::time::Instant::now();
            let _ = eye_pose(&r, Some(&fog), history, None, 1, end, 0.0);
            let seek = start.elapsed();
            let start = std::time::Instant::now();
            let mut t = end - 1200.0;
            let mut calls = 0;
            let _ = eye_pose(&r, Some(&fog), history, None, 1, t, 0.0);
            let warm = std::time::Instant::now();
            let _ = warm;
            let start_frames = std::time::Instant::now();
            while t < end {
                t += 2.0;
                let fog = fog_layer_at(&r, t, Focus::Scientist(1));
                let _ = eye_pose(&r, Some(&fog), history, None, 1, t, 0.0);
                calls += 1;
            }
            let _ = start;
            let per = start_frames.elapsed() / calls;
            println!(
                "eye_pose at {minutes} min: first seek to the end {seek:?}, then {per:?} a frame with the fog layer"
            );
        }
        crate::palette::set_isometric(false);
    }

    /// A walk east to (50, 0) with a perception range of 20, and a
    /// leviathan placed by `beast(t)` (none where it gives none).
    fn seat_world(beast: impl Fn(u64) -> Option<Vec2>) -> ReplayRes {
        let mut frames = Vec::new();
        for t in 0..=200u64 {
            frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some((t.min(100)) as f32 * 0.5),
                    y: Some(0.0),
                    action: "idle".into(),
                    ..default()
                }],
                fauna: beast(t)
                    .map(|p| FaunaFrame {
                        id: 7,
                        kind: "leviathan".into(),
                        x: p.x,
                        y: p.y,
                        state: "attacking".into(),
                        ..default()
                    })
                    .into_iter()
                    .collect(),
                ..default()
            });
        }
        let mut r = Replay {
            frames,
            map: MapData {
                zones: vec![Zone {
                    id: 1,
                    name: "Z1".into(),
                    x: 50.0,
                    y: 0.0,
                    is_outpost: false,
                    terrain: None,
                }],
                ..default()
            },
            ..default()
        };
        r.episode.perception_range = Some(20.0);
        r.episode.agent_count = 1;
        r.register::<crate::derived::FogTable>();
        r.register::<EyeMemo>();
        ReplayRes(r)
    }

    /// The eye of scientist 0 where it stands at `tick`, in a view whose
    /// fog layer follows that scientist (as a seat sees it).
    fn seat_eye(r: &ReplayRes, tick: f32) -> Vec2 {
        let fog = fog_layer_at(r, tick, Focus::Scientist(0));
        assert!(fog.on);
        let history = FogHistory::Layer(fog_layer_at, Focus::Scientist(0));
        eye_ground(r, Some(&fog), history, None, 0, tick).unwrap()
    }

    /// The largest move of the seat's eye in half a tick over `ticks`.
    fn largest_step(r: &ReplayRes, ticks: std::ops::Range<u64>) -> f32 {
        let mut last = seat_eye(r, ticks.start as f32);
        let mut most: f32 = 0.0;
        let mut t = ticks.start as f32 + 0.5;
        while t <= ticks.end as f32 {
            let now = seat_eye(r, t);
            most = most.max(now.distance(last));
            last = now;
            t += 0.5;
        }
        most
    }

    /// The seat's eye is pushed only by a creature it saw at the time: one
    /// out of view before it left moves nothing, one it saw leave lets the
    /// eye glide back, and one coming into view eases the eye aside
    /// (found in review: the past half second was judged by the
    /// playhead's fog, moving the eye 26 units for an unseen creature and
    /// jumping it 38 units as one came into view).
    #[test]
    fn the_seat_eye_moves_only_for_creatures_the_seat_saw_then() {
        let none = seat_world(|_| None);
        let still = seat_eye(&none, 150.0);
        // Out of view (30 away, range 20) until it left at 150.
        let hidden = seat_world(|t| (t < 150).then_some(Vec2::new(50.0, -30.0)));
        for t in [140.0, 149.5, 150.0, 155.0] {
            assert_eq!(seat_eye(&hidden, t), seat_eye(&none, t), "hidden, tick {t}");
        }
        assert_eq!(seat_eye(&hidden, 150.0), still);
        // In view (10 away) until it left at 150: the eye was pushed off
        // and glides back over the clearance's ease.
        let left = seat_world(|t| (t < 150).then_some(Vec2::new(50.0, -10.0)));
        assert!(seat_eye(&left, 140.0).distance(still) > 30.0);
        assert!(seat_eye(&left, 190.0).distance(still) < 1e-3);
        assert!(largest_step(&left, 130..190) < 3.0);
        // Out of view, then in view from 150: the eye eases aside.
        let arriving = seat_world(|t| {
            Some(if t < 150 {
                Vec2::new(50.0, -30.0)
            } else {
                Vec2::new(50.0, -10.0)
            })
        });
        assert_eq!(seat_eye(&arriving, 149.5), still);
        assert!(seat_eye(&arriving, 190.0).distance(still) > 30.0);
        assert!(largest_step(&arriving, 130..190) < 3.0);
    }
}

/// The seat's own work in first person: the eye faces it and looks at it,
/// and the view-model shows only while it works.
#[cfg(test)]
mod own_work {
    use super::*;
    use crate::replay::{AgentFrame, Frame, MapData, ResourceNode, Zone};

    const EVENT: u64 = 100;

    /// One scientist standing at the origin, facing -x (the map's middle)
    /// until a gather on node 3, 40 units to its +y, resolves at `EVENT`.
    /// After it the action reads `noop` with the node as its target, as a
    /// seat's own frame does after a gather succeeds, so only the beat can
    /// turn the eye. `walk_from` moves it east from that tick on.
    fn gather(rate: Option<f32>, walk_from: Option<u64>) -> Replay {
        let mut frames = Vec::new();
        for t in 0..=400u64 {
            let x = walk_from.map_or(0.0, |w| t.saturating_sub(w) as f32 * 0.5);
            let walking = walk_from.is_some_and(|w| t > w);
            frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some(x),
                    y: Some(0.0),
                    zone: Some(0),
                    action: if walking { "move" } else { "noop" }.into(),
                    target: (t >= EVENT).then(|| "node 3".into()),
                    last: (t >= EVENT).then(|| "gather".into()),
                    last_result: (t >= EVENT).then(|| "success".into()),
                    last_tick: (t >= EVENT).then_some(EVENT),
                    ..default()
                }],
                ..default()
            });
        }
        let zone = |id: u32, x: f32| Zone {
            id,
            name: format!("Z{id}"),
            x,
            y: 0.0,
            is_outpost: false,
            terrain: None,
        };
        let mut replay = Replay {
            frames,
            map: MapData {
                zones: vec![zone(0, 0.0), zone(1, -100.0)],
                resources: vec![
                    serde_json::from_str::<ResourceNode>(
                        r#"{"id": 3, "zone_id": 0, "resource_type": "test_ore", "x": 0.0, "y": 40.0}"#,
                    )
                    .unwrap(),
                ],
                ..default()
            },
            ..default()
        };
        replay.episode.agent_count = 1;
        replay.episode.tick_rate = rate;
        replay.register::<BeatTable>();
        replay
    }

    fn rate(replay: &Replay) -> f32 {
        crate::fx::tick_rate(&replay.episode)
    }

    /// The eye faces the node it gathers from, turning at its usual eased
    /// rate, and keeps facing it once the beat is over; a walk on overrides
    /// the work. At the 2 ticks a second of a dataset episode it faces the
    /// node within three ticks.
    #[test]
    fn the_eye_turns_to_face_the_node_it_gathers_from() {
        let r = gather(None, None);
        let ev = EVENT as f32;
        assert!(
            (heading(&r, 0, ev - 1.0) + Vec2::X).length() < 1e-4,
            "-x before"
        );
        // A right angle eased to 110 degrees a second takes about 1.1
        // seconds, 70 ticks.
        let mid = heading(&r, 0, ev + 32.0);
        assert!(mid.x < -0.2 && mid.y > 0.2, "half way round: {mid}");
        assert!((heading(&r, 0, ev + 70.0) - Vec2::Y).length() < 1e-3);
        // The beat (0.95 s) is over at tick 157; the heading holds.
        let beat_end = ev + BeatKind::Gather.seconds() * rate(&r);
        assert!((heading(&r, 0, beat_end + 50.0) - Vec2::Y).length() < 1e-3);

        let slow = gather(Some(2.0), None);
        assert!((heading(&slow, 0, ev) + Vec2::X).length() < 1e-4);
        assert!((heading(&slow, 0, ev + 3.0) - Vec2::Y).length() < 1e-3);

        // Walking east from the event: the walk wins over the work. The
        // view turns right round, which eases over about 1.8 seconds.
        let walk = gather(None, Some(EVENT));
        assert!((heading(&walk, 0, ev + 120.0) - Vec2::X).length() < 1e-3);
        assert!(work_beat(&walk, 0, ev + 40.0).is_none());
        assert!(work_beat(&r, 0, ev + 40.0).is_some());
    }

    /// While the beat plays the eye looks down at the node and comes back
    /// to its usual pitch after; the eye's pose never reads a later frame.
    #[test]
    fn the_eye_looks_at_the_work_and_back() {
        let replay = ReplayRes(gather(None, None));
        let pitch = |tick: f32| {
            let t = eye_pose(&replay, None, FogHistory::Off, None, 0, tick, tick / 60.0).unwrap();
            (-t.forward().y).asin().to_degrees()
        };
        let ev = EVENT as f32;
        assert!((pitch(ev - 1.0) - PITCH_DEG).abs() < 1e-3);
        // The node 40 units off with the eye 16.5 over it: about 21 degrees.
        let down = pitch(ev + 40.0);
        assert!(down > PITCH_DEG + 8.0 && down <= WORK_PITCH_MAX, "{down}");
        let beat_end = ev + BeatKind::Gather.seconds() * 60.0;
        // The eased return finishes within 0.6 seconds of the beat's end.
        assert!((pitch(beat_end + 0.6 * rate(&replay)) - PITCH_DEG).abs() < 1e-3);
        // No lookahead: frames after the playhead do not move the eye.
        let mut changed = gather(None, None);
        changed.frames.retain(|f| f.tick <= EVENT + 30);
        changed.register::<BeatTable>();
        let changed = ReplayRes(changed);
        let at = ev + 30.0;
        assert_eq!(
            eye_pose(&replay, None, FogHistory::Off, None, 0, at, at / 60.0),
            eye_pose(&changed, None, FogHistory::Off, None, 0, at, at / 60.0)
        );
    }

    #[test]
    fn losing_the_observed_repel_target_does_not_snap_the_helmet_pitch() {
        let bytes = include_bytes!("../tests/art_fixtures/art_fauna.thawrec");
        let mut r = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        r.register::<BeatTable>();
        let r = ReplayRes(r);
        let mut previous =
            eye_pose(&r, None, FogHistory::Off, None, 1, 2717.0, 2717.0 / 60.0).unwrap();
        for tick in 2718..=2807 {
            let t = tick as f32;
            let eye = eye_pose(&r, None, FogHistory::Off, None, 1, t, t / 60.0).unwrap();
            let pitch = |eye: Transform| eye.rotation.mul_vec3(Vec3::NEG_Z).y.asin().to_degrees();
            let delta = (pitch(eye) - pitch(previous)).abs();
            assert!(delta <= 4.51, "tick {tick}: pitch jumped {delta} degrees");
            previous = eye;
        }
        // The slow trial left the new creature off screen at the beam.
        // Finish acquisition by that recorded interaction frame.
        let beam_tick = 2792.0;
        let beam_eye = eye_pose(
            &r,
            None,
            FogHistory::Off,
            None,
            1,
            beam_tick,
            beam_tick / 60.0,
        )
        .unwrap();
        let desired = raw_work_pitch(&r, None, None, 1, beam_tick, beam_eye.translation);
        let actual = -beam_eye
            .rotation
            .mul_vec3(Vec3::NEG_Z)
            .y
            .asin()
            .to_degrees();
        assert!(
            (actual - desired).abs() < 5.0,
            "beam pitch {actual}, desired {desired}"
        );
        let at = eye_pose(&r, None, FogHistory::Off, None, 1, 2774.0, 2774.0 / 60.0);
        let _ = eye_pose(&r, None, FogHistory::Off, None, 1, 2720.0, 2720.0 / 60.0);
        assert_eq!(
            eye_pose(&r, None, FogHistory::Off, None, 1, 2774.0, 2774.0 / 60.0),
            at
        );
        let mut truncated = r.0.clone();
        truncated.frames.retain(|f| f.tick <= 2774);
        truncated.register::<BeatTable>();
        assert_eq!(
            eye_pose(
                &ReplayRes(truncated),
                None,
                FogHistory::Off,
                None,
                1,
                2774.0,
                2774.0 / 60.0
            ),
            at
        );
    }

    /// The view-model's app: the camera with its view-model, in `mode`, at
    /// `tick`, with the real `pose_view_model`.
    fn view_model_app(replay: Replay, mode: CameraMode, tick: f32) -> App {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .init_resource::<Assets<StandardMaterial>>()
            .insert_resource(CameraRig::new(mode, 1.0, true))
            .insert_resource(Focus::Scientist(0))
            .insert_resource(ReplayRes(replay))
            .insert_resource(Playback {
                tick,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .add_systems(Update, pose_view_model);
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        let material = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(StandardMaterial::default());
        app.world_mut()
            .spawn((ViewModel, Transform::default(), Visibility::Hidden))
            .with_children(|root| {
                for part in [
                    ViewModelPart::Sleeve,
                    ViewModelPart::Tool,
                    ViewModelPart::Tip,
                ] {
                    root.spawn((
                        part,
                        MeshMaterial3d(material.clone()),
                        Visibility::Inherited,
                    ));
                }
            });
        app
    }

    fn shown(app: &mut App) -> bool {
        let world = app.world_mut();
        let mut q = world.query_filtered::<&Visibility, With<ViewModel>>();
        *q.single(world).unwrap() != Visibility::Hidden
    }

    /// The view-model shows only in first person while a work beat plays
    /// with the scientist standing at it: not before the beat, not after,
    /// not while it walks on, and never in the isometric cameras.
    #[test]
    fn the_view_model_shows_only_while_working() {
        let ev = EVENT as f32;
        let during = ev + 20.0;
        let after = ev + BeatKind::Gather.seconds() * 60.0 + 1.0;
        let cases = [
            (gather(None, None), CameraMode::Ego, during, true),
            (gather(None, None), CameraMode::Ego, ev - 1.0, false),
            (gather(None, None), CameraMode::Ego, after, false),
            (gather(None, Some(EVENT)), CameraMode::Ego, during, false),
            (gather(None, None), CameraMode::Follow, during, false),
            (gather(None, None), CameraMode::Scene, during, false),
        ];
        for (replay, mode, tick, want) in cases {
            let mut app = view_model_app(replay, mode, tick);
            app.update();
            assert_eq!(shown(&mut app), want, "{mode:?} at {tick}");
        }
    }

    /// The pose follows the beat: below the frame at its start and end,
    /// raised in the lower right through the strike, and a pure function
    /// of the progress.
    /// While it gathers, the eye stays where the scientist stands and dips
    /// toward the node (40 units north), its look left to the heading;
    /// after the beat it eases back up without a jump. A gather begun on
    /// the move changes nothing.
    #[test]
    fn the_eye_dips_and_turns_to_gather_without_stepping() {
        let replay = ReplayRes(gather(None, None));
        let ev = EVENT as f32;
        let work = |tick: f32| work_offset(&replay, None, None, 0, tick, Vec2::ZERO);
        assert_eq!(work(ev - 1.0), WorkOffset::default());
        let held = ev + 0.5 * BeatKind::Gather.seconds() * rate(&replay);
        let at = work(held);
        assert_eq!(at.step, Vec2::ZERO);
        assert!((at.drop - GATHER_DIP).abs() < 1e-3);
        assert_eq!(at.face, None);
        let end = ev + BeatKind::Gather.seconds() * rate(&replay);
        let mut previous = work(end - 1.0).drop;
        for t in 0..=(APPROACH_OUT * rate(&replay)) as i32 {
            let now = work(end + t as f32).drop;
            assert!((now - previous).abs() < 0.2, "jumped at {t}");
            previous = now;
        }
        assert_eq!(
            work(end + APPROACH_OUT * rate(&replay) + 1.0),
            WorkOffset::default()
        );
        let moving = ReplayRes(gather(None, Some(EVENT - 5)));
        assert_eq!(
            work_offset(&moving, None, None, 0, held, Vec2::ZERO),
            WorkOffset::default()
        );
        // The look turns toward the work by at most `WORK_TURN_MAX`.
        let side = WorkOffset {
            face: Some(Vec2::X),
            weight: 1.0,
            ..default()
        };
        let turned = side.turn(Vec2::Y);
        assert!((turned.angle_to(Vec2::Y).abs().to_degrees() - WORK_TURN_MAX).abs() < 1e-3);
    }

    /// A stand at a geothermal site's rock face (`work_stand`) keeps off the
    /// scan rocks where it can; within a few units of the work point, which
    /// is inside them, it cannot, and stands straight back along the look,
    /// as it does on open ground.
    #[test]
    fn the_eye_stands_clear_of_the_site_it_gathers_at() {
        let zone = |id: u32, x: f32, outpost: bool| Zone {
            id,
            name: format!("Z{id}"),
            x,
            y: 0.0,
            is_outpost: outpost,
            terrain: None,
        };
        let mut r = Replay {
            map: MapData {
                zones: vec![zone(0, 0.0, true), zone(1, 120.0, false)],
                resources: vec![
                    serde_json::from_str::<crate::replay::ResourceNode>(
                        r#"{"id": 4, "zone_id": 1, "resource_type": "geothermal_ore", "x": 120.0, "y": 0.0}"#,
                    )
                    .unwrap(),
                ],
                ..default()
            },
            ..default()
        };
        r.episode.agent_count = 1;
        let node = r.map.resources[0].clone();
        let site = crate::art::iso_geothermal_site::contact(&r, &node).unwrap();
        // Looking from the zone's middle toward the rock face: the work
        // point sits inside the scan rocks' footprint, so within a gather's
        // reach every spot is on the rocks; the eye stands straight back.
        let look = (site - Vec2::new(120.0, 0.0)).normalize();
        assert!(work_blocked(&r, site - look * STAND_REACH));
        assert_eq!(
            work_stand(&r, site, look, STAND_REACH),
            site - look * STAND_REACH
        );
        // Open ground: straight back.
        let open = Vec2::new(-300.0, 0.0);
        assert_eq!(
            work_stand(&r, open, Vec2::X, STAND_REACH),
            open - Vec2::X * STAND_REACH
        );
    }

    #[test]
    fn service_contacts_replace_only_loaded_visible_station_work() {
        let mut replay = ReplayRes(gather(None, None));
        replay.map.zones[0].is_outpost = true;
        replay.map.resources.clear();
        let (source, _) = replay
            .table::<BeatTable>()
            .unwrap()
            .active(0, EVENT as f32 + 20.0)
            .unwrap();
        let mut beat = source.clone();
        beat.zone = Some(replay.map.zones[0].id);
        let mut anchors = StationAnchors::default();
        anchors.door = Some(Vec3::new(1.0, 2.0, 3.0));
        anchors.stack_top = Some(Vec3::new(4.0, 40.0, 6.0));
        let fallback = anchor_bits(Some(&anchors));
        let service = crate::art::station_service::Targets {
            input_port: Vec3::new(-14.0, 9.0, 14.0),
            output_port: Vec3::new(-11.0, 9.0, 17.0),
            deposit: Vec3::new(-14.0, 10.0, 14.0),
            process: Vec3::new(-13.5, 10.5, 13.5),
            outward: Vec3::new(-1.0, 0.0, 1.0).normalize(),
        };
        for kind in [BeatKind::Deposit, BeatKind::Process] {
            beat.kind = kind;
            let old = work_site(
                &replay,
                None,
                Some(&anchors),
                &beat,
                EVENT as f32 + 20.0,
                Vec3::ZERO,
            )
            .unwrap();
            assert_eq!(old, anchors.work_panel().unwrap());
            anchors.service = Some(service);
            let want = service.contact(kind).unwrap();
            assert_eq!(
                work_site(
                    &replay,
                    None,
                    Some(&anchors),
                    &beat,
                    EVENT as f32 + 20.0,
                    Vec3::ZERO
                ),
                Some(want)
            );
            assert_eq!(
                beat_site(
                    &replay,
                    EgoInputs {
                        fog: None,
                        anchors: Some(&anchors)
                    },
                    &beat,
                    EVENT as f32 + 20.0,
                    Vec2::ZERO
                ),
                Some(Vec2::new(want.x, want.z))
            );
            assert_ne!(
                anchor_bits(Some(&anchors)),
                fallback,
                "a late loaded panel must invalidate cached old eye targets"
            );
            anchors.service = None;
        }
        let site = Vec2::new(-14.5, 14.5);
        let normal = service.outward;
        let outward = Vec2::new(normal.x, normal.z);
        let spot = service_stand(&replay, outward * 33.0, site, normal).unwrap();
        assert!((spot.distance(site) - STAND_REACH).abs() < 1e-4);
        assert!(service_stand(&replay, -outward * 33.0, site, normal).is_none());
        assert!(
            service_stand(&replay, site - outward * 4.0, site, normal).is_none(),
            "a near approach through the habitat wall must fail too"
        );
    }

    /// The glove reaches: at the impact the contact point of a reachable
    /// target lands on it; an unreachable one gets the arm straight toward
    /// it, short of it; before the reach builds and for a repel the pose
    /// is the resting one.
    #[test]
    fn the_glove_touches_the_work_at_the_impact() {
        use crate::fx::beats::IMPACT;
        let vfov = vertical_fov(16.0 / 9.0);
        let eye = Transform::default();
        let rest = view_model_aimed(BeatKind::Deposit, IMPACT, 1.0, vfov, 16.0 / 9.0, eye, None);
        let near = Vec3::new(0.0, -2.0, -6.0);
        for kind in [BeatKind::Gather, BeatKind::Deposit, BeatKind::Process] {
            let pose = view_model_reach(kind, IMPACT, 1.0, 1.0, vfov, 16.0 / 9.0, eye, Some(near));
            let touch = pose.transform_point(contact_point(kind));
            assert!(touch.distance(near) < 0.05, "{kind:?} touches at {touch}");
        }
        // Before the eye has arrived the glove waits at its rest.
        assert_eq!(
            view_model_reach(
                BeatKind::Gather,
                IMPACT,
                1.0,
                0.0,
                vfov,
                16.0 / 9.0,
                eye,
                Some(near)
            ),
            view_model_aimed(
                BeatKind::Gather,
                IMPACT,
                1.0,
                vfov,
                16.0 / 9.0,
                eye,
                Some(near)
            )
        );
        // A little out of reach: the straight arm toward it, in frame.
        let mid = Vec3::new(0.0, -2.5, -8.0);
        let reach_for = |target: Vec3| {
            view_model_reach(
                BeatKind::Deposit,
                IMPACT,
                1.0,
                1.0,
                vfov,
                16.0 / 9.0,
                eye,
                Some(target),
            )
        };
        let wrist = reach_for(mid).translation;
        assert!(wrist.z < rest.translation.z, "reaches ahead toward it");
        assert!(wrist.distance(VM_SHOULDER) < 9.0, "but not off the arm");
        let half = (vfov * 0.5).tan();
        assert!(
            wrist.y / -wrist.z > -half && wrist.x / -wrist.z < half * 16.0 / 9.0,
            "{wrist}"
        );
        // Far out of reach: the glove stays at its rest.
        assert_eq!(reach_for(Vec3::new(0.0, -2.0, -40.0)), rest);
        let early = view_model_reach(
            BeatKind::Deposit,
            0.0,
            1.0,
            1.0,
            vfov,
            16.0 / 9.0,
            eye,
            Some(near),
        );
        assert_eq!(
            early,
            view_model_aimed(BeatKind::Deposit, 0.0, 1.0, vfov, 16.0 / 9.0, eye, None)
        );
        let repel = view_model_reach(
            BeatKind::Repel,
            IMPACT,
            1.0,
            1.0,
            vfov,
            16.0 / 9.0,
            eye,
            Some(near),
        );
        assert_eq!(
            repel,
            view_model_aimed(
                BeatKind::Repel,
                IMPACT,
                1.0,
                vfov,
                16.0 / 9.0,
                eye,
                Some(near)
            )
        );
    }

    /// The fingers grip the instrument through a gather or a repel; close
    /// on the cargo into a deposit and open as it is handed over; are open
    /// as a process reaches and flat at its impact; and settle half shut.
    /// The joints' authored shape is the grip.
    #[test]
    fn the_fingers_grip_carry_open_and_settle() {
        use crate::fx::beats::{HOLD_END, IMPACT};
        assert_eq!(finger_curl(BeatKind::Gather, 0.5), 1.0);
        assert_eq!(finger_curl(BeatKind::Repel, 0.1), 1.0);
        assert!(finger_curl(BeatKind::Deposit, IMPACT - 0.01) > 0.7);
        assert!(finger_curl(BeatKind::Deposit, (IMPACT + HOLD_END) / 2.0) < 0.1);
        assert!(finger_curl(BeatKind::Process, 0.1) < 0.3);
        assert!(finger_curl(BeatKind::Process, 0.99) > 0.4);
        for joint in [
            GloveJointKind::Knuckle,
            GloveJointKind::Middle,
            GloveJointKind::Thumb,
        ] {
            assert_eq!(joint.turn(1.0), Quat::IDENTITY);
            assert!(joint.turn(0.0).angle_between(Quat::IDENTITY) > 0.3);
        }
        assert_eq!(
            GloveJointKind::from_name("finger 2"),
            Some(GloveJointKind::Knuckle)
        );
        assert_eq!(
            GloveJointKind::from_name("finger 2 tip"),
            Some(GloveJointKind::Middle)
        );
        assert_eq!(
            GloveJointKind::from_name("opposing thumb"),
            Some(GloveJointKind::Thumb)
        );
        assert_eq!(GloveJointKind::from_name("finger joint 2"), None);
    }

    /// The cargo rides in the glove into a deposit, stays where the glove
    /// let it go at the impact, and shrinks away by the hold's end.
    #[test]
    fn the_cargo_is_handed_over_at_the_impact() {
        use crate::fx::beats::{HOLD_END, IMPACT};
        let glove = Transform::from_xyz(1.0, -1.0, -5.0);
        let released = Transform::from_xyz(0.0, -2.0, -6.0);
        let before = cargo_place(0.1, glove, released).unwrap();
        assert_eq!(before.translation, glove.transform_point(CARGO_IN_HAND));
        let left = cargo_place(IMPACT + 0.01, glove, released).unwrap();
        assert!(
            left.translation
                .distance(released.transform_point(CARGO_IN_HAND))
                < 0.1
        );
        assert!(left.scale.x < CARGO_SCALE + 1e-3);
        assert!(cargo_place(HOLD_END, glove, released).is_none());
    }

    #[test]
    fn the_view_model_rises_strikes_and_sinks() {
        let vfov = vertical_fov(16.0 / 9.0);
        let half = VM_DEPTH * (vfov * 0.5).tan();
        let y = |u: f32| {
            view_model_pose(BeatKind::Gather, u, vfov, 16.0 / 9.0)
                .translation
                .y
        };
        assert!(y(0.0) < -half, "starts below the frame");
        assert!(y(0.9999) < -half * 1.2, "ends below the frame");
        for u in [0.25, 0.4, 0.6, 0.75] {
            assert!(y(u) > -half * 0.6 && y(u) < 0.0, "raised at {u}: {}", y(u));
            let x = view_model_pose(BeatKind::Gather, u, vfov, 16.0 / 9.0)
                .translation
                .x;
            assert!(x > 0.0, "on the right");
        }
        assert_eq!(
            view_model_pose(BeatKind::Repel, 0.37, vfov, 1.5),
            view_model_pose(BeatKind::Repel, 0.37, vfov, 1.5)
        );
        assert!(tip_glow(crate::fx::beats::IMPACT, 0.95) > 0.99);
        assert_eq!(tip_glow(0.0, 0.95), 0.0);
        assert!(shows_tool(BeatKind::Gather) && !shows_tool(BeatKind::Deposit));
    }

    /// Every part of the station model more than 3 units tall lies in one
    /// of `STATION_SOLIDS` (within a unit), so the eye's clearance keeps
    /// it off all of them.
    #[test]
    fn the_station_solids_cover_the_station_model() {
        let glb = std::fs::read(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/assets/mesh/thaw_station.glb"
        ))
        .expect("station model");
        let len = u32::from_le_bytes(glb[12..16].try_into().unwrap()) as usize;
        let json: serde_json::Value = serde_json::from_slice(&glb[20..20 + len]).unwrap();
        let bin = &glb[20 + len + 8..];
        let view = |accessor: &serde_json::Value| {
            let v = &json["bufferViews"][accessor["bufferView"].as_u64().unwrap() as usize];
            v["byteOffset"].as_u64().unwrap_or(0) as usize
                + accessor["byteOffset"].as_u64().unwrap_or(0) as usize
        };
        let mut checked = 0;
        for primitive in json["meshes"][0]["primitives"].as_array().unwrap() {
            let a =
                &json["accessors"][primitive["attributes"]["POSITION"].as_u64().unwrap() as usize];
            let at = view(a);
            let count = a["count"].as_u64().unwrap() as usize;
            let f =
                |i: usize| f32::from_le_bytes(bin[at + i * 4..at + i * 4 + 4].try_into().unwrap());
            let vertex = |i: usize| Vec3::new(f(i * 3), f(i * 3 + 1), f(i * 3 + 2));
            let ia = &json["accessors"][primitive["indices"].as_u64().unwrap() as usize];
            let it = view(ia);
            let wide = ia["componentType"].as_u64() == Some(5125);
            let index = |i: usize| {
                if wide {
                    u32::from_le_bytes(bin[it + i * 4..it + i * 4 + 4].try_into().unwrap()) as usize
                } else {
                    u16::from_le_bytes(bin[it + i * 2..it + i * 2 + 2].try_into().unwrap()) as usize
                }
            };
            assert!(count > 0);
            for t in 0..ia["count"].as_u64().unwrap() as usize / 3 {
                let [a, b, c] = [0, 1, 2].map(|k| vertex(index(t * 3 + k)));
                for (u, w) in [
                    (0.0, 0.0),
                    (1.0, 0.0),
                    (0.0, 1.0),
                    (0.33, 0.33),
                    (0.5, 0.5),
                    (0.5, 0.0),
                    (0.0, 0.5),
                ] {
                    let p = a + (b - a) * u + (c - a) * w;
                    if p.y < 3.0 {
                        continue;
                    }
                    checked += 1;
                    let in_hab = Vec2::new(p.x, p.z).length() <= STATION_HAB + 1.0;
                    let inside = in_hab
                        || STATION_SOLIDS.iter().any(|&(lo, hi)| {
                            p.x >= lo[0] - 1.0
                                && p.x <= hi[0] + 1.0
                                && p.z >= lo[1] - 1.0
                                && p.z <= hi[1] + 1.0
                        });
                    assert!(inside, "station part at {p} outside every solid");
                }
            }
        }
        assert!(checked > 1000);
    }

    #[test]
    fn the_eye_keeps_clear_of_the_station() {
        let map = crate::replay::MapData {
            zones: vec![crate::replay::Zone {
                id: 0,
                name: "camp".into(),
                x: 100.0,
                y: 50.0,
                is_outpost: true,
                terrain: None,
            }],
            ..default()
        };
        let station = Vec2::new(100.0, 50.0);
        // An apron stand beside the hab moves out to the clearance; one in
        // the open does not move, nor does a point away from any station.
        let apron = station + Vec2::new(18.0, -18.0);
        let cleared = clear_of_station(&map, apron);
        assert!(cleared.distance(apron) > 0.5);
        assert!(station_clear(cleared - station));
        // Every point round the station ends clear, and one already clear
        // does not move.
        for gx in -70..=70 {
            for gy in -70..=70 {
                let q = Vec2::new(gx as f32, gy as f32) * 2.0;
                let moved = clear_of_station(&map, station + q) - station;
                assert!(station_clear(moved), "{q} ends at {moved}");
                if station_clear(q) {
                    assert_eq!(moved, q);
                }
            }
        }
        let open = station + Vec2::new(0.0, -90.0);
        assert_eq!(clear_of_station(&map, open), open);
        let none = crate::replay::MapData::default();
        assert_eq!(clear_of_station(&none, apron), apron);
    }
}
