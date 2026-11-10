//! Timeline bar: play button, speed, and a clickable, draggable scrub track.
//! In the art theme it reads as a slim scrubber: a rail with the played
//! part filled, the mission clock at both ends, and an icon for each
//! world event (fauna, disasters, failures, repels) at its time; a click on
//! an icon jumps there. With an analysis layer on (F, M, D and the rest),
//! the research track comes back: the sparkline
//! whose background is a sparkline that grows as frames arrive. B switches
//! the sparkline between base integrity and the lowest buffer fraction over
//! the three lanes. The marker rows over the track are `markers.rs`'s.
//!
//! Decision lanes (D, `docs/reboot/ui_design.md` section 2.3): with the
//! decisions layer on and a sidecar that has decisions, one lane per
//! scientist sits under the track, a tick per decision in the scientist's
//! color. A column with a command in it is drawn full height; one with only
//! waits (advance_ticks, wait_for, observe) short and faint. Gaps over
//! twice the median gap between the scientist's commands are marked by a
//! thin line in the warning color along the lane's top, so stalls stand
//! out. Hovering a tick names the call and its gap; a click jumps there
//! and focuses the scientist. The bar keeps its height: the lanes take the
//! space of its vertical padding.

use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::prelude::*;
use bevy::ui::RelativeCursorPosition;

use crate::focus::{Focus, Layers, TimelineBackground};
use crate::hud::{self, text};
use crate::inspector::call_text;
use crate::live::ViewState;
use crate::markers::{self, MarkerGrab, column};
use crate::overlay_decisions::{DecisionIndex, Lane};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use crate::sidecar::SidecarRes;
use crate::ui::tokens::color as ui_color;
use crate::ui::tokens::space as ui_space;
use crate::ui::widgets::Tooltip;
use crate::ui::{Face, UiIcon, UiKit, words};
use crate::view::{MARKER_INFO_HEIGHT, PANEL_WIDTH, TIMELINE_HEIGHT};

const SPARK_COLUMNS: usize = 240;
const LANES: [&str; 3] = ["thermal", "power", "biofilter"];

/// Scrub track height, and the bar's vertical padding without and with
/// the decision lanes.
const TRACK_H: f32 = 46.0;
const PAD_Y: f32 = 16.0;
const PAD_Y_LANES: f32 = 7.0;
/// Gap between the track and the lanes, and between lanes.
const LANE_GAP: f32 = 3.0;
const LANE_ROW_GAP: f32 = 1.0;
/// A lane's height with up to three scientists; more share the space.
const LANE_H: f32 = 6.0;
/// How far from a tick, in pixels, the cursor still hits it.
const LANE_SLOP: f32 = 3.0;

/// Height of each lane for `n` scientists: 6 px while they fit in the
/// bar's padding, less when more share it (at least 2).
pub fn lane_height(n: usize) -> f32 {
    let room = TIMELINE_HEIGHT - 2.0 * PAD_Y_LANES - TRACK_H - LANE_GAP;
    let n = n.max(1) as f32;
    ((room + LANE_ROW_GAP) / n - LANE_ROW_GAP)
        .floor()
        .clamp(2.0, LANE_H)
}

#[derive(Component)]
struct TimelineBar;
#[derive(Component)]
struct LaneStack;
#[derive(Component)]
struct LaneRow(usize);
#[derive(Component)]
struct LaneDetail;

/// Decisions of one lane that fall in one pixel column.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct LaneBucket {
    pub col: u32,
    pub count: usize,
    /// Index in the lane of the decision the column stands for: its first
    /// command, else its first wait.
    pub pick: usize,
    pub command: bool,
}

/// Merge a lane's decisions into one bucket per pixel column.
pub fn lane_buckets(lane: &Lane, first: f32, end: f32, width: f32) -> Vec<LaneBucket> {
    let mut out: Vec<LaneBucket> = Vec::new();
    for (i, t) in lane.ticks.iter().enumerate() {
        let col = column(*t, first, end, width);
        let command = !lane.wait.get(i).copied().unwrap_or(false);
        match out.last_mut() {
            Some(b) if b.col == col => {
                b.count += 1;
                if command && !b.command {
                    b.command = true;
                    b.pick = i;
                }
            }
            _ => out.push(LaneBucket {
                col,
                count: 1,
                pick: i,
                command,
            }),
        }
    }
    out
}

/// The bucket nearest `x` pixels, within the hit slop.
pub fn lane_hit(buckets: &[LaneBucket], x: f32) -> Option<LaneBucket> {
    let centre = |b: &LaneBucket| b.col as f32 + 1.0;
    let nearest = buckets
        .iter()
        .min_by(|a, b| (centre(a) - x).abs().total_cmp(&(centre(b) - x).abs()))?;
    ((centre(nearest) - x).abs() <= LANE_SLOP).then_some(*nearest)
}

/// The lanes as drawn: for hover and click.
#[derive(Resource, Debug, Clone, Default, PartialEq)]
pub struct LaneLayout {
    pub width: f32,
    pub lanes: Vec<Vec<LaneBucket>>,
}

#[derive(Component)]
struct PlayButton;
#[derive(Component)]
struct PlayButtonText;
#[derive(Component)]
struct SpeedText;
#[derive(Component)]
pub struct ScrubTrack;
#[derive(Component)]
struct ScrubProgress;
#[derive(Component)]
struct Playhead;
#[derive(Component)]
struct EndText;

/// A time label under the scrubber at a quarter mark (1, 2 or 3).
#[derive(Component)]
struct MidText(u8);

/// Keeps the quarter-mark labels in mission time.
fn update_mid_labels(
    layers: Res<Layers>,
    replay: Res<ReplayRes>,
    mut texts: Query<(&MidText, &mut Text)>,
) {
    if replay.frames.is_empty() {
        return;
    }
    let (first, end) = (replay.first_tick(), scrub_end(&replay, research(&layers)));
    for (mid, mut text) in &mut texts {
        let at = first + (end - first) * f32::from(mid.0) / 4.0;
        let words = words::mission_clock(at as f64, tick_rate(&replay));
        if text.0 != words {
            text.0 = words;
        }
    }
}
#[derive(Component)]
struct SparkColumn(usize);
/// The slim scrubber's rail, its played fill, and the event icons.
#[derive(Component)]
struct Rail;
#[derive(Component)]
struct RailFill;
#[derive(Component)]
struct EventRow;
/// An event icon: the tick it jumps to.
#[derive(Component)]
struct EventMark(f32);
#[derive(Component)]
struct StartText;
#[derive(Component)]
struct PlayIcon;
#[derive(Component)]
struct PlayRing;
/// Red hatch over the part of the mission after a loss.
#[derive(Component)]
struct LossHatch;

/// The slim rail's offset from the track's top.
const RAIL_Y: f32 = 16.0;

/// Event icon slots across the rail; events in one slot share an icon.
const EVENT_SLOTS: usize = 120;

/// One world event on the scrubber: its tick, icon, tone and words.
#[derive(Debug, Clone, PartialEq)]
pub struct TimelineEvent {
    pub tick: f32,
    pub icon: UiIcon,
    pub color: Color,
    pub text: String,
}

/// The end of the scrubber: the recording's end on the research track;
/// on the slim scrubber the whole mission (`max_ticks`), so a loss shows
/// the rest of the mission hatched and the end label matches the header.
pub fn scrub_end(replay: &Replay, research: bool) -> f32 {
    let end = replay.timeline_end();
    match (research, replay.episode.max_ticks) {
        (false, Some(max)) => end.max(max as f32),
        _ => end,
    }
}

/// The events the scrubber marks, one per slot (the loudest wins).
pub fn timeline_events(replay: &Replay, end: f32) -> Vec<TimelineEvent> {
    let first = replay.first_tick();
    let span = (end - first).max(1.0);
    let mut slots: Vec<Option<(u8, TimelineEvent)>> = vec![None; EVENT_SLOTS];
    for frame in &replay.frames {
        for event in &frame.events {
            let text = event.text.to_ascii_lowercase();
            let (rank, icon, color) = match event.kind.as_deref() {
                Some("subsystem_failed") => (4, UiIcon::Alert, ui_color::AMBER),
                Some("fauna_spawned") if text.contains("leviathan") => {
                    (3, UiIcon::Leviathan, ui_color::AMBER)
                }
                Some("fauna_spawned") if text.contains("stalker") => {
                    (2, UiIcon::Stalker, ui_color::AMBER)
                }
                Some("fauna_spawned") => (1, UiIcon::Grazer, ui_color::AMBER),
                Some("disaster") => (3, UiIcon::Alert, ui_color::AMBER),
                Some("leviathan_repelled") => (2, UiIcon::Repel, ui_color::AMBER),
                _ => continue,
            };
            let tick = event.tick.map_or(frame.tick as f32, |t| t as f32);
            let slot = (((tick - first) / span) * EVENT_SLOTS as f32)
                .clamp(0.0, EVENT_SLOTS as f32 - 1.0) as usize;
            if slots[slot].as_ref().is_none_or(|(r, _)| rank > *r) {
                slots[slot] = Some((
                    rank,
                    TimelineEvent {
                        tick,
                        icon,
                        color,
                        text: event.text.clone(),
                    },
                ));
            }
        }
    }
    slots.into_iter().flatten().map(|(_, e)| e).collect()
}

/// Whether the research track shows: the classic theme, or any analysis
/// layer on.
pub fn research(layers: &Layers) -> bool {
    !palette::art()
        || layers.analysis
        || layers.markers
        || layers.decisions
        || layers.fog
        || layers.messages
        || layers.compare
}

pub struct TimelinePlugin;

impl Plugin for TimelinePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<LaneLayout>()
            .add_systems(
                PreUpdate,
                (play_button, event_clicks, scrub, lane_clicks)
                    .chain()
                    .in_set(crate::playback::StateWrite::Timeline)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                Update,
                (
                    update_timeline,
                    update_mid_labels,
                    update_sparkline,
                    update_scrubber,
                    update_play_ring,
                    (layout_lanes, update_lanes, lane_hover).chain(),
                )
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

/// Spawn the bar. `hud::spawn_hud` calls it after the panel and legend, so
/// the Ready schedule keeps one spawn system and the UI stacks as before.
pub fn spawn_timeline(
    commands: &mut Commands,
    kit: &UiKit,
    shapes: &mut Assets<crate::ui::shapes::ShapeMaterial>,
    replay: &Replay,
) {
    let art = palette::art();
    let bar = if art {
        // A 76 px glass bar inside the timeline's band.
        commands
            .spawn((
                DespawnOnExit(ViewState::Ready),
                TimelineBar,
                kit.panel(Node {
                    position_type: PositionType::Absolute,
                    left: Val::Px(ui_space::EDGE),
                    right: Val::Px(ui_space::EDGE),
                    bottom: Val::Px((TIMELINE_HEIGHT - 76.0) / 2.0),
                    height: Val::Px(76.0),
                    flex_direction: FlexDirection::Row,
                    align_items: AlignItems::Center,
                    padding: UiRect::axes(Val::Px(18.0), Val::Px(0.0)),
                    column_gap: Val::Px(18.0),
                    ..default()
                }),
            ))
            .id()
    } else {
        commands
            .spawn((
                DespawnOnExit(ViewState::Ready),
                TimelineBar,
                Node {
                    position_type: PositionType::Absolute,
                    left: Val::Px(0.0),
                    right: Val::Px(0.0),
                    bottom: Val::Px(0.0),
                    height: Val::Px(TIMELINE_HEIGHT),
                    flex_direction: FlexDirection::Row,
                    align_items: AlignItems::Center,
                    padding: UiRect::axes(Val::Px(20.0), Val::Px(16.0)),
                    column_gap: Val::Px(16.0),
                    border: UiRect::top(Val::Px(1.0)),
                    ..default()
                },
                BackgroundColor(palette::hud_panel()),
                BorderColor::all(palette::hud_edge().with_alpha(0.65)),
                crate::camera::Chrome,
            ))
            .id()
    };

    let first = replay.first_tick();

    commands.entity(bar).with_children(|b| {
        if art {
            // A 48 px round play button, the speed beside it.
            b.spawn((
                ControlButton,
                PlayButton,
                Node {
                    width: Val::Px(48.0),
                    height: Val::Px(48.0),
                    flex_shrink: 0.0,
                    justify_content: JustifyContent::Center,
                    align_items: AlignItems::Center,
                    border_radius: BorderRadius::MAX,
                    ..default()
                },
                BackgroundColor(ui_color::ICE.with_alpha(0.08)),
                Tooltip::new("Play or pause", "Space"),
                // The ring around the button is the mission's progress.
                children![
                    (
                        PlayRing,
                        crate::ui::shapes::MaterialNode(
                            shapes.add(crate::ui::shapes::ShapeMaterial::progress_ring(0.0)),
                        ),
                        Node {
                            position_type: PositionType::Absolute,
                            left: Val::Px(-4.0),
                            top: Val::Px(-4.0),
                            width: Val::Px(56.0),
                            height: Val::Px(56.0),
                            ..default()
                        },
                    ),
                    (PlayIcon, kit.icon(UiIcon::Play, 22.0, ui_color::ICE)),
                ],
            ));
            b.spawn(Node {
                flex_direction: FlexDirection::Column,
                min_width: Val::Px(74.0),
                ..default()
            })
            .with_children(|c| {
                c.spawn(kit.caption("Speed"));
                c.spawn((kit.text("", Face::MonoBold, 17.0, ui_color::INK), SpeedText));
            });
        } else {
            b.spawn((
                ControlButton,
                PlayButton,
                Node {
                    width: Val::Px(74.0),
                    height: Val::Px(34.0),
                    justify_content: JustifyContent::Center,
                    align_items: AlignItems::Center,
                    border_radius: BorderRadius::all(Val::Px(6.0)),
                    border: UiRect::all(Val::Px(1.0)),
                    ..default()
                },
                BackgroundColor(palette::TRACK),
                BorderColor::all(palette::PANEL_EDGE),
                children![(text("Play", 14.0, palette::TEXT), PlayButtonText)],
            ));
            b.spawn(Node {
                width: Val::Px(92.0),
                height: Val::Px(34.0),
                align_items: AlignItems::Center,
                ..default()
            })
            .with_children(|c| {
                c.spawn((text("", 13.0, palette::TEXT_MUTED), SpeedText));
            });
        }

        // The track and, under it, the decision lanes.
        b.spawn(Node {
            flex_grow: 1.0,
            flex_direction: FlexDirection::Column,
            row_gap: Val::Px(LANE_GAP),
            ..default()
        })
        .with_children(|col| {
            // Scrub track: sparkline, unplayed part dimmed.
            col.spawn((
                ControlButton,
                ScrubTrack,
                RelativeCursorPosition::default(),
                Node {
                    width: Val::Percent(100.0),
                    height: Val::Px(TRACK_H),
                    border_radius: BorderRadius::all(Val::Px(6.0)),
                    overflow: Overflow::clip(),
                    ..default()
                },
                BackgroundColor(palette::TRACK),
            ))
            .with_children(|t| {
                for c in 0..SPARK_COLUMNS {
                    t.spawn((
                        SparkColumn(c),
                        Node {
                            position_type: PositionType::Absolute,
                            left: Val::Percent(100.0 * c as f32 / SPARK_COLUMNS as f32),
                            width: Val::Percent(100.0 / SPARK_COLUMNS as f32 + 0.05),
                            bottom: Val::Px(0.0),
                            height: Val::Percent(0.0),
                            ..default()
                        },
                        BackgroundColor(Color::NONE),
                    ));
                }
                t.spawn((
                    ScrubProgress,
                    Node {
                        position_type: PositionType::Absolute,
                        right: Val::Px(0.0),
                        top: Val::Px(0.0),
                        bottom: Val::Px(0.0),
                        width: Val::Percent(0.0),
                        ..default()
                    },
                    BackgroundColor(palette::BACKGROUND.with_alpha(0.55)),
                ));
                // Marker rows draw above the dimming of the unplayed part, so
                // markers ahead of the playhead read as clearly as those behind.
                markers::spawn_rows(t);
                t.spawn((
                    Playhead,
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Percent(0.0),
                        top: Val::Px(0.0),
                        bottom: Val::Px(0.0),
                        width: Val::Px(2.0),
                        ..default()
                    },
                    BackgroundColor(palette::OUTPOST),
                ));
                // The slim scrubber: a rail, its fill, and the events.
                t.spawn((
                    Rail,
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(0.0),
                        right: Val::Px(0.0),
                        top: Val::Px(RAIL_Y),
                        height: Val::Px(4.0),
                        ..default()
                    },
                    BackgroundColor(ui_color::TRACK),
                ))
                .with_children(|r| {
                    r.spawn((
                        LossHatch,
                        Node {
                            position_type: PositionType::Absolute,
                            top: Val::Px(-6.0),
                            height: Val::Px(16.0),
                            left: Val::Percent(100.0),
                            right: Val::Px(0.0),
                            column_gap: Val::Px(2.0),
                            overflow: Overflow::clip(),
                            ..default()
                        },
                    ))
                    .with_children(|h| {
                        // 2 px stripes at a 4 px pitch.
                        for _ in 0..240 {
                            h.spawn((
                                Node {
                                    width: Val::Px(2.0),
                                    height: Val::Percent(100.0),
                                    flex_shrink: 0.0,
                                    ..default()
                                },
                                BackgroundColor(ui_color::LOSS.with_alpha(0.7)),
                            ));
                        }
                    });
                    r.spawn((
                        RailFill,
                        Node {
                            width: Val::Percent(0.0),
                            height: Val::Percent(100.0),
                            ..default()
                        },
                        BackgroundColor(ui_color::ICE),
                        BoxShadow::new(
                            ui_color::ICE.with_alpha(0.55),
                            Val::ZERO,
                            Val::ZERO,
                            Val::ZERO,
                            Val::Px(6.0),
                        ),
                    ));
                });
                t.spawn((
                    EventRow,
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(0.0),
                        right: Val::Px(0.0),
                        top: Val::Px(RAIL_Y - 8.0),
                        height: Val::Px(20.0),
                        ..default()
                    },
                ));
                let (label, top) = if art {
                    (
                        kit.text(format!("tick {first:.0}"), Face::Mono, 11.5, ui_color::DIM),
                        Val::Px(RAIL_Y + 10.0),
                    )
                } else {
                    (
                        kit.text(
                            format!("tick {first:.0}"),
                            Face::Body,
                            10.0,
                            palette::TEXT_MUTED,
                        ),
                        Val::Px(3.0),
                    )
                };
                t.spawn((
                    StartText,
                    label,
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(if art { 0.0 } else { 6.0 }),
                        top,
                        ..default()
                    },
                ));
                let end = if art {
                    kit.text("", Face::Mono, 11.5, ui_color::DIM)
                } else {
                    kit.text("", Face::Body, 10.0, palette::TEXT_MUTED)
                };
                t.spawn((
                    end,
                    EndText,
                    Node {
                        position_type: PositionType::Absolute,
                        right: Val::Px(if art { 0.0 } else { 6.0 }),
                        top,
                        ..default()
                    },
                ));
                // Art: mission times at the quarter marks, centered on them.
                if art {
                    for q in 1..=3u8 {
                        t.spawn(Node {
                            position_type: PositionType::Absolute,
                            left: Val::Percent(25.0 * f32::from(q)),
                            top,
                            width: Val::Px(0.0),
                            justify_content: JustifyContent::Center,
                            overflow: Overflow::visible(),
                            ..default()
                        })
                        .with_child((
                            kit.text("", Face::Mono, 11.5, ui_color::DIM),
                            TextLayout::default().with_linebreak(LineBreak::NoWrap),
                            MidText(q),
                        ));
                    }
                }
            });
            // Decision lanes under the track, hidden until the decisions
            // layer is on and a sidecar has decisions.
            col.spawn((
                LaneStack,
                Node {
                    width: Val::Percent(100.0),
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(LANE_ROW_GAP),
                    display: Display::None,
                    ..default()
                },
            ))
            .with_children(|l| {
                for k in 0..replay.episode.agent_count {
                    l.spawn((
                        LaneRow(k),
                        ControlButton,
                        RelativeCursorPosition::default(),
                        Node {
                            width: Val::Percent(100.0),
                            height: Val::Px(LANE_H),
                            overflow: Overflow::clip(),
                            ..default()
                        },
                        BackgroundColor(palette::BACKGROUND.with_alpha(0.6)),
                    ));
                }
            });
        });
    });
    commands.spawn((
        DespawnOnExit(ViewState::Ready),
        LaneDetail,
        text("", 12.0, palette::TEXT),
        TextBackgroundColor(palette::BACKGROUND.with_alpha(0.75)),
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(16.0),
            right: Val::Px(PANEL_WIDTH + 16.0),
            bottom: Val::Px(TIMELINE_HEIGHT + 8.0),
            ..default()
        },
        Visibility::Hidden,
    ));
}

/// The lowest buffer fraction over the three lanes at a frame, or None when
/// the source has no buffers.
pub fn lowest_buffer_fraction(replay: &Replay, tick: f32) -> Option<f32> {
    let buffers = replay.try_frame(tick)?.buffers.as_ref()?;
    LANES
        .iter()
        .filter_map(|lane| {
            let max = replay.subsystems.get(*lane)?.buffer_max;
            let value = buffers.get(*lane)?;
            (max > 0.0).then(|| (value / max).clamp(0.0, 1.0))
        })
        .reduce(f32::min)
}

/// The sparkline value in [0, 1] at a tick.
fn spark_value(replay: &Replay, background: TimelineBackground, tick: f32) -> f32 {
    let integrity = || {
        let initial = replay.episode.initial_integrity.max(1.0);
        (replay.health(tick) / initial).clamp(0.0, 1.0)
    };
    match background {
        TimelineBackground::Integrity => integrity(),
        TimelineBackground::LowestBuffer => {
            lowest_buffer_fraction(replay, tick).unwrap_or_else(integrity)
        }
    }
}

/// Sparkline over [first tick, timeline end]; columns past the newest frame
/// stay empty until frames reach them.
fn update_sparkline(
    replay: Res<ReplayRes>,
    layers: Res<Layers>,
    mut columns: Query<(&SparkColumn, &mut Node, &mut BackgroundColor)>,
    mut seen: Local<Option<(usize, u64, f32, TimelineBackground)>>,
) {
    let key = (
        replay.frames.len(),
        replay.generation,
        replay.timeline_end(),
        layers.background,
    );
    if *seen == Some(key) {
        return;
    }
    *seen = Some(key);
    let first = replay.first_tick();
    let last = replay.last_tick();
    let span = (replay.timeline_end() - first).max(1.0);
    for (col, mut node, mut bg) in &mut columns {
        let tick = first + span * (col.0 as f32 + 0.5) / SPARK_COLUMNS as f32;
        if tick > last {
            node.height = Val::Percent(0.0);
            bg.0 = Color::NONE;
            continue;
        }
        let frac = spark_value(&replay, layers.background, tick);
        node.height = Val::Percent(100.0 * frac.max(0.02));
        bg.0 = palette::health_color(frac).with_alpha(0.16);
    }
}

fn play_button(
    buttons: Query<&UiInteraction, (Changed<UiInteraction>, With<PlayButton>)>,
    replay: Res<ReplayRes>,
    mut pb: ResMut<Playback>,
) {
    for interaction in &buttons {
        if *interaction == UiInteraction::Pressed {
            pb.toggle(replay.first_tick(), replay.last_tick());
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn scrub(
    layers: Res<Layers>,
    track: Single<(&UiInteraction, &RelativeCursorPosition), With<ScrubTrack>>,
    mouse: Res<ButtonInput<MouseButton>>,
    replay: Res<ReplayRes>,
    grab: Option<Res<MarkerGrab>>,
    mut pb: ResMut<Playback>,
    mut dragging: Local<bool>,
) {
    // A press on a marker jumped to it; it does not scrub.
    if grab.is_some_and(|g| g.0) {
        *dragging = false;
        return;
    }
    let (interaction, cursor) = track.into_inner();
    if *interaction == UiInteraction::Pressed {
        *dragging = true;
    }
    if !mouse.pressed(MouseButton::Left) {
        *dragging = false;
    }
    if !*dragging {
        return;
    }
    if let Some(n) = cursor.normalized {
        let frac = (n.x + 0.5).clamp(0.0, 1.0);
        let (first, end) = (replay.first_tick(), scrub_end(&replay, research(&layers)));
        pb.tick = (first + frac * (end - first)).min(replay.last_tick());
        pb.following = false;
    }
}

fn tick_rate(replay: &Replay) -> f32 {
    replay
        .episode
        .tick_rate
        .unwrap_or(words::DEFAULT_TICK_RATE)
        .max(0.1)
}

/// Rebuild the event icons when frames arrive, and switch between the slim
/// scrubber and the research track.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn update_scrubber(
    mut commands: Commands,
    kit: UiKit,
    replay: Res<ReplayRes>,
    layers: Res<Layers>,
    pb: Res<Playback>,
    rows: Query<Entity, With<EventRow>>,
    mut spark: Query<&mut Visibility, (With<SparkColumn>, Without<Rail>, Without<EventRow>)>,
    mut dim: Query<
        &mut Visibility,
        (
            With<ScrubProgress>,
            Without<SparkColumn>,
            Without<Rail>,
            Without<EventRow>,
        ),
    >,
    mut slim: Query<&mut Visibility, (Or<(With<Rail>, With<EventRow>)>, Without<SparkColumn>)>,
    mut fill: Query<&mut Node, With<RailFill>>,
    mut track: Query<&mut BackgroundColor, (With<ScrubTrack>, Without<SparkColumn>)>,
    mut start: Query<&mut Text, With<StartText>>,
    mut hatch: Query<&mut Node, (With<LossHatch>, Without<RailFill>)>,
    mut play_icon: Query<&mut ImageNode, With<PlayIcon>>,
    mut head: Query<
        (&mut Node, &mut BackgroundColor),
        (
            With<Playhead>,
            Without<RailFill>,
            Without<LossHatch>,
            Without<ScrubTrack>,
        ),
    >,
    mut seen: Local<Option<(usize, u64, u32)>>,
) {
    let research = research(&layers);
    let on = |v: bool| {
        if v {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        }
    };
    for mut v in spark.iter_mut().chain(dim.iter_mut()) {
        if *v != on(research) {
            *v = on(research);
        }
    }
    for mut v in &mut slim {
        if *v != on(!research) {
            *v = on(!research);
        }
    }
    for mut bg in &mut track {
        let want = if research {
            palette::TRACK
        } else {
            Color::NONE
        };
        if bg.0 != want {
            bg.0 = want;
        }
    }
    let first = replay.first_tick();
    let end = scrub_end(&replay, research);
    let span = (end - first).max(1.0);
    let progress = ((pb.tick - first) / span).clamp(0.0, 1.0);
    for mut node in &mut fill {
        node.width = Val::Percent(progress * 100.0);
    }

    // After a loss, the rest of the mission is hatched in red.
    let lost = replay
        .episode
        .outcome
        .as_deref()
        .is_some_and(|o| matches!(o.to_ascii_lowercase().as_str(), "loss" | "station_lost"));
    let recorded = ((replay.last_tick() - first) / span).clamp(0.0, 1.0);
    for mut node in &mut hatch {
        let left = Val::Percent(if lost { recorded * 100.0 } else { 100.0 });
        if node.left != left {
            node.left = left;
        }
    }
    let playing = pb.playing || pb.following;
    for mut image in &mut play_icon {
        let want = if playing { UiIcon::Pause } else { UiIcon::Play }.index();
        if let Some(atlas) = image.texture_atlas.as_mut()
            && atlas.index != want
        {
            atlas.index = want;
        }
    }
    if palette::art() {
        // The slim scrubber's head: a 2x28 white bar across the rail.
        for (mut node, mut bg) in &mut head {
            let (top, bottom) = if research {
                (Val::Px(0.0), Val::Px(0.0))
            } else {
                (Val::Px(RAIL_Y - 12.0), Val::Auto)
            };
            if node.top != top {
                node.top = top;
                node.bottom = bottom;
                node.height = if research { Val::Auto } else { Val::Px(28.0) };
            }
            let c = if research {
                palette::OUTPOST
            } else {
                Color::WHITE
            };
            if bg.0 != c {
                bg.0 = c;
            }
        }
    }
    let start_words = if research {
        format!("tick {first:.0}")
    } else {
        words::mission_clock(first as f64, tick_rate(&replay))
    };
    for mut t in &mut start {
        if t.0 != start_words {
            t.0.clone_from(&start_words);
        }
    }
    let key = (replay.frames.len(), replay.generation, end as u32);
    if *seen == Some(key) {
        return;
    }
    *seen = Some(key);
    let rate = tick_rate(&replay);
    for row in &rows {
        commands.entity(row).despawn_children();
        commands.entity(row).with_children(|r| {
            for event in timeline_events(&replay, end) {
                let x = ((event.tick - first) / span).clamp(0.0, 1.0) * 100.0;
                r.spawn((
                    ControlButton,
                    EventMark(event.tick),
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Percent(x),
                        width: Val::Px(20.0),
                        height: Val::Px(20.0),
                        margin: UiRect::left(Val::Px(-10.0)),
                        justify_content: JustifyContent::Center,
                        align_items: AlignItems::Center,
                        ..default()
                    },
                    Tooltip::new(
                        event.text.clone(),
                        words::mission_clock(event.tick as f64, rate),
                    ),
                ))
                .with_child((
                    kit.art.shape(crate::ui::Frame::Diamond, event.color),
                    Node {
                        width: Val::Px(12.0),
                        height: Val::Px(12.0),
                        ..default()
                    },
                ));
            }
        });
    }
}

/// The play button's ring follows the playhead through the mission.
fn update_play_ring(
    layers: Res<Layers>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    rings: Query<
        &crate::ui::shapes::MaterialNode<crate::ui::shapes::ShapeMaterial>,
        With<PlayRing>,
    >,
    mut shapes: ResMut<Assets<crate::ui::shapes::ShapeMaterial>>,
) {
    let first = replay.first_tick();
    let span = (scrub_end(&replay, research(&layers)) - first).max(1.0);
    let progress = ((pb.tick - first) / span).clamp(0.0, 1.0);
    for ring in &rings {
        if let Some(mut m) = shapes.get_mut(&ring.0)
            && (m.u.params.y - progress).abs() > 1e-4
        {
            m.set_value(progress);
        }
    }
}

/// A click on an event icon jumps there.
fn event_clicks(
    marks: Query<(&UiInteraction, &EventMark), Changed<UiInteraction>>,
    replay: Res<ReplayRes>,
    mut pb: ResMut<Playback>,
) {
    for (interaction, mark) in &marks {
        if *interaction == UiInteraction::Pressed {
            pb.tick = mark.0.clamp(replay.first_tick(), replay.last_tick());
            pb.following = false;
        }
    }
}

#[allow(clippy::type_complexity)]
fn update_timeline(
    layers: Res<Layers>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    mut texts: ParamSet<(
        Query<&mut Text, With<PlayButtonText>>,
        Query<&mut Text, With<SpeedText>>,
        Query<&mut Text, With<EndText>>,
    )>,
    mut nodes: ParamSet<(
        Query<&mut Node, With<ScrubProgress>>,
        Query<&mut Node, With<Playhead>>,
    )>,
) {
    if replay.frames.is_empty() {
        return;
    }
    let tick = pb.tick;
    let (first, end) = (replay.first_tick(), scrub_end(&replay, research(&layers)));
    let progress = ((tick - first) / (end - first).max(1.0)).clamp(0.0, 1.0);
    hud::set_text(
        &mut texts.p0(),
        if pb.playing || pb.following {
            "Pause".into()
        } else {
            "Play".into()
        },
    );
    let speed = if pb.following {
        "Live".to_string()
    } else {
        format!("{}x", pb.speed() / tick_rate(&replay))
    };
    hud::set_text(&mut texts.p1(), speed);
    hud::set_text(
        &mut texts.p2(),
        words::mission_clock(end as f64, tick_rate(&replay)),
    );
    // Dim the part of the sparkline that has not been played yet.
    if let Ok(mut node) = nodes.p0().single_mut() {
        node.width = Val::Percent(100.0 * (1.0 - progress));
    }
    if let Ok(mut node) = nodes.p1().single_mut() {
        node.left = Val::Percent(100.0 * progress);
    }
}

/// Show the lanes while the decisions layer is on and there are decisions,
/// taking the space of the bar's vertical padding.
#[allow(clippy::type_complexity)]
fn layout_lanes(
    layers: Res<Layers>,
    index: Res<DecisionIndex>,
    mut bar: Query<&mut Node, (With<TimelineBar>, Without<LaneStack>, Without<LaneRow>)>,
    mut stack: Query<&mut Node, (With<LaneStack>, Without<TimelineBar>, Without<LaneRow>)>,
    mut rows: Query<&mut Node, (With<LaneRow>, Without<TimelineBar>, Without<LaneStack>)>,
) {
    let shown = layers.decisions && index.any();
    let pad = if shown { PAD_Y_LANES } else { PAD_Y };
    let padding = UiRect::axes(Val::Px(20.0), Val::Px(pad));
    for mut n in &mut bar {
        if n.padding != padding {
            n.padding = padding;
        }
    }
    let display = if shown { Display::Flex } else { Display::None };
    for mut n in &mut stack {
        if n.display != display {
            n.display = display;
        }
    }
    let h = Val::Px(lane_height(rows.iter().count()));
    for mut n in &mut rows {
        if n.height != h {
            n.height = h;
        }
    }
}

/// Rebuild the lane ticks when the index, the track width or the timeline
/// span change.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_lanes(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    layers: Res<Layers>,
    index: Res<DecisionIndex>,
    track: Query<&ComputedNode, With<ScrubTrack>>,
    rows: Query<(Entity, &LaneRow)>,
    mut layout: ResMut<LaneLayout>,
    mut seen: Local<Option<(u32, bool, u32, u32)>>,
) {
    let Ok(node) = track.single() else { return };
    let width = (node.size().x * node.inverse_scale_factor()).floor();
    let shown = layers.decisions && index.any();
    let (first, end) = (replay.first_tick(), replay.timeline_end());
    let key = (width as u32, shown, first as u32, end as u32);
    if seen.as_ref() == Some(&key) && !index.is_changed() {
        return;
    }
    *seen = Some(key);
    let next = LaneLayout {
        width,
        lanes: index
            .lanes
            .iter()
            .map(|l| {
                if shown && width > 0.0 {
                    lane_buckets(l, first, end, width)
                } else {
                    Vec::new()
                }
            })
            .collect(),
    };
    for (entity, row) in &rows {
        commands.entity(entity).despawn_children();
        let (Some(lane), Some(buckets)) = (index.lane(row.0), next.lanes.get(row.0)) else {
            continue;
        };
        if buckets.is_empty() {
            continue;
        }
        let color = palette::agent_color(row.0);
        commands.entity(entity).with_children(|r| {
            for [a, b] in &lane.long_gaps {
                let (ca, cb) = (column(*a, first, end, width), column(*b, first, end, width));
                r.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(ca as f32),
                        width: Val::Px((cb - ca) as f32 + 1.0),
                        top: Val::Px(0.0),
                        height: Val::Px(1.0),

                        ..default()
                    },
                    BackgroundColor(palette::WARN.with_alpha(0.75)),
                ));
            }
            for bucket in buckets {
                let (top, alpha) = if bucket.command {
                    (Val::Px(0.0), 1.0)
                } else {
                    (Val::Percent(50.0), 0.45)
                };
                r.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(bucket.col as f32),
                        width: Val::Px(2.0),
                        top,
                        bottom: Val::Px(0.0),
                        ..default()
                    },
                    BackgroundColor(color.with_alpha(alpha)),
                ));
            }
        });
    }
    if *layout != next {
        *layout = next;
    }
}

/// The decision a lane bucket stands for: its tick and its row in the
/// sidecar.
fn bucket_decision<'a>(
    sidecar: &'a crate::sidecar::Sidecar,
    lane: &Lane,
    bucket: &LaneBucket,
) -> Option<&'a crate::sidecar::Decision> {
    let tick = *lane.ticks.get(bucket.pick)?;
    let same = bucket.pick - lane.ticks.partition_point(|t| *t < tick);
    sidecar
        .decisions
        .for_agent(lane.agent, tick..=tick)
        .get(same)
        .copied()
}

/// "Fourier t 66: send_message {...}, gap 33 t, latency 32 t (+2 more here)".
pub fn lane_text(lane: &Lane, bucket: &LaneBucket, d: &crate::sidecar::Decision) -> String {
    let mut s = format!(
        "{} t {}: {}",
        crate::ui::words::scientist_name(lane.agent),
        d.tick,
        call_text(d)
    );
    if let Some(g) = lane.gap_before(bucket.pick) {
        s.push_str(&format!(", gap {g} t"));
    }
    if d.latency_ticks > 0 {
        s.push_str(&format!(", latency {} t", d.latency_ticks));
    }
    if bucket.count > 1 {
        s.push_str(&format!(" (+{} more here)", bucket.count - 1));
    }
    s
}

/// The cursor's x in a lane, in pixels from its left edge.
fn lane_x(cursor: &RelativeCursorPosition, node: &ComputedNode) -> Option<f32> {
    let n = cursor.normalized?;
    Some((n.x + 0.5) * node.size().x * node.inverse_scale_factor())
}

#[allow(clippy::type_complexity)]
fn lane_hover(
    sidecar: Res<SidecarRes>,
    layers: Res<Layers>,
    index: Res<DecisionIndex>,
    layout: Res<LaneLayout>,
    rows: Query<(&LaneRow, &RelativeCursorPosition, &ComputedNode)>,
    mut detail: Query<(&mut Text, &mut Node, &mut Visibility), With<LaneDetail>>,
) {
    let line = rows.iter().find_map(|(row, cursor, node)| {
        if !cursor.cursor_over || !layers.decisions {
            return None;
        }
        let s = sidecar.0.as_ref()?;
        let lane = index.lane(row.0)?;
        let bucket = lane_hit(layout.lanes.get(row.0)?, lane_x(cursor, node)?)?;
        Some(lane_text(lane, &bucket, bucket_decision(s, lane, &bucket)?))
    });
    // Above the marker lines when they show.
    let bottom = Val::Px(
        TIMELINE_HEIGHT
            + 8.0
            + if layers.markers {
                MARKER_INFO_HEIGHT
            } else {
                0.0
            },
    );
    for (mut t, mut n, mut vis) in &mut detail {
        let target = if line.is_some() {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
        if n.bottom != bottom {
            n.bottom = bottom;
        }
        if let Some(line) = &line
            && t.0 != *line
        {
            t.0 = line.clone();
        }
    }
}

/// A click on a lane tick jumps to that decision and focuses its
/// scientist.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn lane_clicks(
    rows: Query<
        (
            &UiInteraction,
            &LaneRow,
            &RelativeCursorPosition,
            &ComputedNode,
        ),
        Changed<UiInteraction>,
    >,
    layers: Res<Layers>,
    index: Res<DecisionIndex>,
    layout: Res<LaneLayout>,
    replay: Res<ReplayRes>,
    mut pb: ResMut<Playback>,
    mut focus: ResMut<Focus>,
) {
    if !layers.decisions {
        return;
    }
    for (interaction, row, cursor, node) in &rows {
        if *interaction != UiInteraction::Pressed {
            continue;
        }
        let Some(lane) = index.lane(row.0) else {
            continue;
        };
        let Some(bucket) = layout
            .lanes
            .get(row.0)
            .and_then(|b| lane_hit(b, lane_x(cursor, node)?))
        else {
            continue;
        };
        let Some(tick) = lane.ticks.get(bucket.pick) else {
            continue;
        };
        pb.tick = (*tick as f32).clamp(replay.first_tick(), replay.last_tick());
        pb.playing = false;
        pb.following = false;
        if *focus != Focus::Scientist(row.0) {
            *focus = Focus::Scientist(row.0);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Frame, SubsystemInfo};

    #[test]
    fn lanes_bucket_by_column_and_prefer_commands() {
        let lane = Lane {
            agent: 1,
            ticks: vec![0, 3, 5, 55, 999],
            wait: vec![true, false, true, true, false],
            median_gap: None,
            long_gaps: Vec::new(),
        };
        // 1000 ticks over 100 px: 10 ticks a column.
        let b = lane_buckets(&lane, 0.0, 1000.0, 100.0);
        assert_eq!(
            b,
            vec![
                LaneBucket {
                    col: 0,
                    count: 3,
                    pick: 1,
                    command: true
                },
                LaneBucket {
                    col: 5,
                    count: 1,
                    pick: 3,
                    command: false
                },
                LaneBucket {
                    col: 99,
                    count: 1,
                    pick: 4,
                    command: true
                },
            ]
        );
        assert_eq!(b.iter().map(|b| b.count).sum::<usize>(), lane.ticks.len());
        assert_eq!(lane_hit(&b, 6.5).map(|b| b.pick), Some(3));
        assert_eq!(lane_hit(&b, 20.0), None);
        assert_eq!(lane_hit(&b, 0.0).map(|b| b.col), Some(0));
    }

    #[test]
    fn lane_height_shares_the_padding() {
        assert_eq!(lane_height(1), LANE_H);
        assert_eq!(lane_height(2), LANE_H);
        assert_eq!(lane_height(3), LANE_H);
        let h4 = lane_height(4);
        assert!((2.0..LANE_H).contains(&h4));
        // Four lanes and their gaps fit under the track.
        let room = TIMELINE_HEIGHT - 2.0 * PAD_Y_LANES - TRACK_H - LANE_GAP;
        assert!(4.0 * h4 + 3.0 * LANE_ROW_GAP <= room);
        assert_eq!(lane_height(40), 2.0);
    }
    use std::collections::BTreeMap;

    #[test]
    fn lowest_buffer_is_the_minimum_lane_fraction() {
        let mut r = Replay::default();
        for lane in LANES {
            r.subsystems
                .insert(lane.to_string(), SubsystemInfo { buffer_max: 30.0 });
        }
        r.push_frame(Frame {
            tick: 1,
            base_health: Some(100.0),
            buffers: Some(BTreeMap::from([
                ("thermal".to_string(), 15.0),
                ("power".to_string(), 6.0),
                ("biofilter".to_string(), 30.0),
            ])),
            ..default()
        });
        assert_eq!(lowest_buffer_fraction(&r, 1.0), Some(0.2));
        assert_eq!(spark_value(&r, TimelineBackground::LowestBuffer, 1.0), 0.2);
        assert_eq!(spark_value(&r, TimelineBackground::Integrity, 1.0), 1.0);
        // Without buffers the background falls back to integrity.
        let mut bare = Replay::default();
        bare.episode.initial_integrity = 100.0;
        bare.push_frame(Frame {
            tick: 1,
            base_health: Some(50.0),
            ..default()
        });
        assert_eq!(lowest_buffer_fraction(&bare, 1.0), None);
        assert_eq!(
            spark_value(&bare, TimelineBackground::LowestBuffer, 1.0),
            0.5
        );
    }
}
