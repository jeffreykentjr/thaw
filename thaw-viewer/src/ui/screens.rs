//! Full-screen layers over the world: the title card, the pause menu with
//! its sound settings, and the replay's debrief. They are modal: while one
//! is up, this frame's keys and clicks go to it and not to the map or the
//! command keys.
//!
//! Esc opens the pause menu when nothing else wants it (the seat has no
//! command armed; the replay is already on the team focus). In a live
//! seat the world keeps running behind the menu; in a replay the playhead
//! stops and resumes where it was.

use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::prelude::*;
use bevy::window::PrimaryWindow;

use super::assets::Face;
use super::tokens::tracking::TITLE;
use super::tokens::{color, motion, size, space};
use super::tween::{CountUp, Tween, Tweens};
use super::widgets::{self, UiButton, UiKit};
use super::words;
use crate::audio::{AudioMix, UiSound};
use crate::focus::Focus;
use crate::live::ViewState;
use crate::playback::Playback;
use crate::replay::ReplayRes;

/// Which full-screen layer is up.
#[derive(Resource, Clone, Copy, PartialEq, Eq, Debug, Default)]
pub enum Screen {
    /// The world and its HUD.
    #[default]
    Play,
    Title,
    Paused,
    Settings,
    Credits,
    /// The replay's end (the seat has its own debrief card).
    Debrief,
}

/// Whether the replay was playing when the pause menu stopped it.
#[derive(Resource, Default)]
pub struct ResumePlaying(bool);

/// The debrief was shown for this recording (a generation), so closing it
/// keeps it closed.
#[derive(Resource, Default)]
struct DebriefSeen(Option<u64>);

#[derive(Component)]
struct ScreenRoot(Screen);

#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
pub enum MenuAction {
    Begin,
    Resume,
    Settings,
    Back,
    /// Native only: a browser tab is closed by the browser.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    Quit,
    SoundToggle,
    /// Only the desktop game carries music.
    #[cfg_attr(
        not(all(feature = "expedition", not(target_arch = "wasm32"))),
        allow(dead_code)
    )]
    MusicToggle,
    EffectsToggle,
    /// The desktop game's music and sound credits.
    #[cfg_attr(
        not(all(feature = "expedition", not(target_arch = "wasm32"))),
        allow(dead_code)
    )]
    Credits,
    WatchAgain,
    CloseDebrief,
}

/// A mix slider: its bus (see `gain`).
#[derive(Component, Clone, Copy)]
struct MixSlider(usize);

#[derive(Component, Clone, Copy)]
struct MixFill(usize);

#[derive(Component, Clone, Copy)]
struct MixValue(usize);

/// The On or Off word of a switch.
#[derive(Component, Clone, Copy)]
struct SwitchLabel(MenuAction);

/// Settings opened from the title go back to it.
#[derive(Resource, Default)]
pub struct FromTitle(bool);

#[derive(Component, Clone, Copy, PartialEq, Eq)]
enum DebriefText {
    Title,
    Clock,
    Deliveries,
    Outcome,
}

/// A menu button on the HUD that opens the pause menu.
#[derive(Component)]
pub struct MenuButton;

/// The title's "Loading the world" line.
#[derive(Component)]
struct LoadLine;

/// Whether the world's art is all in. Only the web build fetches it
/// (`asset_source::ArtLoad`); without that resource the load is complete.
fn art_ready(load: Option<&crate::asset_source::ArtLoad>) -> bool {
    load.is_none_or(|l| l.complete())
}

/// While the art loads, the title shows how far it has come and holds
/// Begin (its button and Enter) until it is all in.
fn title_load(
    load: Option<Res<crate::asset_source::ArtLoad>>,
    mut line: Query<(&mut Text, &mut Node), With<LoadLine>>,
    mut buttons: Query<(&MenuAction, &mut UiButton)>,
) {
    let load = load.as_deref();
    let ready = art_ready(load);
    for (mut text, mut node) in &mut line {
        let want = if ready { Display::None } else { Display::Flex };
        if node.display != want {
            node.display = want;
        }
        if let Some(l) = load.filter(|_| !ready) {
            let words = l.message();
            if text.0 != words {
                text.0 = words;
            }
        }
    }
    for (action, mut button) in &mut buttons {
        if *action == MenuAction::Begin && button.disabled == ready {
            button.disabled = !ready;
        }
    }
}

fn modal_root(screen: Screen) -> impl Bundle {
    (
        ScreenRoot(screen),
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(0.0),
            top: Val::Px(0.0),
            width: Val::Percent(100.0),
            height: Val::Percent(100.0),
            flex_direction: FlexDirection::Column,
            justify_content: JustifyContent::Center,
            align_items: AlignItems::Center,
            row_gap: Val::Px(space::LG),
            ..default()
        },
        BackgroundColor(color::SCRIM),
        GlobalZIndex(50),
        UiInteraction::default(),
        Visibility::Hidden,
    )
}

fn spawn_screens(
    mut commands: Commands,
    kit: UiKit,
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] local: Option<
        Res<crate::expedition::Expedition>,
    >,
) {
    // Title: a glass card in the kit, like the pause and debrief cards.
    let mut title = commands.spawn(modal_root(Screen::Title));
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    if local.is_some() {
        title.insert(BackgroundColor(Color::NONE));
    }
    title.with_children(|s| {
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            if local.is_some() {
                crate::expedition::briefing(s, &kit);
                return;
            }
            s.spawn(kit.panel(Node {
                width: Val::Px(460.0),
                max_width: Val::Percent(92.0),
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::Center,
                row_gap: Val::Px(space::SM),
                padding: UiRect::axes(Val::Px(space::XL + 4.0), Val::Px(space::XL + 4.0)),
                ..default()
            }))
            .with_children(|p| {
                p.spawn(kit.caption("CSA / Arrhenius b"));
                p.spawn(kit.caps("Thaw", Face::Display, size::HERO * 1.4, color::INK, 0.12));
                p.spawn((
                    kit.text(
                        "Keep Station Nansen supplied while the ice gives way. Gather, process, deliver. Follow your mission goals together.",
                        Face::Body,
                        size::BODY + 1.0,
                        color::DIM,
                    ),
                    TextLayout::justify(Justify::Center),
                ));
                // While the web page fetches the world's art.
                p.spawn((
                    kit.text("", Face::Mono, size::MONO_SMALL, color::DIM),
                    LoadLine,
                    Node {
                        display: Display::None,
                        ..default()
                    },
                ));
                p.spawn(kit.hairline());
                p.spawn(Node {
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(space::SM + 2.0),
                    ..default()
                })
                .with_children(|m| {
                    widgets::text_button(m, &kit, "Begin", Some("Enter"), MenuAction::Begin);
                    widgets::text_button(m, &kit, "Settings", None, MenuAction::Settings);
                    #[cfg(not(target_arch = "wasm32"))]
                    widgets::text_button(m, &kit, "Quit", None, MenuAction::Quit);
                });
            });
        });

    // Pause.
    commands
        .spawn(modal_root(Screen::Paused))
        .with_children(|s| {
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            if local.is_some() {
                crate::expedition::pause_buttons(s, &kit);
                return;
            }
            s.spawn(kit.panel(Node {
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::Center,
                row_gap: Val::Px(space::SM + 2.0),
                padding: UiRect::axes(Val::Px(space::XL + 8.0), Val::Px(space::XL)),
                ..default()
            }))
            .with_children(|p| {
                p.spawn(kit.caps(
                    "Paused",
                    Face::Display,
                    size::TITLE + 6.0,
                    color::INK,
                    super::tokens::tracking::TITLE,
                ));
                let pause_note = "A live expedition keeps running while this menu is open.";
                p.spawn(kit.text(pause_note, Face::Body, size::LABEL, color::INK_FAINT));
                p.spawn(Node {
                    height: Val::Px(space::SM),
                    ..default()
                });
                widgets::text_button(p, &kit, "Resume", Some("Esc"), MenuAction::Resume);
                widgets::text_button(p, &kit, "Settings", None, MenuAction::Settings);
                #[cfg(not(target_arch = "wasm32"))]
                widgets::text_button(p, &kit, "Quit", None, MenuAction::Quit);
            });
        });

    // Settings.
    commands
        .spawn(modal_root(Screen::Settings))
        .with_children(|s| {
            s.spawn(kit.panel(Node {
                width: Val::Px(500.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::MD),
                padding: UiRect::axes(Val::Px(space::XL + 4.0), Val::Px(space::XL)),
                ..default()
            }))
            .with_children(|p| {
                p.spawn(kit.caps(
                    "Sound",
                    Face::Display,
                    size::TITLE,
                    color::INK,
                    super::tokens::tracking::TITLE,
                ));
                slider(p, &kit, 0, "Master", Some(MenuAction::SoundToggle));
                // Only the desktop game carries the score.
                #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
                slider(p, &kit, 4, "Music", Some(MenuAction::MusicToggle));
                slider(p, &kit, 2, "Effects", Some(MenuAction::EffectsToggle));
                slider(p, &kit, 3, "Ambience", None);
                slider(p, &kit, 1, "Interface", None);
                slider(p, &kit, 5, "Radio", None);
                #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
                widgets::text_button(p, &kit, "Credits", None, MenuAction::Credits);
                widgets::text_button(p, &kit, "Back", Some("Esc"), MenuAction::Back);
            });
        });

    // Credits.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    commands
        .spawn(modal_root(Screen::Credits))
        .with_children(|s| {
            s.spawn(kit.panel(Node {
                width: Val::Px(720.0),
                max_width: Val::Percent(92.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::SM),
                padding: UiRect::axes(Val::Px(space::XL + 4.0), Val::Px(space::XL)),
                ..default()
            }))
            .with_children(|p| {
                p.spawn(kit.caps(
                    "Credits",
                    Face::Display,
                    size::TITLE,
                    color::INK,
                    super::tokens::tracking::TITLE,
                ));
                p.spawn(kit.text(
                    "Botty Shop Games · botty.games",
                    Face::Strong,
                    size::BODY,
                    color::INK,
                ));
                for (heading, body) in crate::audio::music::credits() {
                    p.spawn(Node {
                        flex_direction: FlexDirection::Column,
                        margin: UiRect::bottom(Val::Px(space::MD)),
                        ..default()
                    })
                    .with_children(|c| {
                        c.spawn(kit.text(&heading, Face::Strong, size::BODY, color::INK));
                        c.spawn(kit.text(&body, Face::Body, size::BODY, color::DIM));
                    });
                }
                widgets::text_button(p, &kit, "Back", Some("Esc"), MenuAction::Settings);
            });
        });

    // Replay debrief: a centered glass panel over the flat scrim.
    commands
        .spawn(modal_root(Screen::Debrief))
        .with_children(|s| {
            // Wide enough for its two 220 px buttons inside the padding.
            s.spawn((kit.panel(Node {
                width: Val::Px(520.0),
                max_width: Val::Percent(92.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::XS + 2.0),
                padding: UiRect::axes(Val::Px(space::XL + 4.0), Val::Px(space::XL)),
                ..default()
            }),))
                .with_children(|p| {
                    p.spawn(kit.caption("Expedition debrief"));
                    p.spawn((
                        kit.caps("", Face::Display, size::TITLE, color::INK, TITLE),
                        DebriefText::Title,
                    ));
                    p.spawn((
                        kit.text("", Face::Body, size::BODY, color::DIM),
                        DebriefText::Outcome,
                    ));
                    p.spawn(kit.hairline());
                    stat(p, &kit, "Mission time", DebriefText::Clock);
                    stat(p, &kit, "Deliveries", DebriefText::Deliveries);
                    p.spawn(Node {
                        flex_direction: FlexDirection::Row,
                        column_gap: Val::Px(space::MD),
                        margin: UiRect::top(Val::Px(space::MD)),
                        ..default()
                    })
                    .with_children(|m| {
                        widgets::text_button(m, &kit, "Watch again", None, MenuAction::WatchAgain);
                        widgets::text_button(
                            m,
                            &kit,
                            "Close",
                            Some("Esc"),
                            MenuAction::CloseDebrief,
                        );
                    });
                });
        });
}

/// A debrief stat row: a caption and a mono value.
fn stat(p: &mut ChildSpawnerCommands, kit: &UiKit, label: &str, which: DebriefText) {
    p.spawn(Node {
        justify_content: JustifyContent::SpaceBetween,
        align_items: AlignItems::Center,
        width: Val::Percent(100.0),
        ..default()
    })
    .with_children(|r| {
        r.spawn(kit.caps(
            label,
            Face::Caption,
            size::LABEL,
            color::DIM,
            super::tokens::tracking::GAUGE,
        ));
        r.spawn((kit.text("", Face::MonoBold, size::STAT, color::INK), which));
    });
}

/// A volume row: its name, slider and value, and its switch when it has one.
fn slider(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    group: usize,
    name: &str,
    switch: Option<MenuAction>,
) {
    p.spawn(Node {
        flex_direction: FlexDirection::Row,
        align_items: AlignItems::Center,
        column_gap: Val::Px(space::MD),
        width: Val::Percent(100.0),
        // The switches set the height; the plain rows keep the same rhythm.
        min_height: Val::Px(32.0),
        ..default()
    })
    .with_children(|r| {
        r.spawn((
            kit.caps(
                name,
                Face::Caption,
                size::LABEL,
                color::DIM,
                super::tokens::tracking::MARKER,
            ),
            Node {
                width: Val::Px(90.0),
                ..default()
            },
        ));
        r.spawn((
            MixSlider(group),
            ControlButton,
            Node {
                flex_grow: 1.0,
                height: Val::Px(14.0),
                padding: UiRect::vertical(Val::Px(5.0)),
                ..default()
            },
            BackgroundColor(Color::NONE),
        ))
        .with_child((
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(0.0),
                right: Val::Px(0.0),
                top: Val::Px(5.0),
                height: Val::Px(4.0),
                ..default()
            },
            BackgroundColor(color::TRACK),
        ))
        .with_child((
            MixFill(group),
            Node {
                width: Val::Percent(0.0),
                height: Val::Percent(100.0),
                ..default()
            },
            BackgroundColor(color::ACCENT),
        ));
        r.spawn((
            kit.text("", Face::MonoBold, size::LABEL, color::INK),
            MixValue(group),
            Node {
                width: Val::Px(40.0),
                ..default()
            },
        ));
        let Some(action) = switch else {
            r.spawn(Node {
                width: Val::Px(52.0),
                ..default()
            });
            return;
        };
        r.spawn((
            ControlButton,
            UiButton::default(),
            Node {
                width: Val::Px(52.0),
                height: Val::Px(30.0),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                border: UiRect::all(Val::Px(1.0)),
                border_radius: BorderRadius::all(Val::Px(super::tokens::radius::PANEL)),
                ..default()
            },
            BackgroundColor(super::tokens::glass::FILL),
            BorderColor::all(super::tokens::glass::EDGE),
            action,
        ))
        .with_child((
            kit.text("On", Face::Strong, size::LABEL, color::INK),
            SwitchLabel(action),
        ));
    });
}

/// Hold a replay still under the title card; Begin starts it.
fn hold_under_title(
    screen: Res<Screen>,
    mut playback: Option<ResMut<Playback>>,
    mut resume: ResMut<ResumePlaying>,
    mut was_title: Local<bool>,
) {
    let Some(pb) = playback.as_mut() else {
        return;
    };
    let title = *screen == Screen::Title;
    if title {
        if !*was_title {
            resume.0 = pb.playing || resume.0;
        }
        if pb.playing {
            resume.0 = true;
            pb.playing = false;
        }
    } else if *was_title && *screen == Screen::Play {
        pb.playing = resume.0;
    }
    *was_title = title;
}

/// Show the layer that is up, with a short fade and its sound.
fn show_screens(
    screen: Res<Screen>,
    mut roots: Query<(&ScreenRoot, &mut Visibility, Entity)>,
    mut commands: Commands,
    mut sound: MessageWriter<UiSound>,
    mut last: Local<Option<Screen>>,
) {
    if !screen.is_changed() {
        return;
    }
    if let Some(before) = *last
        && before != *screen
    {
        sound.write(if *screen == Screen::Play {
            UiSound::Close
        } else {
            UiSound::Open
        });
    }
    *last = Some(*screen);
    for (root, mut vis, entity) in &mut roots {
        let on = root.0 == *screen;
        let want = if on {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != want {
            *vis = want;
            if on {
                commands
                    .entity(entity)
                    .insert(Tweens::new([Tween::fade_in(motion::PANEL)]));
            }
        }
    }
}

/// Esc and Enter for the layers, and the modal guard: while a layer is up
/// the frame's keys and clicks stop here.
#[allow(clippy::too_many_arguments)]
pub fn screen_keys(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] local: Option<
        Res<crate::expedition::Expedition>,
    >,
    mut keys: ResMut<ButtonInput<KeyCode>>,
    mut mouse: ResMut<ButtonInput<MouseButton>>,
    mut screen: ResMut<Screen>,
    focus: Option<Res<Focus>>,
    desk: Option<Res<crate::seat::controls::SeatDesk>>,
    seat: Option<Res<crate::seat::SeatRes>>,
    mut playback: Option<ResMut<Playback>>,
    mut resume: ResMut<ResumePlaying>,
    load: Option<Res<crate::asset_source::ArtLoad>>,
    from_title: Option<Res<FromTitle>>,
) {
    let esc = keys.just_pressed(KeyCode::Escape);
    let enter = keys.just_pressed(KeyCode::Enter) || keys.just_pressed(KeyCode::NumpadEnter);
    match *screen {
        Screen::Play => {
            // Esc belongs to an armed command or a scientist focus first.
            let seat_idle = match (&desk, &seat) {
                (Some(d), Some(s)) => {
                    d.mode == crate::seat::desk::Mode::Idle
                        || !crate::seat::controls::controls_live(s)
                }
                _ => true,
            };
            let team_focus = focus.is_none_or(|f| *f == Focus::Team);
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            let team_focus = team_focus || local.is_some();
            if esc && seat_idle && team_focus {
                *screen = Screen::Paused;
                if let Some(pb) = playback.as_mut() {
                    resume.0 = pb.playing;
                    pb.playing = false;
                }
                keys.reset_all();
            }
            return;
        }
        Screen::Title => {
            if (enter || esc) && art_ready(load.as_deref()) {
                *screen = Screen::Play;
            }
        }
        Screen::Paused => {
            if esc {
                *screen = Screen::Play;
                if let Some(pb) = playback.as_mut() {
                    pb.playing = resume.0;
                }
            }
        }
        Screen::Settings => {
            if esc {
                *screen = if from_title.is_some_and(|t| t.0) {
                    Screen::Title
                } else {
                    Screen::Paused
                };
            }
        }
        Screen::Credits => {
            if esc {
                *screen = Screen::Settings;
            }
        }
        Screen::Debrief => {
            if esc || enter {
                *screen = Screen::Play;
            }
        }
    }
    keys.reset_all();
    mouse.reset_all();
}

#[allow(clippy::too_many_arguments)]
fn menu_clicks(
    buttons: Query<(&UiInteraction, &MenuAction, &UiButton), Changed<UiInteraction>>,
    menu: Query<&UiInteraction, (Changed<UiInteraction>, With<MenuButton>)>,
    mut screen: ResMut<Screen>,
    mut playback: Option<ResMut<Playback>>,
    mut resume: ResMut<ResumePlaying>,
    mut audio: Option<ResMut<AudioMix>>,
    replay: Option<Res<ReplayRes>>,
    mut exit: MessageWriter<AppExit>,
    mut from_title: Option<ResMut<FromTitle>>,
) {
    if menu.iter().any(|i| *i == UiInteraction::Pressed) && *screen == Screen::Play {
        *screen = Screen::Paused;
        if let Some(pb) = playback.as_mut() {
            resume.0 = pb.playing;
            pb.playing = false;
        }
    }
    for (interaction, action, button) in &buttons {
        if *interaction != UiInteraction::Pressed || button.disabled {
            continue;
        }
        match action {
            MenuAction::Begin => *screen = Screen::Play,
            MenuAction::Resume => {
                *screen = Screen::Play;
                if let Some(pb) = playback.as_mut() {
                    pb.playing = resume.0;
                }
            }
            MenuAction::Settings => {
                // Coming back from the credits keeps where settings opened.
                if *screen != Screen::Credits
                    && let Some(from) = from_title.as_mut()
                {
                    from.0 = *screen == Screen::Title;
                }
                *screen = Screen::Settings;
            }
            MenuAction::Back => {
                *screen = if from_title.as_ref().is_some_and(|t| t.0) {
                    Screen::Title
                } else {
                    Screen::Paused
                };
            }
            MenuAction::Quit => {
                exit.write(AppExit::Success);
            }
            MenuAction::SoundToggle => {
                // Sound turns on only once the samples are in, so the click
                // starts the mixer inside its gesture (Safari).
                if let Some(a) = audio.as_mut()
                    && (a.enabled || crate::audio::sound_ready())
                {
                    a.enabled = !a.enabled;
                }
            }
            MenuAction::MusicToggle => {
                if let Some(a) = audio.as_mut() {
                    a.music_on = !a.music_on;
                }
            }
            MenuAction::EffectsToggle => {
                if let Some(a) = audio.as_mut() {
                    a.effects_on = !a.effects_on;
                }
            }
            MenuAction::Credits => *screen = Screen::Credits,
            MenuAction::WatchAgain => {
                if let (Some(pb), Some(r)) = (playback.as_mut(), replay.as_ref()) {
                    pb.tick = r.first_tick();
                    pb.playing = true;
                }
                *screen = Screen::Play;
            }
            MenuAction::CloseDebrief => *screen = Screen::Play,
        }
    }
}

/// While the sound toggle is hovered with sound off, arm the browser's
/// gesture start, so the click that turns sound on also starts the audio
/// context (Safari needs that inside the gesture itself).
fn arm_sound_toggle(
    buttons: Query<(&UiInteraction, &MenuAction)>,
    mix: Option<Res<AudioMix>>,
    mut armed: Local<bool>,
) {
    let want = mix.is_some_and(|m| !m.enabled)
        && buttons
            .iter()
            .any(|(i, a)| *a == MenuAction::SoundToggle && *i != UiInteraction::None);
    if want != *armed {
        *armed = want;
        crate::audio::arm_gesture_start(want);
    }
}

/// The mix slider's gain: master, interface, effects, ambience, music.
fn gain(mix: &mut AudioMix, group: usize) -> &mut f32 {
    match group {
        0 => &mut mix.master,
        1 => &mut mix.ui,
        2 => &mut mix.world,
        3 => &mut mix.ambience,
        4 => &mut mix.music,
        _ => &mut mix.radio,
    }
}

/// Drag or click a mix slider to set its gain, in steps of 5%.
#[allow(clippy::type_complexity)]
fn run_sliders(
    window: Single<&Window, With<PrimaryWindow>>,
    sliders: Query<(
        &MixSlider,
        &UiInteraction,
        &ComputedNode,
        &UiGlobalTransform,
    )>,
    mut audio: Option<ResMut<AudioMix>>,
    mut fills: Query<(&MixFill, &mut Node)>,
    mut values: Query<(&MixValue, &mut Text)>,
    mut labels: Query<(&SwitchLabel, &mut Text, &mut TextColor), Without<MixValue>>,
) {
    let Some(audio) = audio.as_mut() else {
        return;
    };
    if let Some(cursor) = window.cursor_position() {
        for (slider, interaction, computed, transform) in &sliders {
            if *interaction != UiInteraction::Pressed {
                continue;
            }
            let scale = computed.inverse_scale_factor();
            let width = computed.size().x * scale;
            let center = transform.translation.x * scale;
            let t = ((cursor.x - (center - width / 2.0)) / width.max(1.0)).clamp(0.0, 1.0);
            let v = (t * 20.0).round() / 20.0;
            let g = gain(audio, slider.0);
            if *g != v {
                *g = v;
            }
        }
    }
    for (fill, mut node) in &mut fills {
        let w = Val::Percent(*gain(audio, fill.0) * 100.0);
        if node.width != w {
            node.width = w;
        }
    }
    for (value, mut text) in &mut values {
        let v = words::percent(*gain(audio, value.0));
        if text.0 != v {
            text.0 = v;
        }
    }
    for (label, mut text, mut tone) in &mut labels {
        let on = match label.0 {
            MenuAction::MusicToggle => audio.music_on,
            MenuAction::EffectsToggle => audio.effects_on,
            _ => audio.enabled,
        };
        let (word, ink) = if on {
            ("On", color::INK)
        } else {
            ("Off", color::INK_FAINT)
        };
        if text.0 != word {
            text.0 = word.into();
            tone.0 = ink;
        }
    }
}

/// Open the debrief once when a finished replay reaches its end.
fn open_debrief(
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    seat: Option<Res<crate::seat::SeatRes>>,
    mut screen: ResMut<Screen>,
    mut seen: ResMut<DebriefSeen>,
) {
    if seat.is_some() || replay.live || replay.frames.is_empty() {
        return;
    }
    if replay.episode.outcome.is_none() || playback.tick < replay.last_tick() {
        return;
    }
    if seen.0 == Some(replay.generation) || *screen != Screen::Play {
        return;
    }
    seen.0 = Some(replay.generation);
    *screen = Screen::Debrief;
}

/// The replay debrief's words: title and tone from the outcome, the time
/// the station held and the deliveries made.
pub fn debrief_words(outcome: Option<&str>) -> (&'static str, &'static str, Color) {
    match outcome.map(|o| o.to_ascii_lowercase()) {
        Some(o) if matches!(o.as_str(), "win" | "success" | "victory") => (
            "Mission accomplished",
            "The crew completed the expedition's objective.",
            color::INK,
        ),
        Some(o) if matches!(o.as_str(), "loss" | "station_lost" | "failure") => (
            "Station lost",
            "The station's reserves ran out before help arrived.",
            color::AMBER,
        ),
        _ => (
            "Mission complete",
            "The expedition has ended. Review the crew's supplies and discoveries.",
            color::INK,
        ),
    }
}

#[allow(clippy::type_complexity)]
fn update_debrief(
    mut commands: Commands,
    screen: Res<Screen>,
    replay: Res<ReplayRes>,
    mut texts: Query<(
        Entity,
        &DebriefText,
        &mut Text,
        &mut TextColor,
        Option<&mut CountUp>,
    )>,
) {
    if !screen.is_changed() || *screen != Screen::Debrief {
        return;
    }
    let (title, line, tone) = debrief_words(replay.episode.outcome.as_deref());
    let rate = replay.episode.tick_rate.unwrap_or(words::DEFAULT_TICK_RATE);
    let seconds = words::seconds(replay.last_tick() as f64, rate) as f32;
    let deliveries: usize = replay
        .frames
        .windows(2)
        .map(|w| {
            w[1].agents
                .iter()
                .enumerate()
                .filter(|(i, a)| {
                    a.last.as_deref() == Some("deposit")
                        && a.last_result.as_deref() == Some("success")
                        && a.last_tick != w[0].agents.get(*i).and_then(|b| b.last_tick)
                })
                .count()
        })
        .sum();
    for (entity, which, mut text, mut c, count) in &mut texts {
        match which {
            DebriefText::Title => {
                text.0 = title.to_uppercase();
                c.0 = tone;
            }
            DebriefText::Outcome => text.0 = line.into(),
            DebriefText::Clock => {
                let up = CountUp::new(seconds, motion::COUNT, |v| words::clock(v.round() as u64));
                match count {
                    Some(mut c) => c.retarget(up.to),
                    None => {
                        commands.entity(entity).insert(up);
                    }
                }
            }
            DebriefText::Deliveries => {
                let up = CountUp::new(deliveries as f32, motion::COUNT, |v| format!("{v:.0}"));
                match count {
                    Some(mut c) => c.retarget(up.to),
                    None => {
                        commands.entity(entity).insert(up);
                    }
                }
            }
        }
    }
}

pub struct ScreensPlugin {
    pub title: bool,
}

impl Plugin for ScreensPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(if self.title {
            Screen::Title
        } else {
            Screen::Play
        })
        .init_resource::<ResumePlaying>()
        .init_resource::<DebriefSeen>()
        .init_resource::<FromTitle>()
        .add_systems(Startup, spawn_screens)
        .add_systems(
            PreUpdate,
            (
                screen_keys,
                hold_under_title,
                title_load,
                arm_sound_toggle,
                menu_clicks,
            )
                .chain()
                .in_set(crate::playback::StateWrite::Screens),
        )
        .add_systems(
            Update,
            (
                run_sliders,
                open_debrief.run_if(in_state(ViewState::Ready)),
                update_debrief,
                show_screens,
            )
                .chain(),
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn begin_waits_for_the_art_only_where_it_is_fetched() {
        use crate::asset_source::ArtLoad;
        assert!(art_ready(None));
        let partway = ArtLoad {
            done: 3,
            total: 9,
            megabytes: 12.0,
            failed: None,
        };
        assert!(!art_ready(Some(&partway)));
        assert!(art_ready(Some(&ArtLoad { done: 9, ..partway })));
    }

    #[test]
    fn required_failure_displays_the_error_and_blocks_begin_click_and_enter() {
        let mut app = App::new();
        app.init_resource::<ButtonInput<KeyCode>>()
            .init_resource::<ButtonInput<MouseButton>>()
            .init_resource::<ResumePlaying>()
            .add_message::<AppExit>()
            .insert_resource(Screen::Title)
            .insert_resource(crate::asset_source::ArtLoad {
                done: 9,
                total: 9,
                failed: Some("assets/terrain/rime_field_v1_f32.bin"),
                ..default()
            })
            .add_systems(Update, (title_load, screen_keys, menu_clicks).chain());
        let line = app
            .world_mut()
            .spawn((LoadLine, Text::default(), Node::default()))
            .id();
        let button = app
            .world_mut()
            .spawn((
                MenuAction::Begin,
                UiButton::default(),
                UiInteraction::Pressed,
            ))
            .id();
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::Enter);
        app.update();
        assert_eq!(*app.world().resource::<Screen>(), Screen::Title);
        assert!(app.world().get::<UiButton>(button).unwrap().disabled);
        assert_eq!(
            app.world().get::<Node>(line).unwrap().display,
            Display::Flex
        );
        assert!(
            app.world()
                .get::<Text>(line)
                .unwrap()
                .0
                .contains("World loading failed")
        );
        app.world_mut()
            .resource_mut::<crate::asset_source::ArtLoad>()
            .failed = None;
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::Enter);
        app.update();
        assert_eq!(*app.world().resource::<Screen>(), Screen::Play);
        assert!(!app.world().get::<UiButton>(button).unwrap().disabled);
    }

    #[test]
    fn debrief_words_follow_the_outcome() {
        assert_eq!(debrief_words(Some("win")).0, "Mission accomplished");
        assert_eq!(debrief_words(Some("LOSS")).0, "Station lost");
        assert_eq!(debrief_words(None).0, "Mission complete");
    }

    #[test]
    fn esc_pauses_a_replay_on_team_focus_and_resumes_it() {
        let mut app = App::new();
        app.init_resource::<ButtonInput<KeyCode>>()
            .init_resource::<ButtonInput<MouseButton>>()
            .init_resource::<ResumePlaying>()
            .insert_resource(Screen::Play)
            .insert_resource(Focus::Team)
            .insert_resource(Playback {
                tick: 10.0,
                playing: true,
                speed_idx: 3,
                following: false,
            })
            .add_systems(Update, screen_keys);
        let press = |app: &mut App, key: KeyCode| {
            let mut keys = app.world_mut().resource_mut::<ButtonInput<KeyCode>>();
            keys.clear();
            keys.release(key);
            keys.press(key);
        };
        press(&mut app, KeyCode::Escape);
        app.update();
        assert_eq!(*app.world().resource::<Screen>(), Screen::Paused);
        assert!(!app.world().resource::<Playback>().playing);
        press(&mut app, KeyCode::Escape);
        app.update();
        assert_eq!(*app.world().resource::<Screen>(), Screen::Play);
        assert!(app.world().resource::<Playback>().playing);
        // A scientist focus takes Esc first.
        app.insert_resource(Focus::Scientist(1));
        press(&mut app, KeyCode::Escape);
        app.update();
        assert_eq!(*app.world().resource::<Screen>(), Screen::Play);
    }
}
