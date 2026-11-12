//! HUD panel (episode info, base integrity, subsystem buffers, scientists,
//! events), the map legend with the focus and the layers that are on, and
//! the waiting card. The timeline bar is in `timeline.rs`.
//!
//! When the frames carry each scientist's bandwidth (the spectator stream
//! after UI-8), or else a sidecar carries the metrics log's bandwidth rows,
//! each scientist's block has a bandwidth bar under its energy, with the
//! units left; it turns the warning color for a while after a send is
//! rejected. With the message layer on and sends recorded (frames or
//! sidecar), the log lists the sends with their status.

use crate::ui::interaction::ControlButton;
use bevy::prelude::*;

use crate::adapter;
use crate::focus::{Focus, FocusButton, Layers};
use crate::live::{LiveFeed, ViewState};
use crate::map::Icons;
use crate::overlay_messages::{Fate, bandwidth_at, content_text, fate, sends};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Frame, LogEntry, Replay, ReplayRes};
use crate::sidecar::{MessageRow, SidecarRes, Table};
use crate::timeline;
use crate::ui::{UiFonts, words};
use crate::view::{PANEL_WIDTH, TIMELINE_HEIGHT};
use bevy::text::LetterSpacing;

const LANES: [&str; 3] = ["thermal", "power", "biofilter"];
const LOG_LINES: usize = 6;
/// Activity lines in the art theme's bottom-left panel, which keeps it
/// under 180 px with the wildlife line.
const ACTIVITY_LINES: usize = 3;
/// Characters an activity line's words may take after its time, and the
/// wildlife line after its caption, at the panel's 13.5 px body text.
const ACTIVITY_CHARS: usize = 44;
const WILDLIFE_CHARS: usize = 46;
/// Long entries remain readable over at most a few wrapped panel lines.
const LOG_CHARS: usize = 64;
/// Ticks the bandwidth bar shows the warning color after a rejected send.
const REJECT_FLASH_TICKS: u64 = 60;

#[derive(Component)]
struct TickText;
/// Feed status on the waiting card.
#[derive(Component)]
struct StatusText;
/// Connection state on the waiting card.
#[derive(Component)]
struct WaitingConnText;
#[derive(Component)]
struct OutcomeBadge;
#[derive(Component)]
struct HealthText;
/// Panel texts updated together (one query, so no conflicting borrows).
#[derive(Component, Clone, Copy, PartialEq)]
enum HudText {
    AgentDetail(usize),
    /// One line of the combined message and event log.
    LogLine(usize),
    Fauna,
    /// Connection state of a live stream, colored.
    Conn,
    Status,
    Thaw,
    Outcome,
}
#[derive(Component)]
struct HealthFill;
#[derive(Component)]
struct MissionFill;
#[derive(Component)]
struct BufferText(&'static str);
#[derive(Component)]
struct BufferFill(&'static str);
#[derive(Component)]
struct AgentActionText(usize);
#[derive(Component)]
struct AgentEnergyText(usize);
#[derive(Component)]
struct AgentEnergyFill(usize);
#[derive(Component)]
struct AgentBandwidthText(usize);
#[derive(Component)]
struct AgentBandwidthFill(usize);
/// The team row for the scientist currently followed by the camera.
#[derive(Component)]
struct HudFocusRow(usize);
/// The last node of a scientist's block in the panel. The inspector covers
/// the panel from under the lowest one.
#[derive(Component)]
pub struct ScientistBlockEnd;
/// Focus and layers line at the end of the map legend, hidden while the
/// team is in focus and every layer is off.
#[derive(Component)]
struct LayersText;
/// The map legend strip.
#[derive(Component)]
pub struct MapLegend;
/// A part of the legend's key (everything in the strip but the focus and
/// layers line); the art theme hides it without the analysis layer.
#[derive(Component)]
pub struct LegendKey;

pub struct HudPlugin;

#[derive(Component)]
struct HudPanel;

fn style_panel_text(
    roots: Query<Entity, Added<HudPanel>>,
    children: Query<&Children>,
    mut labels: Query<&mut TextFont>,
    fonts: Res<UiFonts>,
) {
    fn visit(
        entity: Entity,
        children: &Query<&Children>,
        labels: &mut Query<&mut TextFont>,
        fonts: &UiFonts,
    ) {
        if let Ok(mut label) = labels.get_mut(entity) {
            let large = matches!(label.font_size, FontSize::Px(size) if size >= 16.0);
            label.font = bevy::text::FontSource::Handle(if large {
                fonts.strong.clone()
            } else {
                fonts.body.clone()
            });
        }
        if let Ok(nodes) = children.get(entity) {
            for child in nodes.iter() {
                visit(child, children, labels, fonts);
            }
        }
    }

    for entity in &roots {
        visit(entity, &children, &mut labels, &fonts);
    }
}

/// The panel's per-frame update. Input systems that move the playhead run
/// before it.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct HudUpdate;

impl Plugin for HudPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(ViewState::Ready), spawn_hud)
            .add_systems(
                Update,
                (
                    style_panel_text,
                    update_hud.in_set(HudUpdate),
                    update_bandwidth.in_set(HudUpdate),
                    update_layers_text,
                    show_research,
                    retire_key_hint,
                    layout_replay_panels,
                    update_focus_rows,
                )
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(OnEnter(ViewState::Waiting), spawn_waiting)
            .add_systems(Update, update_waiting.run_if(in_state(ViewState::Waiting)));
    }
}

fn font(size: f32) -> TextFont {
    TextFont {
        font_size: FontSize::Px(size),
        ..default()
    }
}

pub fn text(value: impl Into<String>, size: f32, color: Color) -> impl Bundle {
    (Text::new(value), font(size), TextColor(color))
}

fn section_title(value: &str) -> impl Bundle {
    (
        Text::new(value.to_uppercase()),
        font(12.0),
        TextColor(palette::TEXT_MUTED),
        Node {
            margin: UiRect::top(Val::Px(6.0)),
            ..default()
        },
    )
}

fn row() -> Node {
    Node {
        flex_direction: FlexDirection::Row,
        justify_content: JustifyContent::SpaceBetween,
        align_items: AlignItems::Center,
        width: Val::Percent(100.0),
        ..default()
    }
}

fn bar_track(height: f32) -> impl Bundle {
    (
        Node {
            width: Val::Percent(100.0),
            height: Val::Px(height),
            border_radius: BorderRadius::all(Val::Px(height / 2.0)),
            overflow: Overflow::clip(),
            ..default()
        },
        BackgroundColor(palette::TRACK),
    )
}

fn bar_fill(height: f32, color: Color) -> (Node, BackgroundColor) {
    (
        Node {
            width: Val::Percent(100.0),
            height: Val::Px(height),
            border_radius: BorderRadius::all(Val::Px(height / 2.0)),
            ..default()
        },
        BackgroundColor(color),
    )
}

fn info_card(compact: bool) -> impl Bundle {
    (
        Node {
            width: Val::Percent(100.0),
            flex_direction: FlexDirection::Column,
            row_gap: Val::Px(if compact { 2.0 } else { 5.0 }),
            padding: UiRect::axes(
                Val::Px(if compact { 7.0 } else { 9.0 }),
                Val::Px(if compact { 5.0 } else { 8.0 }),
            ),
            border: UiRect::all(Val::Px(1.0)),
            border_radius: BorderRadius::all(Val::Px(6.0)),
            ..default()
        },
        BackgroundColor(palette::hud_card()),
        BorderColor::all(palette::hud_edge().with_alpha(0.5)),
    )
}

/// The recording's final outcome, distinguished from the state at the
/// current replay tick.
fn outcome_label(replay: &Replay) -> (String, Color) {
    match replay.episode.outcome.as_deref() {
        Some("win") => ("FINAL WIN".into(), palette::health_color(1.0)),
        Some("loss") => ("FINAL LOSS".into(), palette::health_color(0.0)),
        Some(other) => (
            format!("FINAL {}", other.to_uppercase()),
            palette::TEXT_MUTED,
        ),
        None if replay.live => ("LIVE".into(), palette::LIVE),
        None => ("UNKNOWN".into(), palette::TEXT_MUTED),
    }
}

/// "Waiting for the stream" card shown until a live header arrives. A
/// replay or seat that waits only for its art has the title card up
/// instead, which shows the load, so it gets no card.
fn spawn_waiting(mut commands: Commands, feed: Option<Res<LiveFeed>>) {
    let Some(f) = feed else {
        return;
    };
    let (conn, conn_color) = f.conn.label();
    commands.spawn((
        DespawnOnExit(ViewState::Waiting),
        Node {
            position_type: PositionType::Absolute,
            width: Val::Percent(100.0),
            height: Val::Percent(100.0),
            flex_direction: FlexDirection::Column,
            justify_content: JustifyContent::Center,
            align_items: AlignItems::Center,
            row_gap: Val::Px(10.0),
            ..default()
        },
        children![
            text(format!("THAW LIVE  {}", f.url), 24.0, palette::OUTPOST),
            (text(conn.to_uppercase(), 13.0, conn_color), WaitingConnText),
            (
                text(f.status.clone(), 14.0, palette::TEXT_MUTED),
                StatusText
            ),
        ],
    ));
}

fn update_waiting(
    feed: Option<Res<LiveFeed>>,
    mut texts: Query<&mut Text, (With<StatusText>, Without<WaitingConnText>)>,
    mut conns: Query<(&mut Text, &mut TextColor), With<WaitingConnText>>,
) {
    let Some(feed) = feed else { return };
    for mut t in &mut texts {
        if t.0 != feed.status {
            t.0 = feed.status.clone();
        }
    }
    let (label, color) = feed.conn.label();
    let label = label.to_uppercase();
    for (mut t, mut c) in &mut conns {
        if t.0 != label {
            t.0 = label.clone();
        }
        if c.0 != color {
            c.0 = color;
        }
    }
}

fn spawn_hud(
    mut commands: Commands,
    kit: crate::ui::UiKit,
    mut shapes: ResMut<Assets<crate::ui::shapes::ShapeMaterial>>,
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    icons: Res<Icons>,
    windows: Query<&Window>,
) {
    let ep = &replay.episode;
    let height = windows.single().map_or(1080.0, Window::height);
    let compact = height < 900.0;
    let visible_log_lines = if compact {
        0
    } else if height < 1000.0 {
        2
    } else {
        LOG_LINES
    };
    let has_bandwidth = !compact
        && (replay.has_frame_bandwidth()
            || sidecar.0.as_ref().is_some_and(|s| !s.bandwidth.is_empty()));
    let scope = DespawnOnExit(ViewState::Ready);
    if palette::art() {
        spawn_glass_panels(&mut commands, &kit, &replay, ACTIVITY_LINES, has_bandwidth);
        spawn_map_legend(&mut commands, &icons, scope);
        timeline::spawn_timeline(&mut commands, &kit, &mut shapes, &replay);
        return;
    }

    // Right-hand panel.
    let panel = commands
        .spawn((
            scope.clone(),
            HudPanel,
            Node {
                position_type: PositionType::Absolute,
                right: Val::Px(7.0),
                top: Val::Px(7.0),
                bottom: Val::Px(TIMELINE_HEIGHT + 7.0),
                width: Val::Px(PANEL_WIDTH - 14.0),
                flex_direction: FlexDirection::Column,
                padding: UiRect::axes(Val::Px(13.0), Val::Px(12.0)),
                row_gap: Val::Px(6.0),
                border: UiRect::all(Val::Px(1.0)),
                border_radius: BorderRadius::all(Val::Px(9.0)),
                overflow: Overflow::clip(),
                ..default()
            },
            BackgroundColor(palette::hud_panel()),
            BorderColor::all(palette::hud_edge().with_alpha(0.65)),
            crate::camera::Chrome,
        ))
        .id();

    let mut subtitle = vec![ep.config.clone()];
    if let Some(c) = &ep.controller {
        subtitle.push(c.clone());
    }
    if let Some(seed) = ep.seed {
        subtitle.push(format!("seed {seed}"));
    }
    let (outcome, outcome_color) = outcome_label(&replay);
    let title = if replay.live {
        "THAW LIVE"
    } else {
        "THAW REPLAY"
    };

    commands.entity(panel).with_children(|p| {
        p.spawn((
            row(),
            children![
                text(
                    title,
                    21.0,
                    if palette::isometric() {
                        palette::TEXT
                    } else {
                        palette::OUTPOST
                    },
                ),
                (
                    OutcomeBadge,
                    Node {
                        padding: UiRect::axes(Val::Px(8.0), Val::Px(2.0)),
                        border_radius: BorderRadius::all(Val::Px(4.0)),
                        border: UiRect::all(Val::Px(1.0)),
                        ..default()
                    },
                    BorderColor::all(outcome_color),
                    children![(text(outcome, 12.0, outcome_color), HudText::Outcome)],
                ),
            ],
        ));
        p.spawn(text(subtitle.join(" / "), 13.0, palette::TEXT_MUTED));
        p.spawn((
            text("", 27.0, palette::TEXT),
            TickText,
            Node {
                margin: UiRect::top(Val::Px(2.0)),
                ..default()
            },
        ));
        p.spawn(bar_track(4.0)).with_children(|track| {
            track.spawn((bar_fill(4.0, palette::OUTPOST), MissionFill));
        });
        if replay.live {
            p.spawn((text("", 12.0, palette::TEXT_MUTED), HudText::Conn));
        }
        p.spawn((text("", 11.0, palette::TEXT_FAINT), HudText::Status));

        // One station card keeps the survival clock, integrity, and three
        // reserves together as the primary decision context.
        p.spawn(info_card(compact)).with_children(|card| {
            card.spawn(section_title("Station integrity"));
            card.spawn((
                row(),
                children![
                    (text("", 16.0, palette::TEXT), HealthText),
                    (text("", 12.0, palette::TEXT_MUTED), HudText::Thaw),
                ],
            ));
            card.spawn(bar_track(10.0)).with_children(|track| {
                track.spawn((bar_fill(10.0, palette::health_color(1.0)), HealthFill));
            });

            card.spawn(section_title("Station reserves"));
            if replay.has_buffers {
                for lane in LANES {
                    let color = palette::lane_color(lane);
                    card.spawn((
                        row(),
                        children![
                            text(lane, 14.0, color),
                            (text("", 14.0, palette::TEXT), BufferText(lane)),
                        ],
                    ));
                    card.spawn(bar_track(6.0)).with_children(|track| {
                        track.spawn((bar_fill(6.0, color), BufferFill(lane)));
                    });
                }
            } else {
                card.spawn(text("not in this replay", 12.0, palette::TEXT_FAINT));
            }
        });

        // Scientists.
        p.spawn(section_title("Team"));
        for i in 0..ep.agent_count {
            let color = palette::agent_color(i);
            p.spawn(info_card(compact)).with_children(|card| {
                // Clicking the name row focuses the scientist.
                card.spawn((
                    Node {
                        padding: UiRect::axes(Val::Px(7.0), Val::Px(4.0)),
                        border: UiRect::left(Val::Px(3.0)),
                        border_radius: BorderRadius::all(Val::Px(4.0)),
                        ..row()
                    },
                    BackgroundColor(Color::NONE),
                    BorderColor::all(Color::NONE),
                    ControlButton,
                    FocusButton(i),
                    HudFocusRow(i),
                ))
                .with_children(|r| {
                    r.spawn(Node {
                        align_items: AlignItems::Center,
                        column_gap: Val::Px(8.0),
                        ..default()
                    })
                    .with_children(|l| {
                        l.spawn((
                            ImageNode {
                                image: icons.scientist.clone(),
                                color,
                                ..default()
                            },
                            Node {
                                width: Val::Px(16.0),
                                height: Val::Px(16.0),
                                ..default()
                            },
                        ));
                        l.spawn(text(words::scientist_name(i), 14.0, color));
                    });
                    r.spawn((text("", 14.0, palette::TEXT), AgentActionText(i)));
                });
                card.spawn((text("", 12.0, palette::TEXT_MUTED), HudText::AgentDetail(i)));
                card.spawn((
                    row(),
                    children![
                        text("energy", 12.0, palette::TEXT_MUTED),
                        (text("", 12.0, palette::TEXT), AgentEnergyText(i)),
                    ],
                ));
                let mut energy = card.spawn(bar_track(4.0));
                energy.with_children(|t| {
                    t.spawn((bar_fill(4.0, color.with_alpha(0.8)), AgentEnergyFill(i)));
                });
                if !has_bandwidth {
                    energy.insert(ScientistBlockEnd);
                } else {
                    card.spawn((
                        row(),
                        children![
                            text("bandwidth", 12.0, palette::TEXT_MUTED),
                            (text("", 12.0, palette::TEXT), AgentBandwidthText(i)),
                        ],
                    ));
                    card.spawn((bar_track(3.0), ScientistBlockEnd))
                        .with_children(|t| {
                            t.spawn((bar_fill(3.0, color.with_alpha(0.6)), AgentBandwidthFill(i)));
                        });
                }
            });
        }

        // Fauna and the combined message and event log.
        p.spawn(section_title("Wildlife"));
        p.spawn((text("", 12.0, palette::TEXT_MUTED), HudText::Fauna));
        if visible_log_lines > 0 {
            p.spawn(section_title("Recent activity"));
            for i in 0..visible_log_lines {
                p.spawn((text("", 12.0, palette::TEXT_MUTED), HudText::LogLine(i)));
            }
        }

        // Controls, pinned to the bottom of the panel.
        p.spawn(Node {
            flex_grow: 1.0,
            ..default()
        });
        let mut controls = "SPACE play   1-9 focus   F/M/D layers".to_string();
        if replay.live {
            controls.push_str("   L live");
        }
        p.spawn(text(controls, 11.0, palette::TEXT_MUTED));
    });

    spawn_map_legend(&mut commands, &icons, scope);
    timeline::spawn_timeline(&mut commands, &kit, &mut shapes, &replay);
}

/// The replay HUD in the glass kit (art bible section 9, `hud_full`): the
/// header, recent activity and wildlife down the left; the station's
/// integrity and reserves, then the team, down the right. It carries the
/// same markers the classic panel does, so `update_hud` fills both.
fn spawn_glass_panels(
    commands: &mut Commands,
    kit: &crate::ui::UiKit,
    replay: &Replay,
    log_lines: usize,
    has_bandwidth: bool,
) {
    use crate::ui::Face;
    use crate::ui::tokens::{color as c, size as sz, space, tracking};

    let ep = &replay.episode;
    let scope = DespawnOnExit(ViewState::Ready);
    let column = |left: bool| {
        (
            scope.clone(),
            Node {
                position_type: PositionType::Absolute,
                left: if left {
                    Val::Px(space::EDGE)
                } else {
                    Val::Auto
                },
                right: if left {
                    Val::Auto
                } else {
                    Val::Px(space::EDGE)
                },
                top: Val::Px(space::EDGE_TOP),
                bottom: Val::Px(TIMELINE_HEIGHT + space::MD),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::LG + 6.0),
                ..default()
            },
            bevy::ui::FocusPolicy::Pass,
        )
    };
    let panel = |width: f32| {
        kit.panel(Node {
            width: Val::Px(width),
            flex_direction: FlexDirection::Column,
            row_gap: Val::Px(space::XS),
            padding: UiRect::axes(Val::Px(18.0), Val::Px(14.0)),
            ..default()
        })
    };
    let mut subtitle = vec!["Replay".to_string(), ep.config.clone()];
    if let Some(seed) = ep.seed {
        subtitle.push(format!("seed {seed}"));
    }
    let (outcome, outcome_color) = outcome_label(replay);
    let title = if replay.live {
        "Thaw live"
    } else {
        "Thaw replay"
    };
    let caption = if replay.live { "Live" } else { "Replay" };

    commands.spawn(column(true)).with_children(|col| {
        col.spawn((
            panel(420.0),
            ReplayPanel {
                full: 420.0,
                compact: 300.0,
                hide: false,
            },
            ReplayHeader,
        ))
        .with_children(|p| {
            // The episode name and seed are research detail.
            // Until the first keypress the caption names the replay's keys.
            let keys = if replay.live {
                "Space play · 1-9 focus · L live"
            } else {
                "Space play · 1-9 focus"
            };
            p.spawn((
                kit.caption(keys),
                ResearchOnly(false),
                KeyHint {
                    caption: caption.to_uppercase(),
                    fading: None,
                },
            ));
            p.spawn((kit.caption(subtitle.join(" · ")), ResearchOnly(true)));
            p.spawn(Node {
                align_items: AlignItems::Center,
                column_gap: Val::Px(space::MD),
                margin: UiRect::vertical(Val::Px(2.0)),
                ..default()
            })
            .with_children(|r| {
                r.spawn(kit.caps(title, Face::Display, sz::TITLE, c::INK, tracking::TITLE));
                // No badge until there is an outcome to show (or a live feed).
                if replay.episode.outcome.is_none() && !replay.live {
                    return;
                }
                r.spawn((
                    OutcomeBadge,
                    Node {
                        padding: UiRect::axes(Val::Px(7.0), Val::Px(1.0)),
                        border: UiRect::all(Val::Px(1.0)),
                        ..default()
                    },
                    BackgroundColor(c::LOSS_FILL),
                    BorderColor::all(outcome_color),
                    children![(
                        kit.caps(outcome, Face::Caption, 12.5, outcome_color, 0.12),
                        HudText::Outcome
                    )],
                ));
            });
            p.spawn((
                kit.text("", Face::MonoBold, 24.0, c::INK),
                TickText,
                LetterSpacing::Rem(0.04),
            ));
            // No progress bar in the header: the scrubber below carries it.
            if replay.live {
                p.spawn((kit.text("", Face::Body, sz::LABEL, c::DIM), HudText::Conn));
            }
            p.spawn((
                kit.text("", Face::Body, sz::CAPTION, c::DIM),
                HudText::Status,
            ));
        });
        // Recent activity and wildlife share one short panel at the
        // bottom, above the scrubber.
        col.spawn((
            kit.panel(Node {
                width: Val::Px(380.0),
                max_height: Val::Px(180.0),
                margin: UiRect::top(Val::Auto),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(2.0),
                padding: UiRect::axes(Val::Px(18.0), Val::Px(12.0)),
                overflow: Overflow::clip(),
                ..default()
            }),
            ReplayPanel {
                full: 380.0,
                compact: 300.0,
                hide: true,
            },
        ))
        .with_children(|p| {
            p.spawn((
                kit.caption("Recent activity"),
                Node {
                    margin: UiRect::bottom(Val::Px(space::XS)),
                    ..default()
                },
            ));
            for i in 0..log_lines {
                p.spawn((
                    kit.text("", Face::Body, sz::LABEL, c::INK),
                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                    HudText::LogLine(i),
                ));
            }
            p.spawn(kit.hairline());
            p.spawn(Node {
                column_gap: Val::Px(space::MD),
                align_items: AlignItems::Baseline,
                ..default()
            })
            .with_children(|r| {
                r.spawn(kit.caption("Wildlife"));
                r.spawn((
                    kit.text("", Face::Body, sz::LABEL, c::INK),
                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                    HudText::Fauna,
                ));
            });
        });
    });

    commands.spawn(column(false)).with_children(|col| {
        col.spawn((
            panel(360.0),
            ReplayPanel {
                full: 360.0,
                compact: 300.0,
                hide: false,
            },
        ))
        .with_children(|p| {
            p.spawn(kit.caption("Station integrity"));
            p.spawn(Node {
                justify_content: JustifyContent::SpaceBetween,
                align_items: AlignItems::Baseline,
                width: Val::Percent(100.0),
                ..default()
            })
            .with_children(|r| {
                r.spawn((kit.text("", Face::MonoBold, sz::STAT, c::INK), HealthText));
                r.spawn((kit.text("", Face::Body, sz::LABEL, c::DIM), HudText::Thaw));
            });
            p.spawn((
                Node {
                    width: Val::Percent(100.0),
                    height: Val::Px(6.0),
                    margin: UiRect::vertical(Val::Px(space::XS)),
                    ..default()
                },
                BackgroundColor(c::TRACK),
            ))
            .with_child((
                Node {
                    width: Val::Percent(100.0),
                    height: Val::Percent(100.0),
                    ..default()
                },
                BackgroundColor(c::OK),
                BoxShadow::new(
                    c::OK.with_alpha(0.5),
                    Val::ZERO,
                    Val::ZERO,
                    Val::ZERO,
                    Val::Px(6.0),
                ),
                HealthFill,
            ));
            p.spawn((
                kit.caption("Station reserves"),
                Node {
                    margin: UiRect::top(Val::Px(space::SM)),
                    ..default()
                },
            ));
            if replay.has_buffers {
                for lane in LANES {
                    let tint = crate::ui::tokens::lane_color(lane);
                    p.spawn(Node {
                        align_items: AlignItems::Center,
                        column_gap: Val::Px(space::SM + 2.0),
                        width: Val::Percent(100.0),
                        margin: UiRect::top(Val::Px(space::XS)),
                        ..default()
                    })
                    .with_children(|r| {
                        r.spawn(kit.icon(crate::ui::UiIcon::lane(lane), 15.0, tint));
                        r.spawn((
                            kit.caps(
                                words::lane(lane),
                                Face::Caption,
                                sz::LABEL,
                                tint,
                                tracking::GAUGE,
                            ),
                            Node {
                                width: Val::Px(92.0),
                                ..default()
                            },
                        ));
                        r.spawn((
                            Node {
                                flex_grow: 1.0,
                                height: Val::Px(5.0),
                                ..default()
                            },
                            BackgroundColor(c::TRACK),
                        ))
                        .with_child((
                            Node {
                                height: Val::Percent(100.0),
                                ..default()
                            },
                            BackgroundColor(tint),
                            BufferFill(lane),
                        ));
                        r.spawn((
                            kit.text("", Face::MonoBold, sz::LABEL, c::INK),
                            BufferText(lane),
                            Node {
                                min_width: Val::Px(48.0),
                                justify_content: JustifyContent::End,
                                ..default()
                            },
                            TextLayout::justify(Justify::End),
                        ));
                    });
                }
            } else {
                p.spawn(kit.text("Not in this replay", Face::Body, sz::LABEL, c::DIM));
            }
        });
        col.spawn((
            panel(360.0),
            ReplayPanel {
                full: 360.0,
                compact: 300.0,
                hide: false,
            },
        ))
        .with_children(|p| {
            p.spawn(kit.caption("Team"));
            for i in 0..ep.agent_count {
                let tint = palette::agent_color(i);
                if i > 0 {
                    p.spawn(kit.hairline());
                }
                p.spawn((
                    Node {
                        column_gap: Val::Px(space::MD),
                        padding: UiRect::axes(Val::Px(4.0), Val::Px(6.0)),
                        border: UiRect::left(Val::Px(2.0)),
                        width: Val::Percent(100.0),
                        ..default()
                    },
                    BackgroundColor(Color::NONE),
                    BorderColor::all(Color::NONE),
                    ControlButton,
                    FocusButton(i),
                    HudFocusRow(i),
                ))
                .with_children(|r| {
                    r.spawn((
                        Node {
                            width: Val::Px(44.0),
                            height: Val::Px(44.0),
                            flex_shrink: 0.0,
                            justify_content: JustifyContent::Center,
                            align_items: AlignItems::Center,
                            border: UiRect::all(Val::Px(1.5)),
                            border_radius: BorderRadius::MAX,
                            ..default()
                        },
                        BackgroundColor(Color::srgba(0.1, 0.16, 0.22, 0.9)),
                        BorderColor::all(tint),
                        children![(
                            ImageNode::new(kit.art.portrait(i)),
                            Node {
                                width: Val::Percent(100.0),
                                height: Val::Percent(100.0),
                                ..default()
                            },
                        )],
                    ));
                    r.spawn(Node {
                        flex_direction: FlexDirection::Column,
                        flex_grow: 1.0,
                        row_gap: Val::Px(2.0),
                        ..default()
                    })
                    .with_children(|t| {
                        t.spawn(Node {
                            justify_content: JustifyContent::SpaceBetween,
                            width: Val::Percent(100.0),
                            ..default()
                        })
                        .with_children(|n| {
                            n.spawn(kit.caps(
                                words::scientist_name(i),
                                Face::Display,
                                sz::NAME,
                                c::INK,
                                0.04,
                            ));
                            n.spawn((
                                kit.caps("", Face::Caption, 12.5, c::ICE, 0.14),
                                AgentActionText(i),
                            ));
                        });
                        t.spawn((
                            kit.text("", Face::Body, sz::LABEL - 1.0, c::DIM),
                            HudText::AgentDetail(i),
                        ));
                        let mut energy = t.spawn(Node {
                            align_items: AlignItems::Center,
                            column_gap: Val::Px(space::SM),
                            width: Val::Percent(100.0),
                            margin: UiRect::top(Val::Px(2.0)),
                            ..default()
                        });
                        energy.with_children(|e| {
                            e.spawn(kit.text("Energy", Face::Body, sz::CAPTION, c::DIM));
                            e.spawn((
                                Node {
                                    flex_grow: 1.0,
                                    height: Val::Px(4.0),
                                    ..default()
                                },
                                BackgroundColor(c::TRACK),
                            ))
                            .with_child((
                                Node {
                                    height: Val::Percent(100.0),
                                    ..default()
                                },
                                BackgroundColor(c::OK),
                                AgentEnergyFill(i),
                            ));
                            e.spawn((
                                kit.text("", Face::MonoBold, sz::CAPTION, c::INK),
                                AgentEnergyText(i),
                            ));
                            if has_bandwidth {
                                e.spawn((
                                    kit.text("Radio", Face::Body, sz::CAPTION, c::DIM),
                                    ResearchOnly(true),
                                ));
                                e.spawn((
                                    kit.text("", Face::MonoBold, sz::CAPTION, c::INK),
                                    AgentBandwidthText(i),
                                    ResearchOnly(true),
                                ));
                                e.spawn((
                                    Node {
                                        display: Display::None,
                                        ..default()
                                    },
                                    BackgroundColor(Color::NONE),
                                    AgentBandwidthFill(i),
                                ));
                            }
                        });
                        energy.insert(ScientistBlockEnd);
                    });
                });
            }
        });
    });
}

/// A glass panel of the replay HUD and its width in the full and the
/// compact layout; `hide` panels fold away in the compact one (a 900 px
/// browser pane), so the world keeps the middle of the frame.
#[derive(Component, Clone, Copy)]
struct ReplayPanel {
    full: f32,
    compact: f32,
    hide: bool,
}

/// The replay's header panel, which the toast lane sits under.
#[derive(Component)]
struct ReplayHeader;

fn layout_replay_panels(
    window: Single<&Window, With<bevy::window::PrimaryWindow>>,
    scale: Res<UiScale>,
    rig: Option<Res<crate::camera::CameraRig>>,
    mut panels: Query<(&ReplayPanel, Option<&ReplayHeader>, &mut Node)>,
    header: Query<&ComputedNode, With<ReplayHeader>>,
    mut lane: ResMut<crate::ui::toasts::ToastLane>,
) {
    use crate::ui::tokens::space;
    let size = Vec2::new(window.width(), window.height()) / scale.0.max(0.1);
    let compact = crate::seat::hud::compact_for(size);
    // The replay's toasts run down the left under the header, two at a
    // time and brief, so the middle of the frame stays on the world.
    let below = header
        .single()
        .map_or(160.0, |c| c.size().y * c.inverse_scale_factor());
    let want = crate::ui::toasts::ToastLane {
        left: space::EDGE,
        top: space::EDGE_TOP + below + space::MD,
        width: 300.0,
        max: 2,
        life: 2.5,
    };
    if *lane != want {
        *lane = want;
    }
    for (panel, header, mut node) in &mut panels {
        let compact_header = header.is_some() && rig.as_ref().is_some_and(|rig| rig.mode.is_ego());
        let width = Val::Px(if compact || compact_header {
            panel.compact
        } else {
            panel.full
        });
        if node.width != width {
            node.width = width;
        }
        let display = if compact && panel.hide {
            Display::None
        } else {
            Display::Flex
        };
        if node.display != display {
            node.display = display;
        }
    }
}

/// The header caption while it shows the replay's keys: it fades out at
/// the first keypress or after `KEY_HINT_S`, then fades back in as the
/// held caption ("REPLAY").
#[derive(Component)]
struct KeyHint {
    caption: String,
    /// The HUD clock when the fade began.
    fading: Option<f32>,
}

/// Seconds the key hint stays without a keypress.
const KEY_HINT_S: f32 = 10.0;

fn retire_key_hint(
    mut commands: Commands,
    keys: Res<ButtonInput<KeyCode>>,
    clock: crate::ui::clock::UiClock,
    mut first: Local<Option<f32>>,
    mut hints: Query<(Entity, &mut KeyHint, &mut Text, &mut TextColor)>,
) {
    // A still capture keeps the hint, whatever it waited.
    if clock.still() {
        return;
    }
    let now = clock.elapsed();
    let start = *first.get_or_insert(now);
    let pressed = keys.get_just_pressed().next().is_some();
    let fade = crate::ui::tokens::motion::PANEL;
    let base = crate::ui::tokens::color::DIM;
    for (entity, mut hint, mut text, mut color) in &mut hints {
        if hint.fading.is_none() && (pressed || now - start >= KEY_HINT_S) {
            hint.fading = Some(now);
        }
        let Some(at) = hint.fading else {
            continue;
        };
        let t = (now - at) / fade;
        if t < 1.0 {
            color.0 = base.with_alpha(1.0 - t);
        } else if t < 2.0 {
            if text.0 != hint.caption {
                text.0.clone_from(&hint.caption);
            }
            color.0 = base.with_alpha(t - 1.0);
        } else {
            color.0 = base;
            commands.entity(entity).remove::<KeyHint>();
        }
    }
}

/// A node shown only with (true) or only without (false) an analysis
/// layer on: research detail such as the episode name, the seed and the
/// radio budget stays out of the players' view.
#[derive(Component, Clone, Copy)]
struct ResearchOnly(bool);

fn show_research(layers: Res<Layers>, mut nodes: Query<(&ResearchOnly, &mut Node)>) {
    let research = timeline::research(&layers);
    for (only, mut node) in &mut nodes {
        let want = if only.0 == research {
            Display::Flex
        } else {
            Display::None
        };
        if node.display != want {
            node.display = want;
        }
    }
}

fn update_focus_rows(
    focus: Res<Focus>,
    added: Query<Entity, Added<HudFocusRow>>,
    mut rows: Query<(&HudFocusRow, &mut BackgroundColor, &mut BorderColor)>,
) {
    if !focus.is_changed() && added.is_empty() {
        return;
    }
    for (row, mut background, mut border) in &mut rows {
        let selected = focus.scientist() == Some(row.0);
        let art = palette::art();
        background.0 = match (selected, art) {
            (true, true) => crate::ui::tokens::color::ICE.with_alpha(0.08),
            (true, false) => palette::PANEL_EDGE.with_alpha(0.7),
            (false, _) => Color::NONE,
        };
        *border = BorderColor::all(match (selected, art) {
            (true, true) => crate::ui::tokens::color::ICE,
            (true, false) => palette::agent_color(row.0),
            (false, _) => Color::NONE,
        });
    }
}

/// One swatch of the map legend: a small shape and its name.
fn swatch(node: Node, color: Color, border: Option<Color>, name: &str) -> impl Bundle {
    let (bg, edge) = match border {
        Some(edge) => (Color::NONE, edge),
        None => (color, Color::NONE),
    };
    (
        Node {
            align_items: AlignItems::Center,
            column_gap: Val::Px(5.0),
            ..default()
        },
        children![
            (node, BackgroundColor(bg), BorderColor::all(edge)),
            text(name, 11.0, palette::TEXT_MUTED),
        ],
    )
}

/// Terrain, flood and fauna key along the top of the map area.
fn spawn_map_legend(commands: &mut Commands, icons: &Icons, scope: DespawnOnExit<ViewState>) {
    let square = || Node {
        width: Val::Px(10.0),
        height: Val::Px(10.0),
        border_radius: BorderRadius::all(Val::Px(2.0)),
        ..default()
    };
    let dot = |size: f32| Node {
        width: Val::Px(size),
        height: Val::Px(size),
        border_radius: BorderRadius::MAX,
        ..default()
    };
    let art = palette::art();
    let mut legend = commands.spawn((
        scope,
        MapLegend,
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(16.0),
            top: Val::Px(12.0),
            right: Val::Px(PANEL_WIDTH + 16.0),
            flex_direction: FlexDirection::Row,
            flex_wrap: FlexWrap::Wrap,
            align_items: AlignItems::Center,
            column_gap: Val::Px(12.0),
            row_gap: Val::Px(4.0),
            // Art theme: the legend sits on a plate over the ground.
            padding: if art {
                UiRect::axes(Val::Px(8.0), Val::Px(4.0))
            } else {
                UiRect::default()
            },
            ..default()
        },
    ));
    if art {
        legend.insert(BackgroundColor(crate::art::tokens::plate()));
    }
    legend.with_children(|l| {
        l.spawn((LegendKey, text("TERRAIN", 10.0, palette::TEXT_FAINT)));
        for terrain in palette::TERRAINS {
            let mut node = square();
            node.border = UiRect::all(Val::Px(1.0));
            l.spawn((
                LegendKey,
                (
                    Node {
                        align_items: AlignItems::Center,
                        column_gap: Val::Px(5.0),
                        ..default()
                    },
                    children![
                        (
                            node,
                            BackgroundColor(if art {
                                crate::art::legend_swatch(terrain)
                            } else {
                                palette::terrain_color(terrain)
                            }),
                            BorderColor::all(palette::ZONE_RING),
                        ),
                        text(terrain, 11.0, palette::TEXT_MUTED),
                    ],
                ),
            ));
        }
        l.spawn((
            LegendKey,
            swatch(
                Node {
                    width: Val::Px(14.0),
                    height: Val::Px(3.0),
                    ..default()
                },
                palette::FLOOD,
                None,
                "flooded route",
            ),
        ));
        l.spawn((LegendKey, text("  FAUNA", 10.0, palette::TEXT_FAINT)));
        l.spawn((
            LegendKey,
            swatch(dot(8.0), palette::fauna_color("grazer"), None, "grazer"),
        ));
        // Stalkers are triangles on the map; a small square here.
        l.spawn((
            LegendKey,
            swatch(square(), palette::fauna_color("stalker"), None, "stalker"),
        ));
        let mut ring = dot(13.0);
        ring.border = UiRect::all(Val::Px(2.0));
        l.spawn((
            LegendKey,
            swatch(
                ring,
                palette::fauna_color("leviathan"),
                Some(palette::fauna_color("leviathan")),
                "leviathan",
            ),
        ));
        l.spawn((LegendKey, text("  NODES", 10.0, palette::TEXT_FAINT)));
        let nodes = [
            (icons.ore.clone(), "ore", "thermal"),
            (icons.crystal.clone(), "crystal", "power"),
            (icons.flora.clone(), "xenoflora", "biofilter"),
        ];
        for (image, name, lane) in nodes {
            let color = palette::lane_color(lane);
            l.spawn((
                LegendKey,
                (
                    Node {
                        align_items: AlignItems::Center,
                        column_gap: Val::Px(5.0),
                        ..default()
                    },
                    children![
                        (
                            ImageNode {
                                image,
                                color,
                                ..default()
                            },
                            Node {
                                width: Val::Px(12.0),
                                height: Val::Px(12.0),
                                ..default()
                            },
                        ),
                        text(format!("{name} ({lane})"), 11.0, palette::TEXT_MUTED),
                    ],
                ),
            ));
        }
        l.spawn((
            LegendKey,
            text(
                "dim node: thaw-gated, bar: quantity left",
                11.0,
                palette::TEXT_FAINT,
            ),
        ));
    });
}

/// "FOCUS FOURIER   LAYERS fog (derived, frames every 4 ticks)", or None when
/// the team is in focus and no layer is on.
pub fn layers_line(focus: Focus, layers: &Layers, stride: u64) -> Option<String> {
    let mut parts = Vec::new();
    // The art theme marks the followed scientist on its team card; the
    // line shows only with an analysis layer on.
    if palette::art() && layers.on().is_empty() {
        return None;
    }
    if let Some(k) = focus.scientist() {
        parts.push(if palette::art() {
            format!("FOLLOWING {}", words::scientist_name(k).to_uppercase())
        } else {
            format!("FOCUS {}", words::scientist_name(k).to_uppercase())
        });
    }
    let on = layers.on();
    if !on.is_empty() {
        let mut s = format!("LAYERS {}", on.join(", "));
        if layers.any_derived() {
            let every = if stride == 1 {
                "every tick".to_string()
            } else {
                format!("every {stride} ticks")
            };
            s.push_str(&format!(" (derived, frames {every})"));
        }
        parts.push(s);
    }
    (!parts.is_empty()).then(|| parts.join("   "))
}

fn update_layers_text(
    focus: Res<Focus>,
    layers: Res<Layers>,
    replay: Res<ReplayRes>,
    mut texts: Query<(&mut Text, &mut Node), With<LayersText>>,
    legend: Query<Entity, With<MapLegend>>,
    mut commands: Commands,
) {
    if !(focus.is_changed() || layers.is_changed() || replay.is_changed()) {
        return;
    }
    let line = layers_line(*focus, &layers, replay.stride());
    // The text is spawned the first time there is something to show, so
    // the plain view spawns exactly what it did before layers existed.
    if texts.is_empty() {
        if let (Some(line), Ok(legend)) = (&line, legend.single()) {
            commands
                .entity(legend)
                .with_child((text(line.clone(), 11.0, palette::TEXT), LayersText));
        }
        return;
    }
    for (mut t, mut node) in &mut texts {
        let display = if line.is_some() {
            Display::Flex
        } else {
            Display::None
        };
        if node.display != display {
            node.display = display;
        }
        let value = line.clone().unwrap_or_default();
        if t.0 != value {
            t.0 = value;
        }
    }
}

/// "geothermal_ore x5", "geothermal_ore x1" -> "geothermal ore x6".
pub fn cargo_summary(carrying: &[String]) -> String {
    let mut totals: Vec<(String, u32)> = Vec::new();
    for slot in carrying {
        let (name, qty) = match slot.rsplit_once(" x") {
            Some((name, qty)) => (name, qty.parse().unwrap_or(1)),
            None => (slot.as_str(), 1),
        };
        let name = name.replace('_', " ");
        match totals.iter_mut().find(|(n, _)| *n == name) {
            Some((_, total)) => *total += qty,
            None => totals.push((name, qty)),
        }
    }
    totals
        .iter()
        .map(|(name, qty)| format!("{name} x{qty}"))
        .collect::<Vec<_>>()
        .join(", ")
}

fn agent_detail(replay: &Replay, agent: usize, tick: f32, research: bool) -> String {
    let Some(a) = replay.try_frame(tick).and_then(|f| f.agents.get(agent)) else {
        return String::new();
    };
    if !research {
        return plain_agent_detail(replay, a);
    }
    let mut parts = Vec::new();
    if let Some(target) = &a.target
        && a.action != "noop"
    {
        let mut s = replay.target_label(target).to_string();
        if let Some(p) = a.progress {
            s.push_str(&format!(" {:.0}%", p * 100.0));
        }
        parts.push(s);
    }
    if a.carrying.is_empty() {
        if a.target.is_some() || a.last.is_some() {
            parts.push("empty-handed".into());
        }
    } else {
        parts.push(format!("carrying {}", cargo_summary(&a.carrying)));
    }
    if a.exhausted {
        parts.push("exhausted".into());
    }
    parts.join(" / ")
}

/// A scientist's line for players: "at Moss Hollow, 33% done, carrying 2
/// cryo crystal and 1 xenoflora". Node ids and raw targets stay in the
/// research line.
pub fn plain_agent_detail(replay: &Replay, a: &crate::replay::AgentFrame) -> String {
    let mut parts = Vec::new();
    if let Some(target) = &a.target
        && a.action != "noop"
    {
        let place = replay.target_label(target);
        let place = if place.starts_with("node ") || place.starts_with("station ") {
            "the site".to_string()
        } else {
            place.to_string()
        };
        let mut s = format!("at {place}");
        if let Some(p) = a.progress.filter(|p| *p > 0.0) {
            s.push_str(&format!(", {:.0}% done", p * 100.0));
        }
        parts.push(s);
    }
    if a.carrying.is_empty() {
        if a.target.is_some() || a.last.is_some() {
            parts.push("empty-handed".into());
        }
    } else {
        let summary = cargo_summary(&a.carrying);
        let items: Vec<String> = summary
            .split(", ")
            .map(|item| match item.rsplit_once(" x") {
                Some((name, n)) => format!("{n} {}", words::resource(&name.replace(' ', "_"))),
                None => item.to_string(),
            })
            .collect();
        parts.push(format!("carrying {}", items.join(" and ")));
    }
    if a.exhausted {
        parts.push("exhausted".into());
    }
    parts.join(", ")
}

/// A scientist's bandwidth at the playhead, from the frames when they
/// carry it (UI-8), else from the sidecar's metrics log rows: "7 / 10" and
/// the bar. For a while after a rejected send the bar takes the warning
/// color and the text says "rejected" (never color alone).
fn update_bandwidth(
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    pb: Res<Playback>,
    mut texts: Query<(&mut Text, &mut TextColor, &AgentBandwidthText)>,
    mut fills: Query<(&mut Node, &mut BackgroundColor, &AgentBandwidthFill)>,
) {
    let s = sidecar.0.as_ref();
    if replay.frames.is_empty() {
        return;
    }
    let sent = sends(&replay, s);
    let tick = pb.tick.max(0.0).floor() as u64;
    for (mut t, mut color, a) in &mut texts {
        let rejected = rejected_recently(sent, a.0, tick);
        let value = match (bandwidth_at(&replay, s, a.0, tick), rejected) {
            (Some((left, max)), false) => format!("{left} / {max}"),
            (Some((left, max)), true) => format!("rejected  {left} / {max}"),
            (None, _) => "-".into(),
        };
        if t.0 != value {
            t.0 = value;
        }
        let c = if rejected {
            palette::WARN
        } else {
            palette::TEXT_MUTED
        };
        if color.0 != c {
            color.0 = c;
        }
    }
    for (mut node, mut bg, a) in &mut fills {
        let frac = bandwidth_at(&replay, s, a.0, tick)
            .map(|(left, max)| left as f32 / max.max(1) as f32)
            .unwrap_or(0.0);
        let width = Val::Percent(100.0 * frac.clamp(0.0, 1.0));
        if node.width != width {
            node.width = width;
        }
        let color = if rejected_recently(sent, a.0, tick) {
            palette::WARN
        } else {
            palette::agent_color(a.0).with_alpha(0.6)
        };
        if bg.0 != color {
            bg.0 = color;
        }
    }
}

/// Whether scientist `agent` had a send rejected in the last
/// `REJECT_FLASH_TICKS` ticks.
pub fn rejected_recently(sends: Option<&Table<MessageRow>>, agent: usize, tick: u64) -> bool {
    sends.is_some_and(|s| {
        s.for_agent(agent, tick.saturating_sub(REJECT_FLASH_TICKS)..=tick)
            .iter()
            .any(|m| fate(m.status.as_deref()) == Fate::Rejected)
    })
}

/// The log with the message layer on: the newest sends with their status,
/// in the sender's color, the warning color when they did not arrive.
pub fn message_log(s: &Table<MessageRow>, tick: u64, limit: usize) -> Vec<(String, Color)> {
    s.in_range(0..=tick)
        .iter()
        .rev()
        .take(limit)
        .map(|m| {
            let status = crate::markers::words(m.status.as_deref().unwrap_or("sent"));
            let line = format!(
                "{} {}: {status}",
                words::scientist_name(m.agent),
                content_text(m)
            );
            let short = trim_log_line(&line);
            let color = match fate(m.status.as_deref()) {
                Fate::Delivered => palette::agent_color(m.agent),
                _ => palette::WARN,
            };
            (format!("{:>5}  {short}", m.tick), color)
        })
        .collect()
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn update_hud(
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    layers: Res<Layers>,
    pb: Res<Playback>,
    feed: Option<Res<LiveFeed>>,
    mut texts: ParamSet<(
        Query<&mut Text, With<TickText>>,
        Query<&mut Text, With<HealthText>>,
        Query<(&mut Text, &BufferText)>,
        Query<(&mut Text, &AgentActionText)>,
        Query<(&mut Text, &AgentEnergyText)>,
        Query<(&mut Text, &mut TextColor, &HudText)>,
    )>,
    mut nodes: ParamSet<(
        Query<(&mut Node, &mut BackgroundColor), With<HealthFill>>,
        Query<(&mut Node, &BufferFill)>,
        Query<(&mut Node, &AgentEnergyFill)>,
        Query<&mut BorderColor, With<OutcomeBadge>>,
        Query<&mut Node, With<MissionFill>>,
    )>,
) {
    let tick = pb.tick;
    let Some(frame) = replay.try_frame(tick) else {
        return;
    };
    let ep = &replay.episode;
    let end = replay.timeline_end();
    let max_ticks = ep.max_ticks.map(|m| m as f32).unwrap_or(end);
    let health = replay.health(tick);
    let health_frac = (health / ep.initial_integrity.max(1.0)).clamp(0.0, 1.0);
    let tick_u = tick.max(0.0) as u64;

    let research = crate::timeline::research(&layers);
    let rate = ep.tick_rate.unwrap_or(words::DEFAULT_TICK_RATE);
    set_text(
        &mut texts.p0(),
        if research {
            format!("Tick {:.0} / {:.0}", tick.floor(), max_ticks)
        } else {
            format!(
                "{} / {}",
                words::mission_clock(tick as f64, rate),
                words::mission_clock(max_ticks as f64, rate)
            )
        },
    );
    set_text(
        &mut texts.p1(),
        if research {
            format!("{health:.1} / {:.0}", ep.initial_integrity)
        } else {
            format!("{health:.0} / {:.0}", ep.initial_integrity)
        },
    );
    for (mut t, lane) in &mut texts.p2() {
        let value = frame.buffers.as_ref().and_then(|b| b.get(lane.0)).copied();
        let max = replay
            .subsystems
            .get(lane.0)
            .map(|s| s.buffer_max)
            .unwrap_or(0.0);
        let s = match value {
            Some(v) if research => format!("{v:.1} / {max:.0}"),
            Some(v) => words::percent(v / max.max(1e-3)),
            None => "-".into(),
        };
        if t.0 != s {
            t.0 = s;
        }
    }
    for (mut t, a) in &mut texts.p3() {
        let s = frame
            .agents
            .get(a.0)
            .map(|x| {
                let action = x.display_action(tick_u).to_string();
                if palette::art() {
                    match action.as_str() {
                        "noop" | "idle" | "wait" => "WAITING".to_string(),
                        _ => action.to_uppercase(),
                    }
                } else {
                    action
                }
            })
            .unwrap_or_default();
        if t.0 != s {
            t.0 = s;
        }
    }
    for (mut t, a) in &mut texts.p4() {
        let s = frame
            .agents
            .get(a.0)
            .and_then(|x| x.energy)
            .map(|e| format!("{e:.0}"))
            .unwrap_or_default();
        if t.0 != s {
            t.0 = s;
        }
    }

    let sent = sends(&replay, sidecar.0.as_ref()).filter(|_| layers.messages);
    let log: Vec<(String, Color)> = match sent {
        Some(s) => message_log(s, tick_u, LOG_LINES),
        None => replay
            .recent_log(tick, LOG_LINES)
            .into_iter()
            .map(|entry| log_line(&entry, (!research).then_some(rate), Some(&replay)))
            .collect(),
    };
    let status = match &feed {
        Some(f) if pb.following => format!("{}  (following, L to pause)", f.status),
        Some(f) => format!("{}  (L to follow)", f.status),
        None => String::new(),
    };
    let (conn, conn_color) = feed
        .as_ref()
        .map(|f| f.conn.label())
        .unwrap_or((String::new(), palette::TEXT_MUTED));
    let fauna = fauna_summary(&replay, frame);
    let (outcome, outcome_color) = outcome_label(&replay);
    for (mut t, mut color, which) in &mut texts.p5() {
        let s = match *which {
            HudText::AgentDetail(i) => agent_detail(&replay, i, tick, research),
            HudText::LogLine(0) if log.is_empty() => "none yet".to_string(),
            HudText::LogLine(i) => match log.get(i) {
                Some((line, c)) => {
                    if color.0 != *c {
                        color.0 = *c;
                    }
                    line.clone()
                }
                None => String::new(),
            },
            HudText::Fauna if palette::art() && !research => fit_list(&fauna, WILDLIFE_CHARS),
            HudText::Fauna => fauna.clone(),
            HudText::Conn => {
                if color.0 != conn_color {
                    color.0 = conn_color;
                }
                conn.to_uppercase()
            }
            HudText::Status => status.clone(),
            HudText::Thaw => frame
                .thaw
                .map(|v| {
                    if palette::art() && !crate::timeline::research(&layers) {
                        format!("Thaw {:.0}%", v * 100.0)
                    } else if palette::art() {
                        crate::art::front::hud_line(&replay, pb.tick, v)
                    } else {
                        format!("thaw {:.0}%", v * 100.0)
                    }
                })
                .unwrap_or_default(),
            HudText::Outcome => {
                if color.0 != outcome_color {
                    color.0 = outcome_color;
                }
                outcome.clone()
            }
        };
        if t.0 != s {
            t.0 = s;
        }
    }

    if let Ok((mut node, mut bg)) = nodes.p0().single_mut() {
        node.width = Val::Percent(100.0 * health_frac);
        bg.0 = palette::health_color(health_frac);
    }
    for (mut node, lane) in &mut nodes.p1() {
        let value = frame
            .buffers
            .as_ref()
            .and_then(|b| b.get(lane.0))
            .copied()
            .unwrap_or(0.0);
        let max = replay
            .subsystems
            .get(lane.0)
            .map(|s| s.buffer_max)
            .unwrap_or(1.0)
            .max(1e-3);
        node.width = Val::Percent(100.0 * (value / max).clamp(0.0, 1.0));
    }
    for (mut node, a) in &mut nodes.p2() {
        let e = frame.agents.get(a.0).and_then(|x| x.energy).unwrap_or(0.0);
        node.width = Val::Percent(100.0 * (e / ep.max_energy.max(1.0)).clamp(0.0, 1.0));
    }
    if let Ok(mut border) = nodes.p3().single_mut() {
        let target = BorderColor::all(outcome_color);
        if *border != target {
            *border = target;
        }
    }
    if let Ok(mut node) = nodes.p4().single_mut() {
        node.width = Val::Percent(100.0 * (tick / max_ticks.max(1.0)).clamp(0.0, 1.0));
    }
}

/// What a message said, in player words. The kinds that name a place
/// (a claim, a sighting, a threat, a rally, a ping) name its zone from the
/// map, never an id or coordinates, when the map is at hand.
fn said(payload: &serde_json::Value, replay: Option<&Replay>) -> String {
    let kind = payload
        .as_object()
        .and_then(|o| o.keys().next())
        .map(String::as_str);
    match (replay, kind) {
        (
            Some(r),
            Some("Intent" | "ResourceSighting" | "ThreatAlert" | "FaunaAlert" | "Rally" | "Ping"),
        ) => crate::intent::message_words(r, &serde_json::Value::Null, Some(payload)),
        _ => adapter::message_text(payload),
    }
}

/// "  1234  Fourier: heading to Ember Flats" in the sender's color, or an event
/// in the muted color. With a tick rate (the players' view) the tick is a
/// mission clock and the sender's name: "0:20  Fourier: heading to ...".
fn log_line(entry: &LogEntry, plain: Option<f32>, replay: Option<&Replay>) -> (String, Color) {
    let (tick, line, color) = match entry {
        LogEntry::Message {
            agent,
            tick,
            payload,
        } => (
            *tick,
            format!(
                "{}: {}",
                words::scientist_name(*agent),
                said(payload, replay)
            ),
            palette::agent_color(*agent),
        ),
        LogEntry::Event { tick, text } => (*tick, plain_event(text), palette::TEXT_MUTED),
    };
    match plain {
        Some(rate) => {
            let line = plain_event(&line);
            let mut chars = line.chars();
            let line: String = chars
                .next()
                .map(|f| f.to_uppercase().chain(chars).collect())
                .unwrap_or_default();
            (
                format!(
                    "{}  {}",
                    words::mission_clock(tick as f64, rate),
                    fit_words(&line, ACTIVITY_CHARS)
                ),
                color,
            )
        }
        None => (format!("{tick:>5}  {}", trim_log_line(&line)), color),
    }
}

/// An event line in player words: no `snake_case:` tag, scientists by
/// name, whole numbers, and "to" for arrows. "fauna_struck: stalker struck
/// scientist 0 for 12.20 energy" reads "stalker struck Fourier for 12
/// energy".
fn plain_event(line: &str) -> String {
    let flat = line.replace(['\n', '\r'], " ");
    let body = match flat.split_once(": ") {
        Some((tag, rest))
            if !tag.is_empty() && tag.chars().all(|c| c.is_ascii_lowercase() || c == '_') =>
        {
            rest.to_string()
        }
        _ => flat,
    };
    let words: Vec<String> = body
        .replace(" -> ", " to ")
        .replace("->", " to ")
        .split(' ')
        .map(str::to_string)
        .collect();
    let mut out: Vec<String> = Vec::new();
    let mut i = 0;
    while i < words.len() {
        let w = &words[i];
        if w == "scientist"
            && let Some(k) = words.get(i + 1).and_then(|n| n.parse::<usize>().ok())
        {
            out.push(words::scientist_name(k));
            i += 2;
            continue;
        }
        match w.parse::<f64>() {
            Ok(v) if w.contains('.') => out.push(format!("{}", v.round() as i64)),
            _ => out.push(w.clone()),
        }
        i += 1;
    }
    out.join(" ")
}

/// A ", " list cut to the whole items that fit in `max` characters, with
/// an ellipsis when any were left out: "1 leviathan (Zone 4), 2 stalkers…".
fn fit_list(list: &str, max: usize) -> String {
    if list.chars().count() <= max {
        return list.to_string();
    }
    let mut out = String::new();
    for item in list.split(", ") {
        let next = if out.is_empty() {
            item.chars().count()
        } else {
            out.chars().count() + 2 + item.chars().count()
        };
        if next + 1 > max {
            break;
        }
        if !out.is_empty() {
            out.push_str(", ");
        }
        out.push_str(item);
    }
    if out.is_empty() {
        return fit_words(list, max);
    }
    format!("{out}…")
}

/// `line` cut to at most `max` characters at a word boundary, with an
/// ellipsis when anything was cut: a line never ends mid-word.
fn fit_words(line: &str, max: usize) -> String {
    if line.chars().count() <= max {
        return line.to_string();
    }
    let mut out = String::new();
    for w in line.split(' ') {
        let next = if out.is_empty() {
            w.chars().count()
        } else {
            out.chars().count() + 1 + w.chars().count()
        };
        if next + 1 > max {
            break;
        }
        if !out.is_empty() {
            out.push(' ');
        }
        out.push_str(w);
    }
    let out = out.trim_end_matches([',', ';', ':']).to_string();
    format!("{out}…")
}

fn trim_log_line(line: &str) -> String {
    let flat = line.replace(['\n', '\r'], " ");
    if flat.chars().count() <= LOG_CHARS {
        return flat;
    }
    let prefix = flat.chars().take(LOG_CHARS - 3).collect::<String>();
    let short = prefix
        .rsplit_once(' ')
        .map_or(prefix.as_str(), |(head, _)| head);
    format!("{short}...")
}

/// "2 grazers, 1 leviathan at Vent Ridge" for the fauna in a frame.
pub fn fauna_summary(replay: &Replay, frame: &Frame) -> String {
    if frame.fauna.is_empty() {
        return "none".to_string();
    }
    let mut counts: Vec<(&str, usize)> = Vec::new();
    for f in &frame.fauna {
        match counts.iter_mut().find(|(k, _)| *k == f.kind) {
            Some((_, n)) => *n += 1,
            None => counts.push((f.kind.as_str(), 1)),
        }
    }
    counts.sort_by_key(|(k, _)| match *k {
        "leviathan" => 0,
        "stalker" => 1,
        _ => 2,
    });
    let lev_zones: Vec<&str> = frame
        .fauna
        .iter()
        .filter(|f| f.kind == "leviathan")
        .filter_map(|f| f.zone)
        .map(|z| replay.target_label_zone(z))
        .collect();
    let mut parts: Vec<String> = counts
        .iter()
        .map(|(k, n)| {
            let plural = if *n == 1 { "" } else { "s" };
            if *k == "leviathan" && !lev_zones.is_empty() {
                format!("{n} {k}{plural} ({})", lev_zones.join(", "))
            } else {
                format!("{n} {k}{plural}")
            }
        })
        .collect();
    let hunting = frame
        .fauna
        .iter()
        .filter(|f| matches!(f.state.as_str(), "hunting" | "attacking"))
        .count();
    if hunting > 0 {
        parts.push(format!("{hunting} hunting"));
    }
    parts.join(", ")
}

pub fn set_text(query: &mut Query<&mut Text, impl bevy::ecs::query::QueryFilter>, value: String) {
    for mut t in query.iter_mut() {
        if t.0 != value {
            t.0 = value.clone();
        }
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn the_key_hint_fades_to_the_caption_at_a_keypress() {
        use bevy::prelude::*;
        let mut app = App::new();
        app.insert_resource(crate::ui::clock::Motion::Clip)
            .init_resource::<Time>()
            .init_resource::<Time<Real>>()
            .init_resource::<ButtonInput<KeyCode>>()
            .add_systems(Update, super::retire_key_hint);
        let hint = app
            .world_mut()
            .spawn((
                Text::new("SPACE PLAY"),
                TextColor(crate::ui::tokens::color::DIM),
                super::KeyHint {
                    caption: "REPLAY".into(),
                    fading: None,
                },
            ))
            .id();
        app.update();
        assert_eq!(app.world().get::<Text>(hint).unwrap().0, "SPACE PLAY");
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::Space);
        for _ in 0..8 {
            app.world_mut()
                .resource_mut::<Time>()
                .advance_by(std::time::Duration::from_millis(100));
            app.update();
        }
        assert_eq!(app.world().get::<Text>(hint).unwrap().0, "REPLAY");
        assert!(app.world().get::<super::KeyHint>(hint).is_none());
    }

    use super::{fit_list, fit_words, plain_event};

    #[test]
    fn activity_lines_read_in_player_words_and_never_end_mid_word() {
        let payload = serde_json::json!("heading to the basin");
        let message = crate::replay::LogEntry::Message {
            agent: 0,
            tick: 60,
            payload: &payload,
        };
        let event = crate::replay::LogEntry::Event {
            tick: 60,
            text: "fauna_struck: stalker struck scientist 0 for 12.20 energy",
        };
        for rate in [None, Some(60.0)] {
            assert!(super::log_line(&message, rate, None).0.contains("Fourier:"));
            assert!(
                super::log_line(&event, rate, None)
                    .0
                    .contains("struck Fourier")
            );
        }
        let line = plain_event("fauna_struck: stalker struck scientist 0 for 12.20 energy");
        assert_eq!(line, "stalker struck Fourier for 12 energy");
        assert_eq!(plain_event("Zone 3 -> flooded"), "Zone 3 to flooded");
        let long = "1 leviathan (Zone 4), 2 stalkers, 1 grazer, 1 hunting";
        let fit = fit_words(long, 40);
        assert!(fit.chars().count() <= 40, "{fit}");
        assert!(fit.ends_with('…'));
        let kept = fit.trim_end_matches('…');
        assert!(
            long.starts_with(kept) && long[kept.len()..].starts_with([' ', ',']),
            "{fit}"
        );
        assert_eq!(fit_words("Stalker spawned", 40), "Stalker spawned");
        assert_eq!(fit_list(long, 40), "1 leviathan (Zone 4), 2 stalkers…");
    }

    #[test]
    fn the_players_log_reads_a_clock_and_the_research_log_ticks() {
        let e = crate::replay::LogEntry::Event {
            tick: 1907,
            text: "fauna_spawned: leviathan spawned",
        };
        assert_eq!(
            super::log_line(&e, Some(60.0), None).0,
            "0:31  Leviathan spawned"
        );
        assert_eq!(
            super::log_line(&e, None, None).0,
            " 1907  leviathan spawned"
        );
    }

    #[test]
    fn cargo_is_summed_by_item() {
        let slots = ["geothermal_ore x5", "cryo_crystal x2", "geothermal_ore x1"].map(String::from);
        assert_eq!(
            super::cargo_summary(&slots),
            "geothermal ore x6, cryo crystal x2"
        );
    }
}
