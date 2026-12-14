use super::{Expedition, campaign::CHAPTERS};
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
    Name,
    Dispatch,
    Goal,
    Crew,
    Pace,
    Help,
    Report,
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
                row_gap: Val::Px(9.),
                ..default()
            })
            .with_children(draw);
        });
}

pub fn briefing(parent: &mut ChildSpawnerCommands, kit: &UiKit) {
    instrument(parent, kit, |p| {
        p.spawn(kit.caps("Thaw", Face::Display, 105., color::INK, 0.10));
        p.spawn(kit.text("Station Nansen   ·   Arrhenius b", Face::Strong, 20., KEYS));
        p.spawn(Node {
            height: Val::Px(12.),
            ..default()
        });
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
            key(r, kit, "Previous", "Left", false, Select::Previous);
            key(r, kit, "Next mission", "Right", false, Select::Next);
        });
        p.spawn(kit.hairline());
        station_key(
            p,
            kit,
            "C",
            false,
            Select::Mode,
            (kit.text("", Face::Strong, 19., color::INK), Label::Crew),
        );
        station_key(
            p,
            kit,
            "P",
            false,
            Select::Pace,
            (kit.text("", Face::Strong, 19., color::INK), Label::Pace),
        );
        key(p, kit, "Start shift", "Enter", true, MenuAction::Begin);
        key(p, kit, "Resume saved shift", "L", false, Select::Load);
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
    key(p, kit, "Expeditions", "N", true, Select::Home);
    key(p, kit, "Replay mission", "R", false, Select::Retry);
}

fn report(seat: &SeatRes, mission: &str) -> String {
    let Some(end) = &seat.end else {
        return String::new();
    };
    let story = if end.outcome == "win" {
        match mission {
            "first_supply" => {
                "Fourier   /   The pipes went quiet. I can hear Kepler's kettle again."
            }
            "changing_habitat" => {
                "Kepler   /   The air has cleared. Put a second mark on that ice line."
            }
            "living_colony" => {
                "Margulis   /   Enough for the filters. Leave the flags out. I want to see where the grazers go next."
            }
            "field_emergency" => {
                "Fourier   /   It's gone. Desk, did you get the vibration on the recorder?"
            }
            "research_fieldwork" => {
                "Kepler   /   We have readings from both sides of the crossing now."
            }
            "reconnect_expedition" => {
                "Wegener   /   The relay is back. Give me one call from the far end before we leave."
            }
            _ => "Wegener   /   Nansen held. Keep both reports with the station log.",
        }
    } else {
        "Check the mission goals and try a different route. Use the learning pace for more time."
    };
    format!(
        "{} of {} objectives met.\n{}",
        end.score["objectives_met"], end.score["objectives"], story
    )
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
    match (c.mission().id, c.crew()) {
        ("first_supply", true) => {
            "Bring a heat cell back to Nansen. Kepler will supply power and Margulis will handle filtration."
        }
        ("changing_habitat", true) => {
            "Visit Valley Site 1 to thaw the ore, then order a thermal trip. Kepler will deliver power. Let the weather clear the pollution."
        }
        ("living_colony", true) => {
            "Take a thermal trip to Mineral ledge. Margulis will race the grazers to Trellis grove for filtration."
        }
        _ => c.mission().task,
    }
}

fn coach(seat: &SeatRes, exp: &Expedition) -> String {
    if let Some(e) = &exp.error {
        return e.clone();
    }
    let settings = &exp.settings;
    if let Some(end) = &seat.end {
        return if end.outcome == "win" {
            "Shift complete. N to continue to Expeditions. R to replay."
        } else {
            "Shift ended. R to retry. N to choose a mission."
        }
        .into();
    }
    let Some(v) = &seat.latest else {
        return "Preparing the station...".into();
    };
    if seat.clock.as_ref().is_none_or(|c| c.state == "your_turn") {
        return "Press Enter to start. V switches to the helmet. Esc pauses the expedition.".into();
    }
    let obs = &v.obs;
    if exp.fast {
        return "Running faster. Release F to return to your chosen pace.".into();
    }
    if settings.chapter != 0 {
        if crate::seat::input::repel_zone(&obs.available_actions).is_some() {
            return "A leviathan is here. Press R to repel it.".into();
        }
        if obs
            .available_actions
            .can_interact
            .iter()
            .any(|offer| offer.available)
        {
            return "Field control available. Open local actions with B.".into();
        }
        if !obs.available_actions.can_repair.is_empty() {
            return "Open local actions with B to repair the relay.".into();
        }
        if settings.crew() {
            let delivered = obs
                .scenario_item_progress
                .iter()
                .flatten()
                .all(|g| g.delivered >= g.required);
            if delivered {
                return "All supplies received. Monitor the remaining goals. Hold F to speed up."
                    .into();
            }
            if obs.orders.is_empty() && obs.tick < 550 {
                return objective(settings).into();
            }
        }
        return if obs.tick < 180 {
            objective(settings).into()
        } else {
            String::new()
        };
    }
    let items = obs.scenario_item_progress.as_deref().unwrap_or_default();
    if !items.is_empty() && items.iter().all(|g| g.delivered >= g.required) {
        return "All supplies received. Hold F to run the rest of the shift faster.".into();
    }
    if obs
        .orders
        .iter()
        .any(|order| order.scientist == obs.agent.id)
    {
        return if settings.crew() {
            "V  Helmet view       O  Change orders"
        } else {
            "Order underway. Press Tab to change scientists, then O for another supply trip."
        }
        .into();
    }
    let cargo = &obs.agent.inventory;
    if cargo.iter().any(|s| s.item.is_some()) {
        return if !obs.available_actions.can_deposit.is_empty() {
            "Press D to deliver the finished supplies."
        } else if !obs.available_actions.can_process.is_empty() {
            "Press P to process your cargo at Nansen."
        } else {
            "Click Station Nansen to return with your cargo."
        }
        .into();
    }
    if settings.crew() {
        if items
            .iter()
            .any(|g| g.item == thaw_protocol::ItemType::HeatCell && g.delivered >= g.required)
        {
            "Heat delivered. Check the other supplies in the mission panel.".into()
        } else if obs
            .available_actions
            .can_gather
            .iter()
            .any(|g| g.resource_type.as_deref() == Some("GeothermalOre"))
        {
            "Press G to gather ore for a heat cell.".into()
        } else {
            "You handle heat. Press O, then 1 for a thermal supply trip. Kepler and Margulis cover the other two.".into()
        }
    } else {
        "Press O to assign a supply trip. Use Tab to give each scientist a different job.".into()
    }
}

fn update(
    exp: Res<Expedition>,
    seat: Res<SeatRes>,
    screen: Res<Screen>,
    mut labels: Query<(&Label, &mut Text)>,
    mut hint: Query<&mut Visibility, With<Hint>>,
    (kit, mut speakers): (UiKit, Query<&mut ImageNode, With<Speaker>>),
    mut choices: Query<(&Select, &mut Node)>,
) {
    if !exp.is_changed() && !screen.is_changed() && !seat.is_changed() {
        return;
    }
    let c = &exp.settings;
    let ch = c.mission();
    for mut speaker in &mut speakers {
        let scientist = match ch.letter.split_whitespace().next() {
            Some("Kepler") => 1,
            Some("Margulis") => 2,
            Some("Wegener") => 3,
            _ => 0,
        };
        let portrait = kit.art.portrait(scientist);
        if speaker.image != portrait {
            speaker.image = portrait;
        }
    }
    for (choice, mut button) in &mut choices {
        if matches!(choice, Select::Mode | Select::Save | Select::Load) {
            let display = if match choice {
                Select::Save => {
                    seat.end.is_none() && seat.clock.as_ref().is_some_and(|c| c.state == "running")
                }
                Select::Load => exp.has_save,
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
    let help = coach(&seat, &exp);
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
            Label::Report => report(&seat, ch.id),
            Label::Number => {
                let team = if c.mission().id == "field_emergency" {
                    "Solo"
                } else if c.crew() {
                    "Crew"
                } else {
                    "Commander"
                };
                let status = if c.completed.iter().any(|id| id == ch.id) {
                    "     ·     Completed"
                } else {
                    ""
                };
                format!(
                    "Mission {} of {}     ·     {team}{status}",
                    c.chapter + 1,
                    CHAPTERS.len()
                )
            }
            Label::Name => ch.title.into(),
            Label::Dispatch => ch.letter.replace("   /   ", "    “") + "”",
            Label::Goal => exp.error.clone().unwrap_or_else(|| objective(c).into()),
            Label::Crew if c.crew() => "Fourier with three companions".into(),
            Label::Crew => "Command all four scientists".into(),
            Label::Pace => format!(
                "{} pace    ·    {} per shift",
                if c.slow { "Learning" } else { "Standard" },
                match (c.slow, ch.id == "research_fieldwork") {
                    (true, true) => "8 min",
                    (true, false) => "4 min",
                    (false, true) => "2 min 40 sec",
                    (false, false) => "1 min 20 sec",
                }
            ),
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
        Select::Previous => c.chapter = (c.chapter + CHAPTERS.len() - 1) % CHAPTERS.len(),
        Select::Next => c.chapter = (c.chapter + 1) % CHAPTERS.len(),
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
                && c.chapter + 1 < CHAPTERS.len()
            {
                c.chapter += 1;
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

// Display the station render during shader and mesh preparation. The same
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
                    kit.caps("Thaw", Face::Display, 48., color::INK, 0.10),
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
