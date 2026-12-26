//! A small, explicitly selected wildlife close view. It is a species portrait,
//! not a camera or a position marker. In a human seat, its only sightings
//! come from that seat's current restricted observation at the playhead.

use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::prelude::*;

use crate::focus::Focus;
use crate::live::ViewState;
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::seat::SeatRes;
use crate::seat::model::SeatFrames;

const CARD_WIDTH: f32 = 214.0;
const CARD_HEIGHT: f32 = 148.0;
const INK: Color = Color::srgb(0.91, 0.93, 0.88);
const SOFT: Color = Color::srgb(0.70, 0.82, 0.80);

#[derive(Clone)]
struct Sighting {
    id: u32,
    kind: String,
    state: String,
    zone: Option<u32>,
    target: Option<u32>,
}

#[derive(Resource)]
struct CloseState {
    selected: Option<u32>,
    requested: Option<u32>,
    explicit: bool,
    dismissed_threat: Option<u32>,
    seat: bool,
}

#[derive(Resource, Clone)]
struct Portraits {
    /// The herd animal, and any species without a portrait of its own.
    herd: Handle<Image>,
    striking: Handle<Image>,
    mite: Handle<Image>,
    carrier: Handle<Image>,
    stalker: Handle<Image>,
    leviathan: Handle<Image>,
    font: Handle<Font>,
}

#[derive(Component)]
pub(crate) struct CloseCard;
#[derive(Component)]
pub(crate) struct CloseChip;
#[derive(Component)]
struct CloseButton;
#[derive(Component)]
struct ClosePortrait;
#[derive(Component)]
struct CloseName;
#[derive(Component)]
struct CloseDetail;
#[derive(Component)]
struct ChipCount;

/// The optional id is an explicit native capture selection. Normal play
/// starts closed; the player clicks the ephemeral wildlife chip or presses Y.
pub struct FaunaCloseViewPlugin {
    pub seat: bool,
    pub selected_id: Option<u32>,
}

impl Plugin for FaunaCloseViewPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(CloseState {
            selected: None,
            requested: self.selected_id,
            explicit: false,
            dismissed_threat: None,
            seat: self.seat,
        })
        .add_systems(Startup, spawn_close_view)
        .add_systems(
            PostUpdate,
            place_close_view.after(bevy::ui::UiSystems::Layout),
        )
        .add_systems(Update, update_close_view.run_if(in_state(ViewState::Ready)));
    }
}

/// On small seat windows the clock occupies the old fixed chip position.
/// Follow the scientist card's actual height, including wrapped location text.
#[allow(clippy::type_complexity)]
fn place_close_view(
    state: Res<CloseState>,
    window: Single<&Window, With<bevy::window::PrimaryWindow>>,
    scientist: Query<(&Node, &ComputedNode), With<crate::seat::hud::ScientistCard>>,
    mut panels: Query<
        &mut Node,
        (
            Or<(With<CloseChip>, With<CloseCard>)>,
            Without<crate::seat::hud::ScientistCard>,
        ),
    >,
) {
    if !state.seat || !crate::palette::art() {
        return;
    }
    let (left, top) = if window.width() < 1200.0 {
        let Some((node, computed)) = scientist.iter().next() else {
            return;
        };
        let (Val::Px(left), Val::Px(top)) = (node.left, node.top) else {
            return;
        };
        (
            left,
            top + computed.size().y * computed.inverse_scale_factor() + 8.0,
        )
    } else {
        // Under the guide line, which reaches this far left at 720p.
        (410.0, 96.0)
    };
    for mut node in &mut panels {
        node.left = Val::Px(left);
        node.top = Val::Px(top);
    }
}

fn typeface(font: &Handle<Font>, size: f32) -> TextFont {
    TextFont {
        font: bevy::text::FontSource::Handle(font.clone()),
        font_size: FontSize::Px(size),
        ..default()
    }
}

fn spawn_close_view(
    mut commands: Commands,
    assets: Res<AssetServer>,
    close_state: Res<CloseState>,
    fonts: Res<crate::ui::UiFonts>,
) {
    // Spectator research layers use the upper-left map strip. Leave that
    // instrumentation readable while keeping the seat portrait near the top.
    let top = if close_state.seat { 49.0 } else { 86.0 };
    // The art theme's HUD fills the upper left with its replay or scientist
    // panel; the chip and its card sit just right of it.
    let (left, top) = if crate::palette::art() {
        (if close_state.seat { 410.0 } else { 470.0 }, 40.0)
    } else {
        (16.0, top)
    };
    let portraits = Portraits {
        herd: assets.load("embedded://ui/fauna_grazer_close.png"),
        striking: assets.load("embedded://ui/fauna_grazer_striking_close.png"),
        mite: assets.load("embedded://ui/fauna_ore_mite_close.png"),
        carrier: assets.load("embedded://ui/fauna_seed_carrier_close.png"),
        stalker: assets.load("embedded://ui/fauna_stalker_close.png"),
        leviathan: assets.load("embedded://ui/fauna_leviathan_close.png"),
        font: assets.load("embedded://ui/fauna_close_font.ttf"),
    };
    let font = portraits.font.clone();
    commands.insert_resource(portraits);

    // The chip that opens the close view, in tracked condensed caps on
    // the plate the place names use. Pale text alone is lost on snow.
    commands
        .spawn((
            CloseChip,
            ControlButton,
            Visibility::Hidden,
            ZIndex(50),
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(left),
                top: Val::Px(top),
                height: Val::Px(24.0),
                align_items: AlignItems::Center,
                padding: UiRect::horizontal(Val::Px(8.0)),
                ..default()
            },
            BackgroundColor(Color::srgba(0.025, 0.085, 0.10, 0.8)),
        ))
        .with_children(|p| {
            p.spawn((
                ChipCount,
                Text::new("Y  WILDLIFE"),
                fonts.font(crate::ui::Face::Caption, 14.0),
                bevy::text::LetterSpacing::Rem(0.14),
                TextColor(crate::ui::tokens::color::ICE),
                TextShadow {
                    offset: Vec2::new(1.0, 1.0),
                    color: crate::ui::tokens::color::TEXT_SHADOW,
                },
            ));
        });

    commands
        .spawn((
            CloseCard,
            Visibility::Hidden,
            ZIndex(51),
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(left),
                top: Val::Px(top),
                width: Val::Px(CARD_WIDTH),
                height: Val::Px(CARD_HEIGHT),
                border: UiRect::all(Val::Px(1.0)),
                border_radius: BorderRadius::all(Val::Px(11.0)),
                overflow: Overflow::clip(),
                ..default()
            },
            BackgroundColor(Color::srgba(0.04, 0.12, 0.14, 0.94)),
            BorderColor::all(Color::srgba(0.70, 0.84, 0.79, 0.50)),
        ))
        .with_children(|p| {
            p.spawn((
                Text::new("WILDLIFE · CLOSE VIEW"),
                typeface(&font, 10.0),
                TextColor(SOFT),
                Node {
                    position_type: PositionType::Absolute,
                    left: Val::Px(11.0),
                    top: Val::Px(8.0),
                    ..default()
                },
            ));
            p.spawn((
                CloseButton,
                ControlButton,
                Text::new("×"),
                typeface(&font, 16.0),
                TextColor(SOFT),
                Node {
                    position_type: PositionType::Absolute,
                    right: Val::Px(9.0),
                    top: Val::Px(4.0),
                    ..default()
                },
            ));
            p.spawn((
                ClosePortrait,
                ImageNode::new(assets.load("embedded://ui/fauna_grazer_close.png")),
                Node {
                    position_type: PositionType::Absolute,
                    left: Val::Px(5.0),
                    top: Val::Px(15.0),
                    width: Val::Px(204.0),
                    height: Val::Px(112.0),
                    ..default()
                },
            ));
            p.spawn((
                Node {
                    position_type: PositionType::Absolute,
                    bottom: Val::Px(0.0),
                    width: Val::Percent(100.0),
                    height: Val::Px(31.0),
                    padding: UiRect::horizontal(Val::Px(10.0)),
                    align_items: AlignItems::Center,
                    justify_content: JustifyContent::SpaceBetween,
                    ..default()
                },
                BackgroundColor(Color::srgba(0.02, 0.08, 0.10, 0.88)),
            ))
            .with_children(|band| {
                band.spawn((
                    CloseName,
                    Text::new("GRAZER"),
                    typeface(&font, 12.0),
                    TextColor(INK),
                ));
                band.spawn((
                    CloseDetail,
                    Text::new(""),
                    typeface(&font, 10.0),
                    TextColor(SOFT),
                ));
            });
        });
}

fn sightings(
    seat: bool,
    replay: &ReplayRes,
    tick: f32,
    frames: Option<&SeatFrames>,
    focus: Option<usize>,
    explicit: bool,
) -> Vec<Sighting> {
    if seat {
        return frames
            .and_then(|f| f.at(tick))
            .map(|f| {
                f.visible_fauna
                    .iter()
                    .filter_map(|animal| {
                        Some(Sighting {
                            id: animal.fauna_id?,
                            kind: animal.fauna_type.as_ref()?.to_lowercase(),
                            state: animal
                                .behavior_state
                                .as_deref()
                                .unwrap_or("")
                                .to_lowercase(),
                            zone: animal.zone_id,
                            target: animal.apparent_target,
                        })
                    })
                    .collect()
            })
            .unwrap_or_default();
    }
    replay
        .try_frame(tick)
        .map(|f| {
            let followed = focus.and_then(|id| f.agents.get(id));
            if followed.is_none() && !explicit {
                return Vec::new();
            }
            f.fauna
                .iter()
                .filter(|animal| {
                    if explicit && followed.is_none() {
                        return true;
                    }
                    followed.is_some_and(|scientist| {
                        scientist
                            .x
                            .zip(scientist.y)
                            .is_some_and(|(x, y)| (animal.x - x).hypot(animal.y - y) <= 75.0)
                    })
                })
                .map(|animal| Sighting {
                    id: animal.id,
                    kind: animal.kind.clone(),
                    state: animal.state.clone(),
                    zone: animal.zone,
                    target: animal.target,
                })
                .collect()
        })
        .unwrap_or_default()
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_close_view(
    mut state: ResMut<CloseState>,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    frames: Option<Res<SeatFrames>>,
    seat: Option<Res<SeatRes>>,
    focus: Option<Res<Focus>>,
    keys: Res<ButtonInput<KeyCode>>,
    chip_click: Query<&UiInteraction, (Changed<UiInteraction>, With<CloseChip>)>,
    close_click: Query<&UiInteraction, (Changed<UiInteraction>, With<CloseButton>)>,
    mut cards: Query<&mut Visibility, (With<CloseCard>, Without<CloseChip>)>,
    mut chips: Query<&mut Visibility, (With<CloseChip>, Without<CloseCard>)>,
    mut image: Query<&mut ImageNode, With<ClosePortrait>>,
    mut name: Query<&mut Text, (With<CloseName>, Without<CloseDetail>)>,
    mut detail: Query<&mut Text, (With<CloseDetail>, Without<CloseName>, Without<ChipCount>)>,
    mut chip_count: Query<&mut Text, (With<ChipCount>, Without<CloseName>)>,
    portraits: Res<Portraits>,
) {
    let focus_id = focus.as_ref().and_then(|f| f.scientist());
    let animals = sightings(
        state.seat,
        &replay,
        playback.tick,
        frames.as_deref(),
        focus_id,
        state.requested.is_some() || state.explicit,
    );
    let current_ids: Vec<_> = animals.iter().map(|animal| animal.id).collect();
    if let Some(id) = state.selected
        && !current_ids.contains(&id)
    {
        state.selected = None;
        state.explicit = false;
    }
    if let Some(id) = state.dismissed_threat
        && !current_ids.contains(&id)
    {
        state.dismissed_threat = None;
    }
    if let Some(id) = state.requested
        && current_ids.contains(&id)
    {
        state.selected = Some(id);
        state.requested = None;
        state.explicit = true;
    }

    let clicked_chip = chip_click.iter().any(|i| *i == UiInteraction::Pressed);
    let clicked_close = close_click.iter().any(|i| *i == UiInteraction::Pressed);
    if clicked_close {
        state.dismissed_threat = state.selected;
        state.selected = None;
        state.explicit = false;
    } else if (keys.just_pressed(KeyCode::KeyY) || clicked_chip) && !current_ids.is_empty() {
        let previous = state.selected;
        state.selected = match state
            .selected
            .and_then(|id| current_ids.iter().position(|x| *x == id))
        {
            Some(index) if index + 1 < current_ids.len() => Some(current_ids[index + 1]),
            Some(_) => None,
            None => Some(current_ids[0]),
        };
        state.explicit = state.selected.is_some();
        if state.selected.is_none() {
            state.dismissed_threat = previous;
        }
    }

    // A close view can open itself only for an immediate threat to the
    // controlled scientist. The seat's own restricted list is the gate.
    if state.selected.is_none() {
        let watched = if state.seat {
            seat.as_ref().and_then(|s| s.seat())
        } else {
            focus
                .as_ref()
                .and_then(|f| f.scientist().map(|id| id as u32))
        };
        state.selected = animals
            .iter()
            .find(|a| {
                a.target == watched
                    && watched.is_some()
                    && a.state == "attacking"
                    && state.dismissed_threat != Some(a.id)
            })
            .map(|a| a.id);
    }
    let selected = animals.iter().find(|a| Some(a.id) == state.selected);
    for mut card in &mut cards {
        *card = if selected.is_some() {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
    }
    for mut chip in &mut chips {
        *chip = if selected.is_none() && !animals.is_empty() {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
    }
    if let Some(a) = selected {
        let portrait = match a.kind.as_str() {
            "stalker" => &portraits.stalker,
            "leviathan" => &portraits.leviathan,
            "grazer" => &portraits.striking,
            "ore_mite" => &portraits.mite,
            "seed_carrier" => &portraits.carrier,
            _ => &portraits.herd,
        };
        for mut node in &mut image {
            node.image = portrait.clone();
        }
        for mut value in &mut name {
            **value = a.kind.replace('_', " ").to_uppercase();
        }
        let zone = a
            .zone
            .and_then(|z| replay.map.zones.iter().find(|zone| zone.id == z))
            .map(|zone| zone.name.as_str())
            .unwrap_or("zone unknown");
        for mut value in &mut detail {
            **value = format!("{} · {}", a.state, zone);
        }
    }
    for mut value in &mut chip_count {
        **value = format!("Y  WILDLIFE {}", animals.len());
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{FaunaFrame, Frame, Replay};
    use crate::seat::model::SeatFrame;

    #[test]
    fn restricted_close_view_never_falls_back_to_spectator_fauna() {
        let replay = ReplayRes(Replay {
            frames: vec![Frame {
                tick: 5,
                fauna: vec![FaunaFrame {
                    id: 7,
                    kind: "stalker".into(),
                    ..default()
                }],
                ..default()
            }],
            ..default()
        });
        let restricted = SeatFrames(vec![SeatFrame {
            tick: 5,
            visible_fauna: Vec::new(),
            ..default()
        }]);
        assert_eq!(sightings(false, &replay, 5.0, None, None, true).len(), 1);
        assert!(sightings(true, &replay, 5.0, Some(&restricted), None, true).is_empty());
    }
}
