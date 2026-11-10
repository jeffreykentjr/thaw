//! Pings in the world (`docs/play/pings.md`, "Viewer display"): a received
//! ping draws a ground ring at its point, or at its zone's center when it
//! carries none, with its kind as one world-marker caption ("DANGER").
//!
//! The ring follows the art bible's ring beat (section 8): it grows in over
//! 250 ms, holds, eases out over 400 ms to a faint ring, and stays faint
//! until the message's 240 ticks are up (`overlay_messages::LINE_TICKS`),
//! then fades. A danger ping runs amber to red, as a threat telegraph does;
//! the others take the sender's role color. Every step is a function of
//! the replay tick and the episode's tick rate, never of wall time.
//!
//! The ring is a 3D mesh, so it draws in the isometric cameras and in first
//! person alike; the caption is a UI node placed by projecting the ring
//! through the world camera, as the intent tags are (`intent.rs`).
//!
//! What draws follows the arcs' rules. A replay or a live stream draws the
//! delivered pings its frames carry; with a scientist in focus, a ping that
//! neither came from it nor reached it dims. A seat draws only the pings
//! that reached it (`SeatState::received`) and the ones it sent itself
//! (`SeatState::sends`), and places one at a point only when the message
//! carries that point: the sim leaves the point out for a recipient that
//! cannot see it. A world-only capture hides rings and captions with the
//! HUD (`devtools::WorldOnlyPlugin`).

use bevy::light::NotShadowCaster;
use bevy::mesh::Indices;
use bevy::prelude::*;
use serde_json::Value;

use crate::art::{iso_surface::visible_ground_height, regions};
use crate::camera::IsoCamera;
use crate::focus::Focus;
use crate::intent::IntentSystems;
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::overlay_messages::{Fate, FrameSends, LINE_TICKS, fate};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use crate::ui::tokens::color as tok;
use crate::ui::words;

/// The closed ping vocabulary, as the wire names it (thaw-protocol
/// `PingKind`). Anything else is never drawn.
pub const KINDS: [&str; 6] = ["look", "go", "help", "danger", "done", "no"];

/// A ping to draw.
#[derive(Debug, Clone, PartialEq)]
pub struct PingMark {
    pub from: usize,
    pub tick: u64,
    /// One of `KINDS`.
    pub kind: String,
    pub zone: Option<u32>,
    /// The point it was placed on, when the view was told it.
    pub at: Option<Vec2>,
    /// The scientists it is about: its sender and whoever it reached.
    pub about: Vec<usize>,
}

/// A ping's kind, zone and point from a message as a view holds it: a
/// payload `{"Ping": {...}}`, a seat's radio record `{"payload": {"Ping":
/// {...}}}`, or a seat inbox entry or send whose kind is "ping" with the
/// vocabulary word in `ping` (or `ping_kind`), its zone in `zone` (or
/// `zone_id`) and its point in `position` (or `x` and `y`).
pub fn ping_of(value: &Value) -> Option<(String, Option<u32>, Option<Vec2>)> {
    let body = value
        .get("Ping")
        .or_else(|| value.get("payload").and_then(|p| p.get("Ping")));
    let (kind, fields) = match body {
        Some(b) => (b.get("kind")?.as_str()?, b),
        None => {
            let tag = value.get("kind")?.as_str()?;
            if !tag.eq_ignore_ascii_case("ping") {
                return None;
            }
            let word = value
                .get("ping")
                .or_else(|| value.get("ping_kind"))?
                .as_str()?;
            (word, value)
        }
    };
    let kind = kind.to_ascii_lowercase();
    if !KINDS.contains(&kind.as_str()) {
        return None;
    }
    let zone = fields
        .get("zone_id")
        .or_else(|| fields.get("zone"))
        .and_then(Value::as_u64)
        .map(|z| z as u32);
    let xy = |v: &Value| {
        Some(Vec2::new(
            v.get("x")?.as_f64()? as f32,
            v.get("y")?.as_f64()? as f32,
        ))
    };
    let at = fields
        .get("position")
        .filter(|p| !p.is_null())
        .and_then(xy)
        .or_else(|| xy(fields));
    Some((kind, zone, at))
}

/// The pings up at `now`, oldest first. In a seat, `(seat, received,
/// sends)`: only the pings that reached it and those it sent. Otherwise the
/// model's delivered sends.
pub fn marks(
    replay: &Replay,
    seat: Option<(
        usize,
        &[crate::seat::state::Received],
        &[crate::seat::state::SentCall],
    )>,
    now: u64,
) -> Vec<PingMark> {
    let from = now.saturating_sub(LINE_TICKS - 1);
    let mut out: Vec<PingMark> = Vec::new();
    if let Some((me, received, sends)) = seat {
        for r in received
            .iter()
            .filter(|r| (from..=now).contains(&r.tick) && r.from as usize != me)
        {
            if let Some((kind, zone, at)) = ping_of(&r.content) {
                out.push(PingMark {
                    from: r.from as usize,
                    tick: r.tick,
                    kind,
                    zone,
                    at,
                    about: vec![r.from as usize, me],
                });
            }
        }
        for s in sends.iter().filter(|s| s.from as usize == me) {
            let Some(known) = s.ping_receipt_at(now) else {
                continue;
            };
            let tick = known.observed_tick;
            let receipt = &known.content;
            if !(from..=now).contains(&tick)
                || receipt.get("status").and_then(Value::as_str) != Some("delivered")
            {
                continue;
            }
            if let Some((kind, zone, at)) = ping_of(&s.arguments) {
                out.push(PingMark {
                    from: me,
                    tick,
                    kind,
                    zone,
                    at,
                    about: vec![me],
                });
            }
        }
    } else if let Some(table) = replay.table::<FrameSends>().map(|t| &t.table) {
        for m in table.in_range(from..=now) {
            if fate(m.status.as_deref()) != Fate::Delivered {
                continue;
            }
            let Some((kind, zone, at)) = m.payload.as_ref().and_then(ping_of) else {
                continue;
            };
            let mut about = vec![m.agent];
            about.extend(m.delivered_to.iter().flatten().copied());
            out.push(PingMark {
                from: m.agent,
                tick: m.tick,
                kind,
                zone,
                at,
                about,
            });
        }
    }
    out.sort_by_key(|p| p.tick);
    out
}

/// Where a ping sits on the map: its point, else its zone's center.
pub fn ping_place(replay: &Replay, mark: &PingMark) -> Option<Vec2> {
    mark.at.or_else(|| {
        let z = mark.zone?;
        replay
            .map
            .zones
            .iter()
            .find(|zone| zone.id == z)
            .map(|zone| Vec2::new(zone.x, zone.y))
    })
}

/// A ping in player words: "danger at Ember Flats", "going to Ember
/// Flats". The zone is named, never shown by id.
pub fn ping_words(kind: &str, zone: Option<&str>) -> String {
    let at = |lead: &str| match zone {
        Some(z) => format!("{lead} {z}"),
        None => lead
            .trim_end_matches(" at")
            .trim_end_matches(" to")
            .to_string(),
    };
    match kind {
        "look" => at("look at"),
        "go" => at("going to"),
        "help" => at("help needed at"),
        "danger" => at("danger at"),
        "done" => at("done at"),
        "no" => match zone {
            Some(z) => format!("keep away from {z}"),
            None => "keep away".into(),
        },
        other => other.to_string(),
    }
}

/// Seconds of the ring beat: in, hold, out (art bible section 8).
const BEAT_IN: f32 = 0.25;
const BEAT_HOLD: f32 = 0.6;
const BEAT_OUT: f32 = 0.4;
/// The faint ring's opacity, after the beat.
const FAINT: f32 = 0.3;
/// Ticks over which the faint ring fades out before `LINE_TICKS`.
const TAIL_TICKS: f32 = 40.0;

/// The ring's scale (of its full radius) and opacity `age` ticks after the
/// ping, at `rate` ticks a second, or None when it is not up.
pub fn ring_beat(age: f32, rate: f32) -> Option<(f32, f32)> {
    let life = LINE_TICKS as f32;
    if !(0.0..life).contains(&age) {
        return None;
    }
    let s = age / rate.max(1.0);
    let ease_out = |x: f32| 1.0 - (1.0 - x.clamp(0.0, 1.0)).powi(2);
    let (scale, alpha) = if s < BEAT_IN {
        let u = ease_out(s / BEAT_IN);
        (0.4 + 0.6 * u, u)
    } else if s < BEAT_IN + BEAT_HOLD {
        (1.0, 1.0)
    } else if s < BEAT_IN + BEAT_HOLD + BEAT_OUT {
        let u = (s - BEAT_IN - BEAT_HOLD) / BEAT_OUT;
        (1.0, 1.0 - (1.0 - FAINT) * ease_out(u))
    } else {
        (1.0, FAINT)
    };
    let tail = ((life - age) / TAIL_TICKS).clamp(0.0, 1.0);
    Some((scale, alpha * tail))
}

/// The ring's radius and band width at full scale, world units (about two
/// thirds of a scientist's height across).
const RING_RADIUS: f32 = 12.0;
const RING_BAND: f32 = 2.4;
const RING_SEGMENTS: usize = 48;
/// The ring sits this far over the ground (art bible: terrain + 0.05).
const RING_LIFT: f32 = 0.05;
/// The caption floats this far over the ring, world units.
const CAPTION_LIFT: f32 = 6.0;

/// A ping's color at `u` of its beat (0 to 1): danger amber to red, the
/// others its sender's role color.
pub fn ping_color(mark: &PingMark, u: f32) -> Color {
    if mark.kind == "danger" {
        crate::fx::decals::threat_color(u)
    } else {
        palette::agent_color(mark.from)
    }
}

/// Add one flat ring around `center` to a mesh's buffers.
pub fn ring_strip(
    positions: &mut Vec<[f32; 3]>,
    colors: &mut Vec<[f32; 4]>,
    indices: &mut Vec<u32>,
    center: Vec3,
    radius: f32,
    band: f32,
    color: [f32; 4],
) {
    let base = positions.len() as u32;
    for i in 0..=RING_SEGMENTS {
        let a = i as f32 / RING_SEGMENTS as f32 * std::f32::consts::TAU;
        let d = Vec3::new(a.cos(), 0.0, a.sin());
        positions.push((center + d * (radius - band * 0.5)).to_array());
        positions.push((center + d * (radius + band * 0.5)).to_array());
        colors.push(color);
        colors.push(color);
    }
    for i in 0..RING_SEGMENTS as u32 {
        let k = base + i * 2;
        indices.extend_from_slice(&[k, k + 1, k + 2, k + 1, k + 3, k + 2]);
    }
}

/// The ring mesh of every ping up, rebuilt each frame. A world-only capture
/// hides it with the HUD.
#[derive(Component)]
pub struct PingRings;

/// One pooled ping caption: a fixed box whose bottom center sits over its
/// ring, holding a dim chip with the kind.
#[derive(Component)]
struct PingCaption(usize);

#[derive(Component)]
struct PingCaptionChip(usize);

#[derive(Component)]
struct PingCaptionText(usize);

/// Captions drawn at once; older pings past this keep only their ring.
const CAPTIONS: usize = 4;
/// The caption box, in node units (the intent tags' box).
const BOX: Vec2 = Vec2::new(640.0, 80.0);
const PLATE: Color = Color::srgba(10.0 / 255.0, 18.0 / 255.0, 28.0 / 255.0, 0.62);

pub struct PingsPlugin;

impl Plugin for PingsPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(ViewState::Ready), spawn_pings)
            .add_systems(
                PostUpdate,
                draw_pings
                    .in_set(IntentSystems)
                    .after(bevy::camera::CameraUpdateSystems)
                    .before(bevy::ui::UiSystems::Prepare)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

fn spawn_pings(
    mut commands: Commands,
    fonts: Option<Res<crate::ui::UiFonts>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let font = match &fonts {
        Some(f) => f.font(crate::ui::Face::Caption, 14.0),
        None => TextFont::from_font_size(14.0),
    };
    for i in 0..CAPTIONS {
        commands.spawn((
            scope.clone(),
            PingCaption(i),
            Node {
                position_type: PositionType::Absolute,
                width: Val::Px(BOX.x),
                height: Val::Px(BOX.y),
                flex_direction: FlexDirection::Column,
                justify_content: JustifyContent::FlexEnd,
                align_items: AlignItems::Center,
                ..default()
            },
            GlobalZIndex(-5),
            Visibility::Hidden,
            children![(
                Node {
                    padding: UiRect::axes(Val::Px(7.0), Val::Px(3.0)),
                    border_radius: BorderRadius::all(Val::Px(3.0)),
                    ..default()
                },
                BackgroundColor(PLATE),
                PingCaptionChip(i),
                children![(
                    Text::new(""),
                    font.clone(),
                    bevy::text::LetterSpacing::Rem(0.14),
                    TextColor(tok::INK),
                    TextShadow {
                        offset: Vec2::new(1.0, 1.0),
                        color: Color::srgba(0.0, 0.0, 0.0, 0.65),
                    },
                    PingCaptionText(i),
                )],
            )],
        ));
    }
    commands.spawn((
        scope,
        PingRings,
        Mesh3d(meshes.add(crate::intent::hidden_marker_mesh())),
        MeshMaterial3d(materials.add(StandardMaterial {
            base_color: Color::WHITE,
            unlit: true,
            alpha_mode: AlphaMode::Blend,
            cull_mode: None,
            double_sided: true,
            depth_bias: 50.0,
            ..default()
        })),
        Transform::IDENTITY,
        NotShadowCaster,
        Visibility::Hidden,
    ));
}

/// The rings to draw: (mark, center, scale, alpha, beat share) for each
/// ping up whose place the view knows.
pub fn ring_states(
    replay: &Replay,
    list: &[PingMark],
    tick: f32,
    rate: f32,
    focus: Option<usize>,
) -> Vec<(PingMark, Vec2, f32, f32, f32)> {
    let beat = BEAT_IN + BEAT_HOLD + BEAT_OUT;
    list.iter()
        .filter_map(|m| {
            let at = ping_place(replay, m)?;
            let age = tick - m.tick as f32;
            let (scale, alpha) = ring_beat(age, rate)?;
            let dim = match focus {
                Some(k) if !m.about.contains(&k) => crate::overlay_fog::perceived(0.35),
                _ => 1.0,
            };
            let u = (age / rate.max(1.0) / beat).clamp(0.0, 1.0);
            Some((m.clone(), at, scale, alpha * dim, u))
        })
        .collect()
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn draw_pings(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    seat: Option<Res<crate::seat::SeatRes>>,
    focus: Option<Res<Focus>>,
    fog: Option<Res<FogView>>,
    camera: Query<(&Camera, &Transform), With<IsoCamera>>,
    mut rings: Query<(&Mesh3d, &mut Visibility), With<PingRings>>,
    mut captions: Query<(&PingCaption, &mut Node, &mut Visibility), Without<PingRings>>,
    mut chips: Query<(&PingCaptionChip, &mut BackgroundColor)>,
    mut texts: Query<(&PingCaptionText, &mut Text, &mut TextColor)>,
    mut meshes: ResMut<Assets<Mesh>>,
    ui_scale: Option<Res<UiScale>>,
) {
    let now = pb.tick.max(0.0) as u64;
    let seat_view = seat.as_deref().and_then(|s| {
        Some((
            s.seat()? as usize,
            s.received.as_slice(),
            s.sends.as_slice(),
        ))
    });
    let list = marks(&replay, seat_view, now);
    let rate = replay.episode.tick_rate.unwrap_or(words::DEFAULT_TICK_RATE);
    let states = ring_states(
        &replay,
        &list,
        pb.tick,
        rate,
        focus.as_deref().and_then(|f| f.scientist()),
    );
    let fog = fog.as_deref().cloned().unwrap_or_default();
    let known: Vec<_> = regions::regions(&replay)
        .into_iter()
        .filter(|region| regions::region_known(&fog, region.zone))
        .collect();
    let ground = |p: Vec2| Vec3::new(p.x, visible_ground_height(p, &known, &replay), p.y);
    let mut positions: Vec<[f32; 3]> = Vec::new();
    let mut colors: Vec<[f32; 4]> = Vec::new();
    let mut indices: Vec<u32> = Vec::new();
    for (mark, at, scale, alpha, u) in &states {
        let c = ping_color(mark, *u).to_linear();
        ring_strip(
            &mut positions,
            &mut colors,
            &mut indices,
            ground(*at) + Vec3::Y * RING_LIFT,
            RING_RADIUS * scale,
            RING_BAND,
            [c.red, c.green, c.blue, *alpha],
        );
    }
    for (handle, mut vis) in &mut rings {
        let want = if indices.is_empty() {
            Visibility::Hidden
        } else {
            Visibility::Inherited
        };
        // Keep a valid mesh when a ping expires; visibility removes it.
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

    // Captions for the newest pings, projected over their rings.
    let ui = ui_scale.map_or(1.0, |s| s.0).max(0.1);
    let cam = camera
        .single()
        .ok()
        .map(|(c, t)| (c, GlobalTransform::from(*t)));
    let mut shown: Vec<(Vec2, String, Color, f32)> = states
        .iter()
        .rev()
        .filter_map(|(mark, at, _, alpha, u)| {
            let (c, t) = cam.as_ref()?;
            let p = ground(*at) + Vec3::Y * CAPTION_LIFT;
            let v = c.world_to_viewport(t, p).ok()?;
            let rect = c.logical_viewport_rect()?;
            let q = v + rect.min;
            if !rect.inflate(-4.0).contains(q) {
                return None;
            }
            Some((q, mark.kind.to_uppercase(), ping_color(mark, *u), *alpha))
        })
        .take(CAPTIONS)
        .collect();
    // Pings on one spot stack their captions, the newest lowest, rather
    // than overprint. Sizes are estimated from the text, so the stacking is
    // a function of the text, in window pixels.
    let mut placed: Vec<Rect> = Vec::new();
    for (q, word, ..) in &mut shown {
        let size = Vec2::new(word.chars().count() as f32 * 9.4 + 14.0, 24.0) * ui;
        let mut rect = Rect::from_center_size(*q - Vec2::Y * size.y * 0.5, size);
        for _ in 0..CAPTIONS {
            match placed.iter().find(|r| !r.intersect(rect).is_empty()) {
                Some(r) => {
                    let up = rect.max.y - r.min.y + 2.0;
                    rect = Rect::from_corners(rect.min - Vec2::Y * up, rect.max - Vec2::Y * up);
                }
                None => break,
            }
        }
        placed.push(rect);
        *q = Vec2::new(rect.center().x, rect.max.y);
    }
    for (slot, mut node, mut vis) in &mut captions {
        match shown.get(slot.0) {
            Some((q, ..)) => {
                node.left = Val::Px(q.x / ui - BOX.x * 0.5);
                node.top = Val::Px(q.y / ui - BOX.y);
                if *vis != Visibility::Inherited {
                    *vis = Visibility::Inherited;
                }
            }
            None => {
                if *vis != Visibility::Hidden {
                    *vis = Visibility::Hidden;
                }
            }
        }
    }
    for (slot, mut fill) in &mut chips {
        if let Some((_, _, _, alpha)) = shown.get(slot.0) {
            fill.0 = PLATE.with_alpha(PLATE.alpha() * alpha);
        }
    }
    for (slot, mut text, mut color) in &mut texts {
        if let Some((_, word, c, alpha)) = shown.get(slot.0) {
            if text.0 != *word {
                text.0 = word.clone();
            }
            color.0 = c.with_alpha(*alpha);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, Frame, Zone};
    use crate::seat::state::{Received, SentCall};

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
        r
    }

    fn sent(tick: u64, payload: Value, status: &str, to: Vec<usize>) -> crate::sidecar::MessageRow {
        crate::sidecar::MessageRow {
            agent: 0,
            tick,
            seq: 0,
            target: serde_json::json!("Broadcast"),
            payload: Some(payload),
            content: serde_json::json!({"kind": "ping", "zone": 2}),
            cost: Some(1),
            status: Some(status.into()),
            delivered_to: Some(to),
            injected: false,
        }
    }

    fn replay_with(rows: Vec<crate::sidecar::MessageRow>) -> Replay {
        let mut r = world();
        r.register::<FrameSends>();
        for tick in 0..=40u64 {
            let messages = rows.iter().filter(|m| m.tick == tick).cloned().collect();
            r.push_frame(Frame {
                tick,
                agents: vec![AgentFrame::default(); 3],
                messages,
                ..default()
            });
        }
        r
    }

    #[test]
    fn expired_pings_hide_without_uploading_empty_buffers() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .init_resource::<Assets<Mesh>>()
            .insert_resource(ReplayRes(replay_with(vec![sent(
                10,
                serde_json::json!({"Ping": {"kind": "danger", "zone_id": 2}}),
                "delivered",
                vec![1],
            )])))
            .insert_resource(Playback {
                tick: 0.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .add_systems(Update, draw_pings);
        let handle = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .add(crate::intent::hidden_marker_mesh());
        let entity = app
            .world_mut()
            .spawn((PingRings, Mesh3d(handle.clone()), Visibility::Hidden))
            .id();
        // The first empty frame must retain allocated buffers as well.
        app.update();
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
            3
        );
        app.world_mut().resource_mut::<Playback>().tick = 20.0;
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
        app.world_mut().resource_mut::<Playback>().tick = 20.0;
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
                .indices()
                .unwrap()
                .len()
                > 3
        );
    }

    #[test]
    fn a_ping_reads_from_every_shape_and_only_from_the_vocabulary() {
        let payload = serde_json::json!({"Ping": {"kind": "danger", "zone_id": 2,
            "position": {"x": 96.0, "y": 4.0}}});
        assert_eq!(
            ping_of(&payload),
            Some(("danger".into(), Some(2), Some(Vec2::new(96.0, 4.0))))
        );
        let radio = serde_json::json!({"payload": {"Ping": {"kind": "go", "zone_id": 2,
            "position": null}}});
        assert_eq!(ping_of(&radio), Some(("go".into(), Some(2), None)));
        let inbox = serde_json::json!({"tick": 5, "from": 1, "kind": "ping",
            "ping": "help", "zone": 2});
        assert_eq!(ping_of(&inbox), Some(("help".into(), Some(2), None)));
        let call = serde_json::json!({"kind": "ping", "ping": "look", "zone": 2,
            "x": 90.0, "y": 1.0});
        assert_eq!(
            ping_of(&call),
            Some(("look".into(), Some(2), Some(Vec2::new(90.0, 1.0))))
        );
        // Outside the vocabulary, or not a ping: nothing.
        assert_eq!(
            ping_of(&serde_json::json!({"Ping": {"kind": "run", "zone_id": 2}})),
            None
        );
        assert_eq!(
            ping_of(&serde_json::json!({"Note": {"text": "danger"}})),
            None
        );
        assert_eq!(
            ping_of(&serde_json::json!({"kind": "sighting", "zone": 2})),
            None
        );
    }

    #[test]
    fn the_ring_grows_holds_eases_out_and_fades_by_the_tick() {
        let rate = 60.0;
        let (s0, a0) = ring_beat(0.0, rate).unwrap();
        assert!(s0 < 0.5 && a0 < 0.05, "it starts small and clear");
        assert_eq!(ring_beat(0.25 * rate + 1.0, rate), Some((1.0, 1.0)));
        let (_, faint) = ring_beat(2.0 * rate, rate).unwrap();
        assert!((faint - FAINT).abs() < 1e-6, "faint after the beat");
        let (_, late) = ring_beat(LINE_TICKS as f32 - 5.0, rate).unwrap();
        assert!(late < faint, "fading at the end");
        assert_eq!(ring_beat(LINE_TICKS as f32, rate), None);
        assert_eq!(ring_beat(-1.0, rate), None);
        // A pure function of the tick: the same age gives the same ring.
        assert_eq!(ring_beat(37.5, rate), ring_beat(37.5, rate));
    }

    #[test]
    fn a_replay_draws_delivered_pings_and_dims_those_not_about_the_focus() {
        let r = replay_with(vec![
            sent(
                10,
                serde_json::json!({"Ping": {"kind": "danger", "zone_id": 2}}),
                "delivered",
                vec![1],
            ),
            sent(
                12,
                serde_json::json!({"Ping": {"kind": "go", "zone_id": 2}}),
                "no_bandwidth",
                vec![],
            ),
            sent(
                14,
                serde_json::json!({"Note": {"text": "hi"}}),
                "delivered",
                vec![1],
            ),
        ]);
        let list = marks(&r, None, 20);
        assert_eq!(list.len(), 1, "only the delivered ping");
        assert_eq!(list[0].about, vec![0, 1]);
        assert_eq!(
            ping_place(&r, &list[0]),
            Some(Vec2::new(100.0, 0.0)),
            "the zone center"
        );
        let about = ring_states(&r, &list, 20.0, 60.0, Some(1));
        let other = ring_states(&r, &list, 20.0, 60.0, Some(2));
        assert!(other[0].3 < about[0].3 * 0.2);
    }

    #[test]
    fn a_seat_draws_only_pings_that_reached_it_or_it_sent() {
        // The model holds a send table with a ping the seat never got.
        let r = replay_with(vec![sent(
            10,
            serde_json::json!({"Ping": {"kind": "danger", "zone_id": 2}}),
            "delivered",
            vec![2],
        )]);
        let received = vec![
            Received {
                tick: 12,
                from: 2,
                content: serde_json::json!({"payload": {"Ping": {"kind": "help",
                    "zone_id": 2, "position": null}}}),
            },
            Received {
                tick: 13,
                from: 2,
                content: serde_json::json!({"kind": "sighting", "zone": 2}),
            },
        ];
        let sends = vec![SentCall {
            turn_id: 1,
            from: 1,
            land_tick: 15,
            receipt_tick: Some(16),
            arguments: serde_json::json!({"kind": "ping", "ping": "go", "zone": 2}),
            ping_receipts: vec![crate::seat::state::PingReceipt {
                observed_tick: 15,
                content: serde_json::json!({"kind":"ping", "tick":15, "status":"delivered", "delivered_to":[2]}),
            }],
        }];
        let list = marks(&r, Some((1, &received, &sends)), 20);
        let kinds: Vec<(&str, usize)> = list.iter().map(|m| (m.kind.as_str(), m.from)).collect();
        assert_eq!(kinds, vec![("help", 2), ("go", 1)]);
        assert!(
            list.iter().all(|m| m.at.is_none()),
            "no point unless the message carried it"
        );
        assert!(marks(&r, Some((1, &[], &[])), 20).is_empty());
        assert!(marks(&r, Some((1, &[], &sends)), 14).is_empty());
        let mut refused = sends.clone();
        refused[0].ping_receipts[0].content =
            serde_json::json!({"tick":15, "kind":"ping", "status":"invalid_target"});
        assert!(marks(&r, Some((1, &[], &refused)), 20).is_empty());
        refused[0].ping_receipts.clear();
        assert!(marks(&r, Some((1, &[], &refused)), 20).is_empty());
        assert!(marks(&r, Some((2, &[], &sends)), 20).is_empty());
    }

    #[test]
    fn ping_words_name_zones_and_never_ids() {
        assert_eq!(
            ping_words("danger", Some("Ember Flats")),
            "danger at Ember Flats"
        );
        assert_eq!(
            ping_words("go", Some("Ember Flats")),
            "going to Ember Flats"
        );
        assert_eq!(
            ping_words("no", Some("Ember Flats")),
            "keep away from Ember Flats"
        );
        assert_eq!(ping_words("help", None), "help needed");
        for k in KINDS {
            let w = ping_words(k, Some("Zone 3"));
            assert!(!w.contains("zone "), "{w}");
        }
    }

    /// A world-only capture hides the rings even on a frame the ping system
    /// shows them.
    #[test]
    fn world_only_hides_the_rings_and_captions() {
        type WorldOnlyMarks = Or<(With<PingRings>, With<PingCaption>)>;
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
        let rings = app.world_mut().spawn((PingRings, Visibility::Hidden)).id();
        let caption = app
            .world_mut()
            .spawn((PingCaption(0), Node::default(), Visibility::Hidden))
            .id();
        app.update();
        assert_eq!(
            app.world().get::<Visibility>(rings),
            Some(&Visibility::Hidden)
        );
        assert_eq!(
            app.world().get::<Visibility>(caption),
            Some(&Visibility::Hidden)
        );
    }

    #[test]
    fn a_ring_is_a_flat_band_around_its_center() {
        let (mut p, mut c, mut i) = (Vec::new(), Vec::new(), Vec::new());
        ring_strip(
            &mut p,
            &mut c,
            &mut i,
            Vec3::new(5.0, 2.0, 5.0),
            10.0,
            2.0,
            [1.0; 4],
        );
        assert_eq!(i.len(), RING_SEGMENTS * 6);
        assert!(p.iter().all(|v| (v[1] - 2.0).abs() < 1e-6));
        let r: Vec<f32> = p
            .iter()
            .map(|v| Vec2::new(v[0] - 5.0, v[2] - 5.0).length())
            .collect();
        assert!(r.iter().all(|d| (9.0 - 1e-3..=11.0 + 1e-3).contains(d)));
    }
}
