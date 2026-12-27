//! Readable intent: what each scientist is doing and toward what, in the
//! words a player reads, and in first person who is talking to whom.
//!
//! - `intent_words` turns a scientist's current action and target into a
//!   short phrase ("gathering cryo crystal", "to Ember Flats"). Node and
//!   zone ids become the resource and the zone name; an action the viewer
//!   has no word for, or waiting, gives nothing, so an idle scientist
//!   carries no task.
//! - An intent tag shows it: a UI caption on a dim chip over the helmet,
//!   placed by projecting the 3D suit through the world camera, with a thin
//!   bar for a multi-tick action's progress. UI nodes are not filtered by
//!   render layers, so the same tag works in the isometric art camera
//!   (where it replaces the flat name marker; the analysis layer keeps the
//!   detailed flat labels) and in first person, which hides every
//!   world-anchored 2D mark (`ego::overlay_layers`).
//! - Message arcs in first person: a ribbon from the sender's chest to each
//!   recipient's, grown from the sender over the first part of a second so
//!   the direction reads, then held and faded with the 2D lines
//!   (`overlay_messages::LINE_TICKS`). A teammate a send was meant for but
//!   did not reach gets a broken arc in the warning color. The newest arc
//!   carries a caption with what was said.
//!
//! Everything reads only the view's model at the playhead: in a seat that
//! model is built from the seat's own messages (`seat::model`), so a
//! teammate's intent is the team block's action word with no target, and
//! the arcs are the messages that reached the seat (its team log). Nothing
//! here reads a later tick, wall time or a random draw.

use bevy::asset::RenderAssetUsages;
use bevy::light::NotShadowCaster;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;

use crate::art::iso_world::{IsoAgent, SCIENTIST_ROOT_SCALE};
use crate::camera::{CameraRig, IsoCamera};
use crate::focus::Focus;
use crate::fx::readability::SCIENTIST_HEIGHT;
use crate::live::ViewState;
use crate::overlay_messages::{FrameSends, LINE_TICKS, intended};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{AgentFrame, Replay, ReplayRes};
use crate::ui::tokens::color as tok;
use crate::ui::words;

/// A scientist's current action and target as a player reads it, or None
/// when it is idle or doing something the viewer has no word for.
pub fn intent_words(replay: &Replay, agent: &AgentFrame, tick: u64) -> Option<String> {
    let action = agent.display_action(tick);
    // A lingering deposit or gather shows the finished action, whose
    // target is no longer the frame's.
    let target = agent.target.as_deref().filter(|_| action == agent.action);
    let phrase = match crate::art::actors::verb(action) {
        "move" => match target.and_then(|t| zone_words(replay, t)) {
            Some(zone) => format!("to {zone}"),
            None => "walking".into(),
        },
        "gather" => match target.and_then(|t| node_words(replay, t)) {
            Some(resource) => format!("gathering {resource}"),
            None => "gathering".into(),
        },
        "deposit" => "depositing".into(),
        "process" => "processing".into(),
        "repel" => "repelling".into(),
        "build" => "building".into(),
        "repair" => "repairing".into(),
        _ => return None,
    };
    Some(phrase)
}

/// "zone 3" as the zone's name, when the map has it.
fn zone_words(replay: &Replay, target: &str) -> Option<String> {
    let id: u32 = target.strip_prefix("zone ")?.parse().ok()?;
    let zone = replay.map.zones.iter().find(|z| z.id == id)?;
    let outpost = replay
        .map
        .zones
        .iter()
        .find(|z| z.is_outpost)
        .map_or(u32::MAX, |z| z.id);
    Some(words::zone_name(Some(&zone.name), id, outpost))
}

/// "node 5" as its resource, when the view knows the node.
fn node_words(replay: &Replay, target: &str) -> Option<String> {
    let id: u64 = target.strip_prefix("node ")?.parse().ok()?;
    let node = replay.map.resources.iter().find(|n| n.id == id)?;
    Some(words::resource(&node.resource_type))
}

/// A message to draw as an arc in first person.
#[derive(Debug, Clone, PartialEq)]
pub struct Arc {
    pub from: usize,
    pub tick: u64,
    /// Teammates it reached.
    pub reached: Vec<usize>,
    /// Teammates it was meant for and did not reach.
    pub missed: Vec<usize>,
    /// What was said, in player words.
    pub words: String,
}

/// The arcs up at `now`, oldest first. In a seat, only the messages that
/// reached it (`SeatState::received`, every one kept, so a clip's early
/// ticks draw the same arcs as a still), whatever tables the model holds;
/// otherwise the model's sends (a replay or a live stream that carries
/// them).
pub fn arcs(
    replay: &Replay,
    seat: Option<(usize, &[crate::seat::state::Received])>,
    now: u64,
) -> Vec<Arc> {
    let from = now.saturating_sub(LINE_TICKS - 1);
    let count = replay.episode.agent_count;
    if let Some((me, received)) = seat {
        let mut out: Vec<Arc> = received
            .iter()
            .filter(|r| (from..=now).contains(&r.tick) && r.from as usize != me)
            .map(|r| Arc {
                from: r.from as usize,
                tick: r.tick,
                reached: vec![me],
                missed: Vec::new(),
                words: message_words(replay, &r.content, None),
            })
            .collect();
        out.sort_by_key(|a| a.tick);
        return out;
    }
    if let Some(table) = replay.table::<FrameSends>().map(|t| &t.table) {
        return table
            .in_range(from..=now)
            .iter()
            .filter(|m| {
                crate::overlay_messages::fate(m.status.as_deref())
                    != crate::overlay_messages::Fate::Rejected
            })
            .map(|m| {
                let reached = m.delivered_to.clone().unwrap_or_default();
                let missed = intended(&m.target, m.agent, count)
                    .into_iter()
                    .filter(|k| !reached.contains(k))
                    .collect();
                Arc {
                    from: m.agent,
                    tick: m.tick,
                    reached,
                    missed,
                    words: message_words(replay, &m.content, m.payload.as_ref()),
                }
            })
            .collect();
    }
    Vec::new()
}

/// Own ping arcs use only the recipients named by the actual send receipt.
pub fn own_ping_arcs(
    replay: &Replay,
    me: usize,
    sends: &[crate::seat::state::SentCall],
    now: u64,
) -> Vec<Arc> {
    let from = now.saturating_sub(LINE_TICKS - 1);
    sends
        .iter()
        .filter_map(|s| {
            if s.from as usize != me {
                return None;
            }
            let known = s.ping_receipt_at(now)?;
            let receipt = &known.content;
            let tick = known.observed_tick;
            if !(from..=now).contains(&tick) || receipt.get("status")?.as_str()? != "delivered" {
                return None;
            }
            crate::pings::ping_of(&s.arguments)?;
            let reached = receipt
                .get("delivered_to")
                .and_then(serde_json::Value::as_array)
                .into_iter()
                .flatten()
                .filter_map(|a| a.as_u64().map(|a| a as usize))
                .filter(|a| *a != me && *a < replay.episode.agent_count)
                .collect();
            Some(Arc {
                from: me,
                tick,
                reached,
                missed: Vec::new(),
                words: message_words(replay, &s.arguments, None),
            })
        })
        .collect()
}

/// What a message said, in player words: "heading to Ember Flats",
/// "cryo crystal at Ember Flats", a note's own text, or its kind and zone.
/// `content` is a frame send's content (kind, zone, resource), a seat
/// inbox entry (the same, plus a note's text), or `{"payload": ...}` for a
/// radio payload, whose position is named by its nearest zone. Zones are
/// always named, never shown by id.
pub(crate) fn message_words(
    replay: &Replay,
    content: &serde_json::Value,
    payload: Option<&serde_json::Value>,
) -> String {
    use serde_json::Value;
    let payload = payload.or_else(|| content.get("payload"));
    let tagged = payload
        .and_then(Value::as_object)
        .and_then(|o| o.iter().next());
    let body = tagged.map(|(_, b)| b);
    let kind = content
        .get("kind")
        .and_then(Value::as_str)
        .or(tagged.map(|(k, _)| k.as_str()))
        .map(crate::adapter::message_kind)
        .unwrap_or_else(|| "message".into());
    let field = |key: &str| content.get(key).or_else(|| body.and_then(|b| b.get(key)));
    let zone_id = field("zone")
        .or_else(|| field("zone_id"))
        .and_then(Value::as_u64)
        .map(|z| z as u32)
        .or_else(|| {
            let at = field("position")?;
            let p = Vec2::new(at.get("x")?.as_f64()? as f32, at.get("y")?.as_f64()? as f32);
            crate::overlay_messages::nearest_zone(&replay.map, p)
        });
    let zone = zone_id.and_then(|z| zone_words(replay, &format!("zone {z}")));
    let resource = field("resource_type")
        .and_then(Value::as_str)
        .map(|r| words::resource(&crate::adapter::snake_case(r)));
    let note = field("text")
        .and_then(Value::as_str)
        .filter(|_| kind == "note");
    if let Some((ping, _, _)) =
        crate::pings::ping_of(content).or_else(|| payload.and_then(crate::pings::ping_of))
    {
        return crate::pings::ping_words(&ping, zone.as_deref());
    }
    match (kind.as_str(), zone, resource, note) {
        (_, _, _, Some(text)) => text.to_string(),
        ("claim", Some(z), Some(r), _) => format!("heading to {z} for {r}"),
        ("claim", Some(z), None, _) => format!("heading to {z}"),
        ("sighting", Some(z), Some(r), _) => format!("{r} at {z}"),
        (k, Some(z), _, _) => format!("{k} at {z}"),
        (k, None, _, _) => k.to_string(),
    }
}

/// Screen seconds an arc takes to grow from the sender to the recipient.
const GROW_SECONDS: f32 = 0.75;
/// Ribbon width as a fraction of its distance from the eye: about three
/// pixels at the sender and six at the recipient on a 1080 px frame.
const WIDTH_NEAR: f32 = 0.0022;
const WIDTH_FAR: f32 = 0.0045;
const ARC_SEGMENTS: usize = 28;
/// Intent tags further than this from the eye fade out, and are gone at
/// `TAG_FAR`, world units (about 30 and 45 scientists' heights).
const TAG_FADE: f32 = 560.0;
const TAG_FAR: f32 = 840.0;
/// Characters of a message caption.
const CAPTION_CHARS: usize = 36;
/// The box a tag or caption is centered in, in node units: wide and tall
/// enough for any chip.
const BOX: Vec2 = Vec2::new(640.0, 80.0);
/// A tag chip's estimated size for stacking, from its text: one 15 px
/// tracked capital, the padding, and a row's height, plus the bar's.
const TAG_CHAR: f32 = 9.4;
const TAG_PAD: f32 = 14.0;
const TAG_ROW: f32 = 26.0;
const TAG_BAR: f32 = 7.0;
/// Tags on the map closer than this join into a list.
const TAG_GAP: f32 = 2.0;
/// The fill behind an intent tag and a message caption: the HUD's panel
/// fill, dark enough for a suit color to read over lit snow.
const PLATE: Color = Color::srgba(10.0 / 255.0, 18.0 / 255.0, 28.0 / 255.0, 0.88);

/// The share of an arc drawn `age` ticks after its send: it grows from the
/// sender over `GROW_SECONDS`, then stays whole.
pub fn grown(age: f32, tick_rate: f32) -> f32 {
    (age / (GROW_SECONDS * tick_rate.max(1.0))).clamp(0.0, 1.0)
}

/// An arc's opacity `age` ticks after its send: whole, then fading over
/// the last quarter of `LINE_TICKS`, as the 2D lines do.
pub fn arc_alpha(age: f32) -> f32 {
    let life = LINE_TICKS as f32;
    let tail = life / 4.0;
    if age < 0.0 || age >= life {
        0.0
    } else {
        ((life - age) / tail).min(1.0)
    }
}

/// The point at `s` along the arc from `a` to `b`, a quadratic curve whose
/// middle rises above the straight line by a share of its length, low
/// enough that a nearby recipient's arc stays in the frame.
pub fn arc_point(a: Vec3, b: Vec3, s: f32) -> Vec3 {
    let lift = (a.distance(b) * 0.12).clamp(4.0, 36.0);
    let c = (a + b) * 0.5 + Vec3::Y * lift * 2.0;
    let u = 1.0 - s;
    a * u * u + c * 2.0 * u * s + b * s * s
}

/// Where a scientist's chest and helmet top are, from its suit's root.
fn body_points(t: &Transform) -> (Vec3, Vec3) {
    let height = SCIENTIST_HEIGHT * t.scale.y / SCIENTIST_ROOT_SCALE;
    (
        t.translation + Vec3::Y * height * 0.62,
        t.translation + Vec3::Y * (height + 0.5),
    )
}

/// One scientist's tag over its helmet: a fixed box whose bottom center
/// sits on the helmet, holding its chip. The box, not a measured chip,
/// is what gets placed, so the chip is centered by layout and its place
/// never depends on when a font finished loading.
#[derive(Component)]
pub(crate) struct IntentTag(usize);

/// The dim plate of scientist `k`'s tag.
#[derive(Component)]
struct IntentChip(usize);

#[derive(Component)]
struct IntentName(usize);

#[derive(Component)]
struct IntentVerb(usize);

/// The progress bar's track, laid out only while the action has progress.
#[derive(Component)]
struct IntentTrack(usize);

#[derive(Component)]
struct IntentBar(usize);

/// The caption of the newest arc: its box, plate and text.
#[derive(Component)]
struct ArcCaption;

#[derive(Component)]
struct ArcCaptionChip;

#[derive(Component)]
struct ArcCaptionText;

/// The ribbon mesh of every arc up, rebuilt each frame. A world-only
/// capture hides it with the HUD (`devtools::WorldOnlyPlugin`).
#[derive(Component)]
pub struct ArcRibbon;

/// Hidden world markers still need allocated vertex and index buffers.
/// A transparent, zero-area triangle keeps the render allocator valid
/// before the first message without drawing anything.
pub(crate) fn hidden_marker_mesh() -> Mesh {
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::default(),
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0.0f32; 3]; 3]);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0f32, 1.0, 0.0]; 3]);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, vec![[0.0f32; 4]; 3]);
    mesh.insert_indices(Indices::U32(vec![0, 1, 2]));
    mesh
}

/// The systems that place the tags and draw the arcs, so a capture that
/// hides the HUD (`--world-only`) can run after them.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct IntentSystems;

pub struct IntentPlugin;

impl Plugin for IntentPlugin {
    fn build(&self, app: &mut App) {
        app.add_plugins(crate::pings::PingsPlugin)
            .add_systems(OnEnter(ViewState::Ready), spawn_intent)
            .add_systems(
                PostUpdate,
                (place_tags, draw_arcs)
                    .in_set(IntentSystems)
                    // After the cameras' projections update this frame, so
                    // a tag never projects through last frame's zoom.
                    .after(bevy::camera::CameraUpdateSystems)
                    .before(bevy::ui::UiSystems::Prepare)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

fn spawn_intent(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    fonts: Option<Res<crate::ui::UiFonts>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let font = |size: f32| match &fonts {
        Some(f) => f.font(crate::ui::Face::Caption, size),
        None => TextFont::from_font_size(size),
    };
    let shadow = TextShadow {
        offset: Vec2::new(1.0, 1.0),
        color: Color::srgba(0.0, 0.0, 0.0, 0.65),
    };
    let boxed = || Node {
        position_type: PositionType::Absolute,
        width: Val::Px(BOX.x),
        height: Val::Px(BOX.y),
        flex_direction: FlexDirection::Column,
        justify_content: JustifyContent::FlexEnd,
        align_items: AlignItems::Center,
        ..default()
    };
    let chip = || Node {
        flex_direction: FlexDirection::Column,
        align_items: AlignItems::Center,
        row_gap: Val::Px(3.0),
        padding: UiRect::axes(Val::Px(7.0), Val::Px(3.0)),
        border_radius: BorderRadius::all(Val::Px(3.0)),
        ..default()
    };
    for k in 0..replay.episode.agent_count {
        commands.spawn((
            scope.clone(),
            IntentTag(k),
            boxed(),
            GlobalZIndex(-5),
            Visibility::Hidden,
            children![(
                chip(),
                // A dim glass chip, so the caption reads over lit snow and
                // ochre alike.
                BackgroundColor(PLATE),
                IntentChip(k),
                children![
                    (
                        Text::new(""),
                        font(15.0),
                        bevy::text::LetterSpacing::Rem(0.14),
                        TextColor(palette::agent_color(k)),
                        shadow,
                        IntentName(k),
                        children![(
                            TextSpan::new(""),
                            font(15.0),
                            bevy::text::LetterSpacing::Rem(0.14),
                            TextColor(tok::INK),
                            IntentVerb(k),
                        )],
                    ),
                    (
                        Node {
                            width: Val::Px(44.0),
                            height: Val::Px(4.0),
                            display: Display::None,
                            ..default()
                        },
                        BackgroundColor(Color::srgba(0.84, 0.93, 1.0, 0.14)),
                        IntentTrack(k),
                        children![(
                            Node {
                                width: Val::Percent(0.0),
                                height: Val::Percent(100.0),
                                ..default()
                            },
                            BackgroundColor(palette::agent_color(k)),
                            IntentBar(k),
                        )],
                    ),
                ],
            )],
        ));
    }
    commands.spawn((
        scope.clone(),
        ArcCaption,
        boxed(),
        GlobalZIndex(-5),
        Visibility::Hidden,
        children![(
            chip(),
            BackgroundColor(PLATE),
            ArcCaptionChip,
            children![(
                Text::new(""),
                font(14.0),
                bevy::text::LetterSpacing::Rem(0.06),
                TextColor(tok::INK),
                ArcCaptionText,
            )],
        )],
    ));
    commands.spawn((
        scope,
        ArcRibbon,
        Mesh3d(meshes.add(hidden_marker_mesh())),
        MeshMaterial3d(materials.add(StandardMaterial {
            base_color: Color::WHITE,
            unlit: true,
            fog_enabled: false,
            alpha_mode: AlphaMode::Blend,
            cull_mode: None,
            double_sided: true,
            ..default()
        })),
        Transform::IDENTITY,
        NotShadowCaster,
        Visibility::Hidden,
    ));
}

/// The world camera and its pose this frame. The camera is a root entity,
/// so its pose is its transform, ahead of the propagation that runs after
/// UI layout.
fn world_camera<'a>(
    camera: &'a Query<(&Camera, &Transform), With<IsoCamera>>,
) -> Option<(&'a Camera, GlobalTransform)> {
    let (camera, t) = camera.single().ok()?;
    Some((camera, GlobalTransform::from(*t)))
}

/// The first-person eye. None outside first person.
fn eye<'a>(
    rig: &CameraRig,
    camera: &'a Query<(&Camera, &Transform), With<IsoCamera>>,
) -> Option<(&'a Camera, GlobalTransform)> {
    world_camera(camera).filter(|_| rig.mode.is_ego())
}

/// A world point in window pixels through the world camera, or None
/// behind it or off the frame.
fn on_screen(camera: &Camera, at: &GlobalTransform, p: Vec3) -> Option<Vec2> {
    let v = camera.world_to_viewport(at, p).ok()?;
    let rect = camera.logical_viewport_rect()?;
    let q = v + rect.min;
    rect.inflate(-4.0).contains(q).then_some(q)
}

/// One tag to place: the scientist, its helmet top on screen, its
/// opacity, its name (empty when the view does not name it), its intent,
/// its action's progress, and its distance from the camera.
struct Wanted {
    k: usize,
    at: Vec2,
    alpha: f32,
    name: String,
    phrase: String,
    progress: Option<f32>,
    distance: f32,
}

/// Whether a scientist's tag carries its name: always in first person,
/// where nothing else names a teammate; in the isometric camera, a seat's
/// teammates (the seat's own scientist is named by its card, and a replay
/// names everyone in its Team panel).
pub fn tag_named(ego: bool, seat: Option<usize>, k: usize) -> bool {
    ego || seat.is_some_and(|own| own != k)
}

/// Labels and panels that suit tags and speech captions must leave clear.
#[allow(clippy::type_complexity)]
#[derive(bevy::ecs::system::SystemParam)]
struct MapLabels<'w, 's> {
    station: Option<Res<'w, crate::fx::station::StationAnchors>>,
    window: Query<'w, 's, &'static Window, With<bevy::window::PrimaryWindow>>,
    cameras: Query<'w, 's, (&'static Camera, &'static GlobalTransform), With<Camera2d>>,
    labels: Query<
        'w,
        's,
        (
            &'static GlobalTransform,
            &'static bevy::text::TextLayoutInfo,
            Option<&'static bevy::sprite::Anchor>,
            &'static InheritedVisibility,
        ),
        With<crate::map::ChipBehind>,
    >,
    panels: Query<
        'w,
        's,
        (
            &'static ComputedNode,
            &'static bevy::ui::UiGlobalTransform,
            &'static InheritedVisibility,
        ),
        Or<(With<crate::seat::controls::Blocks>, With<KeepClear>)>,
    >,
}

/// A box over the map that tags keep off, like the guide line. It lets clicks
/// through and hides no site names, unlike `Blocks`.
#[derive(Component)]
pub(crate) struct KeepClear;

impl MapLabels<'_, '_> {
    fn helmet_obstacles(&self, camera: &Camera, eye: &GlobalTransform, ui: f32) -> Vec<Rect> {
        let mut taken = self.panels();
        taken.extend(self.nameboard(camera, eye, ui));
        taken
    }

    /// The plate over the airlock, projected from the door on both bundled
    /// station models. The measurements follow pressure_dome in polar_station.py.
    fn nameboard(&self, camera: &Camera, eye: &GlobalTransform, ui: f32) -> Option<Rect> {
        let door = self.station.as_ref()?.door?;
        if (eye.translation() - door).dot(Vec3::Z - Vec3::X) <= 0.0 {
            return None;
        }
        let center = door + Vec3::Y * (18.09 - 3.0);
        let side = (Vec3::X + Vec3::Z).normalize() * 5.9;
        let top = Vec3::Y * 1.89;
        let offset = camera.logical_viewport_rect()?.min;
        let project = |p| Some((camera.world_to_viewport(eye, p).ok()? + offset) / ui);
        let mut rect = Rect::from_center_size(project(center)?, Vec2::ZERO);
        for corner in [side + top, side - top, -side + top, -side - top] {
            rect = rect.union_point(project(center + corner)?);
        }
        Some(rect.inflate(LABEL_PLATE))
    }

    /// The HUD's panels, in node units.
    fn panels(&self) -> Vec<Rect> {
        self.panels
            .iter()
            .filter(|(node, _, seen)| seen.get() && !node.is_empty())
            .map(|(node, at, _)| {
                let inverse = node.inverse_scale_factor();
                Rect::from_center_size(at.translation * inverse, node.size() * inverse)
            })
            .collect()
    }

    /// Their boxes with the plate around the text, in node units.
    fn boxes(&self, ui: f32) -> Vec<Rect> {
        let scale = self.window.iter().next().map_or(1.0, Window::scale_factor);
        let Some((camera, camera_at)) = self.cameras.iter().find(|(c, _)| c.is_active) else {
            return Vec::new();
        };
        self.labels
            .iter()
            .filter(|(_, layout, _, seen)| seen.get() && layout.size.min_element() > 0.0)
            .filter_map(|(at, layout, anchor, _)| {
                let p = camera.world_to_viewport(camera_at, at.translation()).ok()?;
                let anchor = anchor.map_or(Vec2::ZERO, |a| a.0);
                let text = crate::ui::cull::label_rect(p, layout.size / scale.max(0.1), anchor);
                let plate = text.inflate(LABEL_PLATE);
                Some(Rect::from_corners(plate.min / ui, plate.max / ui))
            })
            .collect()
    }
}

/// How far a map label's plate reaches past its text, in pixels.
const LABEL_PLATE: f32 = 4.0;

/// `rect` moved down until it covers none of `placed`.
fn clear_below(rect: Rect, placed: &[Rect]) -> Rect {
    let flip = |r: Rect| Rect::new(r.min.x, -r.max.y, r.max.x, -r.min.y);
    let placed: Vec<Rect> = placed.iter().map(|r| flip(*r)).collect();
    flip(clear_above(flip(rect), &placed))
}

/// `rect` moved up until it covers none of `placed`.
fn clear_above(mut rect: Rect, placed: &[Rect]) -> Rect {
    // Each step clears one box for good, so it ends within their number.
    for _ in placed {
        let Some(r) = placed.iter().find(|r| !r.intersect(rect).is_empty()) else {
            break;
        };
        let up = rect.max.y - r.min.y + 2.0;
        rect = Rect::from_corners(rect.min - Vec2::Y * up, rect.max - Vec2::Y * up);
    }
    rect
}

/// Keep a helmet caption near its subject. If clearing the panel above it
/// would push the caption off the top of the window, tuck it below instead.
fn helmet_label(start: Rect, taken: &[Rect]) -> Rect {
    let above = clear_above(start, taken);
    if above.min.y < 0.0 {
        let down = Vec2::Y * (-start.min.y).max(0.0);
        clear_below(
            Rect::from_corners(start.min + down, start.max + down),
            taken,
        )
    } else {
        above
    }
}

/// Where one tag goes on the map, and whether it is a row of a list.
#[derive(Debug, Clone, Copy, PartialEq)]
struct Spot {
    rect: Rect,
    listed: bool,
}

/// Places for the map's tags. A tag alone stands over its suit. Tags that
/// would cover each other make one list over the group instead: a row each,
/// all the same width, in crew order from the top. `taken` holds the map's
/// labels and `panels` the HUD's. `floor` is the bottom of the window
/// and `suit` how tall a suit stands on screen.
fn map_tags(
    wants: &[(usize, Rect)],
    taken: &[Rect],
    panels: &[Rect],
    floor: f32,
    suit: f32,
) -> Vec<Spot> {
    // Join whatever touches until no two groups do. A list is wider and
    // taller than its rows, so it can reach a tag they did not.
    let mut groups: Vec<Vec<usize>> = (0..wants.len()).map(|i| vec![i]).collect();
    let list = |group: &[usize]| {
        let Some((first, rest)) = group.split_first().filter(|(_, rest)| !rest.is_empty()) else {
            return wants[group[0]].1;
        };
        let around = rest
            .iter()
            .fold(wants[*first].1, |r, i| r.union(wants[*i].1));
        let width = group
            .iter()
            .map(|i| wants[*i].1.width())
            .fold(0.0, f32::max);
        let height = group.iter().map(|i| wants[*i].1.height()).sum::<f32>();
        // Over the middle of the group, clear of the nearest helmet to it.
        let bottom = group
            .iter()
            .map(|i| wants[*i].1.max.y)
            .fold(f32::MAX, f32::min);
        let middle = around.center().x;
        Rect::new(
            middle - width / 2.0,
            bottom - height,
            middle + width / 2.0,
            bottom,
        )
    };
    'join: loop {
        for a in 0..groups.len() {
            for b in a + 1..groups.len() {
                let near = list(&groups[a]).inflate(TAG_GAP);
                if !near.intersect(list(&groups[b])).is_empty() {
                    let more = groups.remove(b);
                    groups[a].extend(more);
                    continue 'join;
                }
            }
        }
        break;
    }
    let mut placed = [taken, panels].concat();
    let mut spots = vec![
        Spot {
            rect: Rect::default(),
            listed: false,
        };
        wants.len()
    ];
    for group in &mut groups {
        group.sort_by_key(|i| wants[*i].0);
        let start = list(group);
        // The first clear place over the helmets or under the feet, whichever
        // is nearer most of the people.
        let above = clear_above(start, &placed);
        let helmets = group.iter().map(|i| wants[*i].1.max.y);
        let middle = helmets.clone().sum::<f32>() / group.len() as f32;
        let feet = helmets.fold(0.0, f32::max) + suit;
        let down = Vec2::Y * (feet - start.min.y);
        let below = clear_below(
            Rect::from_corners(start.min + down, start.max + down),
            &placed,
        );
        let nearer = middle - above.max.y <= below.min.y - (middle + suit);
        let rect = if above.min.y >= 0.0 && (nearer || below.max.y > floor) {
            above
        } else {
            below
        };
        placed.push(rect);
        let mut top = rect.min.y;
        for i in group.iter() {
            let bottom = top + wants[*i].1.height();
            spots[*i] = Spot {
                rect: Rect::new(rect.min.x, top, rect.max.x, bottom),
                listed: group.len() > 1,
            };
            top = bottom;
        }
    }
    spots
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn place_tags(
    map_labels: MapLabels,
    ui_scale: Option<Res<UiScale>>,
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    focus: Option<Res<Focus>>,
    layers: Option<Res<crate::focus::Layers>>,
    seat: Option<Res<crate::seat::SeatRes>>,
    camera: Query<(&Camera, &Transform), With<IsoCamera>>,
    // Suits are root entities, so their own visibility is this frame's
    // (update_world and the eye set it in Update); the inherited one would
    // be last frame's here, before propagation.
    suits: Query<(&IsoAgent, &Transform, &Visibility), (Without<IsoCamera>, Without<Node>)>,
    mut tags: Query<(&IntentTag, &mut Node, &mut Visibility)>,
    mut chips: Query<
        (&IntentChip, &mut BackgroundColor, &mut Node),
        (Without<IntentTag>, Without<IntentTrack>, Without<IntentBar>),
    >,
    mut names: Query<(&IntentName, &mut Text, &mut TextColor)>,
    mut verbs: Query<(&IntentVerb, &mut TextSpan, &mut TextColor), Without<IntentName>>,
    mut tracks: Query<(&IntentTrack, &mut Node), Without<IntentTag>>,
    mut fills: Query<(&IntentBar, &mut Node), (Without<IntentTag>, Without<IntentTrack>)>,
) {
    let ego = rig.mode.is_ego();
    // The isometric art camera without the analysis layer: the flat
    // labels say the full action there (`agents::label_text`).
    let compact = layers
        .as_deref()
        .is_none_or(|l| !crate::art::analysis_shown(l));
    let on = palette::isometric() && (ego || compact);
    let frame = replay.try_frame(pb.tick);
    let now = pb.tick.max(0.0) as u64;
    let own = crate::ego::ego_scientist(&replay, focus.map_or(Focus::Team, |f| *f));
    let seat_k = seat.as_deref().and_then(|s| s.seat()).map(|k| k as usize);
    let mut wanted: Vec<Wanted> = Vec::new();
    let mut suit_height = 0.0f32;
    if let (true, Some((cam, at)), Some(frame)) = (on, world_camera(&camera), frame) {
        for (suit, t, seen) in &suits {
            let k = suit.index();
            if (ego && k == own) || *seen == Visibility::Hidden {
                continue;
            }
            let Some(agent) = frame.agents.get(k) else {
                continue;
            };
            let named = tag_named(ego, seat_k, k);
            let phrase = intent_words(&replay, agent, now).unwrap_or_default();
            if phrase.is_empty() && !named {
                continue;
            }
            let (_, top) = body_points(t);
            let distance = top.distance(at.translation());
            if ego && distance >= TAG_FAR {
                continue;
            }
            let Some(p) = on_screen(cam, &at, top) else {
                continue;
            };
            if let Some(feet) = on_screen(cam, &at, t.translation) {
                suit_height = suit_height.max(feet.y - p.y);
            }
            let alpha = if ego {
                1.0 - ((distance - TAG_FADE) / (TAG_FAR - TAG_FADE)).clamp(0.0, 1.0)
            } else {
                1.0
            };
            let name = words::scientist_name(k).to_uppercase();
            wanted.push(Wanted {
                k,
                at: p,
                alpha,
                name: match (named, phrase.is_empty()) {
                    (false, _) => String::new(),
                    (true, true) => name,
                    (true, false) => format!("{name}  "),
                },
                phrase: phrase.to_uppercase(),
                progress: agent.progress,
                distance,
            });
        }
    }
    // Nearest first, so a nearer tag keeps its spot in a crowd.
    wanted.sort_by(|a, b| a.distance.total_cmp(&b.distance).then(a.k.cmp(&b.k)));
    let ui = ui_scale.map_or(1.0, |s| s.0).max(0.1);
    for (tag, _, mut vis) in &mut tags {
        if !wanted.iter().any(|w| w.k == tag.0) && *vis != Visibility::Hidden {
            *vis = Visibility::Hidden;
        }
    }
    // In node units (logical pixels over the UI scale). Chip sizes are
    // estimated from the text, so the stacking is a function of the text.
    let start = |w: &Wanted| {
        let chars = (w.name.chars().count() + w.phrase.chars().count()) as f32;
        let size = Vec2::new(
            chars * TAG_CHAR + TAG_PAD,
            TAG_ROW + if w.progress.is_some() { TAG_BAR } else { 0.0 },
        );
        Rect::from_center_size(w.at / ui - Vec2::Y * size.y * 0.5, size)
    };
    let spots: Vec<Spot> = if ego {
        // A tag that would cover a nearer one moves above it.
        let mut placed = world_camera(&camera)
            .map(|(cam, at)| map_labels.helmet_obstacles(cam, &at, ui))
            .unwrap_or_default();
        wanted
            .iter()
            .map(|w| {
                let rect = helmet_label(start(w), &placed);
                placed.push(rect);
                Spot {
                    rect,
                    listed: false,
                }
            })
            .collect()
    } else {
        let taken = map_labels.boxes(ui);
        let panels = map_labels.panels();
        let floor = map_labels
            .window
            .iter()
            .next()
            .map_or(f32::MAX, |w| w.height() / ui);
        let place = |wanted: &[Wanted]| {
            let wants: Vec<_> = wanted.iter().map(|w| (w.k, start(w))).collect();
            map_tags(&wants, &taken, &panels, floor, suit_height / ui)
        };
        // Over its own suit a task needs no name. In a list it does.
        let first = place(&wanted);
        let mut renamed = false;
        for (w, spot) in wanted.iter_mut().zip(&first) {
            if spot.listed && w.name.is_empty() {
                w.name = format!("{}  ", words::scientist_name(w.k).to_uppercase());
                renamed = true;
            }
        }
        if renamed { place(&wanted) } else { first }
    };
    for (w, Spot { rect, listed }) in wanted.iter().zip(spots) {
        let bottom = Vec2::new(rect.center().x, rect.max.y);
        for (tag, mut node, mut vis) in &mut tags {
            if tag.0 == w.k {
                node.left = Val::Px(bottom.x - BOX.x * 0.5);
                node.top = Val::Px(bottom.y - BOX.y);
                *vis = Visibility::Inherited;
            }
        }
        for (chip, mut fill, mut node) in &mut chips {
            if chip.0 == w.k {
                (node.min_width, node.align_items) = if listed {
                    (Val::Px(rect.width()), AlignItems::FlexStart)
                } else {
                    (Val::Auto, AlignItems::Center)
                };
                fill.0 = PLATE.with_alpha(PLATE.alpha() * w.alpha);
            }
        }
        for (name, mut text, mut color) in &mut names {
            if name.0 == w.k {
                if text.0 != w.name {
                    text.0 = w.name.clone();
                }
                color.0 = palette::agent_color(w.k).with_alpha(w.alpha);
            }
        }
        for (verb, mut span, mut color) in &mut verbs {
            if verb.0 == w.k {
                if span.0 != w.phrase {
                    span.0 = w.phrase.clone();
                }
                color.0 = tok::INK.with_alpha(w.alpha);
            }
        }
        for (track, mut node) in &mut tracks {
            if track.0 == w.k {
                let display = if w.progress.is_some() {
                    Display::Flex
                } else {
                    Display::None
                };
                if node.display != display {
                    node.display = display;
                }
            }
        }
        for (bar, mut node) in &mut fills {
            if bar.0 == w.k {
                let p = w.progress.unwrap_or(0.0).clamp(0.0, 1.0);
                node.width = Val::Percent(p * 100.0);
            }
        }
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn draw_arcs(
    map_labels: MapLabels,
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    seat: Option<Res<crate::seat::SeatRes>>,
    focus: Option<Res<Focus>>,
    fog: Option<Res<crate::overlay_fog::FogView>>,
    camera: Query<(&Camera, &Transform), With<IsoCamera>>,
    suits: Query<
        (&IsoAgent, &Transform, &Visibility),
        (Without<IsoCamera>, Without<ArcRibbon>, Without<Node>),
    >,
    mut ribbon: Query<(&Mesh3d, &mut Visibility), With<ArcRibbon>>,
    mut caption: Query<(&mut Node, &mut Visibility), (With<ArcCaption>, Without<ArcRibbon>)>,
    mut caption_chip: Query<&mut BackgroundColor, With<ArcCaptionChip>>,
    mut caption_text: Query<(&mut Text, &mut TextColor), With<ArcCaptionText>>,
    mut meshes: ResMut<Assets<Mesh>>,
    ui_scale: Option<Res<UiScale>>,
) {
    let ui = ui_scale.map_or(1.0, |s| s.0).max(0.1);
    let eye = eye(&rig, &camera);
    let now = pb.tick.max(0.0) as u64;
    let seat_received = seat
        .as_deref()
        .and_then(|s| Some((s.seat()? as usize, s.received.as_slice())));
    let mut list = match eye {
        Some(_) => arcs(&replay, seat_received, now),
        None => Vec::new(),
    };
    if eye.is_some()
        && let Some(s) = seat.as_deref()
        && let Some(me) = s.seat()
    {
        list.extend(own_ping_arcs(&replay, me as usize, &s.sends, now));
        list.sort_by_key(|a| a.tick);
    }
    let rate = replay.episode.tick_rate.unwrap_or(words::DEFAULT_TICK_RATE);
    let own = crate::ego::ego_scientist(&replay, focus.as_deref().map_or(Focus::Team, |f| *f));
    // An end is drawn only where the view shows its suit this frame: the
    // eye's own scientist (its body is hidden only because the eye is in
    // it), or a teammate whose suit is not hidden and whose fog view does
    // not dim it. A hidden suit still sits at its true place, so drawing
    // to it would show where the view has lost it.
    let shown = |k: usize| {
        k == own
            || (fog.as_deref().is_none_or(|f| f.agent_alpha(k) > 0.2)
                && suits
                    .iter()
                    .any(|(s, _, v)| s.index() == k && *v != Visibility::Hidden))
    };
    let chest = |k: usize| {
        replay.agent_position(k, pb.tick)?;
        if !shown(k) {
            return None;
        }
        suits
            .iter()
            .find(|(s, ..)| s.index() == k)
            .map(|(_, t, _)| body_points(t).0)
    };
    let RibbonMesh {
        positions,
        colors,
        indices,
        label,
    } = match eye {
        Some((_, at)) => build_ribbons(
            &list,
            &chest,
            at.translation(),
            pb.tick,
            rate,
            focus.as_deref().and_then(|f| f.scientist()),
        ),
        None => RibbonMesh::default(),
    };
    for (handle, mut vis) in &mut ribbon {
        let want = if indices.is_empty() {
            Visibility::Hidden
        } else {
            Visibility::Inherited
        };
        // Expiry hides the last valid mesh. Uploading empty buffers would
        // copy data for keys the render allocator never allocated.
        if !indices.is_empty()
            && let Some(mut mesh) = meshes.get_mut(&handle.0)
        {
            let normals = vec![[0.0, 1.0, 0.0]; positions.len()];
            mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions.clone());
            mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
            mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors.clone());
            mesh.insert_indices(Indices::U32(indices.clone()));
        }
        if *vis != want {
            *vis = want;
        }
    }
    // At the middle of the drawn arc (the growing head's half way), or the
    // nearest point of it in the frame.
    let shown = eye
        .zip(label.as_ref())
        .and_then(|((cam, at), (a, b, grow, said, alpha))| {
            let p = [0.5, 0.35, 0.65, 0.2, 0.8, 0.95]
                .into_iter()
                .find_map(|s| on_screen(cam, &at, arc_point(*a, *b, s * grow)))?;
            let chars = said.chars().count().min(CAPTION_CHARS + 3) as f32;
            let size = Vec2::new(chars * TAG_CHAR + TAG_PAD, TAG_ROW);
            let center = p / ui - Vec2::Y * (6.0 + size.y * 0.5);
            let taken = map_labels.helmet_obstacles(cam, &at, ui);
            let rect = helmet_label(Rect::from_center_size(center, size), &taken);
            Some((rect, said, *alpha))
        });
    for (mut node, mut vis) in &mut caption {
        let Some((rect, _, _)) = &shown else {
            if *vis != Visibility::Hidden {
                *vis = Visibility::Hidden;
            }
            continue;
        };
        node.left = Val::Px(rect.center().x - BOX.x * 0.5);
        node.top = Val::Px(rect.max.y - BOX.y);
        *vis = Visibility::Inherited;
    }
    if let Some((_, said, alpha)) = shown {
        let short: String = said.chars().take(CAPTION_CHARS).collect();
        let short = if short.len() < said.len() {
            format!("{short}...")
        } else {
            short
        };
        for (mut text, mut color) in &mut caption_text {
            if text.0 != short {
                text.0 = short.clone();
            }
            color.0 = tok::INK.with_alpha(alpha);
        }
        for mut fill in &mut caption_chip {
            fill.0 = PLATE.with_alpha(PLATE.alpha() * alpha);
        }
    }
}

/// The ribbons of the arcs up, as one mesh's buffers, and the caption of
/// the newest arc drawn at full strength.
#[derive(Default)]
pub struct RibbonMesh {
    pub positions: Vec<[f32; 3]>,
    pub colors: Vec<[f32; 4]>,
    pub indices: Vec<u32>,
    /// Sender and recipient chests, the share grown, the words, the alpha.
    pub label: Option<(Vec3, Vec3, f32, String, f32)>,
}

/// Build the ribbons of `list` at `tick`. `chest` gives a scientist's
/// chest, or None when the view does not show it, and then no ribbon
/// touches it. With a `focus`, an arc that neither comes from nor goes to
/// it dims as the 2D message lines dim (`overlay_messages::scene`) and
/// gets no caption.
pub fn build_ribbons(
    list: &[Arc],
    chest: &dyn Fn(usize) -> Option<Vec3>,
    eye: Vec3,
    tick: f32,
    rate: f32,
    focus: Option<usize>,
) -> RibbonMesh {
    let mut out = RibbonMesh::default();
    for arc in list {
        let age = tick - arc.tick as f32;
        let about = |k: usize| arc.from == k || arc.reached.contains(&k) || arc.missed.contains(&k);
        let dim = match focus {
            Some(k) if !about(k) => crate::overlay_fog::perceived(0.35),
            _ => 1.0,
        };
        let alpha = arc_alpha(age) * dim;
        let Some(a) = chest(arc.from).filter(|_| alpha > 0.0) else {
            continue;
        };
        let grow = grown(age, rate);
        let role = palette::agent_color(arc.from).to_linear();
        let ends = arc
            .reached
            .iter()
            .map(|k| (k, false))
            .chain(arc.missed.iter().map(|k| (k, true)));
        for (&k, missed) in ends {
            let Some(b) = chest(k) else { continue };
            let base = if missed {
                palette::WARN.to_linear()
            } else {
                role
            };
            ribbon_strip(
                &mut out.positions,
                &mut out.colors,
                &mut out.indices,
                (a, b, eye),
                grow,
                missed,
                |s| {
                    // Faint at the sender, full at the recipient, and the
                    // growing head brightest.
                    let head = if grow < 1.0 {
                        (1.0 - (grow - s).abs() * 8.0).max(0.0)
                    } else {
                        0.0
                    };
                    let c = base.to_vec3().lerp(Vec3::ONE, head * 0.6);
                    [c.x, c.y, c.z, alpha * (0.35 + 0.55 * s + 0.1 * head)]
                },
            );
            // The caption is what was said: shown only to a view that
            // heard it, never to a focus the message missed.
            let heard = focus.is_none_or(|f| arc.from == f || arc.reached.contains(&f));
            if dim == 1.0 && heard {
                out.label = Some((a, b, grow, arc.words.clone(), alpha));
            }
        }
    }
    out
}

/// Add one arc's ribbon, facing the eye: `ends` is (sender, recipient,
/// eye), `grow` the share drawn from the sender, `broken` every other
/// segment left out, `color` the vertex color at a share along it.
fn ribbon_strip(
    positions: &mut Vec<[f32; 3]>,
    colors: &mut Vec<[f32; 4]>,
    indices: &mut Vec<u32>,
    (a, b, eye): (Vec3, Vec3, Vec3),
    grow: f32,
    broken: bool,
    color: impl Fn(f32) -> [f32; 4],
) {
    let steps = ((ARC_SEGMENTS as f32 * grow).ceil() as usize).max(1);
    let end = grow.max(1.0 / ARC_SEGMENTS as f32);
    for i in 0..steps {
        if broken && i % 2 == 1 {
            continue;
        }
        let s0 = end * i as f32 / steps as f32;
        let s1 = end * (i + 1) as f32 / steps as f32;
        let (p0, p1) = (arc_point(a, b, s0), arc_point(a, b, s1));
        let tangent = (p1 - p0).normalize_or_zero();
        let base = positions.len() as u32;
        for (p, s) in [(p0, s0), (p1, s1)] {
            let to_eye = (eye - p).normalize_or_zero();
            let side = tangent.cross(to_eye).normalize_or_zero();
            let w = p.distance(eye) * (WIDTH_NEAR + (WIDTH_FAR - WIDTH_NEAR) * s) * 0.5;
            positions.push((p - side * w).to_array());
            positions.push((p + side * w).to_array());
            let c = color(s);
            colors.push(c);
            colors.push(c);
        }
        indices.extend_from_slice(&[base, base + 1, base + 2, base + 1, base + 3, base + 2]);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Frame, ResourceNode, Zone};

    fn world() -> Replay {
        let mut r = Replay::default();
        r.episode.agent_count = 3;
        r.map.zones = vec![
            Zone {
                id: 0,
                name: "Outpost".into(),
                x: 0.0,
                y: 0.0,
                is_outpost: true,
                terrain: None,
            },
            Zone {
                id: 2,
                name: "Ember Flats".into(),
                x: 100.0,
                y: 0.0,
                is_outpost: false,
                terrain: None,
            },
        ];
        r.map.resources = vec![ResourceNode {
            id: 5,
            zone_id: 2,
            resource_type: "cryo_crystal".into(),
            quantity_max: None,
            requires_thaw_level: 0.0,
            x: None,
            y: None,
            regen_rate: None,
            quality: None,
        }];
        r
    }

    fn doing(action: &str, target: Option<&str>) -> AgentFrame {
        AgentFrame {
            action: action.into(),
            target: target.map(str::to_string),
            ..default()
        }
    }

    #[test]
    fn intent_reads_as_player_words_without_ids() {
        let r = world();
        let say = |a: &AgentFrame| intent_words(&r, a, 100);
        assert_eq!(
            say(&doing("move", Some("zone 2"))).as_deref(),
            Some("to Ember Flats")
        );
        assert_eq!(
            say(&doing("move", Some("zone 0"))).as_deref(),
            Some("to Station Nansen")
        );
        assert_eq!(
            say(&doing("gather", Some("node 5"))).as_deref(),
            Some("gathering cryo crystal")
        );
        // A node or zone the view does not know is left out, never shown
        // as an id.
        assert_eq!(
            say(&doing("gather", Some("node 9"))).as_deref(),
            Some("gathering")
        );
        assert_eq!(
            say(&doing("move", Some("zone 7"))).as_deref(),
            Some("walking")
        );
        assert_eq!(say(&doing("move", None)).as_deref(), Some("walking"));
        assert_eq!(say(&doing("process", None)).as_deref(), Some("processing"));
        // Idle and unknown actions carry no mark.
        assert_eq!(say(&doing("noop", None)), None);
        assert_eq!(say(&doing("", None)), None);
        assert_eq!(say(&doing("send_message", None)), None);
    }

    #[test]
    fn a_just_finished_gather_shows_without_the_old_target() {
        let r = world();
        let a = AgentFrame {
            action: "noop".into(),
            target: Some("zone 2".into()),
            last: Some("gather".into()),
            last_result: Some("success".into()),
            last_tick: Some(98),
            ..default()
        };
        assert_eq!(intent_words(&r, &a, 100).as_deref(), Some("gathering"));
    }

    /// Every intent a seat's model can show: built from a real seat
    /// session, it names no node or zone by its raw id, and a teammate's (whose
    /// target the seat is never told) is a bare verb.
    #[test]
    fn a_seat_model_shows_only_what_the_seat_knows() {
        use thaw_protocol::seat::SeatServerMessage;
        let msgs = crate::seat::fixtures::session();
        let hello = msgs
            .iter()
            .find_map(|m| match m {
                SeatServerMessage::Hello(h) => Some(h.clone()),
                _ => None,
            })
            .unwrap();
        let seat = hello.seat as usize;
        let (mut replay, mut world) = crate::seat::model::replay_from_hello(&hello);
        let mut seen = 0;
        for m in &msgs {
            let SeatServerMessage::View(v) = m else {
                continue;
            };
            crate::seat::model::grow_nodes(&mut replay, &v.obs);
            let (frame, _) =
                crate::seat::model::frames_from_view(&replay, &mut world, &hello, v.tick, &v.obs);
            for (k, a) in frame.agents.iter().enumerate() {
                let Some(w) = intent_words(&replay, a, frame.tick) else {
                    continue;
                };
                seen += 1;
                // Never the raw "node 5" or "zone 2" target. An unnamed zone
                // reads "Zone 2", as the HUD names it.
                assert!(!w.contains("node") && !w.contains("zone "), "{w}");
                let place = w.strip_prefix("to ").unwrap_or("");
                assert!(
                    !w.chars().any(|c| c.is_ascii_digit()) || place.starts_with("Zone "),
                    "{w}"
                );
                if k != seat {
                    assert!(
                        !w.starts_with("to ") && !w.starts_with("gathering "),
                        "teammate {k}: {w}"
                    );
                }
            }
            replay.push_frame(frame);
        }
        assert!(seen > 0, "the session shows some intent");
        // No sends in a seat's model: its arcs are only the messages that
        // reached it, and their captions name zones, never ids.
        assert!(arcs(&replay, None, 10_000).is_empty());
        let mut state = crate::seat::state::SeatState::new(true);
        for m in msgs {
            state.apply(m);
        }
        assert!(!state.received.is_empty(), "the session receives messages");
        let mut captions = 0;
        for r in &state.received {
            for a in arcs(&replay, Some((seat, &state.received)), r.tick) {
                captions += 1;
                let raw = |prefix: &str| {
                    a.words.match_indices(prefix).any(|(i, _)| {
                        a.words[i + prefix.len()..]
                            .chars()
                            .next()
                            .is_some_and(|c| c.is_ascii_digit())
                    })
                };
                assert!(!raw("zone ") && !raw("node "), "{}", a.words);
                assert!(!a.words.contains("eta"), "{}", a.words);
            }
        }
        assert!(captions > 0);
    }

    /// A seat never draws the model's send table, even if one is there.
    #[test]
    fn a_seat_draws_only_what_reached_it_whatever_the_model_holds() {
        use crate::seat::state::Received;
        let r = sends_world();
        assert!(!arcs(&r, None, 30).is_empty(), "the replay draws its sends");
        let got = vec![Received {
            tick: 25,
            from: 2,
            content: serde_json::json!({"kind": "note", "text": "here"}),
        }];
        let up = arcs(&r, Some((1, &got)), 30);
        assert_eq!(up.len(), 1);
        assert_eq!((up[0].from, up[0].words.as_str()), (2, "here"));
        assert!(arcs(&r, Some((1, &[])), 30).is_empty());
    }

    #[test]
    fn seat_arcs_come_from_received_messages_and_expire() {
        use crate::seat::state::Received;
        let r = world();
        let got = vec![Received {
            tick: 100,
            from: 1,
            content: serde_json::json!({"kind": "sighting", "zone": 2}),
        }];
        let up = arcs(&r, Some((0, &got)), 150);
        assert_eq!(
            up,
            vec![Arc {
                from: 1,
                tick: 100,
                reached: vec![0],
                missed: vec![],
                words: "sighting at Ember Flats".into(),
            }]
        );
        assert!(arcs(&r, Some((0, &got)), 99).is_empty());
        assert!(arcs(&r, Some((0, &got)), 100 + LINE_TICKS).is_empty());
    }

    #[test]
    fn replay_sends_become_arcs_with_reached_and_missed() {
        let mut r = world();
        r.register::<FrameSends>();
        let row = crate::sidecar::MessageRow {
            agent: 0,
            tick: 10,
            seq: 0,
            target: serde_json::json!("Broadcast"),
            payload: None,
            content: serde_json::json!({"kind": "sighting", "zone": 2}),
            cost: Some(2),
            status: Some("delivered".into()),
            delivered_to: Some(vec![1]),
            injected: false,
        };
        r.push_frame(Frame {
            tick: 10,
            messages: vec![row],
            ..default()
        });
        let up = arcs(&r, None, 20);
        assert_eq!(up.len(), 1);
        assert_eq!(up[0].reached, vec![1]);
        assert_eq!(up[0].missed, vec![2]);
        assert_eq!(up[0].words, "sighting at Ember Flats");
        let words = |content: serde_json::Value| message_words(&r, &content, None);
        assert_eq!(
            words(serde_json::json!({"kind": "claim", "zone": 2, "resource_type": "CryoCrystal"})),
            "heading to Ember Flats for cryo crystal"
        );
        assert_eq!(
            words(
                serde_json::json!({"kind": "sighting", "zone": 2, "resource_type": "GeothermalOre"})
            ),
            "geothermal ore at Ember Flats"
        );
    }

    #[test]
    fn own_ping_arcs_require_receipts_and_never_invent_recipients() {
        let r = world();
        let mut sends = vec![crate::seat::state::SentCall {
            turn_id: 1,
            from: 0,
            land_tick: 10,
            receipt_tick: Some(11),
            arguments: serde_json::json!({"to":"all", "kind":"ping", "ping":"help", "zone":2}),
            ping_receipts: Vec::new(),
        }];
        assert!(own_ping_arcs(&r, 0, &sends, 12).is_empty());
        sends[0]
            .ping_receipts
            .push(crate::seat::state::PingReceipt {
                observed_tick: 11,
                content: serde_json::json!({"tick":11, "status":"delivered", "delivered_to":[1]}),
            });
        assert!(own_ping_arcs(&r, 0, &sends, 10).is_empty());
        let arcs = own_ping_arcs(&r, 0, &sends, 12);
        assert_eq!(arcs[0].reached, vec![1]);
        assert!(arcs[0].missed.is_empty());
        assert_eq!(arcs[0].words, "help needed at Ember Flats");
        assert!(own_ping_arcs(&r, 1, &sends, 12).is_empty());
        assert!(own_ping_arcs(&r, 0, &sends, 11 + LINE_TICKS).is_empty());
        sends[0].ping_receipts[0].content["status"] = serde_json::json!("channel_closed");
        assert!(own_ping_arcs(&r, 0, &sends, 12).is_empty());
    }

    #[test]
    fn helmet_captions_clear_the_crew_panel_and_the_station_sign() {
        let crew = Rect::new(23., 580., 319., 697.);
        let sign = Rect::new(580., 193., 743., 307.);
        let top = Rect::new(23., 22., 322., 114.);
        let taken = [crew, sign, top];
        let caption = |x, y| {
            helmet_label(
                Rect::from_center_size(Vec2::new(x, y), Vec2::new(140., TAG_ROW)),
                &taken,
            )
        };
        assert!(caption(222., 610.).max.y < crew.min.y);
        assert!(caption(635., 240.).max.y < sign.min.y);
        assert!(caption(182., 50.).min.y > top.max.y);
        assert_eq!(caption(412., -10.).min.y, 0.0);
        assert_eq!(caption(412., 380.).center(), Vec2::new(412., 380.));
    }

    #[test]
    fn a_crowd_at_the_station_reads_as_one_list() {
        let tag = |x: f32, y: f32, w: f32| Rect::new(x - w / 2.0, y - TAG_ROW, x + w / 2.0, y);
        // Three over each other at the dome, out of crew order, and one apart.
        let wants = [
            (3, tag(500.0, 310.0, 190.0)),
            (1, tag(520.0, 300.0, 70.0)),
            (2, tag(610.0, 320.0, 90.0)),
            (0, tag(900.0, 300.0, 80.0)),
        ];
        let sign = Rect::new(400.0, 210.0, 700.0, 236.0);
        let spots = map_tags(&wants, &[sign], &[], 720.0, 34.0);
        assert_eq!((spots[3].rect, spots[3].listed), (wants[3].1, false));
        // One left edge and one width, top to bottom in crew order.
        let rows = [1, 2, 0].map(|i| spots[i]);
        assert!(rows.iter().all(|r| r.listed && r.rect.width() == 190.0));
        for pair in rows.windows(2) {
            assert_eq!(pair[0].rect.min.x, pair[1].rect.min.x);
            assert_eq!(pair[0].rect.max.y, pair[1].rect.min.y);
        }
        for row in rows {
            assert!(row.rect.intersect(sign).is_empty());
        }
        // The list needs 78 px over the helmets and has 64, and going above the
        // sign would leave its people behind. It moves under them as a whole.
        assert_eq!(rows[0].rect.min.y, 320.0 + 34.0);
        // A row that only reaches a neighbor once it is in a list joins it.
        let wants = [
            (1, tag(100.0, 300.0, 60.0)),
            (2, tag(130.0, 300.0, 60.0)),
            (3, tag(110.0, 260.0, 60.0)),
        ];
        assert!(
            map_tags(&wants, &[], &[], 720.0, 34.0)
                .iter()
                .all(|s| s.listed)
        );
    }

    #[test]
    fn a_tag_goes_above_or_below_its_people_whichever_is_nearer() {
        let want = [(1, Rect::new(450.0, 334.0, 550.0, 360.0))];
        let place = |taken: &[Rect], panels: &[Rect], floor| {
            map_tags(&want, taken, panels, floor, 34.0)[0].rect
        };
        let label = |top: f32, bottom: f32| Rect::new(480.0, top, 600.0, bottom);
        let feet = 360.0 + 34.0;
        assert_eq!(place(&[], &[], 720.0), want[0].1);
        // A tall stack overhead would push the tag up to the next site.
        let tall = label(250.0, 350.0);
        assert_eq!(place(&[tall], &[], 720.0).min.y, feet);
        // A low label costs less to clear than one that is under the feet.
        let low = [label(340.0, 350.0), label(390.0, 440.0)];
        assert_eq!(place(&low, &[], 720.0).max.y, 338.0);
        // Neither the guide line at the top nor the window's edge will do.
        let guide = Rect::new(400.0, 0.0, 700.0, 350.0);
        assert_eq!(place(&[], &[guide], 720.0).min.y, feet);
        assert!(place(&[tall], &[], 400.0).max.y < tall.min.y);
        // One of the crew has walked ahead. The list stays with the rest.
        let wants = [203.0, 222.0, 224.0, 226.0]
            .map(|y| Rect::new(450.0, y - 26.0, 550.0, y))
            .into_iter()
            .enumerate()
            .collect::<Vec<_>>();
        let taken = [label(185.0, 195.0), label(240.0, 269.0)];
        let spots = map_tags(&wants, &taken, &[], 720.0, 20.0);
        assert_eq!(spots[0].rect.min.y, 271.0);
    }

    #[test]
    fn tags_keep_off_the_guide_line() {
        use bevy::ecs::system::RunSystemOnce;
        let mut world = World::new();
        let node = || {
            (
                ComputedNode {
                    size: Vec2::new(400.0, 40.0),
                    inverse_scale_factor: 1.0,
                    ..default()
                },
                bevy::ui::UiGlobalTransform::default(),
                InheritedVisibility::VISIBLE,
            )
        };
        world.spawn((node(), KeepClear));
        world.spawn(node());
        let found = world.run_system_once(|labels: MapLabels| labels.panels().len());
        assert_eq!(found.unwrap(), 1);
    }

    #[test]
    fn a_tag_rises_above_every_label_it_would_cover() {
        let row = |x: f32, y: f32| Rect::from_center_size(Vec2::new(x, y), Vec2::new(80.0, 20.0));
        let placed = [row(0.0, 0.0), row(30.0, -22.0), row(300.0, 0.0)];
        let up = clear_above(row(10.0, 5.0), &placed);
        assert!(placed.iter().all(|r| r.intersect(up).is_empty()));
        assert_eq!((up.center().x, up.max.y), (10.0, -34.0));
        let down = clear_below(row(10.0, 5.0), &placed);
        assert!(placed.iter().all(|r| r.intersect(down).is_empty()));
        assert!(down.min.y > 10.0);
        // One in the clear stays where its scientist is.
        assert_eq!(clear_above(row(150.0, 0.0), &placed), row(150.0, 0.0));
    }

    #[test]
    fn first_person_names_everyone_and_isometric_names_seat_teammates() {
        assert!(tag_named(true, None, 0));
        assert!(tag_named(true, Some(0), 1));
        assert!(
            !tag_named(false, None, 1),
            "a replay's Team panel names them"
        );
        assert!(tag_named(false, Some(0), 1));
        assert!(
            !tag_named(false, Some(0), 0),
            "the seat's card names its own"
        );
    }

    /// Three scientists on a line: 0 at the origin, 1 at x 100, 2 at x
    /// -500. At tick 10, 0 sends to everyone; 1 and 2 receive it.
    fn sends_world() -> Replay {
        let mut r = world();
        r.register::<FrameSends>();
        let at = |x: f32| AgentFrame {
            x: Some(x),
            y: Some(0.0),
            ..default()
        };
        for tick in 0..=40u64 {
            let messages = if tick == 10 {
                vec![crate::sidecar::MessageRow {
                    agent: 0,
                    tick: 10,
                    seq: 0,
                    target: serde_json::json!("Broadcast"),
                    payload: None,
                    content: serde_json::json!({"kind": "sighting", "zone": 2}),
                    cost: Some(2),
                    status: Some("delivered".into()),
                    delivered_to: Some(vec![1, 2]),
                    injected: false,
                }]
            } else {
                Vec::new()
            };
            r.push_frame(Frame {
                tick,
                agents: vec![at(0.0), at(100.0), at(-500.0)],
                messages,
                ..default()
            });
        }
        r
    }

    fn ribbon_app(fogged: bool) -> (App, Handle<Mesh>, Entity) {
        use crate::camera::CameraMode;
        use crate::overlay_fog::FogView;
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .init_resource::<Assets<Mesh>>()
            .insert_resource(ReplayRes(sends_world()))
            .insert_resource(Playback {
                tick: 30.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .insert_resource(CameraRig::new(
                CameraMode::Ego,
                crate::camera::FOLLOW_ZOOM,
                false,
            ))
            .insert_resource(Focus::Scientist(0))
            .insert_resource(FogView {
                on: fogged,
                focus: Some(0),
                dimmed_agents: if fogged {
                    std::collections::HashSet::from([2])
                } else {
                    default()
                },
                ..default()
            })
            .add_systems(Update, draw_arcs);
        app.world_mut().spawn((
            Camera::default(),
            Transform::from_xyz(0.0, 16.0, 0.0),
            IsoCamera,
        ));
        for (k, x) in [(0, 0.0), (1, 100.0), (2, -500.0)] {
            // update_world hides an out-of-view suit but keeps it at its
            // true place.
            let vis = if fogged && k == 2 {
                Visibility::Hidden
            } else {
                Visibility::Inherited
            };
            app.world_mut().spawn((
                IsoAgent::for_test(k),
                Transform::from_xyz(x, 0.0, 0.0).with_scale(Vec3::splat(SCIENTIST_ROOT_SCALE)),
                vis,
            ));
        }
        let mesh = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .add(hidden_marker_mesh());
        let entity = app
            .world_mut()
            .spawn((ArcRibbon, Mesh3d(mesh.clone()), Visibility::Hidden))
            .id();
        (app, mesh, entity)
    }

    /// The first-person arc system at tick 30, riding scientist 0,
    /// with scientist 2 out of its view when `fogged`.
    fn ribbon_xs(fogged: bool) -> Vec<f32> {
        let (mut app, mesh, _) = ribbon_app(fogged);
        app.update();
        let meshes = app.world().resource::<Assets<Mesh>>();
        match meshes
            .get(&mesh)
            .unwrap()
            .attribute(Mesh::ATTRIBUTE_POSITION)
        {
            Some(bevy::mesh::VertexAttributeValues::Float32x3(v)) => {
                v.iter().map(|p| p[0]).collect()
            }
            _ => Vec::new(),
        }
    }

    #[test]
    fn expired_ribbons_hide_without_uploading_empty_buffers() {
        use crate::camera::CameraMode;
        let (mut app, handle, entity) = ribbon_app(false);
        let initial = app.world().resource::<Assets<Mesh>>().get(&handle).unwrap();
        assert_eq!(initial.count_vertices(), 3);
        assert_eq!(initial.indices().unwrap().len(), 3);
        let Some(bevy::mesh::VertexAttributeValues::Float32x4(colors)) =
            initial.attribute(Mesh::ATTRIBUTE_COLOR)
        else {
            panic!("missing colors")
        };
        assert!(colors.iter().all(|c| c[3] == 0.0));

        app.update();
        let live_vertices = app
            .world()
            .resource::<Assets<Mesh>>()
            .get(&handle)
            .unwrap()
            .count_vertices();
        assert!(live_vertices > 3);
        assert_eq!(
            app.world().get::<Visibility>(entity),
            Some(&Visibility::Inherited)
        );
        // Expiry and an isometric switch both hide the previous geometry.
        app.world_mut().resource_mut::<Playback>().tick = 10_000.0;
        for _ in 0..3 {
            app.update();
        }
        assert_eq!(
            app.world().get::<Visibility>(entity),
            Some(&Visibility::Hidden)
        );
        assert_eq!(
            app.world()
                .resource::<Assets<Mesh>>()
                .get(&handle)
                .unwrap()
                .count_vertices(),
            live_vertices
        );
        app.world_mut().resource_mut::<Playback>().tick = 30.0;
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Full;
        app.update();
        assert_eq!(
            app.world().get::<Visibility>(entity),
            Some(&Visibility::Hidden)
        );
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Ego;
        app.update();
        assert_eq!(
            app.world().get::<Visibility>(entity),
            Some(&Visibility::Inherited)
        );
        assert!(
            app.world()
                .resource::<Assets<Mesh>>()
                .get(&handle)
                .unwrap()
                .count_vertices()
                > 3
        );
    }

    #[test]
    fn a_teammate_out_of_view_gets_no_ribbon() {
        let open = ribbon_xs(false);
        assert!(open.iter().any(|&x| x < -100.0), "both recipients drawn");
        let fogged = ribbon_xs(true);
        assert!(!fogged.is_empty(), "the teammate in view still gets one");
        assert!(
            fogged.iter().all(|&x| x > -5.0),
            "no vertex reaches toward the hidden teammate: {:?}",
            fogged.iter().cloned().fold(f32::MAX, f32::min)
        );
    }

    #[test]
    fn a_send_not_about_the_focus_dims_and_has_no_caption() {
        let r = sends_world();
        let list = arcs(&r, None, 30);
        let chest = |k: usize| Some(Vec3::new([0.0, 100.0, -500.0][k], 10.0, 0.0));
        let eye = Vec3::new(0.0, 16.0, 50.0);
        let about = build_ribbons(&list, &chest, eye, 30.0, 60.0, Some(1));
        let other = build_ribbons(&list, &chest, eye, 30.0, 60.0, Some(5));
        assert!(about.label.is_some());
        assert!(other.label.is_none());
        let top = |m: &RibbonMesh| m.colors.iter().map(|c| c[3]).fold(0.0, f32::max);
        assert!(top(&other) < top(&about) * 0.2, "dimmed like the 2D lines");
        // A focus the send was meant for but missed sees the broken arc,
        // not what was said.
        let mut missed = list.clone();
        missed[0].reached.retain(|&k| k != 1);
        missed[0].missed.push(1);
        let at_missed = build_ribbons(&missed, &chest, eye, 30.0, 60.0, Some(1));
        assert!(!at_missed.indices.is_empty(), "the broken arc still draws");
        assert!(at_missed.label.is_none());
    }

    /// A world-only capture hides the ribbon even on a frame the arc
    /// system shows it, as it hides the tags.
    #[test]
    fn world_only_hides_the_ribbon_and_the_tags() {
        type WorldOnlyMarks = Or<(With<ArcRibbon>, With<IntentTag>)>;
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .add_plugins(crate::devtools::WorldOnlyPlugin)
            .add_systems(
                PostUpdate,
                (|mut q: Query<&mut Visibility, WorldOnlyMarks>| {
                    for mut v in &mut q {
                        *v = Visibility::Inherited;
                    }
                })
                .in_set(IntentSystems),
            );
        let ribbon = app.world_mut().spawn((ArcRibbon, Visibility::Hidden)).id();
        let tag = app
            .world_mut()
            .spawn((IntentTag(1), Node::default(), Visibility::Hidden))
            .id();
        app.update();
        assert_eq!(
            app.world().get::<Visibility>(ribbon),
            Some(&Visibility::Hidden)
        );
        assert_eq!(
            app.world().get::<Visibility>(tag),
            Some(&Visibility::Hidden)
        );
    }

    #[test]
    fn seat_arcs_name_zones_from_inbox_entries_and_radio_payloads() {
        use crate::seat::state::Received;
        let r = world();
        let got = vec![
            Received {
                tick: 100,
                from: 1,
                content: serde_json::json!({"tick": 100, "from": 1, "kind": "claim",
                    "zone": 2, "resource_type": "cryo_crystal", "eta_ticks": 160}),
            },
            Received {
                tick: 110,
                from: 2,
                content: serde_json::json!({"payload": {"ResourceSighting": {
                    "position": {"x": 96.0, "y": 4.0}, "resource_type": "GeothermalOre",
                    "quantity": 30.0}}}),
            },
            Received {
                tick: 120,
                from: 1,
                content: serde_json::json!({"payload": {"Note": {"text": "on my way"}}}),
            },
        ];
        let words: Vec<String> = arcs(&r, Some((0, &got)), 130)
            .into_iter()
            .map(|a| a.words)
            .collect();
        assert_eq!(
            words,
            vec![
                "heading to Ember Flats for cryo crystal",
                "geothermal ore at Ember Flats",
                "on my way",
            ]
        );
    }

    #[test]
    fn an_arc_grows_from_the_sender_then_fades() {
        assert_eq!(grown(0.0, 60.0), 0.0);
        assert!((grown(22.5, 60.0) - 0.5).abs() < 1e-6);
        assert_eq!(grown(60.0, 60.0), 1.0);
        assert_eq!(arc_alpha(-1.0), 0.0);
        assert_eq!(arc_alpha(10.0), 1.0);
        assert!(arc_alpha(LINE_TICKS as f32 - 10.0) < 0.25);
        assert_eq!(arc_alpha(LINE_TICKS as f32), 0.0);
        let (a, b) = (Vec3::ZERO, Vec3::new(100.0, 0.0, 0.0));
        assert_eq!(arc_point(a, b, 0.0), a);
        assert_eq!(arc_point(a, b, 1.0), b);
        assert!(arc_point(a, b, 0.5).y > 8.0, "the arc rises between them");
    }

    #[test]
    fn a_broken_ribbon_draws_half_its_segments() {
        let mut p = Vec::new();
        let mut c = Vec::new();
        let mut i = Vec::new();
        let ends = (
            Vec3::ZERO,
            Vec3::new(100.0, 0.0, 0.0),
            Vec3::new(50.0, 10.0, -80.0),
        );
        ribbon_strip(&mut p, &mut c, &mut i, ends, 1.0, false, |_| [1.0; 4]);
        let whole = i.len();
        assert_eq!(whole, ARC_SEGMENTS * 6);
        let (mut p2, mut c2, mut i2) = (Vec::new(), Vec::new(), Vec::new());
        ribbon_strip(&mut p2, &mut c2, &mut i2, ends, 1.0, true, |_| [1.0; 4]);
        assert_eq!(i2.len(), whole / 2);
        // Half grown: half the segments.
        let (mut p3, mut c3, mut i3) = (Vec::new(), Vec::new(), Vec::new());
        ribbon_strip(&mut p3, &mut c3, &mut i3, ends, 0.5, false, |_| [1.0; 4]);
        assert_eq!(i3.len(), whole / 2);
        assert_eq!(p.len(), c.len());
    }
}
