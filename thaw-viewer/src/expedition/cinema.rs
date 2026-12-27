//! The crew's field recordings play between a win and the shift report.
//! The photographs come from authored runs. The response comes from this run.
use super::{
    Expedition,
    campaign::{CHAPTERS, Campaign},
    story::{CROSSING, Chart, Scene},
};
use crate::ui::{
    Face, UiKit,
    interaction::{ControlButton, UiInteraction},
};
use bevy::{
    asset::RenderAssetUsages,
    prelude::*,
    render::render_resource::{Extent3d, TextureDimension, TextureFormat},
};
use std::{
    io::Cursor,
    sync::{Mutex, mpsc},
};

const WHITE: Color = Color::srgb(1., 0.977, 0.914);
const ICE: Color = Color::srgb(0.70, 0.875, 0.94);
const AMBER: Color = Color::srgb(1., 0.73, 0.33);
// The position in this list also picks the film's opening sound (FieldCue).
// Add new films at the end.
const FILMS: &[(&str, &[u8])] = &[
    ("first_supply", include_bytes!("scenes/outpost.webp")),
    ("changing_habitat", include_bytes!("scenes/glass.webp")),
    ("living_colony", include_bytes!("scenes/herd.webp")),
    ("field_emergency", include_bytes!("scenes/arc.webp")),
    ("research_fieldwork", include_bytes!("scenes/gate-run.webp")),
    (
        "reconnect_expedition",
        include_bytes!("scenes/restore.webp"),
    ),
    ("conflicting_reports", include_bytes!("scenes/visor.webp")),
    ("far_shore", include_bytes!("scenes/sundown.webp")),
    // The lamps at Nansen in Night shift.
    ("night_shift", include_bytes!("scenes/night.webp")),
    // A still: Kepler's sketch, drawn by tools/viewer/draw_kepler_sketch.py.
    ("one_more_reading", include_bytes!("scenes/reading.webp")),
    // Fourier among the spores at Moss Hollow in The basin breathes.
    ("basin_breathes", include_bytes!("scenes/hollow.webp")),
    ("cut_road", include_bytes!("scenes/road.webp")),
    ("three_signals", include_bytes!("scenes/signals.webp")),
    ("send_home", include_bytes!("scenes/transport.webp")),
];

fn film(id: &str) -> Option<usize> {
    FILMS.iter().position(|(mission, _)| *mission == id)
}

#[cfg(test)]
pub(super) fn has_film(id: &str) -> bool {
    film(id).is_some()
}

#[derive(Resource, Default)]
pub(super) struct Cinema {
    open: bool,
    mission: Option<&'static str>,
    log: bool,
    page: usize,
}

impl Cinema {
    fn advance(&mut self) {
        if self.decision() {
            return;
        }
        if self.page % 3 < 2 {
            self.page += 1;
        } else {
            self.open = false;
        }
    }

    pub(super) fn active(&self) -> bool {
        self.open
    }
    pub(super) fn show_win(&mut self, mission: &'static str) {
        *self = Self {
            open: true,
            mission: Some(mission),
            ..default()
        };
    }
    pub(super) fn open_log(&mut self) {
        *self = Self {
            open: true,
            log: true,
            ..default()
        };
    }
    fn step(&mut self, c: &Campaign, forward: bool) {
        let id = self.mission.unwrap_or(c.mission().id);
        let start = CHAPTERS.iter().position(|ch| ch.id == id).unwrap_or(0);
        for n in 1..=CHAPTERS.len() {
            let offset = if forward { n } else { CHAPTERS.len() - n };
            let id = CHAPTERS[(start + offset) % CHAPTERS.len()].id;
            if c.scene(id).is_some() {
                self.mission = Some(id);
                self.page = 0;
                return;
            }
        }
        self.open = false;
    }
    fn decision(&self) -> bool {
        self.mission == Some(CROSSING) && self.page == 2
    }
}

#[derive(Component, Clone, Copy)]
enum Action {
    Close,
    Advance,
    Back,
    Forward,
    File(Chart),
}

fn control(
    mut cinema: ResMut<Cinema>,
    mut exp: ResMut<Expedition>,
    mut keys: ResMut<ButtonInput<KeyCode>>,
    buttons: Query<(&Action, &UiInteraction), Changed<UiInteraction>>,
) {
    if !cinema.open {
        return;
    }
    if cinema.mission.is_none() {
        let c = &exp.settings;
        let id = c.mission().id;
        if c.scene(id).is_some() {
            cinema.mission = Some(id);
        } else {
            cinema.step(c, false);
        }
    }
    let action = if keys.just_pressed(KeyCode::Escape) {
        Some(Action::Close)
    } else if keys.just_pressed(KeyCode::Enter)
        || keys.just_pressed(KeyCode::Space)
        || keys.just_pressed(KeyCode::NumpadEnter)
    {
        Some(Action::Advance)
    } else if keys.just_pressed(KeyCode::ArrowLeft) {
        Some(Action::Back)
    } else if keys.just_pressed(KeyCode::ArrowRight) {
        Some(Action::Forward)
    } else if keys.just_pressed(KeyCode::Digit1) {
        Some(Action::File(Chart::Route))
    } else if keys.just_pressed(KeyCode::Digit2) {
        Some(Action::File(Chart::Survey))
    } else {
        buttons
            .iter()
            .find_map(|(a, i)| (*i == UiInteraction::Pressed).then_some(*a))
    };
    // A key closing the log must not also start a shift beneath it.
    keys.reset_all();
    match action {
        Some(Action::Close) => cinema.open = false,
        Some(Action::Advance) => cinema.advance(),
        Some(Action::Forward) if cinema.log => cinema.step(&exp.settings, true),
        Some(Action::Back) if cinema.log => cinema.step(&exp.settings, false),
        Some(Action::File(choice)) if cinema.decision() && exp.settings.choose_chart(choice) => {
            cinema.page = 3;
            if let Err(e) = exp.settings.save() {
                exp.error = Some(e.to_string());
            }
        }
        _ => {}
    }
}

// One bounded queue per open recording. Closing or turning a page drops
// the receiver, releasing even a decoder waiting for the player to resume.
struct Frame {
    rgba: Vec<u8>,
    delay: f32,
}
fn decode(
    bytes: &'static [u8],
    tx: mpsc::SyncSender<Frame>,
) -> Result<(), image_webp::DecodingError> {
    let mut decoder = image_webp::WebPDecoder::new(Cursor::new(bytes))?;
    let mut buf = vec![0; decoder.output_buffer_size().unwrap_or_default()];
    let alpha = decoder.has_alpha();
    if decoder.dimensions() != (960, 540) {
        warn!("Invalid field film dimensions");
        return Ok(());
    }
    for _ in 0..decoder.num_frames().max(1) {
        let delay = if decoder.is_animated() {
            decoder.read_frame(&mut buf)? as f32 / 1000.
        } else {
            decoder.read_image(&mut buf)?;
            1.
        };
        let rgba = if alpha {
            buf.clone()
        } else {
            let mut data = Vec::with_capacity(960 * 540 * 4);
            for p in buf.as_chunks::<3>().0 {
                data.extend_from_slice(&[p[0], p[1], p[2], 255]);
            }
            data
        };
        if tx.send(Frame { rgba, delay }).is_err() {
            break;
        }
    }
    Ok(())
}

struct Reel {
    mission: &'static str,
    receiver: Mutex<mpsc::Receiver<Frame>>,
    texture: Handle<Image>,
    wait: f32,
    started: bool,
}

impl Reel {
    fn new(mission: &'static str, images: &mut Assets<Image>) -> Self {
        let (tx, rx) = mpsc::sync_channel(3);
        // Without a film the sender drops here and the captions play alone.
        if let Some(i) = film(mission) {
            std::thread::spawn(move || {
                if let Err(e) = decode(FILMS[i].1, tx) {
                    warn!("Could not play field recording: {e}");
                }
            });
        }
        let texture = images.add(Image::new(
            Extent3d {
                width: 960,
                height: 540,
                depth_or_array_layers: 1,
            },
            TextureDimension::D2,
            vec![0; 960 * 540 * 4],
            TextureFormat::Rgba8UnormSrgb,
            RenderAssetUsages::default(),
        ));
        Self {
            mission,
            receiver: Mutex::new(rx),
            texture,
            wait: 0.,
            started: false,
        }
    }
}

#[derive(Component)]
struct Film;
#[derive(Component)]
struct Picture;

fn action(
    parent: &mut ChildSpawnerCommands,
    kit: &UiKit,
    action: Action,
    label: &str,
    primary: bool,
) {
    parent
        .spawn((
            ControlButton,
            action,
            Node {
                padding: UiRect::all(px(10)),
                ..default()
            },
        ))
        .with_children(|button| {
            button.spawn(kit.text(label, Face::Strong, 21., if primary { AMBER } else { ICE }));
        });
}

fn draw(commands: &mut Commands, kit: &UiKit, cinema: &Cinema, scene: &Scene, reel: &Reel) {
    let (speaker, line) = match cinema.page % 3 {
        0 | 1 => (
            scene.lines[cinema.page % 3].0,
            scene.lines[cinema.page % 3].1.as_str(),
        ),
        _ => ("Field log", scene.finding.as_str()),
    };
    let backdrop = Color::srgb(0.015, 0.035, 0.054);
    commands
        .spawn((
            Film,
            GlobalZIndex(1500),
            crate::seat::controls::Blocks,
            bevy::ui::FocusPolicy::Block,
            BackgroundColor(backdrop),
            Node {
                position_type: PositionType::Absolute,
                width: percent(100),
                height: percent(100),
                align_items: AlignItems::Center,
                justify_content: JustifyContent::SpaceBetween,
                flex_direction: FlexDirection::Column,
                ..default()
            },
        ))
        .with_children(|p| {
            p.spawn(Node {
                width: percent(93),
                height: px(78),
                flex_shrink: 0.,
                align_items: AlignItems::Center,
                justify_content: JustifyContent::SpaceBetween,
                ..default()
            })
            .with_children(|top| {
                top.spawn(kit.text(scene.title, Face::Display, 36., WHITE));
                if cinema.log {
                    top.spawn(Node {
                        align_items: AlignItems::Center,
                        ..default()
                    })
                    .with_children(|nav| {
                        action(nav, kit, Action::Back, "Previous", false);
                        action(nav, kit, Action::Forward, "Next", false);
                    });
                }
                action(
                    top,
                    kit,
                    Action::Close,
                    if cinema.log {
                        "Close   Esc"
                    } else {
                        "Skip   Esc"
                    },
                    false,
                );
            });
            p.spawn(Node {
                width: percent(100),
                flex_grow: 1.,
                flex_basis: px(0),
                min_height: px(0),
                overflow: Overflow::clip(),
                align_items: AlignItems::Center,
                justify_content: JustifyContent::Center,
                ..default()
            })
            .with_children(|frame| {
                frame.spawn((
                    Picture,
                    ImageNode {
                        image: reel.texture.clone(),
                        image_mode: NodeImageMode::Stretch,
                        ..default()
                    },
                    Node {
                        width: percent(100),
                        aspect_ratio: Some(16. / 9.),
                        flex_shrink: 0.,
                        ..default()
                    },
                ));
            });
            p.spawn(Node {
                width: percent(93),
                min_height: px(154),
                flex_shrink: 0.,
                flex_direction: FlexDirection::Column,
                justify_content: JustifyContent::Center,
                row_gap: px(3),
                padding: UiRect::vertical(px(9)),
                ..default()
            })
            .with_children(|footer| {
                footer.spawn(kit.text(speaker, Face::Caption, 22., ICE));
                footer.spawn(kit.text(line, Face::Body, 26., WHITE));
                footer
                    .spawn(Node {
                        width: percent(100),
                        justify_content: JustifyContent::End,
                        column_gap: px(22),
                        ..default()
                    })
                    .with_children(|row| {
                        if cinema.decision() {
                            for (key, choice) in [(1, Chart::Route), (2, Chart::Survey)] {
                                action(
                                    row,
                                    kit,
                                    Action::File(choice),
                                    &format!("{key}   {}", choice.label()),
                                    true,
                                );
                            }
                        } else {
                            let next = if cinema.page % 3 < 2 {
                                "Continue   Enter"
                            } else if cinema.log {
                                "Close   Enter"
                            } else {
                                "Shift report   Enter"
                            };
                            action(row, kit, Action::Advance, next, true);
                        }
                    });
            });
        });
}

#[allow(clippy::too_many_arguments)]
fn project(
    mut commands: Commands,
    mut cinema: ResMut<Cinema>,
    exp: Res<Expedition>,
    kit: UiKit,
    mut images: ResMut<Assets<Image>>,
    mut reel: Local<Option<Reel>>,
    roots: Query<Entity, With<Film>>,
    time: Res<Time<Real>>,
    mut cues: MessageWriter<crate::audio::FieldCue>,
    mut story: ResMut<crate::audio::music::StoryOpen>,
) {
    if story.0 != cinema.open {
        story.0 = cinema.open;
    }
    let Some(id) = cinema.mission.filter(|_| cinema.open) else {
        if reel.take().is_some() {
            for e in &roots {
                commands.entity(e).despawn();
            }
        }
        return;
    };
    if reel.as_ref().is_none_or(|r| r.mission != id) {
        *reel = Some(Reel::new(id, &mut images));
    }
    let show = reel.as_mut().unwrap();
    let dt = time.delta_secs().min(0.1);
    show.wait -= dt;
    let opening = !show.started;
    if show.wait <= 0. {
        match show.receiver.get_mut().unwrap().try_recv() {
            Ok(frame) => {
                if let Some(mut image) = images.get_mut(&show.texture) {
                    image.data = Some(frame.rgba);
                }
                if opening {
                    show.started = true;
                    if let Some(i) = film(id) {
                        cues.write(crate::audio::FieldCue(i));
                    }
                }
                show.wait = show.wait.max(-dt) + frame.delay;
            }
            // Keep the current picture until the decoder supplies the first
            // frame. If it fails, the captions and controls still work.
            Err(mpsc::TryRecvError::Empty) if opening => return,
            Err(_) => show.started = true,
        }
    }

    if opening || cinema.is_changed() || roots.is_empty() {
        for e in &roots {
            commands.entity(e).despawn();
        }
        let selected = if cinema.page < 3 {
            exp.settings.scene_before_chart(id)
        } else {
            exp.settings.scene(id)
        };
        if let Some(scene) = selected {
            draw(&mut commands, &kit, &cinema, &scene, show);
        } else {
            cinema.open = false;
        }
    }
}

pub(super) struct FieldLog;
impl Plugin for FieldLog {
    fn build(&self, app: &mut App) {
        app.init_resource::<Cinema>()
            .add_systems(
                PreUpdate,
                control
                    .in_set(crate::playback::StateWrite::Screens)
                    .before(crate::ui::screens::screen_keys),
            )
            .add_systems(Update, project);
    }
}

#[cfg(test)]
pub(super) fn press_film_key(w: &mut World) {
    w.run_system_cached(control).unwrap();
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn each_story_has_a_decodable_picture() {
        for chapter in CHAPTERS {
            assert!(has_film(chapter.id), "{}", chapter.id);
        }
        for &(id, film) in FILMS {
            assert!(CHAPTERS.iter().any(|ch| ch.id == id), "{id}");
            let (tx, rx) = mpsc::sync_channel(1);
            let job = std::thread::spawn(move || decode(film, tx));
            let first = rx.recv().unwrap();
            let second = rx.recv().ok();
            drop(rx);
            job.join().unwrap().unwrap();
            assert_eq!(first.rgba.len(), 960 * 540 * 4);
            assert!(first.delay > 0.);
            let still = matches!(
                id,
                "night_shift"
                    | "one_more_reading"
                    | "basin_breathes"
                    | "cut_road"
                    | "three_signals"
                    | "send_home"
            );
            assert_eq!(second.is_none(), still, "{id}");
            if let Some(second) = second {
                assert!(second.delay > 0.);
                assert!(first.rgba != second.rgba);
            }
        }
    }

    #[test]
    fn a_chart_needs_an_explicit_decision_before_the_reply() {
        let mut show = Cinema::default();
        show.show_win(CROSSING);
        show.advance();
        show.advance();
        show.advance();
        assert!(show.decision());
        show.page = 3;
        show.advance();
        show.advance();
        assert!(show.active());
        show.advance();
        assert!(!show.active());
    }

    #[test]
    fn browsing_skips_unearned_chapters_in_both_directions() {
        let mut c = Campaign::default();
        c.complete();
        c.select("far_shore");
        c.complete();
        let mut film = Cinema::default();
        film.show_win("first_supply");
        film.step(&c, true);
        assert_eq!(film.mission, Some("far_shore"));
        film.step(&c, false);
        assert_eq!(film.mission, Some("first_supply"));
    }
}
