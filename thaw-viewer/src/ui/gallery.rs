//! `--ui-gallery DIR`: capture every HUD state at 1920x1080 and 900x740 in
//! one run, then exit. Pair it with a seat capture and `--seat-play` for
//! the seat's states, or with a replay for the spectator's:
//!
//!   thaw-viewer --seat-capture tests/seat_fixtures/session_fog_r60.jsonl \
//!       --at-seq 3244 --seat-play --ui-gallery OUT
//!
//! Each state is set the way a player would reach it (the scripted seat
//! keys, the screen resource, the toast queue), rendered offscreen at the
//! size, and saved as `OUT/<state>_<width>.png`. The debrief states write
//! an end into the seat's state; nothing is sent (a capture's link is
//! read-only) and the run exits after the last shot.

use bevy::asset::{RenderAssetUsages, UntypedAssetId};
use bevy::camera::{ImageRenderTarget, RenderTarget};
use bevy::ecs::system::SystemParam;
use bevy::prelude::*;
use bevy::render::render_resource::{TextureFormat, TextureUsages};
use bevy::render::view::screenshot::{Screenshot, ScreenshotCaptured, save_to_disk};
use bevy::text::FontSource;
use bevy::window::PrimaryWindow;
use thaw_protocol::seat::SeatEnd;

use super::UiIcon;
use super::screens::Screen;
use super::toasts::{Toast, ToastQueue, Tone};
use crate::live::ViewState;

const SIZES: [(u32, u32); 2] = [(1920, 1080), (900, 740)];
const SEAT_STATES: [&str; 10] = [
    "idle",
    "targeting",
    "composer",
    "alert",
    "details",
    "title",
    "pause",
    "settings",
    "debrief_win",
    "debrief_loss",
];
const REPLAY_STATES: [&str; 5] = ["replay", "title", "pause", "settings", "debrief"];
/// Frames each state settles for before its shot.
const SETTLE_FRAMES: u32 = 40;
/// Frames to wait for a window resize before shooting anyway.
const RESIZE_FRAMES: u32 = 600;

/// `THAW_GALLERY_HUD_ONLY=1`: hide the world so a shot holds only the HUD
/// over the clear color, for the still check; the world's own animation
/// (figures, steam, the follow camera) is not the HUD's to hold.
fn hud_only() -> bool {
    std::env::var("THAW_GALLERY_HUD_ONLY").is_ok_and(|v| v == "1")
}

#[allow(clippy::type_complexity)]
fn hide_world(
    mut world: Query<&mut Visibility, Or<(With<Mesh2d>, With<Sprite>, With<Text2d>)>>,
    mut cameras: Query<(&mut Camera, Has<Camera3d>)>,
) {
    for mut vis in &mut world {
        if *vis != Visibility::Hidden {
            *vis = Visibility::Hidden;
        }
    }
    // The inactive 3D cameras suppress rendering without changing the
    // logical terrain visibility that capture readiness validates.
    for (mut camera, is_3d) in &mut cameras {
        if is_3d {
            camera.is_active = false;
        } else {
            camera.clear_color = ClearColorConfig::Custom(Color::BLACK);
        }
    }
}

#[derive(SystemParam)]
struct HudAssets<'w, 's> {
    server: Res<'w, AssetServer>,
    fonts: Res<'w, Assets<Font>>,
    text: Query<'w, 's, (Entity, &'static TextFont)>,
    ancestry: Query<
        'w,
        's,
        (
            Option<&'static InheritedVisibility>,
            Option<&'static ChildOf>,
        ),
    >,
    icons: Query<'w, 's, (&'static ImageNode, &'static InheritedVisibility)>,
}

impl HudAssets<'_, '_> {
    fn visible_text(&self, mut entity: Entity) -> bool {
        while let Ok((visibility, parent)) = self.ancestry.get(entity) {
            if let Some(visibility) = visibility {
                return visibility.get();
            }
            let Some(parent) = parent else { break };
            entity = parent.parent();
        }
        false
    }

    fn asset_ready(&self, id: UntypedAssetId, present: bool) -> Result<bool, String> {
        if let Some((asset, dependencies, recursive)) = self.server.get_load_states(id) {
            if asset.is_failed() || dependencies.is_failed() || recursive.is_failed() {
                return Err(format!("required HUD asset {id:?} failed to load"));
            }
            return Ok(present
                && asset.is_loaded()
                && dependencies.is_loaded()
                && recursive.is_loaded());
        }
        // Generated images and fonts have no server request, but must exist.
        Ok(present)
    }

    fn ready(&self, images: &Assets<Image>) -> Result<bool, String> {
        let mut ready = true;
        for (entity, font) in &self.text {
            if !self.visible_text(entity) {
                continue;
            }
            for source in font.font.flatten() {
                if let FontSource::Handle(handle) = source {
                    ready &=
                        self.asset_ready(handle.id().untyped(), self.fonts.contains(handle))?;
                }
            }
        }
        for (image, visibility) in &self.icons {
            if visibility.get() {
                ready &=
                    self.asset_ready(image.image.id().untyped(), images.contains(&image.image))?;
            }
        }
        Ok(ready)
    }
}

/// Frames each state waits before its shot: `SETTLE_FRAMES`, or
/// `THAW_GALLERY_FRAMES` for the still check
/// (`tools/viewer/gallery_still_check.py`), which shoots the gallery at two
/// waits and expects the same pixels.
fn settle_frames() -> u32 {
    std::env::var("THAW_GALLERY_FRAMES")
        .ok()
        .and_then(|v| v.parse().ok())
        .filter(|&n: &u32| n > 0)
        .unwrap_or(SETTLE_FRAMES)
}

/// The followed scientist's screen box around its marker, in window
/// pixels: the figure stands above the marker.
const ACTOR_HALF_WIDTH: f32 = 40.0;
const ACTOR_ABOVE: f32 = 150.0;
const ACTOR_BELOW: f32 = 12.0;

/// Whether a panel rect covers the actor box by more than a few pixels
/// each way.
pub fn covers(panel: Rect, actor: Rect) -> bool {
    let overlap = panel.intersect(actor);
    !overlap.is_empty() && overlap.width() > 4.0 && overlap.height() > 4.0
}

/// The actor check at the newest frame: which glass panels (by their
/// size) cover the followed scientist, if one is followed.
#[derive(Resource, Default)]
struct ActorClear(Option<(Vec2, Vec<String>)>);

/// Project the followed scientist (the seat's own, or the replay's focus)
/// and list the glass panels over it. Toasts and tooltips come and go and
/// are left out.
#[allow(clippy::type_complexity)]
fn check_actor_clear(
    window: Single<&Window, With<PrimaryWindow>>,
    cameras: Query<(&Camera, &GlobalTransform), With<Camera2d>>,
    seat: Option<Res<crate::seat::SeatRes>>,
    focus: Option<Res<crate::focus::Focus>>,
    markers: Query<(&crate::agents::AgentMarker, &GlobalTransform)>,
    panels: Query<
        (&ComputedNode, &UiGlobalTransform, &InheritedVisibility),
        (
            With<super::widgets::GlassDecor>,
            Without<super::toasts::ToastCard>,
            Without<super::widgets::TooltipCard>,
        ),
    >,
    mut result: ResMut<ActorClear>,
) {
    let followed = seat
        .as_ref()
        .and_then(|s| s.seat())
        .map(|k| k as usize)
        .or_else(|| focus.as_ref().and_then(|f| f.scientist()));
    let (Some(k), Some((camera, camera_at))) =
        (followed, cameras.iter().find(|(c, _)| c.is_active))
    else {
        result.0 = None;
        return;
    };
    let Some(at) = markers
        .iter()
        .find(|(m, _)| m.0 == k)
        .and_then(|(_, t)| camera.world_to_viewport(camera_at, t.translation()).ok())
    else {
        result.0 = None;
        return;
    };
    let actor = Rect::new(
        at.x - ACTOR_HALF_WIDTH,
        at.y - ACTOR_ABOVE,
        at.x + ACTOR_HALF_WIDTH,
        at.y + ACTOR_BELOW,
    );
    let s = window.scale_factor().max(0.1);
    let covering: Vec<String> = panels
        .iter()
        .filter(|(_, _, v)| v.get())
        .map(|(node, t, _)| Rect::from_center_size(t.translation / s, node.size() / s))
        .filter(|r| covers(*r, actor))
        .map(|r| {
            format!(
                "panel at {:.0},{:.0} {:.0}x{:.0}",
                r.min.x,
                r.min.y,
                r.width(),
                r.height()
            )
        })
        .collect();
    result.0 = Some((at, covering));
}

#[derive(Resource)]
pub struct Gallery {
    dir: String,
    shots: Vec<(&'static str, (u32, u32))>,
    /// Shots whose HUD covered the followed scientist.
    covered: Vec<String>,
    /// Where the followed scientist was in each play shot.
    actors: Vec<(String, [f32; 2])>,
    next: usize,
    wait: u32,
    settle: u32,
    /// Frames spent waiting for the window to take the shot's size.
    resize_wait: u32,
    pending: bool,
    started: bool,
    /// The playhead the run started at.
    start: f32,
}

impl Gallery {
    pub fn new(dir: String) -> Self {
        Gallery {
            dir,
            shots: Vec::new(),
            covered: Vec::new(),
            actors: Vec::new(),
            next: 0,
            settle: settle_frames(),
            resize_wait: 0,
            wait: 0,
            pending: false,
            started: false,
            start: 0.0,
        }
    }
}

/// Saved shots, counted by the screenshot observer, and each shot's glass
/// floor readings (`glass_floors`).
#[derive(Resource, Default, Clone)]
struct Saved(
    std::sync::Arc<std::sync::atomic::AtomicUsize>,
    std::sync::Arc<std::sync::Mutex<Vec<FloorReading>>>,
);

/// The contrast floor (art bible section 9): the glass behind text reads at
/// L* 30 or darker at its median, as the judges measure it, and its
/// brightest tenth (frost streaks, the glow) stays under `GLASS_PEAK_L`.
const GLASS_FLOOR_L: f32 = 30.0;
const GLASS_PEAK_L: f32 = 38.0;
/// Pixels brighter than this inside a panel count as its text, icons and
/// meters rather than its glass.
const CONTENT_L: f32 = 40.0;

/// One glass panel in one shot: where it was and how its glass measured.
#[derive(Clone, Debug)]
struct FloorReading {
    shot: String,
    panel: [f32; 4],
    p50: f32,
    p90: f32,
}

/// The HUD as the gallery sees it this frame: each visible glass panel's
/// box in window pixels, and any text that runs past its panel's edge.
#[derive(Resource, Default)]
struct HudInspect {
    /// Each panel and the boxes of what it holds (text, icons, meters,
    /// inner cards), which are not its glass.
    panels: Vec<(Rect, Vec<Rect>, Vec<Rect>)>,
    overflow: Vec<String>,
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn inspect_hud(
    window: Single<&Window, With<PrimaryWindow>>,
    glass: Query<
        (&ComputedNode, &UiGlobalTransform, &InheritedVisibility),
        (
            With<super::widgets::GlassDecor>,
            Without<super::widgets::TooltipCard>,
        ),
    >,
    texts: Query<(
        Entity,
        &Text,
        &ComputedNode,
        &UiGlobalTransform,
        &InheritedVisibility,
    )>,
    parents: Query<&ChildOf>,
    children: Query<&Children>,
    content: Query<
        (
            &ComputedNode,
            &UiGlobalTransform,
            &InheritedVisibility,
            Option<&BackgroundColor>,
            Has<Text>,
            Has<ImageNode>,
            Has<MaterialNode<super::shapes::ShapeMaterial>>,
        ),
        Without<super::widgets::GlassTrim>,
    >,
    glass_ids: Query<Entity, With<super::widgets::GlassDecor>>,
    canvases: Query<(&ComputedNode, &UiGlobalTransform), With<super::minimap::MinimapCanvas>>,
    world: (
        Query<(&Camera, &GlobalTransform), With<Camera2d>>,
        Query<(
            &Text2d,
            &GlobalTransform,
            &bevy::text::TextLayoutInfo,
            Option<&bevy::sprite::Anchor>,
            &InheritedVisibility,
            Has<crate::map::ZoneMark>,
        )>,
    ),
    mut out: ResMut<HudInspect>,
) {
    let scale = window.scale_factor().max(0.01);
    let rect = |node: &ComputedNode, at: &UiGlobalTransform| {
        Rect::from_center_size(at.translation / scale, node.size() / scale)
    };
    out.panels = glass_ids
        .iter()
        .filter_map(|e| glass.get(e).ok().map(|g| (e, g)))
        .filter(|(_, (n, _, v))| v.get() && n.size().min_element() > 0.0)
        .map(|(e, (n, at, _))| {
            // The survey map's drawing is content, not glass.
            let maps: Vec<Rect> = children
                .iter_descendants(e)
                .filter_map(|d| canvases.get(d).ok())
                .map(|(n, at)| rect(n, at))
                .collect();
            let rows: Vec<Rect> = children
                .iter_descendants(e)
                .filter_map(|d| content.get(d).ok())
                .filter(|(n, _, v, _, text, ..)| *text && v.get() && n.size().min_element() > 0.0)
                .map(|(n, at, ..)| rect(n, at))
                .collect();
            let held = children
                .iter_descendants(e)
                .filter_map(|d| content.get(d).ok())
                .filter(|(n, _, v, fill, text, image, shape)| {
                    v.get()
                        && n.size().min_element() > 0.0
                        && (*text || *image || *shape || fill.is_some_and(|f| f.0.alpha() > 0.05))
                })
                .map(|(n, at, ..)| rect(n, at).inflate(2.0))
                .collect();
            // Labels drawn on the map are part of its drawing too.
            let rows: Vec<Rect> = rows
                .into_iter()
                .filter(|r: &Rect| !maps.iter().any(|m| m.contains(r.center())))
                .collect();
            let mut held: Vec<Rect> = held;
            held.extend(maps.iter().copied());
            (rect(n, at), held, rows)
        })
        .collect();
    out.overflow.clear();
    // No world label may draw partly off screen, and an art zone marker
    // keeps its 28 px safe inset.
    let (cameras, labels) = world;
    if let Some((camera, camera_at)) = cameras.iter().find(|(c, _)| c.is_active) {
        let frame = Rect::new(0.0, 0.0, window.width(), window.height());
        for (text, at, layout, anchor, vis, zone) in &labels {
            if !vis.get() || text.0.trim().is_empty() || layout.size.min_element() <= 0.0 {
                continue;
            }
            let Ok(p) = camera.world_to_viewport(camera_at, at.translation()) else {
                continue;
            };
            let r =
                super::cull::label_rect(p, layout.size / scale, anchor.map_or(Vec2::ZERO, |a| a.0));
            let inset = if zone && crate::palette::art() {
                super::cull::MARKER_INSET - 1.0
            } else {
                0.0
            };
            let safe = frame.inflate(-inset);
            if safe.union(r) != safe {
                out.overflow.push(format!(
                    "world label \"{}\" runs past the frame's safe edge",
                    text.0
                ));
            }
        }
    }
    for (entity, text, node, at, vis) in &texts {
        if !vis.get() || node.size().min_element() <= 0.0 || text.0.trim().is_empty() {
            continue;
        }
        // The nearest glass panel above the text, if any.
        let panel = parents
            .iter_ancestors(entity)
            .find_map(|a| glass.get(a).ok());
        let Some((pn, pat, _)) = panel else {
            continue;
        };
        let (t, p) = (rect(node, at), rect(pn, pat));
        if t.min.x < p.min.x - 1.0 || t.max.x > p.max.x + 1.0 {
            out.overflow
                .push(format!("\"{}\" runs past its panel", text.0));
        }
    }
}

/// The glass floor of each panel in a captured shot: L* percentiles of the
/// glass behind its text (art bible 9: "the rendered glass behind text"),
/// the glass within 8 px of each text row, 4 px inside the panel's edge;
/// the corner frost, kept out of the text rows, does not count. What the panel holds (its
/// text, icons, meters and inner cards, by their boxes) is left out, and so
/// is anything lighter than `CONTENT_L` or strongly colored, with 2 px
/// around it, so anti-aliased glyph edges do not count as glass.
fn glass_floors(
    image: &Image,
    panels: &[(Rect, Vec<Rect>, Vec<Rect>)],
    scale: f32,
    shot: &str,
) -> Vec<FloorReading> {
    let mut out = Vec::new();
    for (panel, held, rows) in panels {
        let inner = Rect::from_corners(panel.min * scale, panel.max * scale).inflate(-4.0 * scale);
        if inner.is_empty() {
            continue;
        }
        let (x0, y0) = (inner.min.x.max(0.0) as u32, inner.min.y.max(0.0) as u32);
        let (w, h) = (
            (inner.max.x as u32).saturating_sub(x0),
            (inner.max.y as u32).saturating_sub(y0),
        );
        let mut l = vec![0.0f32; (w * h) as usize];
        let mut content = vec![false; (w * h) as usize];
        for y in 0..h {
            for x in 0..w {
                let Ok(c) = image.get_color_at(x0 + x, y0 + y) else {
                    content[(y * w + x) as usize] = true;
                    continue;
                };
                let s = c.to_srgba();
                let chroma = s.red.max(s.green).max(s.blue) - s.red.min(s.green).min(s.blue);
                let v = lightness(c);
                l[(y * w + x) as usize] = v;
                content[(y * w + x) as usize] = v > CONTENT_L || chroma > 0.16;
            }
        }
        let near = |x: u32, y: u32| {
            let r = 2i64;
            (-r..=r).any(|dy| {
                (-r..=r).any(|dx| {
                    let (xx, yy) = (x as i64 + dx, y as i64 + dy);
                    xx >= 0
                        && yy >= 0
                        && xx < w as i64
                        && yy < h as i64
                        && content[(yy as u32 * w + xx as u32) as usize]
                })
            })
        };
        let held_px = |x: u32, y: u32| {
            let p = Vec2::new((x0 + x) as f32, (y0 + y) as f32) / scale;
            held.iter().any(|r| r.contains(p))
        };
        // The glass behind the text: within 8 px of a text row, outside
        // the text itself. A panel without text is measured whole.
        let behind_text = |x: u32, y: u32| {
            let p = Vec2::new((x0 + x) as f32, (y0 + y) as f32) / scale;
            rows.is_empty() || rows.iter().any(|r| r.inflate(8.0).contains(p))
        };
        let mut glass: Vec<f32> = Vec::new();
        for y in 0..h {
            for x in 0..w {
                if !near(x, y) && !held_px(x, y) && behind_text(x, y) {
                    glass.push(l[(y * w + x) as usize]);
                }
            }
        }
        if glass.len() < 64 {
            continue;
        }
        glass.sort_by(f32::total_cmp);
        let at = |q: f32| glass[((glass.len() - 1) as f32 * q) as usize];
        out.push(FloorReading {
            shot: shot.to_string(),
            panel: [panel.min.x, panel.min.y, panel.width(), panel.height()],
            p50: at(0.5),
            p90: at(0.9),
        });
    }
    out
}

/// CIE L* of a color.
fn lightness(c: Color) -> f32 {
    let l = c.to_linear();
    let y = 0.2126 * l.red + 0.7152 * l.green + 0.0722 * l.blue;
    let f = if y > 0.008856 {
        y.cbrt()
    } else {
        7.787 * y + 16.0 / 116.0
    };
    116.0 * f - 16.0
}

type Cameras<'w, 's> =
    Query<'w, 's, (Entity, Has<Camera2d>, Has<Camera3d>), Or<(With<Camera2d>, With<Camera3d>)>>;

fn retarget(
    commands: &mut Commands,
    images: &mut Assets<Image>,
    cameras: &Cameras,
    size: (u32, u32),
) -> Handle<Image> {
    let mut image = Image::new_target_texture(size.0, size.1, TextureFormat::Rgba8UnormSrgb, None);
    image.texture_descriptor.usage |= TextureUsages::COPY_SRC;
    image.asset_usage = RenderAssetUsages::RENDER_WORLD;
    let handle = images.add(image);
    for (camera, is_2d, is_3d) in cameras {
        if is_2d || (is_3d && crate::palette::isometric()) {
            commands
                .entity(camera)
                .insert(RenderTarget::Image(ImageRenderTarget {
                    handle: handle.clone(),
                    scale_factor: 1.0,
                }));
            if is_2d {
                commands.entity(camera).insert(IsDefaultUiCamera);
            }
        }
    }
    handle
}

fn sample_toasts(queue: &mut ToastQueue) {
    queue.push(Toast::new(
        UiIcon::Stalker,
        "Stalker hunting",
        "Sighted near Moss Hollow",
        Tone::Warn,
    ));
    queue.push(Toast::new(
        UiIcon::Biofilter,
        "Biofilter reserve low",
        "25% left. Bring supplies to the station",
        Tone::Critical,
    ));
    queue.push(Toast::new(
        UiIcon::Deposit,
        "Supplies delivered",
        "Power reserve topped up",
        Tone::Good,
    ));
}

/// Put the viewer in `state`.
#[allow(clippy::too_many_arguments)]
fn apply(
    state: &str,
    screen: &mut Screen,
    queue: &mut ToastQueue,
    seat: Option<&mut crate::seat::SeatRes>,
    desk: Option<&mut crate::seat::controls::SeatDesk>,
    script: Option<&mut crate::seat::controls::SeatScript>,
    details: Option<&mut crate::seat::hud::SeatDetailsOpen>,
    playback: Option<(&mut crate::playback::Playback, f32)>,
    replay: &crate::replay::ReplayRes,
) {
    *screen = match state {
        "title" => Screen::Title,
        "pause" => Screen::Paused,
        "settings" => Screen::Settings,
        "debrief" => Screen::Debrief,
        _ => Screen::Play,
    };
    queue.clear();
    if state == "alert" {
        sample_toasts(queue);
    }
    if let Some(desk) = desk {
        desk.0 = crate::seat::desk::Desk::new();
    }
    if let Some(script) = script {
        script.0.clear();
        if state == "targeting" {
            script.0.extend(["m".to_string(), "hover=4".to_string()]);
        }
        if state == "composer" {
            script.0.extend(["c".to_string()]);
        }
    }
    if let Some(details) = details {
        details.0 = state == "details";
    }
    if let Some(seat) = seat {
        seat.end = match state {
            "debrief_win" | "debrief_loss" => Some(SeatEnd {
                seq: 0,
                outcome: if state == "debrief_win" {
                    "win"
                } else {
                    "loss"
                }
                .into(),
                survival_ticks: Some(if state == "debrief_win" {
                    18000
                } else {
                    13_260
                }),
                score: serde_json::json!({"deposits": 14, "coverage": 0.62, "total_reward": 12.6}),
                reveal_token: None,
            }),
            _ => None,
        };
    }
    if let Some((pb, start)) = playback {
        // The debrief at the end; every other state where the run started.
        pb.tick = if state == "debrief" {
            replay.last_tick()
        } else {
            start
        };
        pb.playing = false;
    }
}

/// The seat's resources a state sets, when the viewer shows a seat.
#[derive(SystemParam)]
struct SeatParts<'w> {
    seat: Option<ResMut<'w, crate::seat::SeatRes>>,
    desk: Option<ResMut<'w, crate::seat::controls::SeatDesk>>,
    script: Option<ResMut<'w, crate::seat::controls::SeatScript>>,
    details: Option<ResMut<'w, crate::seat::hud::SeatDetailsOpen>>,
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn run_gallery(
    mut commands: Commands,
    mut gallery: ResMut<Gallery>,
    saved: Res<Saved>,
    mut window: Single<&mut Window, With<PrimaryWindow>>,
    mut images: ResMut<Assets<Image>>,
    cameras: Cameras,
    mut screen: ResMut<Screen>,
    mut queue: ResMut<ToastQueue>,
    mut parts: SeatParts,
    mut playback: Option<ResMut<crate::playback::Playback>>,
    replay: Res<crate::replay::ReplayRes>,
    mut target: Local<Option<Handle<Image>>>,
    mut size_now: Local<Option<(u32, u32)>>,
    mut exit: MessageWriter<AppExit>,
    (clear, hud, settle, hud_assets): (
        Res<ActorClear>,
        Res<HudInspect>,
        Option<Res<crate::devtools::Settle>>,
        HudAssets,
    ),
) {
    if !gallery.started {
        gallery.started = true;
        let states: &[&'static str] = if parts.seat.is_some() {
            &SEAT_STATES
        } else {
            &REPLAY_STATES
        };
        gallery.shots = SIZES
            .iter()
            .flat_map(|size| states.iter().map(move |s| (*s, *size)))
            .collect();
        if let Some(pb) = playback.as_mut() {
            pb.playing = false;
            gallery.start = pb.tick;
        }
        std::fs::create_dir_all(&gallery.dir).ok();
    }
    if gallery.pending {
        if saved.0.load(std::sync::atomic::Ordering::SeqCst) < gallery.next {
            return;
        }
        gallery.pending = false;
    }
    let Some(&(state, size)) = gallery.shots.get(gallery.next) else {
        // The capture test: no play state may put a panel over the
        // followed scientist.
        // The contrast floor over every panel of every shot.
        let floors = saved.1.lock().map(|f| f.clone()).unwrap_or_default();
        for f in floors
            .iter()
            .filter(|f| f.p50 > GLASS_FLOOR_L || f.p90 > GLASS_PEAK_L)
        {
            gallery.covered.push(format!(
                "{}: the glass of the panel at {:?} reads L* p50 {:.1}, p90 {:.1}, over the floor (p50 {GLASS_FLOOR_L}, p90 {GLASS_PEAK_L})",
                f.shot, f.panel, f.p50, f.p90
            ));
        }
        let floor_rows: Vec<_> = floors
            .iter()
            .map(|f| serde_json::json!({"shot": f.shot, "panel": f.panel, "p50": f.p50, "p90": f.p90}))
            .collect();
        let _ = std::fs::write(
            format!("{}/glass_floor.json", gallery.dir),
            serde_json::to_string_pretty(&floor_rows).unwrap_or_default(),
        );
        let report = serde_json::json!({
            "covered": gallery.covered,
            "actor_at": gallery.actors,
        });
        let _ = std::fs::write(
            format!("{}/actor_clear.json", gallery.dir),
            serde_json::to_string_pretty(&report).unwrap_or_default(),
        );
        if gallery.covered.is_empty() {
            println!(
                "ui gallery: the followed scientist is clear, no text runs past its panel, and all glass holds the contrast floor"
            );
            exit.write(AppExit::Success);
        } else {
            for c in &gallery.covered {
                eprintln!("ui gallery: {c}");
            }
            exit.write(AppExit::error());
        }
        return;
    };
    if gallery.wait == 0 {
        if *size_now != Some(size) {
            window.resolution.set(size.0 as f32, size.1 as f32);
            *target = Some(retarget(&mut commands, &mut images, &cameras, size));
            *size_now = Some(size);
        }
        apply(
            state,
            &mut screen,
            &mut queue,
            parts.seat.as_deref_mut(),
            parts.desk.as_deref_mut(),
            parts.script.as_deref_mut(),
            parts.details.as_deref_mut(),
            playback.as_deref_mut().map(|pb| (pb, gallery.start)),
            &replay,
        );
    }
    // The HUD lays out against the window, so the settle count starts only
    // once the window has taken the shot's size; a compositor can apply a
    // resize some frames late.
    let resized = (window.width() - size.0 as f32).abs() < 1.0
        && (window.height() - size.1 as f32).abs() < 1.0;
    if !resized && gallery.resize_wait < RESIZE_FRAMES {
        gallery.resize_wait += 1;
        window.resolution.set(size.0 as f32, size.1 as f32);
        gallery.wait = 1;
        return;
    }
    if !resized && gallery.resize_wait == RESIZE_FRAMES {
        gallery.resize_wait += 1;
        eprintln!(
            "ui gallery: the window stayed {}x{}, not {}x{}",
            window.width(),
            window.height(),
            size.0,
            size.1
        );
    }
    match hud_assets.ready(&images) {
        Ok(true) => {}
        Ok(false) => {
            gallery.wait = 1;
            return;
        }
        Err(error) => {
            eprintln!("ui gallery: {error}");
            exit.write(AppExit::error());
            return;
        }
    }
    // Pipelines still compiling or assets still loading: the frame would
    // show the HUD over an empty world. Count no frames until they are in.
    if settle.as_ref().is_some_and(|s| !s.settled()) {
        // Applied once (wait 0 above); hold the count until settled.
        gallery.wait = gallery.wait.max(1);
        return;
    }
    gallery.wait += 1;
    if gallery.wait < gallery.settle {
        return;
    }
    gallery.wait = 0;
    gallery.resize_wait = 0;
    let play = matches!(state, "idle" | "targeting" | "alert" | "replay");
    if play && let Some((at, covering)) = &clear.0 {
        let shot = format!("{state}_{}", size.0);
        gallery.actors.push((shot, [at.x, at.y]));
        for c in covering {
            gallery.covered.push(format!(
                "{state}_{}: {c} covers the followed scientist",
                size.0
            ));
        }
    }
    let shot = format!("{state}_{}", size.0);
    for o in &hud.overflow {
        gallery.covered.push(format!("{shot}: {o}"));
    }
    let path = format!("{}/{shot}.png", gallery.dir);
    println!("ui gallery: {path}");
    let counter = saved.0.clone();
    let floors = saved.1.clone();
    let panels = hud.panels.clone();
    let scale = window.scale_factor();
    if let Some(handle) = target.clone() {
        commands
            .spawn(Screenshot::image(handle))
            .observe(save_to_disk(path))
            .observe(move |captured: On<ScreenshotCaptured>| {
                let rows = glass_floors(&captured.image, &panels, scale, &shot);
                if let Ok(mut f) = floors.lock() {
                    f.extend(rows);
                }
                counter.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
            });
    }
    gallery.next += 1;
    gallery.pending = true;
}

pub struct GalleryPlugin {
    pub dir: String,
}

impl Plugin for GalleryPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(Gallery::new(self.dir.clone()))
            .init_resource::<Saved>()
            .init_resource::<ActorClear>()
            .init_resource::<HudInspect>()
            .add_systems(
                Update,
                (
                    check_actor_clear,
                    inspect_hud,
                    run_gallery,
                    super::tween::settle_all,
                )
                    .chain()
                    .run_if(in_state(ViewState::Ready)),
            );
        if hud_only() {
            app.add_systems(PostUpdate, hide_world);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::asset::AssetPlugin;
    use bevy::ecs::system::SystemState;

    #[test]
    fn hud_only_capture_preserves_logical_terrain_visibility() {
        let mut app = App::new();
        app.add_systems(Update, hide_world);
        let terrain = app
            .world_mut()
            .spawn((Mesh3d::default(), Visibility::Visible))
            .id();
        let label = app
            .world_mut()
            .spawn((Text2d::new("world label"), Visibility::Visible))
            .id();
        let scene = app.world_mut().spawn(Camera3d::default()).id();
        let hud = app.world_mut().spawn(Camera2d).id();
        app.update();
        assert_eq!(
            app.world().get::<Visibility>(terrain),
            Some(&Visibility::Visible)
        );
        assert_eq!(
            app.world().get::<Visibility>(label),
            Some(&Visibility::Hidden)
        );
        assert!(!app.world().get::<Camera>(scene).unwrap().is_active);
        let hud = app.world().get::<Camera>(hud).unwrap();
        assert!(hud.is_active);
        assert!(matches!(
            hud.clear_color,
            ClearColorConfig::Custom(color) if color == Color::BLACK
        ));
    }

    fn ui_ready(app: &mut App) -> Result<bool, String> {
        let world = app.world_mut();
        let mut state = SystemState::<HudAssets>::new(world);
        state
            .get(world)
            .unwrap()
            .ready(world.resource::<Assets<Image>>())
    }

    #[test]
    fn capture_waits_for_its_visible_hud_image_and_font() {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, AssetPlugin::default()));
        app.init_asset::<Image>().init_asset::<Font>();
        let font = app
            .world_mut()
            .resource_mut::<Assets<Font>>()
            .add(Font::from_bytes(
                include_bytes!("../../assets/fonts/barlow/Barlow-Regular.ttf").to_vec(),
            ));
        let image = app
            .world_mut()
            .resource_mut::<Assets<Image>>()
            .reserve_handle();
        app.world_mut().spawn((
            TextFont::default().with_font(font.clone()),
            InheritedVisibility::VISIBLE,
        ));
        app.world_mut()
            .spawn((ImageNode::new(image.clone()), InheritedVisibility::VISIBLE));
        assert_eq!(ui_ready(&mut app), Ok(false));
        app.world_mut()
            .resource_mut::<Assets<Image>>()
            .insert(image.id(), Image::default())
            .unwrap();
        assert_eq!(ui_ready(&mut app), Ok(true));
        app.world_mut()
            .resource_mut::<Assets<Font>>()
            .remove(font.id());
        assert_eq!(ui_ready(&mut app), Ok(false));
    }

    #[test]
    fn capture_waits_for_a_visible_text_spans_own_font() {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, AssetPlugin::default()));
        app.init_asset::<Image>().init_asset::<Font>();
        let font = app
            .world_mut()
            .resource_mut::<Assets<Font>>()
            .reserve_handle();
        let root = app.world_mut().spawn(InheritedVisibility::VISIBLE).id();
        app.world_mut().spawn((
            TextSpan::new("pending font"),
            TextFont::default().with_font(font.clone()),
            ChildOf(root),
        ));
        assert_eq!(ui_ready(&mut app), Ok(false));
        app.world_mut()
            .resource_mut::<Assets<Font>>()
            .insert(
                font.id(),
                Font::from_bytes(
                    include_bytes!("../../assets/fonts/barlow/Barlow-Regular.ttf").to_vec(),
                ),
            )
            .unwrap();
        assert_eq!(ui_ready(&mut app), Ok(true));
        app.world_mut()
            .resource_mut::<Assets<Font>>()
            .remove(font.id());
        app.world_mut()
            .entity_mut(root)
            .insert(InheritedVisibility::HIDDEN);
        assert_eq!(ui_ready(&mut app), Ok(true));
    }

    #[test]
    fn failed_hud_image_is_an_error_instead_of_an_empty_capture() {
        let mut app = App::new();
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin::default(),
            bevy::image::ImagePlugin::default(),
        ));
        app.init_asset::<Font>();
        app.register_asset_loader(bevy::image::ImageLoader::new(
            bevy::image::CompressedImageFormats::NONE,
        ));
        let image = app
            .world()
            .resource::<AssetServer>()
            .load("missing-gallery-dependency.png");
        app.world_mut()
            .spawn((ImageNode::new(image), InheritedVisibility::VISIBLE));
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(3);
        while std::time::Instant::now() < deadline {
            app.update();
            if ui_ready(&mut app).is_err() {
                return;
            }
            std::thread::sleep(std::time::Duration::from_millis(1));
        }
        panic!("missing HUD image did not produce a capture error");
    }

    #[test]
    fn a_panel_covers_the_actor_only_by_real_overlap() {
        let actor = Rect::new(100.0, 100.0, 156.0, 182.0);
        assert!(covers(Rect::new(0.0, 0.0, 120.0, 120.0), actor));
        // Touching edges or a sliver do not count.
        assert!(!covers(Rect::new(0.0, 0.0, 100.0, 300.0), actor));
        assert!(!covers(Rect::new(0.0, 0.0, 101.0, 300.0), actor));
        assert!(!covers(Rect::new(200.0, 0.0, 400.0, 400.0), actor));
    }
}
