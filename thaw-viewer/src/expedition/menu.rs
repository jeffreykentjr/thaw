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
    Previous,
    Next,
    Tab(usize),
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
    Report,
    Continue,
}

#[derive(Component, Clone, Copy)]
enum StationKey {
    Start,
    Tab,
    Page,
    Pause,
}

const PAPER: Color = Color::srgb(0.923, 0.938, 0.908);
const INK: Color = Color::srgb(0.043, 0.16, 0.205);
const NOTE: Color = Color::srgb(0.185, 0.32, 0.352);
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
    let ink = if matches!(kind, StationKey::Page) {
        INK
    } else {
        color::INK
    };
    let size = if matches!(kind, StationKey::Start) {
        23.
    } else {
        19.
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
    let primary = matches!(kind, StationKey::Start);
    let shortcut = matches!(kind, StationKey::Page) && !hint.is_empty();
    p.spawn((
        ControlButton,
        UiButton::default(),
        kind,
        Node {
            max_height: Val::Px(if primary { 55. } else { 42. }),
            min_height: Val::Px(if primary { 44. } else { 33. }),
            flex_grow: if primary { 3. } else { 1. },
            flex_basis: if shortcut { Val::ZERO } else { Val::Auto },
            height: Val::Px(if primary { 55. } else { 42. }),
            padding: UiRect::horizontal(Val::Px(if primary { 18. } else { 6. })),
            justify_content: match kind {
                StationKey::Page if shortcut => JustifyContent::FlexStart,
                StationKey::Page => JustifyContent::Center,
                _ => JustifyContent::SpaceBetween,
            },
            align_items: AlignItems::Center,
            column_gap: Val::Px(8.),
            ..default()
        },
        BackgroundColor(Color::NONE),
        action,
    ))
    .with_children(|b| {
        if shortcut {
            b.spawn((
                Node {
                    min_width: Val::Px(28.),
                    height: Val::Px(28.),
                    padding: UiRect::horizontal(Val::Px(6.)),
                    border: UiRect::bottom(Val::Px(2.)),
                    align_items: AlignItems::Center,
                    justify_content: JustifyContent::Center,
                    flex_shrink: 0.,
                    ..default()
                },
                BackgroundColor(Color::srgb(0.824, 0.875, 0.857)),
                BorderColor::all(Color::srgb(0.529, 0.636, 0.644)),
                children![kit.text(hint, Face::MonoBold, 15.5, INK)],
            ));
        }
        b.spawn(text);
        if !hint.is_empty() && !shortcut {
            let ink = if primary { color::INK } else { KEYS };
            b.spawn(kit.text(hint, Face::Mono, 16., ink));
        }
    });
}

fn station_keys(mut keys: Query<(&StationKey, &UiButton, &UiInteraction, &mut BackgroundColor)>) {
    use StationKey::*;
    use UiInteraction::*;
    for (key, button, pointer, mut bg) in &mut keys {
        let paint = match (key, button.disabled, *pointer) {
            (_, true, _) => NOTE,
            (Start, _, None) => SEA,
            (Start, _, Hovered) => Color::srgb(0.04, 0.414, 0.464),
            (Start, _, Pressed) => INK,
            (Tab, _, _) if button.active => PAPER,
            (Tab, _, None) => Color::srgb(0.625, 0.732, 0.724),
            (Page | Pause, _, None) => Color::NONE,
            (Pause, _, Hovered) => Color::srgb(0.105, 0.225, 0.265),
            (Pause, _, Pressed) => Color::srgb(0.18, 0.32, 0.35),
            (_, _, Hovered) => Color::srgb(0.761, 0.87, 0.853),
            (_, _, Pressed) => Color::srgb(0.56, 0.754, 0.712),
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

fn rule() -> impl Bundle {
    (
        Node {
            height: Val::Px(1.5),
            flex_shrink: 0.,
            ..default()
        },
        BackgroundColor(NOTE.with_alpha(0.46)),
    )
}

fn switches() -> Node {
    Node {
        column_gap: Val::Px(10.),
        align_items: AlignItems::Center,
        ..default()
    }
}

// One tab per entry in the current log. The seed switch remains independent.
fn tabs(p: &mut ChildSpawnerCommands, kit: &UiKit) {
    p.spawn(Node {
        flex_direction: FlexDirection::Column,
        row_gap: Val::Px(3.),
        margin: UiRect::top(Val::Px(111.)),
        ..default()
    })
    .with_children(|stack| {
        for i in 0..super::campaign::CHAPTERS
            .len()
            .max(super::campaign::CHALLENGES.len())
        {
            stack
                .spawn((
                    ControlButton,
                    UiButton::default(),
                    StationKey::Tab,
                    Select::Tab(i),
                    Node {
                        width: Val::Px(51.),
                        height: Val::Px(58.),
                        align_items: AlignItems::Center,
                        justify_content: JustifyContent::Center,
                        ..default()
                    },
                    BackgroundColor(PAPER),
                ))
                .with_children(|tab| {
                    tab.spawn(kit.text(format!("{:02}", i + 1), Face::MonoBold, 19., INK));
                });
        }
    });
}

pub fn briefing(parent: &mut ChildSpawnerCommands, kit: &UiKit) {
    parent
        .spawn(Node {
            position_type: PositionType::Absolute,
            left: Val::Px(24.),
            max_width: Val::Percent(96.),
            height: Val::Px(705.),
            max_height: Val::Percent(95.),
            ..default()
        })
        .with_children(|row| {
            tabs(row, kit);
            row.spawn((
                Node {
                    width: Val::Px(568.),
                    flex_direction: FlexDirection::Column,
                    padding: UiRect::axes(Val::Px(30.), Val::Px(24.)),
                    justify_content: JustifyContent::SpaceBetween,
                    row_gap: Val::Px(6.),
                    ..default()
                },
                BackgroundColor(PAPER),
                BoxShadow::new(
                    Color::srgba(0.01, 0.075, 0.095, 0.32),
                    Val::Px(4.),
                    Val::Px(8.),
                    Val::ZERO,
                    Val::Px(24.),
                ),
            ))
            .with_children(|p| {
                p.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        width: Val::Percent(100.),
                        height: Val::Percent(100.),
                        ..default()
                    },
                    ImageNode {
                        image: kit.art.frost.clone(),
                        color: NOTE.with_alpha(0.4),
                        image_mode: NodeImageMode::Tiled {
                            tile_x: true,
                            tile_y: true,
                            stretch_value: 1.,
                        },
                        ..default()
                    },
                    bevy::ui::FocusPolicy::Pass,
                ));
                p.spawn(Node {
                    align_items: AlignItems::Center,
                    justify_content: JustifyContent::SpaceBetween,
                    ..default()
                })
                .with_children(|header| {
                    header.spawn((
                        ImageNode {
                            color: INK,
                            ..ImageNode::new(kit.art.thaw.clone())
                        },
                        Node {
                            width: Val::Px(155.52),
                            height: Val::Px(36.),
                            ..default()
                        },
                    ));
                    header.spawn(kit.caps(
                        "Station Nansen   /   Arrhenius b",
                        Face::Caption,
                        18.,
                        NOTE,
                        0.08,
                    ));
                });
                p.spawn(rule());
                p.spawn(Node {
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(6.),
                    ..default()
                })
                .with_children(|body| {
                    body.spawn((kit.text("", Face::Display, 46., INK), Label::Name));
                    body.spawn((kit.text("", Face::Strong, 19., SEA), Label::Number));
                    body.spawn((kit.text("", Face::Strong, 21., INK), Label::Goal));
                });
                p.spawn(Node {
                    align_items: AlignItems::Center,
                    column_gap: Val::Px(16.),
                    ..default()
                })
                .with_children(|r| {
                    r.spawn((
                        Node {
                            width: Val::Px(78.),
                            height: Val::Px(78.),
                            flex_shrink: 0.,
                            ..default()
                        },
                        ImageNode::new(kit.art.portrait(0)),
                        Speaker,
                    ));
                    r.spawn((
                        kit.text("", Face::Strong, 19., NOTE),
                        Label::Dispatch,
                        Node {
                            flex_basis: Val::Px(0.),
                            flex_grow: 1.,
                            ..default()
                        },
                    ));
                });
                p.spawn(Node {
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(6.),
                    ..default()
                })
                .with_children(|p| {
                    use StationKey::Page;
                    let label = |kind| (kit.text("", Face::Strong, 19., INK), kind);
                    p.spawn(rule());
                    p.spawn(switches()).with_children(|r| {
                        key(r, kit, "Previous", "Left", Page, Select::Previous);
                        key(r, kit, "Next", "Right", Page, Select::Next);
                        station_key(r, kit, "X", Page, Select::Board, label(Label::Board));
                    });
                    p.spawn(rule());
                    p.spawn(switches()).with_children(|r| {
                        station_key(r, kit, "C", Page, Select::Mode, label(Label::Crew));
                        station_key(r, kit, "S", Page, Select::Case, label(Label::Case));
                        station_key(r, kit, "P", Page, Select::Pace, label(Label::Pace));
                    });
                    p.spawn(switches()).with_children(|r| {
                        station_key(r, kit, "T", Page, Select::Guide, label(Label::Guide));
                        key(r, kit, "Resume save", "L", Page, Select::Load);
                    });
                    p.spawn(rule());
                    p.spawn(switches()).with_children(|r| {
                        key(r, kit, "Sound", "", Page, MenuAction::Settings);
                        key(r, kit, "Quit", "", Page, MenuAction::Quit);
                        key(
                            r,
                            kit,
                            "Start shift",
                            "Enter",
                            StationKey::Start,
                            MenuAction::Begin,
                        );
                    });
                });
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

pub fn debrief_buttons(p: &mut ChildSpawnerCommands, kit: &UiKit) {
    p.spawn(kit.hairline());
    p.spawn((kit.text("", Face::Strong, 17., color::ICE), Label::Report));
    station_key(
        p,
        kit,
        "N",
        StationKey::Start,
        Select::Home,
        (kit.text("", Face::Strong, 22., color::INK), Label::Continue),
    );
    key(
        p,
        kit,
        "Replay mission",
        "R",
        StationKey::Pause,
        Select::Retry,
    );
}

fn report(seat: &SeatRes, chapter: &super::campaign::Chapter) -> String {
    let Some(end) = &seat.end else {
        return String::new();
    };
    if end.outcome == "win" {
        let letter = chapter.dispatch();
        format!("{}    “{}”", letter.sender, letter.reply)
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
            "You’re Fourier. Bring heat. Kepler handles power and Margulis handles filters. Deliver all three. Keep Nansen running to 0:00. Hold F to speed up."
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
    (seat, desk): (Res<SeatRes>, Res<crate::seat::controls::SeatDesk>),
    screen: Res<Screen>,
    mut labels: Query<(&Label, &mut Text)>,
    mut hint: Query<&mut Visibility, With<Hint>>,
    (kit, mut speakers): (UiKit, Query<&mut ImageNode, With<Speaker>>),
    mut choices: Query<(&Select, &mut Node, &mut UiButton)>,
) {
    if !exp.is_changed() && !screen.is_changed() && !seat.is_changed() && !desk.is_changed() {
        return;
    }
    // Selection changes in PreUpdate. The host installs that mission and
    // its duration in Last. Keep the entire previous card until both agree.
    if *screen == Screen::Title && exp.restart {
        return;
    }
    // In the field the seat can change every frame. Leave the hidden
    // briefing, tabs and report alone until a menu actually opens.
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
    if *screen == Screen::Title && !exp.is_changed() && !screen.is_changed() {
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
    for (choice, mut button, mut state) in &mut choices {
        let visible = match choice {
            Select::Tab(i) => {
                let (current, count) = c.position();
                if state.active != (*i == current) {
                    state.active = *i == current;
                }
                *i < count
            }
            Select::Save => {
                seat.end.is_none() && seat.clock.as_ref().is_some_and(|c| c.state == "running")
            }
            Select::Load => exp.has_save,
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
            Label::Report => report(&seat, ch),
            Label::Continue
                if seat.end.as_ref().is_some_and(|e| e.outcome == "win")
                    && c.position().0 + 1 < c.position().1 =>
            {
                "Next briefing".into()
            }
            Label::Continue => "Expeditions".into(),
            Label::Number => {
                // The mode switch already shows the crew on flexible missions.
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
            Label::Dispatch => format!("{}    “{}”", letter.sender, letter.opening),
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

fn open_tab(c: &mut super::Campaign, index: usize) -> bool {
    let (current, count) = c.position();
    if index == current || index >= count {
        return false;
    }
    *c.challenge.as_mut().unwrap_or(&mut c.chapter) = index;
    true
}

fn tab_shortcut(key: &KeyCode) -> Option<Select> {
    let crate::seat::desk::Intent::Digit(digit) = crate::seat::controls::key_intent(*key)? else {
        return None;
    };
    Some(Select::Tab(digit.to_digit(10)?.checked_sub(1)? as usize))
}

fn choose(
    mut exp: ResMut<Expedition>,
    mut screen: ResMut<Screen>,
    keys: Res<ButtonInput<KeyCode>>,
    buttons: Query<(&Select, &UiInteraction), Changed<UiInteraction>>,
    seat: Res<SeatRes>,
) {
    let keyboard = if *screen == Screen::Title {
        [
            (KeyCode::ArrowRight, Select::Next),
            (KeyCode::ArrowLeft, Select::Previous),
            (KeyCode::KeyC, Select::Mode),
            (KeyCode::KeyS, Select::Case),
            (KeyCode::KeyT, Select::Guide),
            (KeyCode::KeyX, Select::Board),
            (KeyCode::KeyP, Select::Pace),
            (KeyCode::KeyL, Select::Load),
        ]
        .into_iter()
        .find_map(|(k, s)| keys.just_pressed(k).then_some(s))
        .or_else(|| keys.get_just_pressed().find_map(tab_shortcut))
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
    let has_save = exp.has_save;
    let c = &mut exp.settings;
    match action {
        Select::Tab(i) => {
            if !open_tab(c, i) {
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
            p.spawn((
                Node {
                    position_type: PositionType::Absolute,
                    bottom: Val::Px(32.),
                    left: Val::Px(28.),
                    flex_direction: FlexDirection::Column,
                    padding: UiRect::axes(Val::Px(20.), Val::Px(12.)),
                    ..default()
                },
                BackgroundColor(Color::srgba(0.025, 0.066, 0.088, 0.9)),
                children![
                    wordmark(&kit, 40.),
                    kit.caps(
                        "Preparing the expedition",
                        Face::Caption,
                        18.,
                        color::INK,
                        0.14
                    )
                ],
            ));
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
        app.add_systems(Startup, (hint, loading_screen))
            .add_systems(
                PreUpdate,
                choose
                    .in_set(crate::playback::StateWrite::Screens)
                    .before(crate::ui::screens::screen_keys),
            )
            .add_systems(Update, update)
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
    fn numbered_tabs_follow_the_current_log_and_keep_the_challenge_seed_choice() {
        let mut c = super::super::Campaign::default();
        let Some(Select::Tab(shore)) = tab_shortcut(&KeyCode::Numpad8) else {
            panic!()
        };
        assert!(open_tab(&mut c, shore));
        assert_eq!(c.mission().id, "far_shore");
        c.challenge = Some(0);
        c.case = 1;
        assert!(!open_tab(&mut c, shore));
        let Some(Select::Tab(channel)) = tab_shortcut(&KeyCode::Digit3) else {
            panic!()
        };
        assert!(open_tab(&mut c, channel));
        assert_eq!(c.mission().id, "station_receipts_693");
        assert!(!open_tab(&mut c, channel));
        c.challenge = None;
        assert_eq!(c.mission().id, "far_shore");
        assert!(tab_shortcut(&KeyCode::Digit0).is_none());
    }
}
