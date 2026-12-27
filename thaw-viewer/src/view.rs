//! Camera fitting and screen-space sizing.
//!
//! The bounds are computed when the views are built (entering
//! `ViewState::Ready`), so a live stream fits the map from its header.
//!
//! World units are sim units, so positions from the replay are used as is.
//! The full-map fit is recomputed every frame so the map fills the area
//! left of the HUD panel and above the timeline; the camera rig
//! (`camera.rs`) then frames the full map, follows a scientist or the
//! action, or holds a free view. Markers and labels are authored in
//! logical pixels under a `ScreenScaled` root whose scale cancels the zoom,
//! so they keep a constant on-screen size at any window size; roots tagged
//! `Grows` also take the art's growth with the zoom.

use bevy::camera::visibility::RenderLayers;
use bevy::camera::{CameraOutputMode, ShadowLodOrigin};
use bevy::prelude::*;
use bevy::render::render_resource::BlendState;
use bevy::render::view::Tonemapping;
use bevy::window::PrimaryWindow;

use crate::camera::{self, CameraRig, Grow, Grows};
use crate::focus::{Focus, Layers};
use crate::live::ViewState;
use crate::playback::Playback;
use crate::replay::ReplayRes;

pub const PANEL_WIDTH: f32 = 280.0;
pub const TIMELINE_HEIGHT: f32 = 88.0;
const MAP_MARGIN: f32 = 72.0;
const ISO_MAP_MARGIN: f32 = 36.0;
/// Strip along the top of the map area kept for the legend.
pub const LEGEND_HEIGHT: f32 = 46.0;
/// Strip above the timeline kept for the marker legend and detail lines
/// while the marker layer is on.
pub const MARKER_INFO_HEIGHT: f32 = 36.0;

#[derive(Resource, Clone, Copy)]
pub struct MapBounds {
    pub min: Vec2,
    pub max: Vec2,
}

/// World units per logical pixel.
#[derive(Resource, Clone, Copy)]
pub struct ViewScale(pub f32);

#[derive(Component)]
pub struct ScreenScaled;

/// A line in world space drawn as a stretched unit quad, `width` in pixels.
#[derive(Component)]
pub struct Segment {
    pub a: Vec2,
    pub b: Vec2,
    pub width: f32,
    pub z: f32,
}

pub struct ViewPlugin;

impl Plugin for ViewPlugin {
    fn build(&self, app: &mut App) {
        // `THAW_AMBIGUITY=1` logs every pair of PreUpdate, Update and
        // PostUpdate
        // systems that touch the same data with no order between them
        // (live play runs them in either order, frame to frame).
        #[cfg(not(target_arch = "wasm32"))]
        if std::env::var_os("THAW_AMBIGUITY").is_some() {
            use bevy::ecs::schedule::{LogLevel, ScheduleBuildSettings, ScheduleLabel};
            for label in [PreUpdate.intern(), Update.intern(), PostUpdate.intern()] {
                app.edit_schedule(label, |s| {
                    s.set_build_settings(ScheduleBuildSettings {
                        ambiguity_detection: LogLevel::Warn,
                        ..default()
                    });
                });
            }
        }
        crate::playback::configure_state_write(app);
        app.add_plugins(crate::look::LookPlugin)
            .insert_resource(ViewScale(1.0))
            .init_resource::<Grow>()
            .init_resource::<CameraRig>()
            .init_resource::<crate::ego::EgoLook>()
            .init_resource::<crate::ego::ViewModelContact>()
            .add_systems(
                OnEnter(ViewState::Ready),
                (compute_bounds, camera::spawn_edge_markers),
            )
            .add_systems(Startup, (spawn_camera, crate::ego::register_memo))
            // After the transforms are final (the eye and every mesh) and
            // before visibility is worked out from them.
            .add_systems(
                PostUpdate,
                (crate::ego::clear_eye, crate::ego::clear_eye_of_actors)
                    .after(TransformSystems::Propagate)
                    .before(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate),
            )
            // Camera input is state every presentation system reads, so it
            // runs in PreUpdate, before any of them.
            // After the systems that consume keys (the composer, the modal
            // screens, a capture's input guard), so a key they took never
            // moves the camera.
            .add_systems(
                PreUpdate,
                (
                    camera::camera_input,
                    camera::chrome_opacity,
                    crate::ego::mouse_look,
                )
                    .chain()
                    .in_set(camera::CameraInput)
                    .after(bevy::input::InputSystems)
                    .after(crate::ui::screens::screen_keys)
                    .after(crate::seat::controls::read_keys)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                PostUpdate,
                (
                    fit_camera.run_if(resource_exists::<MapBounds>),
                    apply_screen_scale,
                    camera::keep_text_size,
                    camera::upright_text,
                    camera::edge_markers
                        .run_if(in_state(ViewState::Ready))
                        .run_if(resource_exists::<Playback>),
                    crate::ego::overlay_layers,
                    // The eye stands on the ground as drawn, which on the
                    // web reads the baked landform patches: not before the
                    // art is in (found by the web check).
                    crate::ego::fit_ego_camera.run_if(in_state(ViewState::Ready)),
                    crate::ego::spawn_view_model
                        .run_if(in_state(ViewState::Ready))
                        .run_if(crate::palette::isometric),
                    crate::ego::prepare_view_model.run_if(in_state(ViewState::Ready)),
                    crate::ego::tag_glove_joints.run_if(in_state(ViewState::Ready)),
                    crate::ego::pose_view_model.run_if(in_state(ViewState::Ready)),
                    camera::fit_iso_camera,
                )
                    .chain()
                    .before(TransformSystems::Propagate)
                    // So the view-model's visibility set here reaches the
                    // frame it is set in.
                    .before(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate)
                    .before(bevy::camera::CameraUpdateSystems)
                    .before(crate::ui::cull::cull_world_text),
            );
    }
}

fn compute_bounds(mut commands: Commands, replay: Res<ReplayRes>) {
    let mut min = Vec2::splat(f32::MAX);
    let mut max = Vec2::splat(f32::MIN);
    for zone in &replay.map.zones {
        let p = Vec2::new(zone.x, zone.y);
        min = min.min(p);
        max = max.max(p);
    }
    if min.x > max.x {
        min = Vec2::splat(-100.0);
        max = Vec2::splat(100.0);
    }
    commands.insert_resource(MapBounds { min, max });
}

fn spawn_camera(mut commands: Commands, rig: Res<CameraRig>) {
    let mut transform = Transform::default();
    if crate::palette::isometric() {
        transform.rotation = Quat::from_rotation_z(camera::ISO_ANGLE);
        transform.scale.y = -1.0 / camera::iso_squash();
    }
    if crate::palette::isometric() {
        commands.spawn((
            Camera2d,
            // The overlay draws into its own texture, cleared transparent,
            // and is blended over the art camera's finished output. Sharing
            // the art camera's HDR main texture instead intermittently drew
            // the overlay over a stale world frame (a double exposure).
            Camera {
                order: 1,
                is_active: true,
                clear_color: ClearColorConfig::Custom(Color::NONE),
                output_mode: CameraOutputMode::Write {
                    blend_state: Some(BlendState::PREMULTIPLIED_ALPHA_BLENDING),
                    clear_color: ClearColorConfig::None,
                },
                ..default()
            },
            IsDefaultUiCamera,
            RenderLayers::layer(0),
            Msaa::Sample4,
            Tonemapping::Linear,
            transform,
        ));
        // The render stack (HDR, tonemapping, bloom, grade, haze, sky
        // light, anti-aliasing) comes from the look (look.rs).
        commands.spawn((
            Camera3d::default(),
            Camera {
                order: 0,
                ..default()
            },
            // First person draws in perspective (`ego.rs` fits its field of
            // view to the window every frame); the other cameras look
            // straight down an orthographic projection.
            if rig.mode.is_ego() {
                Projection::Perspective(PerspectiveProjection {
                    near: crate::ego::NEAR,
                    far: crate::ego::FAR,
                    ..default()
                })
            } else {
                Projection::Orthographic(OrthographicProjection::default_3d())
            },
            RenderLayers::layer(0),
            ShadowLodOrigin,
            camera::IsoCamera,
        ));
    } else {
        commands.spawn((Camera2d, Msaa::Sample4, transform));
    }
}

#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
fn opening_clearance(shelf: Vec2, window: Vec2) -> Vec2 {
    // Center-relative pixels, y up. Allow room for the name under the ring.
    let left = (window.x * 0.35).min(445.) - window.x * 0.5;
    let bottom = (window.y * 0.4).min(280.) - window.y * 0.5;
    (Vec2::new(left, bottom) - shelf).clamp(Vec2::ZERO, window * Vec2::new(0.10, 0.065))
}

#[cfg(all(test, feature = "expedition", not(target_arch = "wasm32")))]
#[test]
fn opening_ring_clears_the_log_and_lesson_in_a_short_window() {
    let window = Vec2::new(1152., 648.);
    let shelf = Vec2::new(285., 428.);
    let shift = opening_clearance(Vec2::new(shelf.x - 576., 324. - shelf.y), window);
    assert!(shelf.x + shift.x - 35. > 319.);
    assert!(shelf.y - shift.y + 60. < 471.);
    assert_eq!(opening_clearance(Vec2::ZERO, window), Vec2::ZERO);
}

/// How far the overview moved to clear the panels, and the session, window
/// and fit that was worked out for.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
type Clearance = (Option<(u64, Vec2, Vec3)>, Vec2);

/// How far to shift the overview, in pixels (y up), so no site or its name
/// lies under a panel. `sites` are offsets from the window's center (y up).
/// The panels are taken at a full size that holds for the whole shift, so the
/// map stays still when a message makes one taller.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
fn clear_of_panels(sites: &[Vec2], window: Vec2) -> Vec2 {
    let panels = crate::seat::hud::overview_panels(window);
    let screen = Rect::from_corners(Vec2::ZERO, window).inflate(-8.);
    let area = |r: Rect| r.width().max(0.) * r.height().max(0.);
    let covered = |shift: Vec2| -> f32 {
        sites
            .iter()
            .map(|site| {
                let at = window / 2. + (*site + shift) * Vec2::new(1., -1.);
                // The ring, and the name to its lower right.
                let mark = Rect::from_corners(at - 35., at + Vec2::new(115., 50.));
                let hidden: f32 = panels.iter().map(|p| area(p.intersect(mark))).sum();
                hidden + area(mark) - area(screen.intersect(mark))
            })
            .sum()
    };
    let mut best = (covered(Vec2::ZERO), 0., Vec2::ZERO);
    if best.0 == 0. {
        return Vec2::ZERO;
    }
    const STEP: f32 = 6.;
    let reach = (window * Vec2::new(0.15, 0.12) / STEP).as_ivec2();
    for x in -reach.x..=reach.x {
        for y in -reach.y..=reach.y {
            let shift = Vec2::new(x as f32, y as f32) * STEP;
            // Sideways first: people and hints stand above the top site.
            let far = (shift * Vec2::new(1., 2.)).length();
            let hidden = covered(shift);
            if hidden < best.0 || hidden == best.0 && far < best.1 {
                best = (hidden, far, shift);
            }
        }
    }
    best.2
}

#[cfg(all(test, feature = "expedition", not(target_arch = "wasm32")))]
#[test]
fn the_overview_keeps_every_site_clear_of_the_panels() {
    let mut moved = 0;
    for (mission, zones) in crate::expedition::mission_sites() {
        for window in [
            Vec2::new(1280., 720.),
            Vec2::new(1366., 768.),
            Vec2::new(1600., 900.),
            Vec2::new(1920., 1080.),
        ] {
            let bounds = |points: &[Vec2]| {
                let min = points.iter().copied().reduce(Vec2::min).unwrap();
                (min, points.iter().copied().reduce(Vec2::max).unwrap())
            };
            let flat = |p: Vec2| camera::iso_delta(p, camera::iso_squash());
            let (min, max) = bounds(&zones);
            let corners = [min, max, Vec2::new(min.x, max.y), Vec2::new(max.x, min.y)];
            let (low, high) = bounds(&corners.map(flat));
            let guide = (window.y * 0.075).min(80.);
            let margin = 2. * ISO_MAP_MARGIN;
            let room = Vec2::new(
                window.x - PANEL_WIDTH - margin,
                window.y - TIMELINE_HEIGHT - LEGEND_HEIGHT - margin - guide,
            );
            let scale = ((high - low) / room).max_element();
            let middle = flat((min + max) / 2.) + Vec2::Y * guide / 2. * scale;
            let sites: Vec<_> = zones.iter().map(|z| (flat(*z) - middle) / scale).collect();
            let covered = |shift: Vec2| {
                let panels = crate::seat::hud::overview_panels(window);
                sites.iter().any(|s| {
                    let at = window / 2. + (*s + shift) * Vec2::new(1., -1.);
                    let name = Rect::from_corners(at - 30., at + Vec2::new(110., 45.));
                    panels.iter().any(|p| !p.intersect(name).is_empty())
                })
            };
            let shift = clear_of_panels(&sites, window);
            assert!(!covered(shift), "{mission} at {window}: moved {shift}");
            moved += usize::from(covered(Vec2::ZERO));
        }
    }
    assert!(moved > 0, "some mission needs the shift");
}

#[allow(clippy::too_many_arguments)]
fn fit_camera(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] briefing: (
        Option<Res<crate::expedition::Expedition>>,
        Option<Res<crate::ui::screens::Screen>>,
    ),
    window: Single<&Window, With<PrimaryWindow>>,
    camera: Single<(&mut Projection, &mut Transform), With<Camera2d>>,
    bounds: Res<MapBounds>,
    layers: Option<Res<Layers>>,
    mut view: ResMut<ViewScale>,
    mut rig: ResMut<CameraRig>,
    mut grow: ResMut<Grow>,
    replay: Res<ReplayRes>,
    pb: Option<Res<Playback>>,
    focus: Option<Res<Focus>>,
    time: Res<Time<Real>>,
    seat: Option<Res<crate::seat::link::SeatLink>>,
    agents: Query<(&crate::art::iso_world::IsoAgent, &GlobalTransform)>,
    iso: Query<(&Camera, &GlobalTransform), With<camera::IsoCamera>>,
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] mut clearance: Local<
        Clearance,
    >,
) {
    let (mut projection, mut transform) = camera.into_inner();
    let w = window.width().max(1.0);
    let h = window.height().max(1.0);
    // The marker lines sit over the bottom of the map area; keep the map
    // clear of them while they show.
    let markers = layers.as_ref().is_some_and(|l| l.markers);
    let compare = layers.as_ref().is_some_and(|l| l.compare);
    let bottom = TIMELINE_HEIGHT
        + if markers { MARKER_INFO_HEIGHT } else { 0.0 }
        + if compare {
            crate::compare::STRIP_HEIGHT + 6.0
        } else {
            0.0
        };
    let margin = if crate::palette::isometric() {
        ISO_MAP_MARGIN
    } else {
        MAP_MARGIN
    };
    // The game's guide line sits over the top of the map.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let guide = if briefing.0.is_some() {
        (h * 0.075).min(80.)
    } else {
        0.
    };
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let guide = 0.;
    let avail = Vec2::new(
        (w - PANEL_WIDTH - 2.0 * margin).max(80.0),
        (h - bottom - LEGEND_HEIGHT - 2.0 * margin - guide).max(80.0),
    );
    let size = rig
        .projected_size(bounds.min, bounds.max)
        .max(Vec2::splat(1.0));
    let scale = (size.x / avail.x).max(size.y / avail.y);
    // Centre of the free map area relative to the window centre, in pixels
    // with y up: shifted left by half the panel and up by half the timeline.
    // The seat HUD has no side panel or timeline (glass panels sit in the
    // corners over the world), so a seat centers on the whole window. Its
    // zoom stays relative to the same full-map fit.
    let offset_px = if seat.is_some() {
        Vec2::new(0.0, -guide / 2.0)
    } else {
        Vec2::new(-PANEL_WIDTH / 2.0, (bottom - LEGEND_HEIGHT) / 2.0)
    };
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let at_title =
        briefing.0.is_some() && briefing.1.as_deref() == Some(&crate::ui::screens::Screen::Title);
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let offset_px = if at_title {
        Vec2::Y * (h * 0.125)
    } else {
        offset_px
    };
    // In First supply the first click is on Rime Shelf. Keep its marker
    // beside the crew log and above the lesson even in a short window.
    // Fit from the full map so panning and zooming never chase the marker.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let offset_px = if !at_title
        && briefing
            .0
            .as_ref()
            .is_some_and(|exp| exp.settings.kind() == "first_supply")
        && let Some(shelf) = replay.map.zones.iter().find(|z| z.id == 107)
    {
        let delta = Vec2::new(shelf.x, shelf.y) - (bounds.min + bounds.max) / 2.;
        let position = rig.project_delta(delta) / scale + offset_px;
        offset_px + opening_clearance(position, Vec2::new(w, h))
    } else {
        offset_px
    };
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let map_px = if at_title || briefing.0.is_none() {
        offset_px
    } else {
        let key = (replay.timeline(), Vec2::new(w, h), offset_px.extend(scale));
        if clearance.0 != Some(key) {
            let middle = (bounds.min + bounds.max) / 2.;
            let sites: Vec<_> = replay
                .map
                .zones
                .iter()
                .map(|z| rig.project_delta(Vec2::new(z.x, z.y) - middle) / scale + offset_px)
                .collect();
            *clearance = (Some(key), clear_of_panels(&sites, key.1));
        }
        offset_px + clearance.1
    };
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let map_px = offset_px;
    let centre = (bounds.min + bounds.max) / 2.0 - rig.unproject_delta(map_px * scale);
    // The launcher reopens the last map. On a long route the map midpoint
    // can be several hills away from Nansen. Keep the station above the
    // mission title until the player starts the shift.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let (centre, scale) = if at_title
        && rig.mode == camera::CameraMode::Full
        && rig.seat_auto_zoom
        && let Some(home) = replay.map.zones.iter().find(|z| z.is_outpost)
    {
        let scale = (192. / w).max(172. / h);
        let station = Vec2::new(home.x, home.y);
        let dome = rig.unproject_delta(Vec2::Y * 9. - offset_px * scale);
        (station + dome, scale)
    } else {
        (centre, scale)
    };
    // The full-map fit, then the rig's mode (camera.rs); in the full-map
    // mode, once settled, the camera is exactly this fit.
    rig.full_center = centre;
    rig.full_scale = scale;
    rig.local_follow = seat.is_some() && crate::palette::art();
    rig.area_offset = offset_px;
    rig.area_half = if seat.is_some() {
        Vec2::new(w, h) / 2.0
    } else {
        camera::map_area_half(w, h, bottom)
    };
    let tick = pb.as_ref().map_or(0.0, |p| p.tick);
    let focus = focus.map_or(Focus::Team, |f| *f);
    let goal = camera::target(&rig, &replay, tick, focus);
    // Where the followed scientist is drawn, in pixels from the map area's
    // center (y up): through the art camera, so terrain height counts, or
    // on the ground plane without the mesh world.
    let area_center = Vec2::new(w, h) / 2.0 + Vec2::new(rig.area_offset.x, -rig.area_offset.y);
    let actor = focus.scientist().and_then(|k| {
        let drawn = iso.single().ok().and_then(|(cam, cam_at)| {
            let (_, at) = agents.iter().find(|(a, _)| a.index() == k)?;
            let p = cam.world_to_viewport(cam_at, at.translation()).ok()?;
            let rel = p - area_center;
            Some(Vec2::new(rel.x, -rel.y))
        });
        drawn.or_else(|| {
            let p = replay.agent_position(k, tick)?;
            Some(rig.project_delta(p - rig.center) / rig.scale.max(1e-6) - rig.area_offset)
        })
    });
    camera::ease(&mut rig, goal, actor, time.delta_secs());
    let (centre, scale) = (rig.center, rig.scale);
    if let Projection::Orthographic(ortho) = projection.as_mut()
        && ortho.scale != scale
    {
        ortho.scale = scale;
    }
    if crate::palette::isometric() {
        transform.scale.y = -1.0 / rig.squash();
    }
    let target = centre.extend(transform.translation.z);
    if transform.translation != target {
        transform.translation = target;
    }
    view.0 = scale;
    let g = camera::grow_for(rig.zoom(), crate::palette::art());
    if grow.0 != g {
        grow.0 = g;
    }
}

#[allow(clippy::type_complexity)]
fn apply_screen_scale(
    view: Res<ViewScale>,
    grow: Res<Grow>,
    mut scaled: Query<(&mut Transform, Has<Grows>), (With<ScreenScaled>, Without<Segment>)>,
    mut segments: Query<(&mut Transform, &Segment), Without<ScreenScaled>>,
) {
    let s = view.0;
    for (mut t, grows) in &mut scaled {
        let k = if grows { s * grow.0 } else { s };
        let target = Vec3::new(k, k, 1.0);
        if t.scale != target {
            t.scale = target;
        }
    }
    for (mut t, seg) in &mut segments {
        let d = seg.b - seg.a;
        let mid = (seg.a + seg.b) / 2.0;
        t.translation = mid.extend(seg.z);
        t.rotation = Quat::from_rotation_z(d.y.atan2(d.x));
        t.scale = Vec3::new(d.length().max(0.001), seg.width * s, 1.0);
    }
}
