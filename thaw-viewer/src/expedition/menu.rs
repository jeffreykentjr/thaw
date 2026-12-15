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
    Previous,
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

#[derive(Component)]
struct StationKey {
    primary: bool,
}

const DARK: Color = Color::srgb(0.025, 0.078, 0.102);
const KEYS: Color = Color::srgb(0.68, 0.81, 0.85);

fn key(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    label: &str,
    hint: &str,
    primary: bool,
    action: impl Bundle,
) {
    station_key(
        p,
        kit,
        hint,
        primary,
        action,
        kit.text(
            label,
            Face::Strong,
            if primary { 22. } else { 19. },
            if primary { DARK } else { color::INK },
        ),
    );
}

fn station_key(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    hint: &str,
    primary: bool,
    action: impl Bundle,
    text: impl Bundle,
) {
    p.spawn((
        ControlButton,
        UiButton::default(),
        StationKey { primary },
        Node {
            max_height: Val::Px(if primary { 55. } else { 40. }),
            min_height: Val::Px(if primary { 44. } else { 30. }),
            flex_grow: 1.,
            height: Val::Px(if primary { 55. } else { 40. }),
            padding: UiRect::horizontal(Val::Px(if primary { 18. } else { 10. })),
            justify_content: JustifyContent::SpaceBetween,
            align_items: AlignItems::Center,
            column_gap: Val::Px(12.),
            ..default()
        },
        BackgroundColor(if primary { color::AMBER } else { Color::NONE }),
        action,
    ))
    .with_children(|b| {
        b.spawn(text);
        if !hint.is_empty() {
            b.spawn(kit.text(hint, Face::Strong, 17., if primary { DARK } else { KEYS }));
        }
    });
}

// These switches share the normal pointer, keyboard and sound behavior.
// The paint belongs to the polar instrument, with a single amber start key.
fn station_keys(mut keys: Query<(&StationKey, &UiButton, &UiInteraction, &mut BackgroundColor)>) {
    for (key, button, pointer, mut bg) in &mut keys {
        let paint = match (key.primary, button.disabled, *pointer) {
            (_, true, _) => color::DIM,
            (true, _, UiInteraction::None) => color::AMBER,
            (true, _, UiInteraction::Hovered) => Color::srgb(1., 0.84, 0.53),
            (true, _, UiInteraction::Pressed) => color::INK,
            (false, _, UiInteraction::None) => Color::NONE,
            (false, _, UiInteraction::Hovered) => Color::srgb(0.105, 0.225, 0.265),
            (false, _, UiInteraction::Pressed) => Color::srgb(0.18, 0.32, 0.35),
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

#[derive(Component)]
struct BriefingMark;

// On short windows leave room for three lines of objectives and all five
// button rows. Shrink the mark before giving up any of the controls.
fn fit_briefing_mark(
    window: Single<&Window, With<bevy::window::PrimaryWindow>>,
    scale: Res<UiScale>,
    mut marks: Query<&mut Node, With<BriefingMark>>,
) {
    let room = window.height() / scale.0 - 610.;
    let height = (room / 1.26).clamp(0., 78.);
    for mut mark in &mut marks {
        if mark.height != Val::Px(height) {
            mark.height = Val::Px(height);
            mark.width = Val::Px(height * 4.32);
            mark.margin = UiRect::vertical(Val::Px(height * 0.13));
        }
    }
}

pub fn briefing(parent: &mut ChildSpawnerCommands, kit: &UiKit) {
    instrument(parent, kit, |p| {
        p.spawn((wordmark(kit, 78.), BriefingMark));
        p.spawn(kit.text("Station Nansen   ·   Arrhenius b", Face::Strong, 20., KEYS));
        p.spawn(kit.hairline());
        p.spawn((kit.text("", Face::Strong, 18., KEYS), Label::Number));
        p.spawn((kit.text("", Face::Display, 44., color::INK), Label::Name));
        p.spawn((kit.text("", Face::Body, 20., color::INK), Label::Goal));
        p.spawn(Node {
            align_items: AlignItems::Center,
            column_gap: Val::Px(16.),
            margin: UiRect::vertical(Val::Px(5.)),
            ..default()
        })
        .with_children(|r| {
            r.spawn((
                Node {
                    width: Val::Px(76.),
                    height: Val::Px(76.),
                    flex_shrink: 0.,
                    ..default()
                },
                ImageNode::new(kit.art.portrait(0)),
                Speaker,
            ));
            r.spawn((
                kit.text("", Face::Body, 18., color::INK),
                Label::Dispatch,
                Node {
                    flex_basis: Val::Px(0.),
                    flex_grow: 1.,
                    ..default()
                },
            ));
        });
        p.spawn(pair()).with_children(|r| {
            station_key(
                r,
                kit,
                "Left",
                false,
                Select::Previous,
                (kit.text("", Face::Strong, 19., color::INK), Label::Previous),
            );
            key(r, kit, "Next", "Right", false, Select::Next);
            station_key(
                r,
                kit,
                "X",
                false,
                Select::Board,
                (kit.text("", Face::Strong, 19., color::INK), Label::Board),
            );
        });
        p.spawn(kit.hairline());
        p.spawn(pair()).with_children(|r| {
            station_key(
                r,
                kit,
                "C",
                false,
                Select::Mode,
                (kit.text("", Face::Strong, 19., color::INK), Label::Crew),
            );
            station_key(
                r,
                kit,
                "S",
                false,
                Select::Case,
                (kit.text("", Face::Strong, 19., color::INK), Label::Case),
            );
            station_key(
                r,
                kit,
                "P",
                false,
                Select::Pace,
                (kit.text("", Face::Strong, 19., color::INK), Label::Pace),
            );
        });
        p.spawn(pair()).with_children(|r| {
            station_key(
                r,
                kit,
                "T",
                false,
                Select::Guide,
                (kit.text("", Face::Strong, 19., color::INK), Label::Guide),
            );
            key(r, kit, "Resume save", "L", false, Select::Load);
        });
        key(p, kit, "Start shift", "Enter", true, MenuAction::Begin);
        p.spawn(pair()).with_children(|r| {
            key(r, kit, "Sound", "", false, MenuAction::Settings);
            key(r, kit, "Quit", "", false, MenuAction::Quit);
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
        true,
        Select::Home,
        (kit.text("", Face::Strong, 22., DARK), Label::Continue),
    );
    key(p, kit, "Replay mission", "R", false, Select::Retry);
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
        key(p, kit, "Resume shift", "Esc", true, MenuAction::Resume);
        key(
            p,
            kit,
            "Save shift and return to menu",
            "",
            false,
            Select::Save,
        );
        key(p, kit, "Restart mission", "", false, Select::Retry);
        key(p, kit, "Expeditions", "", false, Select::Home);
        p.spawn(pair()).with_children(|row| {
            key(row, kit, "Sound", "", false, MenuAction::Settings);
            key(row, kit, "Quit", "", false, MenuAction::Quit);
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
    mut choices: Query<(&Select, &mut Node)>,
) {
    if !exp.is_changed() && !screen.is_changed() && !seat.is_changed() && !desk.is_changed() {
        return;
    }
    // Selection changes in PreUpdate. The host installs that mission and
    // its duration in Last. Keep the entire previous card until both agree.
    if *screen == Screen::Title && exp.restart {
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
        if matches!(
            choice,
            Select::Mode | Select::Save | Select::Load | Select::Case
        ) {
            let display = if match choice {
                Select::Save => {
                    seat.end.is_none() && seat.clock.as_ref().is_some_and(|c| c.state == "running")
                }
                Select::Load => exp.has_save,
                Select::Case => c.challenge.is_some(),
                _ => c.supports_crew(),
            } {
                Display::Flex
            } else {
                Display::None
            };
            if button.display != display {
                button.display = display;
            }
        }
    }
    let help = super::guide::coach(&seat, &exp, &desk);
    for mut visible in &mut hint {
        visible.set_if_neq(
            if *screen == Screen::Play && seat.end.is_none() && !help.is_empty() {
                Visibility::Inherited
            } else {
                Visibility::Hidden
            },
        );
    }
    for (label, mut text) in &mut labels {
        let value = match label {
            Label::Help => help.clone(),
            Label::Report => report(&seat, ch),
            Label::Continue
                if seat.end.as_ref().is_some_and(|e| e.outcome == "win")
                    && c.position().0 + 1 < c.position().1 =>
            {
                "Next briefing".into()
            }
            Label::Continue => "Expeditions".into(),
            Label::Number => {
                let team = if c.mission().id == "field_emergency" {
                    "Solo"
                } else if c.crew() {
                    "Crew"
                } else {
                    "Commander"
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
                    format!(" {}:{:02}", secs / 60, secs % 60)
                };
                format!(
                    "{board} {} / {count}   ·   {team}   ·   {}{clock}{status}",
                    index + 1,
                    c.pace_name()
                )
            }
            Label::Previous if ch.id == "first_supply" => "Far shore".into(),
            Label::Previous => "Previous".into(),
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
            .add_systems(Update, (update, fit_briefing_mark))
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
