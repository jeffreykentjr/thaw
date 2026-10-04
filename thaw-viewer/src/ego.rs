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
/// The eye turns toward the held heading at most this fast, degrees a
/// world second: a reversal takes two thirds of a second (40 ticks at 60
/// ticks a second, 4.5 degrees a tick), a right angle a third. The turn is
/// integrated in steps of `TURN_STEP_SECONDS` over the last `TURN_SECONDS`
/// (enough for any turn to finish), on a grid fixed to the tick, so it is a
/// pure function of the tick. At 60 ticks a second a step is 2 ticks and
/// the window 96; at the 2 ticks a second of a dataset episode a step is a
/// fifteenth of a tick, so the eye has turned to its work by the next tick.
const TURN_DEG_PER_SECOND: f32 = 270.0;
const TURN_STEP_SECONDS: f32 = 2.0 / 60.0;
const TURN_SECONDS: f32 = 96.0 / 60.0;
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
    use crate::art::motion_plan;
    let p = replay.agent_position(k, tick)?;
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
        return Some(walked.normalize());
    }
    // The eye stands where the suit is drawn: on the station's apron there.
    let from = crate::agents::apron_position(replay, k, p);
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
            let id = beat.node?;
            let node = replay.map.resources.iter().find(|n| n.id == id)?;
            crate::art::iso_effects::node_work_point(replay, node)
        }
        BeatKind::Deposit | BeatKind::Process => {
            let outpost = replay.map.zones.iter().find(|z| z.is_outpost)?;
            if beat.zone != Some(outpost.id) {
                return None;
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
    start_heading(replay, k, p)
}

/// The heading before a scientist has walked or worked: out from the
/// station when it stands at one (an episode starts there, and toward the
/// middle of the map the eye would look into the dome a few units away),
/// else toward the middle of the map, else along +x. Public map layout and
/// the scientist's own position only. At the station a scientist stands on
/// its service apron (`agents::apron_position`, public layout), so that is
/// where the eye looks out from.
fn start_heading(replay: &Replay, k: usize, p: Vec2) -> Vec2 {
    let p = crate::agents::apron_position(replay, k, p);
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

/// The eye's turn rate in degrees a replay tick at this episode's rate.
fn turn_deg_per_tick(replay: &Replay) -> f32 {
    TURN_DEG_PER_SECOND / crate::fx::tick_rate(&replay.episode)
}

/// The camera's heading on the ground at `tick` (a unit vector in map
/// coordinates): it turns toward the held heading at `TURN_DEG_PER_SECOND`,
/// so a scientist that turns back on its path turns the view round
/// smoothly instead of flipping it in a frame. A pure function of the
/// replay up to `tick`. With no view (`heading_in` takes one), every
/// creature in the frame counts for a repel.
#[cfg(test)]
pub fn heading(replay: &Replay, k: usize, tick: f32) -> Vec2 {
    heading_in(replay, EgoInputs::default(), k, tick)
}

/// `heading` for a view: a repel faces only a creature its fog shows, and
/// work at the station faces the station's anchor for it.
pub fn heading_in(replay: &Replay, view: EgoInputs, k: usize, tick: f32) -> Vec2 {
    body_heading(replay, view, k, tick, false)
}

/// The heading of scientist `k`'s suit at `tick`: `heading_in`, the same
/// turn as the eye's, with `ahead` (`art::motion_plan::may_look_ahead`)
/// letting a spectator's suit lead into its turns. The eye passes false.
pub fn body_heading(replay: &Replay, view: EgoInputs, k: usize, tick: f32, ahead: bool) -> Vec2 {
    let hz = crate::fx::tick_rate(&replay.episode);
    let step = TURN_STEP_SECONDS * hz;
    let first = (((tick - TURN_SECONDS * hz) / step).floor() * step).max(0.0);
    let mut h = held_heading(replay, view, k, first, ahead);
    let mut target = h;
    let mut s = first;
    let rate = turn_deg_per_tick(replay);
    // Each step turns toward the heading held at its start, so the view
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
    let mut angle = from.perp_dot(to).atan2(from.dot(to));
    if angle.abs() >= std::f32::consts::PI - 1e-6 {
        angle = std::f32::consts::PI;
    }
    Vec2::from_angle(angle.clamp(-max, max))
        .rotate(from)
        .try_normalize()
        .unwrap_or(to)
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
        let at = clear_of_station(&replay.map, probe.ground(&replay.map));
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
    if let Some(eye) = eye_pose(
        &replay,
        fog.as_deref(),
        anchors.as_deref(),
        k,
        tick,
        seconds,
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
/// along its heading, pitched down toward its work while a work beat plays
/// (`work_pitch`). A pure function of the view's replay up to `tick`, so
/// the effects that start at the eye (`fx::beats`) and the camera agree.
pub fn eye_pose(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    seconds: f32,
) -> Option<Transform> {
    let p = replay.agent_position(k, tick)?;
    let empty = FogView::default();
    let fog_view = fog.unwrap_or(&empty);
    let at = crate::agents::placed_position(replay, fog_view, k, tick, p, false);
    let at = clear_of_creatures(replay, fog, tick, at);
    let at = clear_of_structures(replay, fog, tick, at);
    let at = clear_of_station(&replay.map, at);
    let eye = Vec3::new(
        at.x,
        ground(replay, fog, at) + EYE_HEIGHT + bob(walk_amount(replay, k, tick), seconds),
        at.y,
    );
    let pitch = work_pitch(replay, fog, anchors, k, tick, eye);
    let view = EgoInputs { fog, anchors };
    Some(eye_transform(eye, heading_in(replay, view, k, tick), pitch))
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
    ([-26.0, -44.0], [-14.0, -32.0]),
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
/// over the zone.
const WORK_PITCH_MAX: f32 = 30.0;
const WORK_PITCH_MIN: f32 = -6.0;
const REPEL_PITCH_MIN: f32 = -55.0;
/// The look toward the work eases in and out over this many world seconds
/// at the ends of a run of beats.
const WORK_EASE_SECONDS: f32 = 0.2;

/// The eye's pitch at `tick`, degrees below the horizon: `PITCH_DEG`, eased
/// toward the work site of the beat playing (`work_site`) by the beat
/// queue's work weight, so a run of quick beats holds the look and the eye
/// rises again as the last one settles.
fn work_pitch(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    eye: Vec3,
) -> f32 {
    let hz = crate::fx::tick_rate(&replay.episode);
    let step = TURN_STEP_SECONDS * hz;
    // Two seconds exceeds the time needed to traverse the full permitted
    // pitch range. A fixed past grid makes seeking and pausing reproducible.
    let first = (((tick - 2.0 * hz) / step).floor() * step).max(0.0);
    let mut pitch = raw_work_pitch(replay, fog, anchors, k, first, eye);
    let mut at = first;
    while at < tick {
        let next = (at + step).min(tick);
        let target = raw_work_pitch(replay, fog, anchors, k, at, eye);
        let limit = TURN_DEG_PER_SECOND * (next - at) / hz;
        pitch += (target - pitch).clamp(-limit, limit);
        at = next;
    }
    pitch
}

fn raw_work_pitch(
    replay: &ReplayRes,
    fog: Option<&FogView>,
    anchors: Option<&StationAnchors>,
    k: usize,
    tick: f32,
    eye: Vec3,
) -> f32 {
    let Some(table) = replay.table::<BeatTable>() else {
        return PITCH_DEG;
    };
    let ramp = WORK_EASE_SECONDS * crate::fx::tick_rate(&replay.episode);
    let w = table.work_weight(k, tick, ramp);
    if w <= 0.0 {
        return PITCH_DEG;
    }
    let Some((beat, _)) = table.active(k, tick) else {
        return PITCH_DEG;
    };
    let Some(site) = work_site(replay, fog, anchors, beat, tick, eye) else {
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

/// Where a beat works in the world, for the eye to look at: the node's
/// contact a little over the ground, the station's door (deposit) or stack
/// top (process), or the creature's body at its near side toward the eye.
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
    let site = beat_site(
        replay,
        EgoInputs { fog, anchors },
        beat,
        tick,
        Vec2::new(eye.x, eye.z),
    )?;
    match beat.kind {
        BeatKind::Gather => Some(Vec3::new(site.x, ground(replay, fog, site) + 1.2, site.y)),
        BeatKind::Deposit | BeatKind::Process => {
            let anchor = anchors.and_then(|a| {
                if beat.kind == BeatKind::Process {
                    a.stack_top
                } else {
                    a.door
                }
            });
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
        let from = crate::agents::apron_position(replay, k, here);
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
pub fn view_model_pose(kind: BeatKind, u: f32, vfov: f32, aspect: f32) -> Transform {
    use crate::fx::beats::{HOLD_END, IMPACT};
    let hh = VM_DEPTH * (vfov * 0.5).tan();
    let hw = hh * aspect;
    let raise = ease_out(u / 0.2).min(1.0 - ease_in((u - 0.8) / 0.2));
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
    vfov: f32,
    aspect: f32,
    eye: Transform,
    target: Option<Vec3>,
) -> Transform {
    let mut pose = view_model_pose(kind, u, vfov, aspect);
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
        Without<ViewModel>,
    >,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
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
    let pose = match target {
        Some((eye, site)) => {
            view_model_aimed(beat.kind, u, vertical_fov(aspect), aspect, eye, Some(site))
        }
        None => view_model_pose(beat.kind, u, vertical_fov(aspect), aspect),
    };
    if *transform != pose {
        *transform = pose;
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

fn creature_clearance(kind: &str) -> f32 {
    match crate::fauna::shape_kind(kind) {
        "leviathan" => CLEAR_LEVIATHAN,
        "stalker" => CLEAR_STALKER,
        _ => CLEAR_GRAZER,
    }
}

/// Hide every actor the eye stands inside: a scientist within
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
) {
    if !rig.mode.is_ego() {
        return;
    }
    let Ok(eye) = camera.single().map(|t| t.translation) else {
        return;
    };
    let within = |foot: Vec3, radius: f32, tall: f32| {
        Vec2::new(eye.x - foot.x, eye.z - foot.z).length() < radius
            && eye.y > foot.y - 4.0
            && eye.y < foot.y + tall
    };
    for (at, mut vis) in &mut agents {
        if within(at.translation(), CLEAR_SCIENTIST, EYE_HEIGHT + 8.0) && *vis != Visibility::Hidden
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
        if *vis != Visibility::Hidden && within(at.translation(), radius, radius * 2.0 + EYE_HEIGHT)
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
    use bevy::core_pipeline::tonemapping::{DebandDither, Tonemapping};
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
        let mut last = heading(&r, 0, 90.0);
        assert!((last - Vec2::X).length() < 1e-4);
        let mut t = 90.5;
        while t <= 200.0 {
            let h = heading(&r, 0, t);
            let turned = last.angle_to(h).abs().to_degrees();
            assert!(
                turned <= turn_deg_per_tick(&r) * 0.5 + 1e-3,
                "tick {t}: {turned}"
            );
            last = h;
            t += 0.5;
        }
        assert!((heading(&r, 0, 190.0) + Vec2::X).length() < 1e-4);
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

    /// The eye faces the node it gathers from, turning at its usual rate,
    /// and keeps facing it once the beat is over; a walk on overrides the
    /// work. At the 2 ticks a second of a dataset episode it faces the node
    /// by the next tick.
    #[test]
    fn the_eye_turns_to_face_the_node_it_gathers_from() {
        let r = gather(None, None);
        let ev = EVENT as f32;
        assert!(
            (heading(&r, 0, ev - 1.0) + Vec2::X).length() < 1e-4,
            "-x before"
        );
        // A right angle at 4.5 degrees a tick takes 20 ticks.
        let mid = heading(&r, 0, ev + 10.0);
        assert!(mid.x < -0.2 && mid.y > 0.2, "half way round: {mid}");
        assert!((heading(&r, 0, ev + 30.0) - Vec2::Y).length() < 1e-3);
        // The beat (0.95 s) is over at tick 157; the heading holds.
        let beat_end = ev + BeatKind::Gather.seconds() * rate(&r);
        assert!((heading(&r, 0, beat_end + 50.0) - Vec2::Y).length() < 1e-3);

        let slow = gather(Some(2.0), None);
        assert!((heading(&slow, 0, ev) + Vec2::X).length() < 1e-4);
        assert!((heading(&slow, 0, ev + 1.0) - Vec2::Y).length() < 1e-3);

        // Walking east from the event: the walk wins over the work.
        let walk = gather(None, Some(EVENT));
        assert!((heading(&walk, 0, ev + 40.0) - Vec2::X).length() < 1e-3);
        assert!(work_beat(&walk, 0, ev + 40.0).is_none());
        assert!(work_beat(&r, 0, ev + 40.0).is_some());
    }

    /// While the beat plays the eye looks down at the node and comes back
    /// to its usual pitch after; the eye's pose never reads a later frame.
    #[test]
    fn the_eye_looks_at_the_work_and_back() {
        let replay = ReplayRes(gather(None, None));
        let pitch = |tick: f32| {
            let t = eye_pose(&replay, None, None, 0, tick, tick / 60.0).unwrap();
            (-t.forward().y).asin().to_degrees()
        };
        let ev = EVENT as f32;
        assert!((pitch(ev - 1.0) - PITCH_DEG).abs() < 1e-3);
        // The node 40 units off with the eye 16.5 over it: about 21 degrees.
        let down = pitch(ev + 30.0);
        assert!(down > PITCH_DEG + 8.0 && down <= WORK_PITCH_MAX, "{down}");
        let beat_end = ev + BeatKind::Gather.seconds() * 60.0;
        // The bounded return finishes within the original 0.2-second ease.
        assert!((pitch(beat_end + WORK_EASE_SECONDS * rate(&replay)) - PITCH_DEG).abs() < 1e-3);
        // No lookahead: frames after the playhead do not move the eye.
        let mut changed = gather(None, None);
        changed.frames.retain(|f| f.tick <= EVENT + 30);
        changed.register::<BeatTable>();
        let changed = ReplayRes(changed);
        let at = ev + 30.0;
        assert_eq!(
            eye_pose(&replay, None, None, 0, at, at / 60.0),
            eye_pose(&changed, None, None, 0, at, at / 60.0)
        );
    }

    #[test]
    fn losing_the_observed_repel_target_does_not_snap_the_helmet_pitch() {
        let bytes = include_bytes!("../tests/art_fixtures/art_fauna.thawrec");
        let mut r = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        r.register::<BeatTable>();
        let r = ReplayRes(r);
        let mut previous = eye_pose(&r, None, None, 1, 2717.0, 2717.0 / 60.0).unwrap();
        for tick in 2718..=2807 {
            let t = tick as f32;
            let eye = eye_pose(&r, None, None, 1, t, t / 60.0).unwrap();
            let pitch = |eye: Transform| eye.rotation.mul_vec3(Vec3::NEG_Z).y.asin().to_degrees();
            let delta = (pitch(eye) - pitch(previous)).abs();
            assert!(delta <= 4.51, "tick {tick}: pitch jumped {delta} degrees");
            previous = eye;
        }
        // The slow trial left the new creature off screen at the beam.
        // Finish acquisition by that recorded interaction frame.
        let beam_tick = 2792.0;
        let beam_eye = eye_pose(&r, None, None, 1, beam_tick, beam_tick / 60.0).unwrap();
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
        let at = eye_pose(&r, None, None, 1, 2774.0, 2774.0 / 60.0);
        let _ = eye_pose(&r, None, None, 1, 2720.0, 2720.0 / 60.0);
        assert_eq!(eye_pose(&r, None, None, 1, 2774.0, 2774.0 / 60.0), at);
        let mut truncated = r.0.clone();
        truncated.frames.retain(|f| f.tick <= 2774);
        truncated.register::<BeatTable>();
        assert_eq!(
            eye_pose(&ReplayRes(truncated), None, None, 1, 2774.0, 2774.0 / 60.0),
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
