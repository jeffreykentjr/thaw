//! The camera rig: the full map (the default), a follow and zoom mode, and
//! a free camera (art_design.md section 12).
//!
//! - Full map: every zone in view, as the viewer always drew it. Classic
//!   screenshots and the analysis commands use it.
//! - Follow: with a scientist focused (keys 1 to 9), the camera follows
//!   it at `follow_zoom` times the full map's zoom; with the team focused
//!   (0 or Escape) it follows the action: the scientists, where they are
//!   heading, zones with recent events and fauna on the hunt. The wheel
//!   (or a pinch) changes the follow zoom.
//! - Free: the wheel or a pinch zooms about the cursor and a drag pans;
//!   either one leaves the follow mode.
//!
//! Z switches between the full map and the follow mode, and returns to the
//! full map from the free camera. `--camera full|follow|scene`, `--zoom Z` and
//! `--follow K` (`?camera=`, `?zoom=`, `?follow=` on the web) set the mode
//! at start. Transitions ease on screen time; a screenshot snaps to the
//! target, so it is the same on every run.
//! Scene is an optional lower-angle composition preset for art review.
//!
//! In the art theme the world grows with the zoom (`Grow`): the roots
//! tagged `Grows` (zones with their props, scientists, fauna) scale with
//! the camera up to 3x, so a zoomed view is the full map magnified, while
//! labels and overlays keep their pixel size. Off-screen zones and
//! scientists get markers at the edge of the map area (`edge_markers`).

use std::sync::atomic::{AtomicU32, Ordering};

use bevy::input::gestures::PinchGesture;
use bevy::input::mouse::{MouseScrollUnit, MouseWheel};
use bevy::input::touch::Touches;
use bevy::prelude::*;
use bevy::sprite::Anchor;
use bevy::window::PrimaryWindow;

use crate::focus::Focus;
use crate::live::ViewState;
use crate::map::{ZoneNameOffset, label_font};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use crate::view::{LEGEND_HEIGHT, PANEL_WIDTH, ScreenScaled};

/// The largest world growth of the art in a zoomed view.
pub const GROW_MAX: f32 = 3.0;
/// Zoom limits relative to the full map.
const ZOOM_MIN: f32 = 0.8;
const ZOOM_MAX: f32 = 6.0;
/// The follow mode's zoom by default, and the range the action framing
/// uses.
pub const FOLLOW_ZOOM: f32 = 2.0;
/// Human-facing composition study: closer framing and a lower orthographic
/// elevation, with the 2D and 3D cameras sharing the same projection.
pub const SCENE_ZOOM: f32 = 3.2;
/// The default human-seat composition keeps the scientist readable while
/// retaining the neighboring work site at 1080p.
pub const SEAT_ZOOM: f32 = 2.7;
/// At narrow desktop sizes the fixed relative zoom makes the playable actor
/// much smaller than at 1080p. Preserve a minimum view scale until the user
/// chooses a zoom with the wheel or an explicit startup option.
const SEAT_MIN_VIEW_WIDTH_PX: f32 = 800.0;
const ACTION_ZOOM: (f32, f32) = (1.0, 2.5);
/// Margin round the action's box, in world units.
const ACTION_MARGIN: f32 = 45.0;
/// Ticks a zone's events keep it in the action.
const ACTION_EVENT_TICKS: u64 = 300;
/// Keep some of the shared world in frame when following a seat at close zoom.
/// The offset is capped in screen pixels so the focused scientist remains
/// comfortably inside the playable area, including on smaller windows.
const FOLLOW_CONTEXT_FRACTION: f32 = 0.28;
const FOLLOW_CONTEXT_MAX_PX: f32 = 145.0;
/// Easing rates per second of screen time (center, zoom).
const EASE_CENTER: f32 = 5.0;
/// A settled follow camera moves as a critically damped spring toward a
/// goal that changes smoothly, with soft limits on its speed and its
/// acceleration, so it eases in and out of every pan and never reverses
/// or whips. The goal barely moves while the aim point stays in a small
/// dead zone round the frame center (the camera drifts onto it slowly).
/// The aim is the middle of the walk ahead while the scientist is on a
/// move, so the camera leads toward the destination, and the middle of its
/// recent path otherwise, so quick trips out and back barely move it. Near
/// the edge of the central band (`FOLLOW_KEEP` of the half size each way)
/// the goal also leads the scientist by its smoothed screen speed.
const FOLLOW_DEAD_ZONE: f32 = 0.07;
const FOLLOW_KEEP: f32 = 0.25;
/// The share of the aim inside the dead zone the goal takes.
const FOLLOW_DRIFT: f32 = 0.15;
/// The spring's natural frequency, radians a second.
const FOLLOW_OMEGA: f32 = 2.8;
/// The map area width the speed and acceleration limits are given for.
const FOLLOW_REF_WIDTH: f32 = 1640.0;
/// Top pan speed, pixels a second, and acceleration, pixels a second
/// squared (about 20 px and 1.5 px a frame at 30 fps).
const FOLLOW_MAX_SPEED: f32 = 1100.0;
const FOLLOW_MAX_ACCEL: f32 = 1350.0;
/// Time constant of the scientist's smoothed screen speed, seconds.
const FOLLOW_SPEED_SMOOTH: f32 = 0.3;
const EASE_ZOOM: f32 = 3.0;
/// Shader compilation and reconnect can stall a frame for several seconds.
/// Keep the spring's explicit integration stable and its next pan bounded.
const MAX_EASE_STEP: f32 = 0.1;
/// Pixels a press must move before it pans.
const DRAG_START_PX: f32 = 4.0;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum CameraMode {
    #[default]
    Full,
    Follow,
    Scene,
    Free,
    /// First person: a perspective camera at the followed scientist's eye
    /// (`fit_ego_camera`).
    Ego,
}

impl CameraMode {
    pub fn parse(name: &str) -> Result<Self, String> {
        match name {
            "full" => Ok(CameraMode::Full),
            "follow" => Ok(CameraMode::Follow),
            "scene" => Ok(CameraMode::Scene),
            "free" => Ok(CameraMode::Free),
            "ego" => Ok(CameraMode::Ego),
            other => Err(format!(
                "unknown camera mode: {other} (full, follow, scene, ego)"
            )),
        }
    }

    /// Whether this is the first-person camera.
    pub fn is_ego(self) -> bool {
        self == CameraMode::Ego
    }
}

/// Run condition: the camera is not the first-person one. The systems that
/// place marks on the orthographic ground plane skip while it is.
pub fn not_ego(rig: Option<Res<CameraRig>>) -> bool {
    !rig.is_some_and(|r| r.mode.is_ego())
}

/// Where the camera is and where it is going.
#[derive(Resource, Debug, Clone)]
pub struct CameraRig {
    pub mode: CameraMode,
    /// Keep the low projection while a scene camera is dragged into Free.
    scene_projection: bool,
    /// Zoom of the follow mode, relative to the full map.
    pub follow_zoom: f32,
    /// Only the default seat follow camera adapts its zoom to narrow windows.
    pub seat_auto_zoom: bool,
    /// Seat worlds frame nearby work within a bounded local view scale.
    pub local_follow: bool,
    /// Snap to the target instead of easing (screenshots).
    pub snap: bool,
    /// The full-map fit: camera translation and world units per pixel.
    pub full_center: Vec2,
    pub full_scale: f32,
    /// The camera now.
    pub center: Vec2,
    pub scale: f32,
    /// Offset of the map area's center from the window's, in pixels (y
    /// up), and the map area's half size.
    pub area_offset: Vec2,
    pub area_half: Vec2,
    started: bool,
    drag: Option<Drag>,
    pinch: Option<f32>,
    /// The follow camera's velocity, in screen pixels a second (y up).
    velocity: Vec2,
    /// The followed scientist's last drawn position, and its smoothed
    /// screen speed (pixels a second, less the camera's own motion).
    last_actor: Option<Vec2>,
    actor_speed: Vec2,
    /// Where Z goes from the full map.
    return_mode: CameraMode,
    /// A free camera can have either projection, depending on where
    /// the player started dragging.
    ego_return: (CameraMode, bool),
}

#[derive(Debug, Clone, Copy)]
struct Drag {
    last: Vec2,
    moved: bool,
}

impl CameraRig {
    pub fn new(mode: CameraMode, follow_zoom: f32, snap: bool) -> Self {
        CameraRig {
            mode,
            scene_projection: mode == CameraMode::Scene,
            follow_zoom: follow_zoom.clamp(1.0, ZOOM_MAX),
            seat_auto_zoom: false,
            local_follow: false,
            snap,
            full_center: Vec2::ZERO,
            full_scale: 1.0,
            center: Vec2::ZERO,
            scale: 1.0,
            area_offset: Vec2::ZERO,
            area_half: Vec2::splat(100.0),
            started: false,
            drag: None,
            pinch: None,
            velocity: Vec2::ZERO,
            last_actor: None,
            actor_speed: Vec2::ZERO,
            return_mode: if mode == CameraMode::Scene {
                CameraMode::Scene
            } else {
                CameraMode::Follow
            },
            ego_return: (CameraMode::Follow, false),
        }
    }

    /// Switch between first person and the isometric camera it was entered
    /// from (the follow camera when it started in first person). The rig
    /// eases afresh from where it stands; the projection is rebuilt by
    /// `fit_iso_camera` or `ego::fit_ego_camera` on the same frame.
    pub fn toggle_ego(&mut self) {
        if self.mode.is_ego() {
            // Restoring Full is not another press of Z. Preserve the
            // scene camera Z should return to after the helmet closes.
            (self.mode, self.scene_projection) = self.ego_return;
        } else {
            self.ego_return = (self.mode, self.scene_projection);
            self.set_mode(CameraMode::Ego);
        }
        self.drag = None;
        self.pinch = None;
        self.velocity = Vec2::ZERO;
        self.last_actor = None;
        self.actor_speed = Vec2::ZERO;
    }

    /// The zoom now, relative to the full map.
    pub fn zoom(&self) -> f32 {
        self.full_scale / self.scale.max(1e-6)
    }

    fn follow_base_scale(&self) -> f32 {
        if self.local_follow {
            let height = (self.area_half.y * 2.0).max(1.0);
            // Tiny creator worlds must not magnify a scientist until its
            // body fills the screen. Large expeditions keep local work legible.
            self.full_scale.clamp(240.0 / height, 320.0 / height)
        } else {
            self.full_scale
        }
    }

    /// Whether the closer, lower scene projection (the seat camera) is in use.
    pub fn scene_projection(&self) -> bool {
        self.scene_projection
    }

    pub fn squash(&self) -> f32 {
        if self.scene_projection {
            scene_squash()
        } else {
            iso_squash()
        }
    }

    fn set_mode(&mut self, mode: CameraMode) {
        // Z returns from the full map to the camera it left, so a seat
        // that starts on the closer scene camera gets it back.
        if mode == CameraMode::Full && self.mode != CameraMode::Full {
            self.return_mode = self.mode;
        }
        self.mode = mode;
        match mode {
            CameraMode::Scene => self.scene_projection = true,
            CameraMode::Full | CameraMode::Follow | CameraMode::Ego => {
                self.scene_projection = false
            }
            CameraMode::Free => {}
        }
    }

    pub fn project_delta(&self, world: Vec2) -> Vec2 {
        project_delta_with(world, self.squash())
    }

    pub fn unproject_delta(&self, screen: Vec2) -> Vec2 {
        unproject_delta_with(screen, self.squash())
    }

    pub fn projected_size(&self, min: Vec2, max: Vec2) -> Vec2 {
        projected_size_with(min, max, self.squash())
    }

    /// The world point at the center of the map area.
    pub fn area_center(&self) -> Vec2 {
        self.center + self.unproject_delta(self.area_offset * self.scale)
    }

    /// A camera translation that puts `world` at the map area's center.
    fn center_on(&self, world: Vec2, scale: f32) -> Vec2 {
        world - self.unproject_delta(self.area_offset * scale)
    }

    fn follow_center(&self, scientist: Vec2, scale: f32) -> Vec2 {
        let map_center =
            self.full_center + self.unproject_delta(self.area_offset * self.full_scale);
        let context = self.project_delta(map_center - scientist) * FOLLOW_CONTEXT_FRACTION;
        let max_px = FOLLOW_CONTEXT_MAX_PX.min(self.area_half.min_element() * 0.35);
        let context = context.clamp_length_max(max_px * scale);
        self.center_on(scientist + self.unproject_delta(context), scale)
    }

    /// Open the long expedition at the station. Z can still fit the whole
    /// basin. Preserve an explicit launch camera or the player's wheel zoom.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    pub(crate) fn start_shift(&mut self, long_trails: bool) {
        if self.seat_auto_zoom {
            self.set_mode(if long_trails {
                CameraMode::Follow
            } else {
                CameraMode::Full
            });
            self.started = false;
        }
    }

    /// A distant scientist can be several screens away on the basin map.
    /// After changing crew, settle on them before accepting the next click.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    pub(crate) fn change_seat(&mut self) {
        if matches!(self.mode, CameraMode::Scene | CameraMode::Follow) {
            self.started = false;
        }
    }

    /// Leave room for the four separate consoles around the station. Ease
    /// back to field scale on the trail, without crossing a zoom threshold.
    #[cfg(not(target_arch = "wasm32"))]
    fn station_context(at: Vec2) -> f32 {
        let t = (1. - at.length() / 155.).clamp(0., 1.);
        t * t * (3. - 2. * t)
    }

    /// Frame the first trail from the station, then look a short way ahead as
    /// the selected scientist walks. The midpoint of a long trail may be two
    /// viewports away. Keep that lead on screen even at the closest zoom.
    #[cfg(not(target_arch = "wasm32"))]
    fn basin_center(&self, position: Vec2, facing: Vec2, height: f32, scale: f32) -> Vec2 {
        let room = 0.32 - 0.225 * Self::station_context(position);
        let lead = self
            .project_delta(facing - position)
            .clamp_length_max(self.area_half.min_element() * room * scale);
        let lift = height * (1.0 - self.squash().powi(2)).max(0.).sqrt();
        self.center_on(
            position + self.unproject_delta(lead + Vec2::Y * lift),
            scale,
        )
    }
}

/// The art camera looks across the ground at a dimetric angle. The map's
/// simulation positions remain unchanged; projection belongs to the camera,
/// so routes, ranges, fog and hit targets share the same transform.
pub const ISO_ANGLE: f32 = std::f32::consts::FRAC_PI_4;
/// The default ground squash of the full and follow cameras and of the
/// scene camera: the sine of the art camera's pitch. The look
/// (`look.ron`, `camera`) sets the pitch in use with `set_pitch`.
pub const ISO_SQUASH: f32 = 0.56;
pub const SCENE_SQUASH: f32 = 0.43;

static ISO_SQUASH_BITS: AtomicU32 = AtomicU32::new(0);
static SCENE_SQUASH_BITS: AtomicU32 = AtomicU32::new(0);

fn stored_squash(bits: &AtomicU32, default: f32) -> f32 {
    match bits.load(Ordering::Relaxed) {
        0 => default,
        b => f32::from_bits(b),
    }
}

/// The squash of the full and follow cameras in use.
pub fn iso_squash() -> f32 {
    stored_squash(&ISO_SQUASH_BITS, ISO_SQUASH)
}

pub fn scene_squash() -> f32 {
    stored_squash(&SCENE_SQUASH_BITS, SCENE_SQUASH)
}

/// Set the art camera's pitch above the ground, in degrees, for the full
/// and follow cameras and for the scene camera. The overlay's projection
/// follows, so markers, fog and clicks stay on the ground.
pub fn set_pitch(iso_deg: f32, scene_deg: f32) {
    let squash = |deg: f32| deg.clamp(15.0, 75.0).to_radians().sin();
    ISO_SQUASH_BITS.store(squash(iso_deg).to_bits(), Ordering::Relaxed);
    SCENE_SQUASH_BITS.store(squash(scene_deg).to_bits(), Ordering::Relaxed);
}

#[cfg(test)]
pub fn project_delta(world: Vec2) -> Vec2 {
    project_delta_with(world, iso_squash())
}

fn project_delta_with(world: Vec2, squash: f32) -> Vec2 {
    if !crate::palette::isometric() {
        return world;
    }
    iso_delta(world, squash)
}

/// A world offset as the isometric camera draws it, y up.
pub fn iso_delta(world: Vec2, squash: f32) -> Vec2 {
    let (sin, cos) = ISO_ANGLE.sin_cos();
    Vec2::new(
        cos * world.x + sin * world.y,
        (sin * world.x - cos * world.y) * squash,
    )
}

pub fn unproject_delta(screen: Vec2) -> Vec2 {
    unproject_delta_with(screen, iso_squash())
}

fn unproject_delta_with(screen: Vec2, squash: f32) -> Vec2 {
    if !crate::palette::isometric() {
        return screen;
    }
    let (sin, cos) = ISO_ANGLE.sin_cos();
    let y = screen.y / squash;
    Vec2::new(cos * screen.x + sin * y, sin * screen.x - cos * y)
}

impl Default for CameraRig {
    fn default() -> Self {
        CameraRig::new(CameraMode::Full, FOLLOW_ZOOM, false)
    }
}

/// How much the art grows with the zoom: 1 on the full map, up to
/// `GROW_MAX`, and always 1 in the classic theme.
#[derive(Resource, Debug, Clone, Copy)]
pub struct Grow(pub f32);

impl Default for Grow {
    fn default() -> Self {
        Grow(1.0)
    }
}

/// A `ScreenScaled` root whose art grows with the zoom in the art theme.
/// Its `Text2d` children keep their pixel size.
#[derive(Component)]
pub struct Grows;

pub fn grow_for(zoom: f32, art: bool) -> f32 {
    if art { zoom.clamp(1.0, GROW_MAX) } else { 1.0 }
}

/// The box the action framing fits: every scientist, the zone each one is
/// moving to, zones with events in the last `ACTION_EVENT_TICKS`, and fauna
/// that are hunting, attacking or holding a zone.
pub fn action_box(replay: &Replay, tick: f32) -> Option<Rect> {
    let frame = replay.try_frame(tick)?;
    let mut pts: Vec<Vec2> = Vec::new();
    let zone_pos = |id: u32| {
        replay
            .map
            .zones
            .iter()
            .find(|z| z.id == id)
            .map(|z| Vec2::new(z.x, z.y))
    };
    for (i, a) in frame.agents.iter().enumerate() {
        if let Some(p) = replay.agent_position(i, tick) {
            pts.push(p);
        }
        if a.action == "move"
            && let Some(id) = a
                .target
                .as_deref()
                .and_then(|t| t.strip_prefix("zone "))
                .and_then(|z| z.parse().ok())
            && let Some(p) = zone_pos(id)
        {
            pts.push(p);
        }
    }
    let now = tick.max(0.0) as u64;
    let end = replay.sample(tick).a;
    for f in replay.frames[..=end.min(replay.frames.len().saturating_sub(1))]
        .iter()
        .rev()
    {
        if f.tick + ACTION_EVENT_TICKS < now {
            break;
        }
        for e in &f.events {
            pts.extend(e.zones.iter().filter_map(|z| zone_pos(*z)));
        }
    }
    for fa in &frame.fauna {
        if fa.kind == "leviathan" || matches!(fa.state.as_str(), "hunting" | "attacking" | "alert")
        {
            pts.push(Vec2::new(fa.x, fa.y));
        }
    }
    let first = *pts.first()?;
    let mut r = Rect::from_center_size(first, Vec2::ZERO);
    for p in pts {
        r = r.union_point(p);
    }
    Some(Rect::from_center_half_size(
        r.center(),
        r.half_size() + Vec2::splat(ACTION_MARGIN),
    ))
}

/// Replay ticks of a scientist's recent path the follow camera frames.
const FOLLOW_WINDOW_TICKS: f32 = 120.0;

/// Where the follow camera aims for a scientist: the middle of its path
/// over the last `FOLLOW_WINDOW_TICKS`, so a quick trip out and back holds
/// both ends in view and the frame barely moves. A function of replay
/// time only, so pause and seek give the same frame.
pub fn follow_point(replay: &Replay, k: usize, tick: f32) -> Option<Vec2> {
    let now = replay.agent_position(k, tick)?;
    // On the move: the middle of the walk still ahead, so the camera leads
    // toward where the scientist is going instead of chasing it.
    if let Some(dest) = move_destination(replay, k, tick) {
        return Some((now + dest) / 2.0);
    }
    let steps = 12;
    let mut sum = Vec2::ZERO;
    let mut n = 0.0;
    for i in 0..=steps {
        let t = tick - FOLLOW_WINDOW_TICKS * i as f32 / steps as f32;
        if let Some(p) = replay.agent_position(k, t.max(0.0)) {
            sum += p;
            n += 1.0;
        }
    }
    Some(if n > 0.0 { sum / n } else { now })
}

/// Where a scientist is walking to at `tick`, if it is on a move.
fn move_destination(replay: &Replay, k: usize, tick: f32) -> Option<Vec2> {
    let a = replay.try_frame(tick)?.agents.get(k)?;
    if a.action != "move" {
        return None;
    }
    let id: u32 = a.target.as_deref()?.strip_prefix("zone ")?.parse().ok()?;
    let z = replay.map.zones.iter().find(|z| z.id == id)?;
    Some(Vec2::new(z.x, z.y))
}

/// The camera's target (translation, scale) for the mode.
pub fn target(rig: &CameraRig, replay: &Replay, tick: f32, focus: Focus) -> (Vec2, f32) {
    match rig.mode {
        CameraMode::Full => (rig.full_center, rig.full_scale),
        CameraMode::Free => (rig.center, rig.scale),
        // First person: the rig's ground center stays on the scientist, so
        // the effects that work round the rig's center (snow, the action
        // box) work round the eye. The 3D camera is placed by
        // `fit_ego_camera`.
        CameraMode::Ego => {
            let p = replay
                .agent_position(crate::ego::ego_scientist(replay, focus), tick)
                .unwrap_or(rig.full_center);
            let scale = rig.full_scale / rig.follow_zoom.min(ZOOM_MAX);
            (rig.center_on(p, scale), scale)
        }
        CameraMode::Follow | CameraMode::Scene => {
            let follow = focus.scientist().and_then(|k| {
                // A still aims exactly at the scientist, as the target
                // frames were painted; the path midpoint is for motion.
                if rig.snap {
                    replay.agent_position(k, tick)
                } else {
                    follow_point(replay, k, tick)
                }
            });
            if let Some(p) = follow {
                let adaptive = if rig.seat_auto_zoom {
                    (SEAT_MIN_VIEW_WIDTH_PX / (rig.area_half.x * 2.0)).clamp(1.0, 1.6)
                } else {
                    1.0
                };
                let scale = rig.follow_base_scale() / (rig.follow_zoom * adaptive).min(ZOOM_MAX);
                #[cfg(not(target_arch = "wasm32"))]
                if rig.local_follow
                    && crate::art::basin::matches(&replay.map)
                    && let Some(at) = focus
                        .scientist()
                        .and_then(|k| replay.agent_position(k, tick))
                {
                    let facing = if tick < 60. && at.length_squared() < 1. {
                        replay
                            .map
                            .zones
                            .iter()
                            .find(|z| z.id == 107)
                            .map_or(p, |z| Vec2::new(z.x, z.y))
                    } else {
                        p
                    };
                    let scale = if rig.seat_auto_zoom {
                        scale * (1. + 0.47 * CameraRig::station_context(at))
                    } else {
                        scale
                    };
                    let height = crate::art::iso_world::public_ground(at, &replay.map) + 6.;
                    return (rig.basin_center(at, facing, height, scale), scale);
                }
                return (rig.follow_center(p, scale), scale);
            }
            match action_box(replay, tick) {
                Some(b) => {
                    let size = rig.projected_size(b.min, b.max).max(Vec2::splat(1.0));
                    let fit =
                        (size.x / (2.0 * rig.area_half.x)).max(size.y / (2.0 * rig.area_half.y));
                    let zoom = (rig.full_scale / fit)
                        .clamp(ACTION_ZOOM.0, ACTION_ZOOM.1.max(rig.follow_zoom));
                    let scale = rig.full_scale / zoom;
                    (rig.center_on(b.center(), scale), scale)
                }
                None => (rig.full_center, rig.full_scale),
            }
        }
    }
}

fn projected_size_with(min: Vec2, max: Vec2, squash: f32) -> Vec2 {
    let corners = [
        project_delta_with(Vec2::new(min.x, min.y), squash),
        project_delta_with(Vec2::new(min.x, max.y), squash),
        project_delta_with(Vec2::new(max.x, min.y), squash),
        project_delta_with(Vec2::new(max.x, max.y), squash),
    ];
    let lo = corners
        .iter()
        .copied()
        .reduce(Vec2::min)
        .unwrap_or(Vec2::ZERO);
    let hi = corners
        .iter()
        .copied()
        .reduce(Vec2::max)
        .unwrap_or(Vec2::ZERO);
    hi - lo
}

/// Move the camera toward the target: exponential easing on screen time,
/// in log space for the zoom, exact once close.
/// `actor`: where the followed scientist is drawn, in pixels from the map
/// area's center (y up).
pub fn ease(rig: &mut CameraRig, target: (Vec2, f32), actor: Option<Vec2>, dt: f32) {
    let dt = dt.clamp(0.0, MAX_EASE_STEP);
    let (tc, ts) = target;
    if rig.snap || !rig.started || matches!(rig.mode, CameraMode::Free | CameraMode::Ego) {
        rig.velocity = Vec2::ZERO;
        rig.last_actor = None;
        rig.actor_speed = Vec2::ZERO;
        rig.center = tc;
        rig.scale = ts;
        rig.started = true;
        return;
    }
    let kz = 1.0 - (-EASE_ZOOM * dt).exp();
    let ls = rig.scale.ln() + (ts.ln() - rig.scale.ln()) * kz;
    let mut scale = ls.exp();
    let settled = (rig.scale / ts - 1.0).abs() < 0.05;
    let following = matches!(rig.mode, CameraMode::Follow | CameraMode::Scene);
    let mut center = if following && settled {
        // The aim point, in pixels from the frame center, and how far it is
        // outside the dead zone.
        let off = rig.project_delta(tc - rig.center) / rig.scale.max(1e-6);
        let zone = rig.area_half * 2.0 * FOLLOW_DEAD_ZONE;
        // Inside the zone the goal is a fraction of the aim, so an idle
        // camera still settles on it, slowly.
        let inside = off.clamp(-zone, zone);
        let mut goal = off - inside + inside * FOLLOW_DRIFT;
        // The scientist as drawn, and how far past the central band.
        if let Some(o) = actor {
            let keep = rig.area_half * FOLLOW_KEEP;
            if let Some(last) = rig.last_actor.filter(|_| dt > 0.0) {
                let raw = (o - last) / dt + rig.velocity;
                let k = 1.0 - (-dt / FOLLOW_SPEED_SMOOTH).exp();
                rig.actor_speed += (raw - rig.actor_speed) * k;
            }
            // Per axis: a soft band. From 60% of the band outward the goal
            // blends in the scientist's lead (its speed times the spring's
            // lag), and past the band it adds the excess as well, so the
            // goal never jumps.
            let lead = rig.actor_speed * (2.0 / FOLLOW_OMEGA);
            let axis = |o: f32, keep: f32, lead: f32| {
                let t = ((o.abs() / keep.max(1.0) - 0.6) / 0.4).clamp(0.0, 1.0);
                let w = t * t * (3.0 - 2.0 * t);
                let excess = o - o.clamp(-keep, keep);
                let lead = if lead * o > 0.0 { lead * w } else { 0.0 };
                excess + lead
            };
            let band = Vec2::new(axis(o.x, keep.x, lead.x), axis(o.y, keep.y, lead.y));
            goal += band;
        }
        rig.last_actor = actor;
        if dt > 0.0 {
            let w = FOLLOW_OMEGA;
            // Speed and acceleration limits in pixels, scaled to the
            // window (the targets were judged at 1920 wide). Both are soft
            // (tanh), so the motion has no corner where they are reached.
            let px = rig.area_half.x.max(1.0) * 2.0 / FOLLOW_REF_WIDTH;
            let soft = |v: Vec2, max: f32| {
                let len = v.length();
                if len > 1e-6 {
                    v * (max * (len / max).tanh() / len)
                } else {
                    v
                }
            };
            let accel = soft(goal * w * w - rig.velocity * 2.0 * w, FOLLOW_MAX_ACCEL * px);
            rig.velocity = soft(rig.velocity + accel * dt, FOLLOW_MAX_SPEED * px);
        }
        let step = rig.velocity * dt;
        rig.center + rig.unproject_delta(step * rig.scale)
    } else {
        rig.center + (tc - rig.center) * (1.0 - (-EASE_CENTER * dt).exp())
    };
    // Close enough: land exactly, so a settled full map draws exactly as
    // the viewer did before the rig.
    if (scale / ts - 1.0).abs() < 1e-4 {
        scale = ts;
    }
    if (center - tc).length() < 0.01 * ts {
        center = tc;
    }
    rig.center = center;
    rig.scale = scale;
}

/// The map area in window pixels (y down): left, top, right, bottom.
fn map_area(window: &Window, rig: &CameraRig) -> Rect {
    let w = window.width();
    let h = window.height();
    let c = Vec2::new(w / 2.0, h / 2.0) + Vec2::new(rig.area_offset.x, -rig.area_offset.y);
    Rect::from_center_half_size(c, rig.area_half)
}

/// Window pixels (y down) to a world point.
fn to_world(window: &Window, rig: &CameraRig, px: Vec2) -> Vec2 {
    let rel = px - Vec2::new(window.width(), window.height()) / 2.0;
    rig.center + rig.unproject_delta(Vec2::new(rel.x, -rel.y) * rig.scale)
}

fn zoom_about(rig: &mut CameraRig, window: &Window, px: Option<Vec2>, factor: f32) {
    // A manual zoom becomes the new absolute follow zoom. Keeping the seat's
    // automatic multiplier here would apply it twice on the next frame.
    rig.seat_auto_zoom = false;
    let base = if matches!(rig.mode, CameraMode::Follow | CameraMode::Scene) {
        rig.follow_base_scale()
    } else {
        rig.full_scale
    };
    let new_scale = (rig.scale / factor).clamp(base / ZOOM_MAX, base / ZOOM_MIN);
    match (rig.mode, px) {
        (CameraMode::Follow | CameraMode::Scene, _) => {
            rig.follow_zoom = (base / new_scale).clamp(1.0, ZOOM_MAX);
        }
        (_, Some(px)) => {
            // Keep the world point under the cursor where it is.
            let w = to_world(window, rig, px);
            rig.set_mode(CameraMode::Free);
            let rel = px - Vec2::new(window.width(), window.height()) / 2.0;
            rig.center = w - rig.unproject_delta(Vec2::new(rel.x, -rel.y) * new_scale);
            rig.scale = new_scale;
        }
        (_, None) => {
            let c = rig.area_center();
            rig.set_mode(CameraMode::Free);
            rig.scale = new_scale;
            rig.center = rig.center_on(c, new_scale);
        }
    }
}

/// Keys, wheel, drag, trackpad pinch and touch.
#[allow(clippy::too_many_arguments)]
pub fn camera_input(
    keys: Res<ButtonInput<KeyCode>>,
    mouse: Res<ButtonInput<MouseButton>>,
    touches: Res<Touches>,
    mut wheel: MessageReader<MouseWheel>,
    mut pinch: MessageReader<PinchGesture>,
    window: Single<&Window, With<PrimaryWindow>>,
    seat_sidebar: Query<(&ComputedNode, &Visibility), With<crate::seat::hud::SeatSidebar>>,
    mut rig: ResMut<CameraRig>,
) {
    // First person has no zoom, pan or full-map switch: the wheel, drags
    // and Z leave it alone.
    if rig.mode.is_ego() {
        wheel.clear();
        pinch.clear();
        rig.drag = None;
        rig.pinch = None;
        return;
    }
    if keys.just_pressed(KeyCode::KeyZ) {
        let next = match rig.mode {
            CameraMode::Full => match rig.return_mode {
                CameraMode::Scene => CameraMode::Scene,
                _ => CameraMode::Follow,
            },
            _ => CameraMode::Full,
        };
        rig.set_mode(next);
    }
    let cursor = window.cursor_position();
    let area = map_area(&window, &rig);
    let in_map = cursor.filter(|c| {
        area.contains(*c)
            || (c.x >= area.max.x
                && c.x < window.width()
                && c.y >= area.min.y
                && c.y < area.max.y
                && seat_sidebar.iter().any(|(computed, visibility)| {
                    *visibility != Visibility::Hidden
                        && !crate::seat::hud::sidebar_covers(*c, &window, computed)
                }))
    });
    for ev in wheel.read() {
        if cursor.is_some() && in_map.is_none() {
            continue;
        }
        let steps = match ev.unit {
            MouseScrollUnit::Line => ev.y,
            MouseScrollUnit::Pixel => ev.y / 40.0,
        };
        if steps != 0.0 {
            zoom_about(&mut rig, &window, in_map, 1.15f32.powf(steps));
        }
    }
    for ev in pinch.read() {
        zoom_about(&mut rig, &window, in_map, (1.0 + ev.0).max(0.2));
    }
    // Drag to pan, from a press inside the map area.
    if mouse.just_pressed(MouseButton::Left)
        && let Some(c) = in_map
    {
        rig.drag = Some(Drag {
            last: c,
            moved: false,
        });
    }
    if !mouse.pressed(MouseButton::Left) {
        rig.drag = None;
    }
    if let (Some(mut d), Some(c)) = (rig.drag, cursor) {
        let delta = c - d.last;
        if d.moved || delta.length() >= DRAG_START_PX {
            if !d.moved && rig.mode != CameraMode::Free {
                rig.set_mode(CameraMode::Free);
            }
            d.moved = true;
            let s = rig.scale;
            let world_delta = rig.unproject_delta(Vec2::new(delta.x, -delta.y) * s);
            rig.center -= world_delta;
            d.last = c;
        }
        rig.drag = Some(d);
    }
    // Touch: two fingers pinch and pan, one finger pans.
    let active: Vec<_> = touches.iter().collect();
    if active.len() == 2 {
        let (a, b) = (active[0], active[1]);
        let dist = a.position().distance(b.position()).max(1.0);
        if let Some(before) = rig.pinch {
            let mid = (a.position() + b.position()) / 2.0;
            zoom_about(&mut rig, &window, Some(mid), dist / before);
        }
        rig.pinch = Some(dist);
    } else {
        rig.pinch = None;
        if active.len() == 1 {
            let t = active[0];
            let delta = t.delta();
            if delta != Vec2::ZERO && area.contains(t.position()) {
                rig.set_mode(CameraMode::Free);
                let s = rig.scale;
                let world_delta = rig.unproject_delta(Vec2::new(delta.x, -delta.y) * s);
                rig.center -= world_delta;
            }
        }
    }
}

/// A marker at the edge of the map area for a threat, zone or scientist
/// out of view. Declared first, a threat keeps its true spot when markers
/// stack, and zone and scientist labels move aside for it.
#[derive(Component, Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum EdgeTarget {
    /// The n-th animal this view marks as a threat (`fx::decals::is_threat`).
    Threat(usize),
    Zone(u32),
    Scientist(usize),
}

#[derive(Component)]
pub struct EdgeArrow;

/// A zone edge marker's ice pip, left of its label as on the world markers.
#[derive(Component)]
pub struct EdgePip;

/// Edge markers for threats: at most this many animals are pointed at.
const THREAT_MARKERS: usize = 4;

pub fn spawn_edge_markers(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    fonts: Option<Res<crate::ui::UiFonts>>,
    ui_art: Option<Res<crate::ui::UiArt>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let art = palette::art();
    // A slender arrow pointing along +x, rotated toward its target.
    let arrow = meshes.add(Triangle2d::new(
        Vec2::new(9.0, 0.0),
        Vec2::new(-6.0, 5.0),
        Vec2::new(-6.0, -5.0),
    ));
    let mut targets: Vec<(EdgeTarget, Color, String)> = replay
        .map
        .zones
        .iter()
        .map(|z| {
            let name = if art {
                z.name.to_uppercase()
            } else {
                z.name.clone()
            };
            // Art zone markers read in ink, as the world markers do.
            let ink = if art {
                crate::ui::tokens::color::INK
            } else {
                palette::TEXT
            };
            (EdgeTarget::Zone(z.id), ink, name)
        })
        .collect();
    for i in 0..replay.episode.agent_count {
        let name = if art {
            crate::ui::words::scientist_name(i).to_uppercase()
        } else {
            crate::ui::words::scientist_name(i)
        };
        targets.push((EdgeTarget::Scientist(i), palette::agent_color(i), name));
    }
    for n in 0..THREAT_MARKERS {
        targets.push((
            EdgeTarget::Threat(n),
            crate::fx::decals::threat_color(0.0),
            String::new(),
        ));
    }
    for (k, (target, color, text)) in targets.into_iter().enumerate() {
        let pip = match (&ui_art, target) {
            (Some(ui_art), EdgeTarget::Zone(_)) if art => {
                Some(ui_art.frame(crate::ui::Frame::Diamond))
            }
            _ => None,
        };
        let mut marker = commands.spawn((
            scope.clone(),
            target,
            // A z of its own per marker keeps the draw order stable.
            Transform::from_xyz(0.0, 0.0, 46.0 + k as f32 * 0.01),
            Visibility::Hidden,
            ScreenScaled,
            children![
                (
                    EdgeArrow,
                    Mesh2d(arrow.clone()),
                    MeshMaterial2d(materials.add(color)),
                    Transform::from_xyz(0.0, 0.0, 0.1),
                ),
                (
                    Text2d::new(text),
                    crate::map::ChipBehind,
                    match (&fonts, art) {
                        (Some(f), true) => f.font(crate::ui::Face::Caption, 13.0),
                        _ => label_font(11.0),
                    },
                    bevy::text::LetterSpacing::Rem(if art { 0.14 } else { 0.0 }),
                    bevy::sprite::Text2dShadow {
                        offset: Vec2::new(1.0, -1.0),
                        color: if art {
                            Color::srgba(0.0, 0.0, 0.0, 0.85)
                        } else {
                            Color::NONE
                        },
                    },
                    TextColor(color),
                    // Art: no plate, as the world markers; the shadow carries it.
                    TextBackgroundColor(if art {
                        Color::NONE
                    } else {
                        palette::BACKGROUND.with_alpha(0.85)
                    }),
                    Anchor::CENTER,
                    Transform::from_xyz(0.0, 0.0, 0.2),
                ),
            ],
        ));
        // The pip rides on the label, which stays upright over the tilted
        // world (`upright_text`), so it keeps its diamond shape.
        if let Some(image) = pip {
            let label = marker.id();
            marker.commands().queue(move |world: &mut World| {
                let text = world
                    .get::<Children>(label)
                    .and_then(|c| c.iter().find(|&e| world.get::<Text2d>(e).is_some()));
                if let Some(text) = text {
                    world.spawn((
                        EdgePip,
                        Sprite {
                            image,
                            color: crate::ui::tokens::color::ICE,
                            custom_size: Some(Vec2::splat(11.0)),
                            ..default()
                        },
                        Transform::from_xyz(0.0, 0.0, -0.01),
                        ChildOf(text),
                    ));
                }
            });
        }
    }
}

/// How far in from the map area's edge an edge marker's arrow sits: the
/// arrow's tip and the label beside it keep clear of the frame edge, the
/// label by the art bible's 28 px safe inset on the top and bottom.
const EDGE_BAND: Vec2 = Vec2::new(44.0, 40.0);
/// Room for a zone marker's ice pip left of its label.
const PIP_ROOM: f32 = 14.0;

/// Where an edge marker's label sits, as an offset of its center from the
/// arrow's point, in screen pixels (y up). The label reads beside the
/// arrow with 4 px of air: inward of it on a side edge, left of it on the
/// top or bottom edge.
pub fn label_offset(dir: Vec2, width: f32) -> Vec2 {
    if dir.x.abs() >= dir.y.abs() {
        Vec2::new(-dir.x.signum() * (width / 2.0 + 8.0), 0.0)
    } else {
        // The upward or downward arrow is 10 px wide; 4 px of air past it.
        Vec2::new(-(width / 2.0 + 14.0), 0.0)
    }
}

/// An edge marker's whole box (arrow, label and pip room) for stacking and
/// avoidance, in the same pixels as `label_offset`.
pub fn marker_rect(p: Vec2, dir: Vec2, width: f32) -> Rect {
    let label = Rect::from_center_half_size(
        p + label_offset(dir, width),
        Vec2::new(width / 2.0 + PIP_ROOM, 9.0),
    );
    let arrow = Rect::from_center_half_size(p + dir * 7.5, Vec2::splat(8.0));
    label.union(arrow)
}

/// Where an edge marker sits for a target at `rel` pixels from the map
/// area's center (y up), or None when the target is in view.
pub fn edge_spot(rel: Vec2, half: Vec2) -> Option<(Vec2, Vec2)> {
    let inner = (half - EDGE_BAND).max(Vec2::splat(10.0));
    if rel.x.abs() <= half.x - 8.0 && rel.y.abs() <= half.y - 8.0 {
        return None;
    }
    let dir = rel.normalize_or_zero();
    let t = (inner.x / rel.x.abs().max(1e-6)).min(inner.y / rel.y.abs().max(1e-6));
    Some((rel * t.min(1.0), dir))
}

/// Place edge markers one after another (zones, then scientists), each
/// moved along the edge past any marker or obstacle it would overlap. `spots` holds
/// each marker's spot, direction and label width; the result is the spots
/// moved. A marker stays inside the edge band; it tries spots out along the
/// whole edge, nearest first. A full row of cockpit instruments can leave
/// no gap on that edge. In that case try a second row below the instruments.
pub fn stack_edge_markers(
    spots: &[(Vec2, Vec2, f32)],
    half: Vec2,
    obstacles: &[Rect],
) -> Vec<Vec2> {
    // On-screen figures and name plates come first, so a marker moves
    // along the edge off them rather than covering them.
    let mut placed: Vec<Rect> = obstacles.to_vec();
    let mut out = Vec::new();
    for (at, dir, width) in spots {
        // Along the edge the marker sits on: side edges stack up and down,
        // the top and bottom edges left and right.
        let on_side = at.x.abs() / half.x.max(1.0) > at.y.abs() / half.y.max(1.0);
        let step = if on_side {
            Vec2::Y * 18.0
        } else {
            Vec2::X * 18.0
        };
        let rect = |p: Vec2| marker_rect(p, *dir, *width);
        let band = (half - EDGE_BAND).max(Vec2::splat(10.0));
        let reach = if on_side { band.y } else { band.x };
        let tries = (2.0 * reach / 18.0).ceil() as u32 * 2;
        let free = |p: Vec2| !placed.iter().any(|r| !r.intersect(rect(p)).is_empty());
        let mut p = *at;
        if !free(p) {
            p = (1..=tries)
                .map(|k| {
                    let sign = if k % 2 == 1 { 1.0 } else { -1.0 };
                    let q = *at + step * sign * k.div_ceil(2) as f32;
                    // Along the edge only: the distance in from it stays.
                    if on_side {
                        Vec2::new(q.x, q.y.clamp(-band.y, band.y))
                    } else {
                        Vec2::new(q.x.clamp(-band.x, band.x), q.y)
                    }
                })
                .find(|&q| free(q))
                .or_else(|| {
                    let inward = if on_side {
                        -Vec2::X * at.x.signum()
                    } else {
                        -Vec2::Y * at.y.signum()
                    };
                    (1..=5).map(|n| *at + inward * n as f32 * 24.).find(|&q| {
                        free(q) && rect(q).min.cmpge(-half).all() && rect(q).max.cmple(half).all()
                    })
                })
                .unwrap_or(*at);
        }
        placed.push(rect(p));
        out.push(p);
    }
    out
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub fn edge_markers(
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    grow: Res<Grow>,
    mut markers: Query<(
        Entity,
        &EdgeTarget,
        &mut Transform,
        &mut Visibility,
        &Children,
    )>,
    mut arrows: Query<
        (&mut Transform, &MeshMaterial2d<ColorMaterial>),
        (With<EdgeArrow>, Without<EdgeTarget>),
    >,
    mut texts: Query<
        (&mut Text2d, &mut Transform, &mut TextColor),
        (Without<EdgeArrow>, Without<EdgeTarget>),
    >,
    mut pips: Query<
        &mut Transform,
        (
            With<EdgePip>,
            Without<EdgeArrow>,
            Without<EdgeTarget>,
            Without<Text2d>,
        ),
    >,
    text_children: Query<&Children, With<Text2d>>,
    layouts: Query<&bevy::text::TextLayoutInfo, With<Text2d>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    fog: Option<Res<crate::overlay_fog::FogView>>,
    window: Option<Single<&Window, With<bevy::window::PrimaryWindow>>>,
    hud: Query<HudSurface>,
) {
    let frame = replay.try_frame(pb.tick);
    let fog = fog.map(|f| f.clone()).unwrap_or_default();
    // The animals this view marks as threats, in frame order.
    let threats: Vec<&crate::replay::FaunaFrame> = frame
        .map(|f| {
            f.fauna
                .iter()
                .filter(|a| crate::fx::decals::is_threat(a, &fog))
                .collect()
        })
        .unwrap_or_default();
    let center = rig.area_center();
    let g = grow.0;
    let rel = |w: Vec2| rig.project_delta(w - center) / rig.scale;
    // What shows of the world: the map area and the legend strip over it
    // (the ground runs on under the legend).
    let view = Rect::new(
        -rig.area_half.x,
        -rig.area_half.y,
        rig.area_half.x,
        rig.area_half.y + LEGEND_HEIGHT,
    );
    // What the markers must not cover, in pixels from the map area's
    // center (y up): scientists with their labels, fauna, and the zones'
    // name plates, where they are on screen.
    let mut obstacles: Vec<Rect> = Vec::new();
    for k in 0..replay.episode.agent_count {
        if let Some(p) = replay.agent_position(k, pb.tick) {
            let r = rel(p);
            obstacles.push(Rect::new(
                r.x - 18.0 * g,
                r.y - 8.0 * g,
                r.x + 18.0 * g,
                r.y + 40.0 * g + 20.0,
            ));
        }
    }
    if let Some(f) = frame {
        for fa in &f.fauna {
            let r = rel(Vec2::new(fa.x, fa.y));
            let h = if fa.kind == "leviathan" { 70.0 } else { 22.0 } * g;
            obstacles.push(Rect::from_center_half_size(r, Vec2::splat(h)));
        }
    }
    for z in &replay.map.zones {
        let plate = zone_plate(rel(Vec2::new(z.x, z.y)), &z.name, g);
        obstacles.push(plate);
    }
    // Every HUD surface on screen (glass panels, chips, toasts), so no
    // widget can sit over a marker's label.
    if let Some(window) = window.as_deref() {
        let size = Vec2::new(window.width(), window.height());
        obstacles.extend(hud_rects(
            &hud,
            size,
            window.scale_factor(),
            rig.area_offset,
        ));
    }
    let obstacles: Vec<Rect> = obstacles
        .into_iter()
        .filter(|r| !r.intersect(view).is_empty())
        .collect();
    // The whole window in the same pixels: art markers float over the
    // world under the side panels too.
    let window_view = window.as_deref().map_or(view, |w| {
        Rect::from_center_half_size(-rig.area_offset, Vec2::new(w.width(), w.height()) / 2.0)
    });
    // This expedition has long trails. Point to open exits from the
    // nearest site and the way home. Z still shows every destination.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let waypost = (rig.local_follow
        && rig.mode == CameraMode::Follow
        && crate::art::basin::matches(&replay.map))
    .then(|| {
        replay
            .map
            .zones
            .iter()
            .map(|z| Vec2::new(z.x, z.y))
            .min_by(|a, b| {
                a.distance_squared(center)
                    .total_cmp(&b.distance_squared(center))
            })
    })
    .flatten();
    let mut shown: Vec<(EdgeTarget, Entity, Vec2, Vec2, String)> = Vec::new();
    for (entity, target, _, mut vis, _) in &mut markers {
        let world = match *target {
            EdgeTarget::Zone(id) => replay
                .map
                .zones
                .iter()
                .find(|z| z.id == id)
                .map(|z| Vec2::new(z.x, z.y)),
            EdgeTarget::Scientist(k) => replay.agent_position(k, pb.tick),
            EdgeTarget::Threat(n) => threats.get(n).map(|a| Vec2::new(a.x, a.y)),
        };
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        if let (Some(here), EdgeTarget::Zone(id), Some(at)) = (waypost, *target, world)
            && !replay.map.zones.iter().any(|z| z.id == id && z.is_outpost)
            && at != here
            && !replay.map.routes.iter().any(|r| {
                let joins = (r.a == here.to_array() && r.b == at.to_array())
                    || (r.b == here.to_array() && r.a == at.to_array());
                joins
                    && !frame
                        .and_then(|f| f.routes.as_ref())
                        .into_iter()
                        .flatten()
                        .any(|s| Some(s.id) == r.id && !s.ok)
            })
        {
            *vis = Visibility::Hidden;
            continue;
        }
        // A zone whose name plate is on screen needs no marker: the plate
        // already names it.
        let plate_seen = match *target {
            EdgeTarget::Zone(id) => replay
                .map
                .zones
                .iter()
                .find(|z| z.id == id)
                .is_some_and(|z| {
                    let at = rel(Vec2::new(z.x, z.y));
                    if palette::art() {
                        // An art marker flips to whichever side of its pip
                        // fits (`map::flip_zone_labels`), so it names the
                        // zone while the pip is in the frame; past that
                        // `ui::cull` hides it and this marker takes over.
                        window_view
                            .inflate(-crate::ui::cull::MARKER_INSET)
                            .contains(at)
                    } else {
                        let plate = zone_plate(at, &z.name, g);
                        !plate.intersect(view).is_empty()
                    }
                }),
            EdgeTarget::Scientist(_) | EdgeTarget::Threat(_) => false,
        };
        let spot = world
            .filter(|_| !matches!(rig.mode, CameraMode::Full | CameraMode::Ego) && !plate_seen)
            .and_then(|w| edge_spot(rel(w), rig.area_half));
        let Some((at, dir)) = spot else {
            if *vis != Visibility::Hidden {
                *vis = Visibility::Hidden;
            }
            continue;
        };
        if *vis != Visibility::Inherited {
            *vis = Visibility::Inherited;
        }
        let label = match *target {
            EdgeTarget::Zone(id) => zone_edge_label(&replay, id),
            EdgeTarget::Scientist(k) if palette::art() => {
                crate::ui::words::scientist_name(k).to_uppercase()
            }
            EdgeTarget::Scientist(k) => crate::ui::words::scientist_name(k),
            EdgeTarget::Threat(n) => threats.get(n).map_or_else(String::new, |a| {
                if palette::art() {
                    a.kind.to_uppercase()
                } else {
                    a.kind.clone()
                }
            }),
        };
        shown.push((*target, entity, at, dir, label));
    }
    shown.sort_by_key(|s| s.0);
    // The art theme's labels are tracked Condensed capitals at 13 px.
    let per_char = if palette::art() { 7.9 } else { 6.6 };
    let width = |label: &str| label.chars().count() as f32 * per_char + 6.0;
    // Each label as laid out (last frame), else as estimated, so stacking,
    // the arrow and the pip all use its real width.
    let scale = window.as_deref().map_or(1.0, |w| w.scale_factor().max(0.1));
    let drawn_width = |entity: Entity, label: &str| {
        markers
            .get(entity)
            .ok()
            .and_then(|(.., children)| children.iter().find_map(|c| layouts.get(c).ok()))
            .map(|l| l.size.x / scale)
            .filter(|w| *w > 0.0)
            .unwrap_or_else(|| width(label))
    };
    let widths: Vec<f32> = shown
        .iter()
        .map(|(_, entity, _, _, label)| drawn_width(*entity, label))
        .collect();
    let spots: Vec<(Vec2, Vec2, f32)> = shown
        .iter()
        .zip(&widths)
        .map(|((_, _, at, dir, _), w)| (*at, *dir, *w))
        .collect();
    let stacked = stack_edge_markers(&spots, rig.area_half, &obstacles);
    for (((target, entity, _, dir, label), at), drawn) in shown.into_iter().zip(stacked).zip(widths)
    {
        let Ok((_, _, mut t, _, children)) = markers.get_mut(entity) else {
            continue;
        };
        let p = center + rig.unproject_delta(at * rig.scale);
        t.translation.x = p.x;
        t.translation.y = p.y;
        // The children sit in world units under the marker, so screen
        // offsets and the arrow's heading go through the iso projection
        // (an identity off it); otherwise an arrow at the top edge draws
        // pointing down and its label on the wrong side of it.
        let heading = rig.unproject_delta(dir);
        let angle = heading.y.atan2(heading.x);
        // A threat marker goes from amber to red as the threat lands, as
        // its ground telegraph does.
        let threat_color = match target {
            EdgeTarget::Threat(n) => frame.zip(threats.get(n)).map(|(f, a)| {
                crate::fx::decals::threat_color(crate::fx::decals::danger(f, a, &fog))
            }),
            _ => None,
        };
        for child in children.iter() {
            if let Ok((mut a, material)) = arrows.get_mut(child) {
                a.rotation = Quat::from_rotation_z(angle);
                a.translation = rig.unproject_delta(dir * 6.0).extend(0.1);
                if let Some(c) = threat_color
                    && let Some(mut m) = materials.get_mut(&material.0)
                    && m.color != c
                {
                    m.color = c;
                }
            }
            if let Ok((mut text, mut tt, mut color)) = texts.get_mut(child) {
                if let Some(c) = threat_color
                    && color.0 != c
                {
                    color.0 = c;
                }
                // The label reads beside the arrow, toward the map.
                if text.0 != label {
                    text.0 = label.clone();
                }
                tt.translation = rig.unproject_delta(label_offset(dir, drawn)).extend(0.2);
            }
            // The pip sits left of the label, in the label's own upright
            // frame.
            if let Ok(kids) = text_children.get(child) {
                for kid in kids.iter() {
                    if let Ok(mut pt) = pips.get_mut(kid) {
                        pt.translation = Vec3::new(-(drawn / 2.0 + 9.0), 0.0, -0.01);
                    }
                }
            }
        }
    }
}

/// A UI node that may cover an edge marker: its box, whether it shows, and
/// what it draws.
pub type HudSurface = (
    &'static ComputedNode,
    &'static bevy::ui::UiGlobalTransform,
    &'static InheritedVisibility,
    Option<&'static GlobalZIndex>,
    Option<&'static BackgroundColor>,
    Has<Text>,
    Has<ImageNode>,
);

/// Pixels kept clear around a HUD surface.
const HUD_GAP: f32 = 12.0;

/// The boxes of the visible HUD surfaces, in pixels from the map area's
/// center (y up). A surface is a node that draws a fill, text or an image.
/// Backdrops under the HUD (a negative global z, such as the look's glare
/// and cloud banks) and full-window scrims do not count.
fn hud_rects(hud: &Query<HudSurface>, window: Vec2, scale: f32, offset: Vec2) -> Vec<Rect> {
    let mut out = Vec::new();
    for (node, at, vis, z, fill, text, image) in hud {
        let draws = text || image || fill.is_some_and(|f| f.0.alpha() > 0.01);
        if !vis.get() || !draws || z.is_some_and(|z| z.0 < 0) {
            continue;
        }
        let size = node.size() / scale.max(0.01);
        if size.x <= 0.0 || size.y <= 0.0 || (size.x > window.x * 0.9 && size.y > window.y * 0.9) {
            continue;
        }
        let center = at.translation / scale.max(0.01);
        let rel = Vec2::new(center.x - window.x / 2.0, window.y / 2.0 - center.y) - offset;
        // A little air, so a label never sits flush against a panel.
        out.push(Rect::from_center_size(
            rel,
            size + Vec2::splat(2.0 * HUD_GAP),
        ));
    }
    out
}

/// Where a zone's name plate is, in pixels from the map area's center,
/// given the zone center there: under the zone (`map.rs`, 23 px down on a
/// root that grows with the zoom; the text keeps its size).
pub fn zone_plate(center: Vec2, name: &str, grow: f32) -> Rect {
    let w = name.chars().count() as f32 * 7.2 + 8.0;
    let top = center.y - 23.0 * grow;
    Rect::new(center.x - w / 2.0, top - 17.0, center.x + w / 2.0, top)
}

/// A zone's edge label: its name, and a threat in it (a leviathan holding
/// it, a stalker on the hunt) as a word, so it reads without color.
fn zone_edge_label(replay: &Replay, id: u32) -> String {
    let name = replay
        .map
        .zones
        .iter()
        .find(|z| z.id == id)
        .map_or_else(|| format!("Zone {id}"), |z| z.name.clone());
    // Threats have edge markers of their own (`EdgeTarget::Threat`), so the
    // zone's label no longer names them.
    let text = name;
    // The art theme's world markers are capitals.
    if palette::art() {
        text.to_uppercase()
    } else {
        text
    }
}

/// The HUD panel and the timeline: see-through over the full map, as the
/// viewer always drew them, and opaque while the camera is zoomed, since
/// the world then runs on under them.
#[derive(Component)]
pub struct Chrome;

pub fn chrome_opacity(rig: Res<CameraRig>, mut chrome: Query<&mut BackgroundColor, With<Chrome>>) {
    let zoomed = rig.mode != CameraMode::Full || (rig.zoom() - 1.0).abs() > 1e-3;
    let color = if zoomed {
        palette::PANEL.with_alpha(1.0)
    } else {
        palette::PANEL
    };
    for mut bg in &mut chrome {
        if bg.0 != color {
            bg.0 = color;
        }
    }
}

/// Text under a growing root keeps its pixel size.
#[allow(clippy::type_complexity)]
pub fn keep_text_size(
    grow: Res<Grow>,
    growing: Query<(), With<Grows>>,
    mut texts: Query<(&mut Transform, &ChildOf), With<Text2d>>,
) {
    let k = 1.0 / grow.0;
    for (mut t, parent) in &mut texts {
        if growing.get(parent.parent()).is_ok() && t.scale.x != k {
            t.scale = Vec3::new(k, k, 1.0);
        }
    }
}

#[derive(Component)]
pub struct IsoCamera;

/// The camera input systems (PreUpdate), which write the `CameraRig`.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct CameraInput;

/// Orthographic views can cover ground behind the eye or beyond the
/// default far plane. Keep the same projection while including that ground.
fn iso_depth_range(rig: &CameraRig) -> (f32, f32) {
    let reach = rig.area_half.length() * rig.scale / rig.squash() + 300.0;
    ((640.0 - reach).min(0.0), (640.0 + reach).max(1000.0))
}

/// An optional cubic path lets a capture follow a bend at continuous speed.
/// Sample the replay clock so a still and the same frame of a clip match.
/// The seat continues to own visibility and character positions.
#[derive(Resource, Debug, serde::Deserialize)]
pub struct Dolly {
    ticks: [f32; 2],
    eye: [[f32; 3]; 2],
    aim: [[f32; 3]; 2],
    fov: f32,
    #[serde(default)]
    eye_handles: Option<[[f32; 3]; 2]>,
    #[serde(default)]
    aim_handles: Option<[[f32; 3]; 2]>,
}

impl Dolly {
    fn pose(&self, tick: f32) -> (Transform, PerspectiveProjection) {
        let t = ((tick - self.ticks[0]) / (self.ticks[1] - self.ticks[0]).max(0.001)).clamp(0., 1.);
        let point = |pair: [[f32; 3]; 2], handles: Option<[[f32; 3]; 2]>| {
            let [a, b] = pair.map(Vec3::from);
            let Some([u, v]) = handles else {
                return a.lerp(b, t);
            };
            let (u, v) = (Vec3::from(u), Vec3::from(v));
            let middle = u.lerp(v, t);
            a.lerp(u, t)
                .lerp(middle, t)
                .lerp(middle.lerp(v.lerp(b, t), t), t)
        };
        (
            Transform::from_translation(point(self.eye, self.eye_handles))
                .looking_at(point(self.aim, self.aim_handles), Vec3::Y),
            PerspectiveProjection {
                fov: self.fov.clamp(5., 120.).to_radians(),
                near: crate::ego::NEAR,
                far: crate::ego::FAR,
                ..default()
            },
        )
    }
}

/// Place the mesh camera so its ground plane is the exact same projection
/// as the analysis camera. That lets fog, ranges, map clicks and labels
/// share the simulation's coordinates.
pub fn fit_iso_camera(
    dolly: Option<Res<Dolly>>,
    playback: Option<Res<crate::playback::Playback>>,
    rig: Res<CameraRig>,
    mut cameras: Query<(&mut Projection, &mut Transform), With<IsoCamera>>,
) {
    if rig.mode.is_ego() {
        return;
    }
    let Ok((mut projection, mut transform)) = cameras.single_mut() else {
        return;
    };
    if let Some(shot) = dolly {
        let (pose, mut lens) = shot.pose(playback.map_or(0., |p| p.tick));
        if let Projection::Perspective(previous) = projection.as_ref() {
            lens.aspect_ratio = previous.aspect_ratio;
        }
        *projection = Projection::Perspective(lens);
        *transform = pose;
        return;
    }
    let (near, far) = iso_depth_range(&rig);
    match projection.as_mut() {
        Projection::Orthographic(ortho) => {
            ortho.scale = rig.scale;
            ortho.near = near;
            ortho.far = far;
        }
        // Back from first person: the orthographic projection the camera
        // was spawned with.
        other => {
            *other = Projection::Orthographic(OrthographicProjection {
                scale: rig.scale,
                near,
                far,
                ..OrthographicProjection::default_3d()
            })
        }
    }
    let (sin, _) = ISO_ANGLE.sin_cos();
    let squash = rig.squash();
    let h = (1.0 - squash * squash).sqrt();
    let back = Vec3::new(-sin * h, squash, sin * h) * 640.0;
    let target = Vec3::new(rig.center.x, 0.0, rig.center.y);
    *transform = Transform::from_translation(target + back).looking_at(target, Vec3::Y);
}

/// World-space text remains upright and at its original pixel size over
/// the tilted mesh world. The ground marks themselves remain projected.
#[allow(clippy::type_complexity)]
pub fn upright_text(
    rig: Res<CameraRig>,
    mut texts: Query<
        (
            &mut Transform,
            Option<&ZoneNameOffset>,
            Option<&crate::map::ZoneNudge>,
        ),
        With<Text2d>,
    >,
) {
    if !crate::palette::isometric() || rig.mode.is_ego() {
        return;
    }
    for (mut t, zone_offset, nudge) in &mut texts {
        t.rotation = Quat::from_rotation_z(ISO_ANGLE);
        t.scale.y = -t.scale.x / rig.squash();
        if let Some(offset) = zone_offset {
            let lift = nudge.map_or(0.0, |n| n.0);
            let position = rig.unproject_delta(Vec2::new(0.0, offset.0 + lift));
            t.translation.x = position.x;
            t.translation.y = position.y;
        }
    }
}

pub fn map_area_half(w: f32, h: f32, bottom: f32) -> Vec2 {
    Vec2::new(
        ((w - PANEL_WIDTH) / 2.0).max(40.0),
        ((h - bottom - LEGEND_HEIGHT) / 2.0).max(40.0),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    fn expedition_starts_near_the_west_trail_and_keeps_distant_sites_out_of_frame() {
        let mut rig = CameraRig::new(CameraMode::Full, FOLLOW_ZOOM, false);
        rig.seat_auto_zoom = true;
        rig.local_follow = true;
        rig.area_half = Vec2::new(640., 360.);
        rig.full_scale = 1.8;
        rig.start_shift(true);
        assert_eq!(rig.mode, CameraMode::Follow);
        let scale = rig.follow_base_scale() / rig.follow_zoom;
        let west = Vec2::new(-355., 0.);
        assert_eq!(CameraRig::station_context(west), 0.);
        assert_eq!(CameraRig::station_context(Vec2::ZERO), 1.);
        let scale = scale * (1. + 0.47 * CameraRig::station_context(Vec2::ZERO));
        let aim = rig.basin_center(Vec2::ZERO, west, 0., scale);
        assert!(aim.x < 0.);
        assert!((rig.project_delta(aim) / scale).length() < 120.);
        assert!((rig.project_delta(west - aim) / scale).x.abs() > rig.area_half.x);
        rig.start_shift(false);
        assert_eq!(rig.mode, CameraMode::Full);
    }

    #[test]
    fn overview_depth_includes_ground_on_both_sides_of_the_eye() {
        let mut rig = CameraRig::new(CameraMode::Full, FOLLOW_ZOOM, true);
        rig.area_half = Vec2::new(960.0, 540.0);
        rig.scale = 2.0;
        let (near, far) = iso_depth_range(&rig);
        // Ground at either projected vertical edge, with room for relief.
        let ground_depth = rig.area_half.y * rig.scale / rig.squash();
        assert!(near < 640.0 - ground_depth - 200.0);
        assert!(far > 640.0 + ground_depth + 200.0);
        assert!(near < 0.0);
        assert!(far > 1000.0);
    }

    #[test]
    fn large_seat_follow_keeps_local_scale_and_manual_zoom() {
        let mut rig = CameraRig::new(CameraMode::Follow, FOLLOW_ZOOM, true);
        rig.local_follow = true;
        rig.area_half = Vec2::new(640.0, 360.0);
        rig.full_scale = 1.0;
        let base = rig.follow_base_scale();
        rig.full_scale = 100.0;
        assert_eq!(rig.follow_base_scale(), base);
        rig.scale = base / FOLLOW_ZOOM;
        zoom_about(&mut rig, &Window::default(), None, 1.5);
        assert!((rig.follow_zoom - FOLLOW_ZOOM * 1.5).abs() < 1e-5);
        rig.local_follow = false;
        assert_eq!(rig.follow_base_scale(), rig.full_scale);
    }

    #[test]
    fn tiny_seat_follow_preserves_work_area_and_manual_zoom_at_both_window_sizes() {
        for size in [Vec2::new(1920.0, 1080.0), Vec2::new(900.0, 507.0)] {
            let mut rig = CameraRig::new(CameraMode::Follow, SEAT_ZOOM, true);
            rig.local_follow = true;
            rig.area_half = size / 2.0;
            rig.full_scale = 0.02;
            let base = rig.follow_base_scale();
            assert!((base * size.y - 240.0).abs() < 1e-4);
            rig.scale = base / SEAT_ZOOM;
            zoom_about(&mut rig, &Window::default(), None, 1.5);
            assert!((rig.follow_zoom - SEAT_ZOOM * 1.5).abs() < 1e-5);
            assert!(base / rig.follow_zoom < rig.scale);
            // Full-map analysis and classic presentation retain their fit.
            rig.local_follow = false;
            assert_eq!(rig.follow_base_scale(), rig.full_scale);
        }
    }

    #[test]
    fn scene_projection_survives_free_pan_until_a_mode_switch() {
        let mut rig = CameraRig::new(CameraMode::Scene, SCENE_ZOOM, true);
        assert_eq!(rig.squash(), SCENE_SQUASH);
        let window = Window::default();
        zoom_about(&mut rig, &window, Some(Vec2::new(40.0, 100.0)), 1.15);
        assert_eq!(rig.mode, CameraMode::Scene);
        rig.set_mode(CameraMode::Free);
        assert_eq!(rig.squash(), SCENE_SQUASH);
        rig.center = Vec2::new(10.0, 20.0);
        rig.scale = 0.5;
        rig.full_scale = 1.0;
        let cursor = Vec2::new(40.0, 100.0);
        let before = to_world(&window, &rig, cursor);
        zoom_about(&mut rig, &window, Some(cursor), 1.15);
        assert!((to_world(&window, &rig, cursor) - before).length() < 1e-4);
        assert_eq!(rig.squash(), SCENE_SQUASH);
        rig.set_mode(CameraMode::Full);
        assert_eq!(rig.squash(), ISO_SQUASH);
        rig.set_mode(CameraMode::Follow);
        assert_eq!(rig.squash(), ISO_SQUASH);
    }

    #[test]
    fn an_edge_marker_shows_only_for_targets_out_of_view() {
        let half = Vec2::new(300.0, 200.0);
        assert!(edge_spot(Vec2::new(100.0, 50.0), half).is_none());
        let (at, dir) = edge_spot(Vec2::new(900.0, 0.0), half).unwrap();
        assert!(at.x < half.x && at.x >= half.x - EDGE_BAND.x && at.y.abs() < 1e-3);
        assert!((dir - Vec2::X).length() < 1e-6);
        let (at, _) = edge_spot(Vec2::new(-600.0, -800.0), half).unwrap();
        assert!(at.y.abs() <= half.y && at.x.abs() <= half.x);
    }

    #[test]
    fn edge_markers_on_one_spot_stack_along_the_edge() {
        let half = Vec2::new(300.0, 200.0);
        let at = Vec2::new(0.0, -190.0);
        let down = Vec2::new(0.0, -1.0);
        let out = stack_edge_markers(&[(at, down, 80.0), (at, down, 20.0)], half, &[]);
        assert_eq!(out[0], at);
        assert!(out[1].y == at.y && (out[1].x - at.x).abs() >= 18.0);
    }

    #[test]
    fn a_threat_marker_keeps_its_spot_and_zones_move_aside() {
        let half = Vec2::new(300.0, 200.0);
        let at = Vec2::new(0.0, -190.0);
        let down = Vec2::new(0.0, -1.0);
        let mut shown = [
            (EdgeTarget::Zone(1), 60.0),
            (EdgeTarget::Threat(0), 90.0),
            (EdgeTarget::Zone(2), 60.0),
        ];
        // `edge_markers` sorts by target before stacking.
        shown.sort_by_key(|s| s.0);
        assert_eq!(shown[0].0, EdgeTarget::Threat(0));
        let spots: Vec<_> = shown.iter().map(|(_, w)| (at, down, *w)).collect();
        let out = stack_edge_markers(&spots, half, &[]);
        assert_eq!(out[0], at, "the threat points true");
        assert!(out[1] != at && out[2] != at && out[1] != out[2]);
    }

    #[test]
    fn an_edge_marker_moves_off_a_figure_on_screen() {
        let half = Vec2::new(300.0, 200.0);
        let at = Vec2::new(0.0, 190.0);
        let up = Vec2::new(0.0, 1.0);
        // A scientist standing right where the marker would go.
        let figure = Rect::new(-20.0, 150.0, 20.0, 200.0);
        let out = stack_edge_markers(&[(at, up, 60.0)], half, &[figure]);
        let r = marker_rect(out[0], up, 60.0);
        assert!(r.intersect(figure).is_empty(), "{:?}", out[0]);
        assert_eq!(out[0].y, at.y);
    }

    #[test]
    fn an_edge_marker_moves_along_the_edge_off_a_hud_panel_and_stays_in_the_band() {
        let half = Vec2::new(300.0, 200.0);
        let at = Vec2::new(-200.0, 184.0);
        let up = Vec2::new(0.0, 1.0);
        // A wide panel across the top left, and a chip next to it.
        let panel = Rect::new(-300.0, 120.0, -60.0, 200.0);
        let chip = Rect::new(-60.0, 160.0, 10.0, 200.0);
        let out = stack_edge_markers(&[(at, up, 90.0)], half, &[panel, chip]);
        let r = marker_rect(out[0], up, 90.0);
        assert!(
            r.intersect(panel).is_empty() && r.intersect(chip).is_empty(),
            "{:?}",
            out[0]
        );
        assert_eq!(out[0].y, at.y);
        assert!(out[0].x.abs() <= half.x - 34.0);
    }

    #[test]
    fn a_full_instrument_row_pushes_a_trail_label_just_inboard() {
        let half = Vec2::new(640., 360.);
        let at = Vec2::new(40., 320.);
        let instruments = Rect::new(-640., 245., 640., 360.);
        let pos = stack_edge_markers(&[(at, Vec2::Y, 100.)], half, &[instruments])[0];
        assert!(
            marker_rect(pos, Vec2::Y, 100.)
                .intersect(instruments)
                .is_empty()
        );
        assert_eq!(pos.x, at.x);
    }

    #[test]
    fn a_zone_plate_sits_under_its_zone_and_grows_down_with_the_zoom() {
        let p1 = zone_plate(Vec2::ZERO, "Ember Flats", 1.0);
        let p2 = zone_plate(Vec2::ZERO, "Ember Flats", 2.0);
        assert!(p1.max.y < 0.0 && p2.max.y < p1.max.y);
        assert!(p1.width() > 11.0 * 7.0);
    }

    #[test]
    fn easing_lands_exactly_and_snaps_for_screenshots() {
        let mut rig = CameraRig::new(CameraMode::Follow, 2.0, false);
        ease(&mut rig, (Vec2::new(10.0, 0.0), 0.5), None, 0.016);
        // The first frame snaps.
        assert_eq!((rig.center, rig.scale), (Vec2::new(10.0, 0.0), 0.5));
        // A settled follow drifts in slowly, so give it a long time.
        for _ in 0..4000 {
            ease(&mut rig, (Vec2::new(50.0, 20.0), 0.25), None, 0.016);
        }
        assert_eq!((rig.center, rig.scale), (Vec2::new(50.0, 20.0), 0.25));
        let mut shot = CameraRig::new(CameraMode::Follow, 2.0, true);
        shot.started = true;
        ease(&mut shot, (Vec2::new(3.0, 4.0), 0.3), None, 0.016);
        assert_eq!((shot.center, shot.scale), (Vec2::new(3.0, 4.0), 0.3));
    }

    #[test]
    fn a_loading_stall_keeps_the_followed_scientist_in_view() {
        for mode in [CameraMode::Follow, CameraMode::Scene] {
            let mut rig = CameraRig::new(mode, 2.7, false);
            rig.area_half = Vec2::new(640.0, 360.0);
            let station = Vec2::new(20.0, 10.0);
            let goal = (station, 0.3);
            ease(&mut rig, goal, None, 0.016);
            // A drawn figure sits above its ground position. A stalled load
            // must not turn that small framing correction into a long pan.
            let actor = Vec2::new(-90.0, 100.0);
            rig.last_actor = Some(actor);
            ease(&mut rig, goal, Some(actor), 4.5);
            let step = rig.project_delta(rig.center - station) / rig.scale;
            assert!(step.length() < 20.0, "{mode:?}: {step:?}");
            // Feed the projection back as live frames do. Recovery must
            // settle near the station rather than preserving the excursion.
            for _ in 0..300 {
                let drawn = actor + rig.project_delta(station - rig.center) / rig.scale;
                ease(&mut rig, goal, Some(drawn), 1.0 / 60.0);
            }
            let offset = rig.project_delta(station - rig.center) / rig.scale;
            assert!(offset.length() < 20.0, "{mode:?}: {offset:?}");
        }
    }

    #[test]
    fn follow_context_keeps_the_scientist_inside_the_map_area() {
        let mut rig = CameraRig::new(CameraMode::Follow, 2.0, true);
        rig.full_center = Vec2::ZERO;
        rig.full_scale = 0.5;
        rig.area_offset = Vec2::new(-165.0, 21.0);
        rig.area_half = Vec2::new(795.0, 473.0);
        let scientist = Vec2::new(-600.0, -300.0);
        let scale = 0.25;
        let center = rig.follow_center(scientist, scale);
        let area_center = center + unproject_delta(rig.area_offset * scale);
        let displacement = project_delta(scientist - area_center) / scale;
        assert!(displacement.length() <= FOLLOW_CONTEXT_MAX_PX + 1e-3);
        assert!(displacement.x.abs() < rig.area_half.x);
        assert!(displacement.y.abs() < rig.area_half.y);

        rig.area_half = Vec2::splat(80.0);
        let center = rig.follow_center(scientist, scale);
        let area_center = center + unproject_delta(rig.area_offset * scale);
        let displacement = project_delta(scientist - area_center) / scale;
        assert!(displacement.length() <= 28.0 + 1e-3);
    }

    #[test]
    fn ego_centers_the_rig_on_its_scientist_and_ignores_pan_and_zoom() {
        let bytes = std::fs::read(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/tests/art_fixtures/art_fauna.thawrec"
        ))
        .unwrap();
        let r = crate::adapter::replay_from_recording(&bytes).unwrap();
        let mut rig = CameraRig::new(CameraMode::Ego, FOLLOW_ZOOM, false);
        rig.full_scale = 0.5;
        rig.area_offset = Vec2::new(-140.0, 20.0);
        for focus in [Focus::Scientist(1), Focus::Team] {
            let k = crate::ego::ego_scientist(&r, focus);
            let goal = target(&rig, &r, 2000.0, focus);
            ease(&mut rig, goal, None, 0.016);
            // Not a frame of easing: the rig lands on the target at once.
            assert_eq!((rig.center, rig.scale), goal);
            let p = r.agent_position(k, 2000.0).unwrap();
            assert!((rig.area_center() - p).length() < 1e-3);
        }
        // Z, the wheel and drags never take the camera out of first person.
        rig.set_mode(CameraMode::Ego);
        assert!(!rig.scene_projection());
        assert_eq!(rig.mode, CameraMode::Ego);
    }

    #[test]
    fn the_first_person_toggle_returns_to_the_camera_it_left() {
        // A seat on the follow camera goes to first person and back.
        let mut rig = CameraRig::new(CameraMode::Follow, 2.0, false);
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Ego);
        assert!(!rig.scene_projection());
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Follow);
        // The scene camera keeps its lower projection when it comes back.
        let mut rig = CameraRig::new(CameraMode::Scene, SCENE_ZOOM, false);
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Ego);
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Scene);
        assert!(rig.scene_projection());
        // Started in first person, the toggle goes to the follow camera.
        let mut rig = CameraRig::new(CameraMode::Ego, FOLLOW_ZOOM, false);
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Follow);
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Ego);
    }

    #[test]
    fn helmet_detours_preserve_a_dragged_scene_and_the_full_map_return() {
        let mut rig = CameraRig::new(CameraMode::Scene, SCENE_ZOOM, false);
        rig.set_mode(CameraMode::Free);
        rig.center = Vec2::new(41., -38.);
        rig.scale = 1.7;
        let before = rig.area_center();
        for _ in 0..3 {
            rig.toggle_ego();
            assert!(!rig.scene_projection());
            rig.toggle_ego();
            assert_eq!(rig.mode, CameraMode::Free);
            assert!(rig.scene_projection());
            assert_eq!(rig.area_center(), before);
        }
        rig.set_mode(CameraMode::Scene);
        rig.set_mode(CameraMode::Full);
        rig.toggle_ego();
        rig.toggle_ego();
        assert_eq!(rig.mode, CameraMode::Full);
        assert_eq!(rig.return_mode, CameraMode::Scene);
    }

    /// Switching rebuilds the projection: perspective in first person,
    /// the orthographic one the camera was spawned with again after it.
    #[test]
    fn the_toggle_rebuilds_the_projection() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(CameraRig::new(CameraMode::Follow, 2.0, true))
            .add_systems(Update, fit_iso_camera);
        let camera = app
            .world_mut()
            .spawn((
                IsoCamera,
                Projection::Perspective(PerspectiveProjection::default()),
                Transform::default(),
            ))
            .id();
        app.world_mut().resource_mut::<CameraRig>().scale = 0.75;
        app.update();
        let Projection::Orthographic(o) = app.world().get::<Projection>(camera).unwrap() else {
            panic!("the isometric camera must be orthographic");
        };
        assert_eq!(o.scale, 0.75);
        let (near, far) = iso_depth_range(app.world().resource::<CameraRig>());
        assert_eq!(o.near, near);
        assert_eq!(o.far, far);
        // In first person the isometric fit leaves the projection alone.
        app.world_mut().resource_mut::<CameraRig>().toggle_ego();
        *app.world_mut().get_mut::<Projection>(camera).unwrap() =
            Projection::Perspective(PerspectiveProjection::default());
        app.update();
        assert!(matches!(
            app.world().get::<Projection>(camera).unwrap(),
            Projection::Perspective(_)
        ));
    }

    #[test]
    fn the_art_grows_with_the_zoom_up_to_a_bound_and_never_in_classic() {
        assert_eq!(grow_for(1.0, true), 1.0);
        assert_eq!(grow_for(2.0, true), 2.0);
        assert_eq!(grow_for(5.0, true), GROW_MAX);
        assert_eq!(grow_for(0.8, true), 1.0);
        assert_eq!(grow_for(2.0, false), 1.0);
    }

    #[test]
    fn the_action_box_holds_the_scientists_and_where_they_are_going() {
        let bytes = std::fs::read(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/tests/art_fixtures/art_fauna.thawrec"
        ))
        .unwrap();
        let r = crate::adapter::replay_from_recording(&bytes).unwrap();
        let b = action_box(&r, 2000.0).unwrap();
        for k in 0..r.episode.agent_count {
            let p = r.agent_position(k, 2000.0).unwrap();
            assert!(b.contains(p), "scientist {k} at {p} outside {b:?}");
        }
    }
}
