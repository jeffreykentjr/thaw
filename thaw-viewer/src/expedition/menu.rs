use super::Expedition;
use crate::seat::SeatRes;
use crate::ui::{
    Face, UiKit,
    interaction::{ControlButton, UiInteraction},
    screens::{MenuAction, Screen},
    tokens::color,
    widgets::UiButton,
};
use bevy::prelude::*;

#[derive(Component, Clone, Copy)]
enum Select {
    Details,
    Log,
    Previous,
    Next,
    Mission(usize),
    Board,
    Case,
    Guide,
    Mode,
    Pace,
    Save,
    Load,
    Retry,
    Home,
}
#[derive(Component)]
enum Label {
    Number,
    Board,
    Case,
    Guide,
    Name,
    Dispatch,
    Goal,
    Crew,
    Pace,
    Help,
    Summary,
    Setup,
    More,
    Continue,
}

#[derive(Component, Clone, Copy)]
enum StationKey {
    Start,
    Action,
    Page,
    Pause,
}

const WHITE: Color = Color::srgb(1., 0.977, 0.914);
const ICE: Color = Color::srgb(0.70, 0.875, 0.94);
const AMBER: Color = Color::srgb(1., 0.73, 0.33);
const VISOR: Color = Color::srgb(0.012, 0.048, 0.082);
const SEA: Color = Color::srgb(0.018, 0.327, 0.376);
const KEYS: Color = Color::srgb(0.68, 0.81, 0.85);

fn key(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    label: &str,
    hint: &str,
    kind: StationKey,
    action: impl Bundle,
) {
    let (size, ink) = match kind {
        StationKey::Start => (23., color::INK),
        StationKey::Pause => (19., color::INK),
        StationKey::Page => (21., WHITE),
        StationKey::Action => (28., AMBER),
    };
    station_key(
        p,
        kit,
        hint,
        kind,
        action,
        kit.text(label, Face::Strong, size, ink),
    );
}

fn station_key(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    hint: &str,
    kind: StationKey,
    action: impl Bundle,
    text: impl Bundle,
) {
    let primary = matches!(kind, StationKey::Start | StationKey::Action);
    let field = matches!(kind, StationKey::Pause | StationKey::Start);
    p.spawn((
        ControlButton,
        UiButton::default(),
        kind,
        Node {
            min_height: Val::Px(if primary { 44. } else { 36. }),
            flex_grow: if field { 1. } else { 0. },
            height: Val::Px(if primary { 55. } else { 42. }),
            padding: UiRect::horizontal(Val::Px(if field { 14. } else { 8. })),
            justify_content: JustifyContent::SpaceBetween,
            align_items: AlignItems::Center,
            column_gap: Val::Px(12.),
            ..default()
        },
        BackgroundColor(Color::NONE),
        action,
    ))
    .with_children(|b| {
        b.spawn(text);
        if !hint.is_empty() {
            let ink = match kind {
                StationKey::Action => AMBER,
                StationKey::Page => ICE,
                _ => KEYS,
            };
            b.spawn(kit.text(hint, Face::Mono, 16., ink));
        }
    });
}

fn station_keys(mut keys: Query<(&StationKey, &UiButton, &UiInteraction, &mut BackgroundColor)>) {
    use StationKey::*;
    use UiInteraction::*;
    for (key, button, pointer, mut bg) in &mut keys {
        let paint = match (key, button.disabled, *pointer) {
            (_, true, _) => VISOR,
            (Start, _, None) => SEA,
            (Start, _, Hovered) => Color::srgb(0.04, 0.414, 0.464),
            (Start, _, Pressed) => VISOR,
            (_, _, None) => Color::NONE,
            (Action, _, Hovered) => AMBER.with_alpha(0.14),
            (_, _, Hovered) => ICE.with_alpha(0.14),
            (_, _, Pressed) => ICE.with_alpha(0.26),
        };
        bg.set_if_neq(BackgroundColor(paint));
    }
}

fn pair() -> Node {
    Node {
        column_gap: Val::Px(24.),
        align_items: AlignItems::Center,
        ..default()
    }
}

fn instrument(
    parent: &mut ChildSpawnerCommands,
    kit: &UiKit,
    draw: impl FnOnce(&mut ChildSpawnerCommands),
) {
    parent
        .spawn((
            ImageNode {
                image: kit.art.rime.clone(),
                image_mode: NodeImageMode::Stretch,
                ..default()
            },
            Node {
                position_type: PositionType::Absolute,
                left: Val::ZERO,
                height: Val::Percent(100.),
                width: Val::Px(615.),
                max_width: Val::Percent(100.),
                ..default()
            },
        ))
        .with_children(|r| {
            r.spawn(Node {
                width: Val::Percent(100.),
                height: Val::Percent(100.),
                padding: UiRect {
                    left: Val::Px(49.),
                    right: Val::Px(64.),
                    top: Val::Px(12.),
                    bottom: Val::Px(12.),
                },
                flex_direction: FlexDirection::Column,
                justify_content: JustifyContent::Center,
                row_gap: Val::Px(7.),
                ..default()
            })
            .with_children(draw);
        });
}

fn wordmark(kit: &UiKit, height: f32) -> impl Bundle + use<> {
    (
        ImageNode::new(kit.art.thaw.clone()),
        Node {
            width: Val::Px(height * 4.32),
            height: Val::Px(height),
            margin: UiRect::vertical(Val::Px(height * 0.13)),
            flex_shrink: 0.,
            ..default()
        },
    )
}

#[derive(Resource, Default, PartialEq)]
struct Details(bool);

#[derive(Component)]
struct Expanded;

fn reveal_details(details: Res<Details>, mut panels: Query<&mut Node, With<Expanded>>) {
    if details.is_changed() {
        for mut panel in &mut panels {
            panel.display = if details.0 {
                Display::Flex
            } else {
                Display::None
            };
        }
    }
}

// The station fills the window. Smoke at the edges keeps the type legible
// against snow while leaving the crew and the dome in clear light.
fn visor(
    parent: &mut ChildSpawnerCommands,
    kit: &UiKit,
    title: bool,
    draw: impl FnOnce(&mut ChildSpawnerCommands),
) {
    let full = || Node {
        position_type: PositionType::Absolute,
        top: Val::ZERO,
        left: Val::ZERO,
        width: Val::Percent(100.),
        height: Val::Percent(100.),
        ..default()
    };
    parent.spawn((
        full(),
        BackgroundGradient(vec![
            LinearGradient::to_bottom(vec![
                ColorStop::new(VISOR.with_alpha(0.98), Val::ZERO),
                ColorStop::new(VISOR.with_alpha(0.86), Val::Px(82.)),
                ColorStop::new(VISOR.with_alpha(0.), Val::Px(205.)),
            ])
            .into(),
            LinearGradient::to_top(vec![
                ColorStop::new(VISOR, Val::ZERO),
                ColorStop::new(VISOR.with_alpha(0.96), Val::Px(148.)),
                ColorStop::new(VISOR.with_alpha(0.87), Val::Px(276.)),
                ColorStop::new(VISOR.with_alpha(0.), Val::Px(465.)),
            ])
            .into(),
        ]),
    ));
    parent.spawn((
        Expanded,
        Node {
            display: Display::None,
            ..full()
        },
        BackgroundColor(VISOR.with_alpha(0.86)),
    ));
    parent
        .spawn(Node {
            flex_direction: FlexDirection::Column,
            padding: UiRect::axes(Val::Percent(5.), Val::Px(34.)),
            justify_content: JustifyContent::SpaceBetween,
            ..full()
        })
        .with_children(|s| {
            s.spawn(Node {
                align_items: AlignItems::Center,
                column_gap: Val::Px(20.),
                ..default()
            })
            .with_children(|top| {
                top.spawn(wordmark(kit, 45.));
                if title {
                    top.spawn(Node {
                        flex_grow: 1.,
                        ..default()
                    });
                    key(top, kit, "Resume save", "L", StationKey::Page, Select::Load);
                    key(top, kit, "Field log", "J", StationKey::Page, Select::Log);
                    key(
                        top,
                        kit,
                        "Sound",
                        "",
                        StationKey::Page,
                        MenuAction::Settings,
                    );
                    key(top, kit, "Quit", "", StationKey::Page, MenuAction::Quit);
                }
            });
            s.spawn(Node {
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(7.),
                ..default()
            })
            .with_children(draw);
        });
}

fn measure() -> Node {
    Node {
        max_width: Val::Px(765.),
        ..default()
    }
}

fn line() -> Node {
    Node {
        flex_wrap: FlexWrap::Wrap,
        column_gap: Val::Px(24.),
        align_items: AlignItems::Center,
        ..default()
    }
}

fn mission_arrow(p: &mut ChildSpawnerCommands, kit: &UiKit, previous: bool) {
    p.spawn((
        ControlButton,
        UiButton::default(),
        StationKey::Page,
        if previous {
            Select::Previous
        } else {
            Select::Next
        },
        Node {
            width: Val::Px(44.),
            height: Val::Px(44.),
            align_items: AlignItems::Center,
            justify_content: JustifyContent::Center,
            ..default()
        },
        BackgroundColor(Color::NONE),
        children![kit.text(if previous { "‹" } else { "›" }, Face::Strong, 36., WHITE)],
    ));
}

pub fn briefing(parent: &mut ChildSpawnerCommands, kit: &UiKit) {
    use StationKey::{Action, Page};
    visor(parent, kit, true, |p| {
        p.spawn(Node {
            align_items: AlignItems::Center,
            margin: UiRect::left(Val::Px(-14.)),
            ..default()
        })
        .with_children(|s| {
            mission_arrow(s, kit, true);
            s.spawn((kit.text("", Face::Strong, 21., ICE), Label::Number));
            mission_arrow(s, kit, false);
        });
        p.spawn((kit.text("", Face::Display, 61., WHITE), Label::Name));
        p.spawn((kit.text("", Face::Body, 23., WHITE), Label::Goal, measure()));

        p.spawn((
            Expanded,
            Node {
                display: Display::None,
                flex_direction: FlexDirection::Column,
                margin: UiRect::top(Val::Px(14.)),
                row_gap: Val::Px(16.),
                ..default()
            },
        ))
        .with_children(|extra| {
            extra
                .spawn(Node {
                    align_items: AlignItems::Center,
                    column_gap: Val::Px(16.),
                    ..measure()
                })
                .with_children(|row| {
                    row.spawn((
                        Node {
                            width: Val::Px(70.),
                            height: Val::Px(70.),
                            flex_shrink: 0.,
                            ..default()
                        },
                        ImageNode::new(kit.art.portrait(0)),
                        Speaker,
                    ));
                    row.spawn((
                        kit.text("", Face::Strong, 20., ICE),
                        Label::Dispatch,
                        Node {
                            flex_basis: Val::ZERO,
                            flex_grow: 1.,
                            ..default()
                        },
                    ));
                });
            extra.spawn(line()).with_children(|row| {
                let label = |kind| (kit.text("", Face::Strong, 21., WHITE), kind);
                station_key(row, kit, "C", Page, Select::Mode, label(Label::Crew));
                station_key(row, kit, "P", Page, Select::Pace, label(Label::Pace));
                station_key(row, kit, "T", Page, Select::Guide, label(Label::Guide));
                station_key(row, kit, "S", Page, Select::Case, label(Label::Case));
            });
        });

        p.spawn(Node {
            margin: UiRect::top(Val::Px(15.)),
            ..line()
        })
        .with_children(|row| {
            let label = |kind| (kit.text("", Face::Strong, 21., WHITE), kind);
            station_key(row, kit, "B", Page, Select::Details, label(Label::Setup));
            station_key(row, kit, "X", Page, Select::Board, label(Label::Board));
            row.spawn(Node {
                flex_grow: 1.,
                ..default()
            });
            key(row, kit, "Start shift", "Enter", Action, MenuAction::Begin);
        });
    });
}

#[derive(Component)]
struct Speaker;

// Game panels are positioned independently so they can reflow on small
// screens. Keep them off the station until the player leaves the briefing.
#[allow(clippy::type_complexity)]
fn title_scene(
    screen: Res<Screen>,
    seat: Res<SeatRes>,
    mut hud: Query<
        (&mut Visibility, Has<crate::intent::IntentTag>),
        Or<(
            With<crate::intent::IntentTag>,
            With<crate::seat::hud::SeatPanel>,
            With<crate::seat::hud::EndCard>,
            With<crate::seat::hud::AlertStrip>,
            With<crate::seat::hud::ScenarioProgressCard>,
            With<crate::seat::controls::ControlsRoot>,
        )>,
    >,
) {
    for (mut v, name) in &mut hud {
        if *screen == Screen::Title || (name && (*screen != Screen::Play || seat.end.is_some())) {
            v.set_if_neq(Visibility::Hidden);
        }
    }
}

pub fn debrief_buttons(
    parent: &mut ChildSpawnerCommands,
    kit: &UiKit,
    outcome: impl Component,
    report: impl Component,
) {
    use StationKey::{Action, Page};
    visor(parent, kit, false, |p| {
        p.spawn((kit.text("", Face::Strong, 22., ICE), Label::Name));
        p.spawn((kit.text("", Face::Display, 61., WHITE), outcome));
        p.spawn((
            kit.text("", Face::Body, 23., WHITE),
            Label::Summary,
            measure(),
        ));
        p.spawn((
            Expanded,
            Node {
                display: Display::None,
                margin: UiRect::vertical(Val::Px(12.)),
                ..measure()
            },
            kit.text("", Face::Body, 20., ICE),
            report,
        ));
        p.spawn(Node {
            margin: UiRect::top(Val::Px(15.)),
            ..line()
        })
        .with_children(|row| {
            station_key(
                row,
                kit,
                "B",
                Page,
                Select::Details,
                (kit.text("", Face::Strong, 21., WHITE), Label::More),
            );
            key(row, kit, "Replay mission", "R", Page, Select::Retry);
            row.spawn(Node {
                flex_grow: 1.,
                ..default()
            });
            station_key(
                row,
                kit,
                "N",
                Action,
                Select::Home,
                (kit.text("", Face::Strong, 28., AMBER), Label::Continue),
            );
        });
    });
}

fn summary(seat: &SeatRes, campaign: &super::Campaign, expanded: bool) -> String {
    let Some(end) = &seat.end else {
        return String::new();
    };
    if end.outcome == "win" && campaign.challenge.is_some() {
        // Challenges close with a single radio line instead of a story scene.
        let letter = campaign.mission().dispatch();
        format!("{}    “{}”", letter.sender, letter.reply)
    } else if end.outcome == "win" {
        if expanded && let Some(scene) = campaign.scene(campaign.chapter) {
            return scene.finding;
        }
        end.survival_ticks
            .map(|tick| {
                let time = crate::ui::words::mission_clock(tick as f64, campaign.pace() as f32);
                format!("Nansen held for {time}.")
            })
            .unwrap_or_default()
    } else {
        end.score["retry"]
            .as_str()
            .unwrap_or("Try learning pace for more time at the controls.")
            .into()
    }
}

pub fn pause_buttons(parent: &mut ChildSpawnerCommands, kit: &UiKit) {
    instrument(parent, kit, |p| {
        p.spawn(kit.text("Shift paused", Face::Display, 56., color::INK));
        p.spawn((kit.text("", Face::Strong, 20., KEYS), Label::Name));
        p.spawn(kit.hairline());
        for (left, right) in [
            ("O    Orders", "Tab    Switch scientist"),
            ("M    Move", "V        Helmet view"),
            ("G    Gather", "P        Process"),
            ("D    Deposit", "B        Local actions"),
            ("H    Sent commands", "F        Hold to speed up"),
        ] {
            p.spawn(pair()).with_children(|row| {
                row.spawn((
                    kit.text(left, Face::Strong, 18., KEYS),
                    Node {
                        width: Val::Px(183.),
                        ..default()
                    },
                ));
                row.spawn(kit.text(right, Face::Strong, 18., KEYS));
            });
        }
        p.spawn(kit.hairline());
        key(
            p,
            kit,
            "Resume shift",
            "Esc",
            StationKey::Start,
            MenuAction::Resume,
        );
        key(
            p,
            kit,
            "Save shift and return to menu",
            "",
            StationKey::Pause,
            Select::Save,
        );
        key(
            p,
            kit,
            "Restart mission",
            "",
            StationKey::Pause,
            Select::Retry,
        );
        key(p, kit, "Expeditions", "", StationKey::Pause, Select::Home);
        p.spawn(pair()).with_children(|row| {
            key(
                row,
                kit,
                "Sound",
                "",
                StationKey::Pause,
                MenuAction::Settings,
            );
            key(row, kit, "Quit", "", StationKey::Pause, MenuAction::Quit);
        });
    });
}

fn hint(mut commands: Commands, kit: UiKit) {
    commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px(26.),
                left: Val::Percent(32.5),
                width: Val::Percent(35.),
                padding: UiRect::axes(Val::Px(14.), Val::Px(9.)),
                justify_content: JustifyContent::Center,
                ..default()
            },
            BackgroundColor(Color::srgba(0.025, 0.075, 0.11, 0.93)),
            GlobalZIndex(25),
            Hint,
        ))
        .with_children(|p| {
            p.spawn((
                kit.text("", Face::Body, 18., color::INK),
                TextLayout::justify(Justify::Center),
                Label::Help,
            ));
        });
}

#[derive(Component)]
struct Hint;

fn objective(c: &super::Campaign) -> &'static str {
    match (c.kind(), c.crew()) {
        ("far_shore", true) => {
            "Deliver heat. Kepler brings fuel. Meet Margulis at Moss Hollow. Signal together at Meltwater Basin and deliver three filter compounds."
        }
        ("first_supply", true) => {
            "Bring heat back to Nansen. Kepler and Margulis will handle power and filters. Keep the station running until the shift ends."
        }
        ("changing_habitat", true) => {
            "Visit Valley Site 1 to thaw the ore, then order a thermal trip. Kepler will deliver power. Let the weather clear the pollution."
        }
        ("living_colony", true) => {
            "Bring ore from Mineral ledge for heat. Margulis races the grazers to Trellis grove for two filter compounds."
        }
        ("flood_recovery", true) => {
            "Bring heat from Split vent. Kepler will supply power. When the causeway floods, return by Ice bridge and the spur."
        }
        _ => c.mission().task,
    }
}

fn update(
    exp: Res<Expedition>,
    (seat, desk, details): (
        Res<SeatRes>,
        Res<crate::seat::controls::SeatDesk>,
        Res<Details>,
    ),
    screen: Res<Screen>,
    mut labels: Query<(&Label, &mut Text)>,
    mut hint: Query<&mut Visibility, With<Hint>>,
    (kit, mut speakers): (UiKit, Query<&mut ImageNode, With<Speaker>>),
    mut choices: Query<(&Select, &mut Node)>,
) {
    if !exp.is_changed()
        && !screen.is_changed()
        && !seat.is_changed()
        && !desk.is_changed()
        && !details.is_changed()
    {
        return;
    }
    // Selection changes in PreUpdate. The host installs that mission and
    // its duration in Last. Keep the entire previous briefing until both agree.
    if *screen == Screen::Title && exp.restart {
        return;
    }
    // In the field the seat can change every frame. Leave the hidden
    // briefing and report alone until a menu actually opens.
    if *screen == Screen::Play && seat.end.is_none() {
        let help = super::guide::coach(&seat, &exp, &desk);
        for mut visible in &mut hint {
            visible.set_if_neq(if help.is_empty() {
                Visibility::Hidden
            } else {
                Visibility::Inherited
            });
        }
        if let Some((_, mut text)) = labels
            .iter_mut()
            .find(|(label, _)| matches!(label, Label::Help))
            && text.0 != help
        {
            text.0 = help;
        }
        return;
    }
    for mut visible in &mut hint {
        visible.set_if_neq(Visibility::Hidden);
    }
    if *screen == Screen::Title
        && !exp.is_changed()
        && !screen.is_changed()
        && !details.is_changed()
    {
        return;
    }
    let c = &exp.settings;
    let ch = c.mission();
    let letter = ch.dispatch();
    for mut speaker in &mut speakers {
        let scientist = match letter.sender.as_str() {
            "Kepler" => 1,
            "Margulis" => 2,
            "Wegener" => 3,
            _ => 0,
        };
        let portrait = kit.art.portrait(scientist);
        if speaker.image != portrait {
            speaker.image = portrait;
        }
    }
    for (choice, mut button) in &mut choices {
        let visible = match choice {
            Select::Save => {
                seat.end.is_none() && seat.clock.as_ref().is_some_and(|c| c.state == "running")
            }
            Select::Load => exp.has_save,
            Select::Log => has_log(c),
            Select::Case => c.challenge.is_some(),
            Select::Mode => c.supports_crew(),
            _ => continue,
        };
        let display = if visible {
            Display::Flex
        } else {
            Display::None
        };
        if button.display != display {
            button.display = display;
        }
    }
    for (label, mut text) in &mut labels {
        let value = match label {
            Label::Help => continue,
            Label::Setup if details.0 => "Close setup".into(),
            Label::Setup => "Shift setup".into(),
            Label::More if details.0 => "Close report".into(),
            Label::More => "Shift report".into(),
            Label::Summary => summary(&seat, c, details.0),
            Label::Continue if seat.end.as_ref().is_some_and(|e| e.outcome == "win") => {
                if let Some(next) = c.followup() {
                    next.title.into()
                } else if c.position().0 + 1 < c.position().1 {
                    "Next briefing".into()
                } else {
                    "Expeditions".into()
                }
            }
            Label::Continue => "Expeditions".into(),
            Label::Number => {
                // Fixed roles cannot be changed in shift setup.
                let team = if c.supports_crew() {
                    ""
                } else if ch.id == "field_emergency" {
                    "   ·   Solo"
                } else {
                    "   ·   Commander"
                };
                let status = if c.completed.iter().any(|id| id == ch.id) {
                    "   ·   Completed"
                } else {
                    ""
                };
                let (index, count) = c.position();
                let board = if c.challenge.is_some() {
                    "Challenge"
                } else {
                    "Mission"
                };
                let clock = if exp.error.is_some() {
                    String::new()
                } else {
                    let secs = (exp.duration as f64 / c.pace()).ceil() as u64;
                    format!("   ·   {}:{:02}", secs / 60, secs % 60)
                };
                format!("{board} {} of {count}{team}{clock}{status}", index + 1)
            }
            Label::Name => ch.title.into(),
            Label::Dispatch => format!("{}    “{}”", letter.sender, c.opening()),
            Label::Goal => exp.error.clone().unwrap_or_else(|| objective(c).into()),
            Label::Board => if c.challenge.is_some() {
                "Story"
            } else {
                "Challenges"
            }
            .into(),
            Label::Case => format!("Seed {}", c.seed().unwrap_or_default()),
            Label::Guide => if c.guided {
                "Field guide on"
            } else {
                "Field guide off"
            }
            .into(),
            Label::Crew if c.crew() => "Crew".into(),
            Label::Crew => "Commander".into(),
            Label::Pace => c.pace_name().into(),
        };
        if text.0 != value {
            text.0 = value;
        }
    }
}

fn has_log(c: &super::Campaign) -> bool {
    super::campaign::CHAPTERS
        .iter()
        .any(|story| c.completed.iter().any(|id| id == story.id))
}

fn choose_mission(c: &mut super::Campaign, index: usize) -> bool {
    let (current, count) = c.position();
    if index == current || index >= count {
        return false;
    }
    *c.challenge.as_mut().unwrap_or(&mut c.chapter) = index;
    true
}

fn mission_shortcut(key: &KeyCode) -> Option<Select> {
    let crate::seat::desk::Intent::Digit(digit) = crate::seat::controls::key_intent(*key)? else {
        return None;
    };
    Some(Select::Mission(digit.to_digit(10)?.checked_sub(1)? as usize))
}

fn choose(
    mut exp: ResMut<Expedition>,
    mut screen: ResMut<Screen>,
    mut keys: ResMut<ButtonInput<KeyCode>>,
    mut details: ResMut<Details>,
    mut cinema: ResMut<super::Cinema>,
    buttons: Query<(&Select, &UiInteraction), Changed<UiInteraction>>,
    seat: Res<SeatRes>,
) {
    if cinema.active() {
        return;
    }
    let at_menu = *screen == Screen::Title || (*screen == Screen::Play && seat.end.is_some());
    if !at_menu {
        details.set_if_neq(Details(false));
    }
    if details.0 && keys.just_pressed(KeyCode::Escape) {
        keys.reset(KeyCode::Escape);
        details.0 = false;
        return;
    }
    let keyboard = if at_menu && keys.just_pressed(KeyCode::KeyB) {
        Some(Select::Details)
    } else if *screen == Screen::Title {
        [
            (KeyCode::ArrowRight, Select::Next),
            (KeyCode::ArrowLeft, Select::Previous),
            (KeyCode::KeyC, Select::Mode),
            (KeyCode::KeyS, Select::Case),
            (KeyCode::KeyT, Select::Guide),
            (KeyCode::KeyX, Select::Board),
            (KeyCode::KeyP, Select::Pace),
            (KeyCode::KeyL, Select::Load),
            (KeyCode::KeyJ, Select::Log),
        ]
        .into_iter()
        .find_map(|(k, s)| keys.just_pressed(k).then_some(s))
        .or_else(|| keys.get_just_pressed().find_map(mission_shortcut))
    } else if *screen == Screen::Play && seat.end.is_some() {
        if keys.just_pressed(KeyCode::KeyN) {
            Some(Select::Home)
        } else if keys.just_pressed(KeyCode::KeyR) {
            Some(Select::Retry)
        } else {
            None
        }
    } else {
        None
    };
    let clicked = buttons
        .iter()
        .find_map(|(s, i)| (*i == UiInteraction::Pressed).then_some(*s));
    let Some(action) = keyboard.or(clicked) else {
        return;
    };
    if matches!(
        action,
        Select::Case | Select::Guide | Select::Mode | Select::Pace
    ) {
        details.set_if_neq(Details(true));
    }
    if matches!(action, Select::Home | Select::Retry | Select::Load) {
        details.set_if_neq(Details(false));
    }
    let has_save = exp.has_save;
    let c = &mut exp.settings;
    match action {
        Select::Log => {
            if *screen == Screen::Title && has_log(c) {
                details.set_if_neq(Details(false));
                cinema.open_log();
            }
            return;
        }
        Select::Details => {
            details.0 = !details.0;
            return;
        }
        Select::Mission(i) => {
            if !choose_mission(c, i) {
                return;
            }
        }
        Select::Previous => c.browse(false),
        Select::Next => c.browse(true),
        Select::Board => c.challenge = c.challenge.is_none().then_some(0),
        Select::Case if c.challenge.is_some() => c.case = 1 - c.case,
        Select::Case => return,
        Select::Guide => c.guided = !c.guided,
        Select::Mode if c.supports_crew() => c.companions = !c.companions,
        Select::Mode => return,
        Select::Pace => c.slow = !c.slow,
        Select::Save => {
            exp.saving = true;
            return;
        }
        Select::Load if has_save => {
            exp.loading = true;
            return;
        }
        Select::Load => return,
        Select::Retry => *screen = Screen::Play,
        Select::Home => {
            if seat.end.as_ref().is_some_and(|e| e.outcome == "win")
                && !c.open_followup()
                && c.position().0 + 1 < c.position().1
            {
                c.browse(true);
            }
            *screen = Screen::Title;
        }
    }
    if let Err(e) = c.save() {
        warn!("Cannot save campaign: {e}");
    }
    exp.restart = true;
}

#[derive(Component)]
struct Cover;

// Display the crossing during shader and mesh preparation. The same
// view readiness signal that gates controls also releases the cover.
fn loading_screen(mut commands: Commands, mut images: ResMut<Assets<Image>>, kit: UiKit) {
    let image = crate::ui::assets::png(&mut images, include_bytes!("../../assets/ui/nansen.png"));
    commands
        .spawn((
            Cover,
            GlobalZIndex(1001),
            Node {
                position_type: PositionType::Absolute,
                width: Val::Percent(100.),
                height: Val::Percent(100.),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                ..default()
            },
            BackgroundColor(Color::srgb(0.03, 0.075, 0.105)),
            bevy::ui::FocusPolicy::Block,
            crate::seat::controls::Blocks,
        ))
        .with_children(|p| {
            p.spawn((
                Node {
                    width: Val::Percent(100.),
                    aspect_ratio: Some(16. / 9.),
                    max_height: Val::Percent(100.),
                    ..default()
                },
                ImageNode::new(image),
            ));
            visor(p, &kit, false, |label| {
                label.spawn(kit.text("Loading Nansen…", Face::Strong, 22., ICE));
            });
        });
}

fn show_cover(
    mut view: Query<&mut Visibility, With<Cover>>,
    waiting: Query<&Visibility, (With<crate::seat::hud::WaitingCard>, Without<Cover>)>,
) {
    if let Ok(&visibility) = waiting.single() {
        for mut cover in &mut view {
            cover.set_if_neq(visibility);
        }
    }
}

pub struct Menu;
impl Plugin for Menu {
    fn build(&self, app: &mut App) {
        app.init_resource::<Details>()
            .add_systems(Startup, (hint, loading_screen))
            .add_systems(
                PreUpdate,
                choose
                    .in_set(crate::playback::StateWrite::Screens)
                    .before(crate::ui::screens::screen_keys),
            )
            .add_systems(Update, (update, reveal_details))
            .add_systems(
                PostUpdate,
                (
                    title_scene.after(crate::intent::IntentSystems),
                    show_cover,
                    station_keys,
                )
                    .before(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate),
            );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn setup_and_report_open_only_outside_live_play() {
        let mut app = App::new();
        app.insert_resource(Expedition {
            settings: default(),
            restart: false,
            saving: false,
            loading: false,
            has_save: false,
            fast: false,
            duration: 2400,
            error: None,
            record: default(),
        })
        .insert_resource(Screen::Title)
        .insert_resource(SeatRes(crate::seat::state::SeatState::new(false)))
        .init_resource::<Details>()
        .init_resource::<ButtonInput<KeyCode>>()
        .init_resource::<super::super::Cinema>()
        .add_systems(Update, (choose, reveal_details).chain());
        let panel = app.world_mut().spawn((Expanded, Node::default())).id();
        let press = |app: &mut App, key| {
            app.world_mut()
                .resource_mut::<ButtonInput<KeyCode>>()
                .press(key);
            app.update();
            let mut keys = app.world_mut().resource_mut::<ButtonInput<KeyCode>>();
            if key == KeyCode::Escape {
                assert!(!keys.just_pressed(key));
            }
            keys.reset_all();
            app.world().get::<Node>(panel).unwrap().display
        };
        assert_eq!(press(&mut app, KeyCode::KeyB), Display::Flex);
        assert_eq!(press(&mut app, KeyCode::Escape), Display::None);
        app.insert_resource(Screen::Play);
        assert_eq!(press(&mut app, KeyCode::KeyB), Display::None);
        app.world_mut().resource_mut::<SeatRes>().end = Some(thaw_protocol::SeatEnd {
            seq: 2,
            outcome: "win".into(),
            survival_ticks: Some(2400),
            score: default(),
            reveal_token: None,
        });
        assert_eq!(press(&mut app, KeyCode::KeyB), Display::Flex);
        app.world_mut().resource_mut::<SeatRes>().end = None;
        app.insert_resource(Screen::Paused);
        app.world_mut()
            .spawn((Select::Save, UiInteraction::Pressed));
        app.update();
        assert!(app.world().resource::<Expedition>().saving);
        assert_eq!(
            app.world().get::<Node>(panel).unwrap().display,
            Display::None
        );

        app.insert_resource(Screen::Title);
        press(&mut app, KeyCode::KeyJ);
        assert!(!app.world().resource::<super::super::Cinema>().active());
        app.world_mut()
            .resource_mut::<Expedition>()
            .settings
            .complete();
        press(&mut app, KeyCode::KeyJ);
        assert!(app.world().resource::<super::super::Cinema>().active());
        assert_eq!(press(&mut app, KeyCode::KeyB), Display::None);
    }

    #[test]
    fn the_field_log_unlocks_after_a_story_mission() {
        let mut c = super::super::Campaign::default();
        assert!(!has_log(&c));
        c.challenge = Some(0);
        c.complete();
        assert!(!has_log(&c));
        c.challenge = None;
        c.complete();
        assert!(has_log(&c));
    }

    #[test]
    fn number_keys_follow_the_current_list_and_keep_the_challenge_seed_choice() {
        let mut c = super::super::Campaign::default();
        let Some(Select::Mission(shore)) = mission_shortcut(&KeyCode::Numpad8) else {
            panic!()
        };
        assert!(choose_mission(&mut c, shore));
        assert_eq!(c.mission().id, "far_shore");
        c.challenge = Some(0);
        c.case = 1;
        assert!(!choose_mission(&mut c, shore));
        let Some(Select::Mission(channel)) = mission_shortcut(&KeyCode::Digit3) else {
            panic!()
        };
        assert!(choose_mission(&mut c, channel));
        assert_eq!(c.mission().id, "station_receipts_693");
        assert!(!choose_mission(&mut c, channel));
        c.challenge = None;
        assert_eq!(c.mission().id, "far_shore");
        assert!(mission_shortcut(&KeyCode::Digit0).is_none());
    }
}
