//! Optional public station facts from the current seat observation.
//!
//! Radio claims remain in the team channel. This drawer reads only public
//! deposits and confinement deadlines. It never classifies a scientist.
use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::prelude::*;
use bevy::ui::FocusPolicy;
use bevy::window::PrimaryWindow;

use super::SeatRes;
use super::controls::{ActionBar, Blocks, SeatDesk, UiProbe};
use super::desk::Mode;
use super::state::{SeatState, resource_words};
use crate::ui::screens::Screen;
use crate::ui::tokens::{color, space};
use crate::ui::{Face, UiKit};

pub struct SeatEvidencePlugin;

impl Plugin for SeatEvidencePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Drawer>()
            .add_systems(Startup, spawn)
            .add_systems(
                PreUpdate,
                (
                    // The pause menu clears every key it sees.
                    paused_gestures
                        .after(bevy::input::InputSystems)
                        .before(crate::ui::screens::screen_keys),
                    gestures.after(super::controls::read_keys),
                ),
            )
            .add_systems(Update, draw)
            .add_systems(
                PostUpdate,
                probe
                    .after(bevy::ui::UiSystems::PostLayout)
                    .after(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate),
            );
    }
}

#[derive(Resource, Default)]
pub(crate) struct Drawer {
    pub(crate) open: bool,
    // None follows the newest public receipt. Paging selects an older one.
    receipt: Option<usize>,
    confinement: bool,
    session: Option<String>,
}

#[derive(Component)]
struct EvidenceRoot;
#[derive(Component)]
struct EvidenceCard;
#[derive(Component)]
struct EvidenceBody;
#[derive(Component, Clone, Copy, PartialEq, Eq)]
enum EvidenceButton {
    Toggle,
    Previous,
    Next,
    Section,
}
#[derive(Component)]
struct EvidenceButtonText(EvidenceButton);

/// How far the desktop game's pause menu reaches from the left edge.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
const PAUSE_MENU: f32 = crate::expedition::MENU_WIDTH;
#[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
const PAUSE_MENU: f32 = 0.0;

/// Treatment is nothing to investigate: the gauges show who is in it.
pub(super) fn offered(seat: &SeatState) -> bool {
    seat.latest.as_ref().is_some_and(|v| {
        !super::treatment::treats(&v.obs)
            && (v.obs.station_log.is_some() || v.obs.quarantined_until.is_some())
    })
}

fn readable(seat: &SeatState, desk: &SeatDesk) -> bool {
    offered(seat) && seat.end.is_none() && desk.mode == Mode::Idle && !desk.log_open
}

fn playing(screen: Option<&Screen>) -> bool {
    screen.is_none_or(|s| *s == Screen::Play)
}

fn receipt_count(seat: &SeatState) -> usize {
    seat.latest.as_ref().map_or(0, |view| {
        view.obs
            .station_log
            .iter()
            .flatten()
            .filter(|r| r.tick <= view.obs.tick)
            .count()
    })
}

fn press(drawer: &mut Drawer, button: EvidenceButton, count: usize) {
    match button {
        EvidenceButton::Toggle => {
            drawer.open = !drawer.open;
        }
        EvidenceButton::Section => drawer.confinement = !drawer.confinement,
        EvidenceButton::Previous => {
            drawer.receipt = Some(
                drawer
                    .receipt
                    .unwrap_or(count.saturating_sub(1))
                    .saturating_sub(1),
            );
        }
        EvidenceButton::Next => {
            let next = drawer
                .receipt
                .unwrap_or(count.saturating_sub(1))
                .saturating_add(1);
            drawer.receipt = (next < count.saturating_sub(1)).then_some(next);
        }
    }
}

type Pressed<'w, 's> = Query<
    'w,
    's,
    (
        &'static EvidenceButton,
        &'static UiInteraction,
        &'static InheritedVisibility,
    ),
    Changed<UiInteraction>,
>;

/// The desktop game, where there is one.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
type Game<'w> = Option<Res<'w, crate::expedition::Expedition>>;
#[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
type Game<'w> = Option<Res<'w, NoGame>>;
#[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
#[derive(Resource)]
struct NoGame;

// This local input path has no SeatLink, command dispatch or mutable SeatRes.
fn gestures(
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    screen: Option<Res<Screen>>,
    keys: Res<ButtonInput<KeyCode>>,
    drawer: ResMut<Drawer>,
    buttons: Pressed,
) {
    if playing(screen.as_deref()) && readable(&seat, &desk) {
        turn_pages(&seat, &keys, drawer, &buttons);
    }
}

/// The desktop game stops while it is paused, so the drawer can still be read.
/// Like the rest of this file it reaches no command. Orders and isolation wait
/// for the shift to resume (`controls::read_keys`).
fn paused_gestures(
    game: Game,
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    screen: Option<Res<Screen>>,
    keys: Res<ButtonInput<KeyCode>>,
    drawer: ResMut<Drawer>,
    buttons: Pressed,
) {
    if game.is_some() && screen.is_some_and(|s| *s == Screen::Paused) && readable(&seat, &desk) {
        turn_pages(&seat, &keys, drawer, &buttons);
    }
}

fn turn_pages(
    seat: &SeatState,
    keys: &ButtonInput<KeyCode>,
    mut drawer: ResMut<Drawer>,
    buttons: &Pressed,
) {
    if keys.just_pressed(KeyCode::KeyJ) {
        press(&mut drawer, EvidenceButton::Toggle, receipt_count(seat));
    }
    for (button, interaction, visible) in buttons {
        if *interaction == UiInteraction::Pressed && visible.get() {
            press(&mut drawer, *button, receipt_count(seat));
        }
    }
}

fn spawn(mut commands: Commands, kit: UiKit) {
    commands
        .spawn((
            EvidenceRoot,
            GlobalZIndex(20),
            FocusPolicy::Pass,
            Visibility::Hidden,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Percent(50.0),
                top: Val::Px(124.0),
                width: Val::Px(440.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(6.0),
                ..default()
            },
            UiTransform::from_translation(Val2::new(Val::Percent(-50.0), Val::ZERO)),
        ))
        .with_children(|root| {
            let button = |parent: &mut ChildSpawnerCommands, kind: EvidenceButton, label: &str| {
                parent
                    .spawn((
                        ControlButton,
                        Blocks,
                        kind,
                        Node {
                            height: Val::Px(30.0),
                            padding: UiRect::horizontal(Val::Px(space::MD)),
                            align_items: AlignItems::Center,
                            justify_content: JustifyContent::Center,
                            flex_grow: 1.0,
                            flex_shrink: 0.0,
                            ..default()
                        },
                        BackgroundColor(crate::ui::tokens::glass::FILL),
                    ))
                    .with_child((
                        kit.text(label, Face::Strong, 14.0, color::INK),
                        EvidenceButtonText(kind),
                    ));
            };
            button(root, EvidenceButton::Toggle, "Station evidence  J");
            root.spawn((
                EvidenceCard,
                Blocks,
                UiInteraction::default(),
                kit.panel(Node {
                    display: Display::None,
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(6.0),
                    padding: UiRect::all(Val::Px(12.0)),
                    ..default()
                }),
            ))
            .with_children(|card| {
                card.spawn((EvidenceBody, kit.text("", Face::Body, 14.0, color::INK)));
                card.spawn(Node {
                    flex_direction: FlexDirection::Row,
                    column_gap: Val::Px(6.0),
                    ..default()
                })
                .with_children(|row| {
                    button(row, EvidenceButton::Previous, "Older");
                    button(row, EvidenceButton::Next, "Newer");
                    button(row, EvidenceButton::Section, "Confinement");
                });
            });
        });
}

fn body(seat: &SeatState, selected: Option<usize>, confinement: bool) -> String {
    let Some(view) = &seat.latest else {
        return String::new();
    };
    let obs = &view.obs;
    let mut lines = vec![format!("Observed through tick {}", obs.tick)];
    if confinement {
        if let Some(quarantines) = &obs.quarantined_until {
            for row in quarantines {
                let status = match row.until_tick {
                    Some(until) if until > obs.tick => format!("confined until tick {until}"),
                    _ => "not confined".into(),
                };
                lines.push(format!("{}: {status}", seat.name(row.agent_id)));
            }
        } else {
            lines.push("No public confinement facts provided".into());
        }
        return lines.join("\n");
    }
    let receipts: Vec<_> = obs
        .station_log
        .iter()
        .flatten()
        .filter(|r| r.tick <= obs.tick)
        .collect();
    if let Some(receipt) = selected
        .and_then(|i| receipts.get(i))
        .or_else(|| receipts.last())
    {
        lines.push(format!(
            "Receipt t{}: {} delivered {} {}",
            receipt.tick,
            seat.name(receipt.agent_id),
            receipt.quantity,
            resource_words(&receipt.item)
        ));
        match (
            receipt.buffer_before,
            receipt.buffer_after,
            receipt.buffer_max,
        ) {
            (Some(before), Some(after), Some(max))
                if [before, after, max].iter().all(|v| v.is_finite()) =>
            {
                lines.push(format!(
                    "{} buffer: {before:.1} to {after:.1} of {max:.1}",
                    resource_words(&receipt.subsystem)
                ));
            }
            _ => lines.push("Buffer change not provided".into()),
        }
    } else {
        lines.push("No public delivery receipt yet".into());
    }
    lines.join("\n")
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn draw(
    seat: Res<SeatRes>,
    game: Game,
    desk: Res<SeatDesk>,
    screen: Option<Res<Screen>>,
    mut drawer: ResMut<Drawer>,
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    mut roots: Query<(&mut Node, &mut Visibility, &mut GlobalZIndex), With<EvidenceRoot>>,
    mut cards: Query<&mut Node, (With<EvidenceCard>, Without<EvidenceRoot>)>,
    mut texts: Query<
        (&mut Text, Option<&EvidenceButtonText>),
        Or<(With<EvidenceBody>, With<EvidenceButtonText>)>,
    >,
    deck: Query<&ComputedNode, With<ActionBar>>,
    clock: Query<(&ComputedNode, &UiGlobalTransform), With<super::hud::TurnCapsule>>,
    mut buttons: Query<
        (&EvidenceButton, &mut Node),
        (Without<EvidenceRoot>, Without<EvidenceCard>),
    >,
) {
    let session = seat.hello.as_ref().map(|h| h.session_id.clone());
    if drawer.session != session {
        *drawer = Drawer {
            session,
            ..default()
        };
    }
    let width = window.width() / scale.0.max(0.1);
    let paused = game.is_some() && screen.as_deref() == Some(&Screen::Paused);
    // Beside the pause menu, over the dimmed map.
    let left = if paused { PAUSE_MENU } else { 0.0 };
    let show =
        readable(&seat, &desk) && (playing(screen.as_deref()) || paused && width - left >= 312.0);
    // The menus of the desktop game leave it as it was.
    if !show && (game.is_none() || !readable(&seat, &desk)) {
        drawer.open = false;
    }
    let height = window.height() / scale.0.max(0.1);
    let compact = super::hud::compact_for(Vec2::new(width, height));
    // Stay between the corner HUD panels. In a short pane this leaves the
    // bottom command deck untouched even with a wrapping scientist card.
    let card_width = if compact {
        (width - 2.0 * 294.0).clamp(280.0, 440.0)
    } else {
        440.0
    }
    .min(width - left - 2.0 * space::MD);
    let deck_height = deck
        .iter()
        .next()
        .map_or(96.0, |n| n.size().y * n.inverse_scale_factor());
    // The closed toggle always fits. A compact drawer starts below the clock,
    // with room for the receipt and four public crew deadlines above the deck.
    let top = clock
        .iter()
        .map(|(node, at)| {
            (at.translation.y + node.size().y / 2.0) * node.inverse_scale_factor() + space::SM
        })
        .next()
        .unwrap_or(170.0)
        .max(170.0);
    let room = height - deck_height - 2.0 * space::MD - top;
    for (mut node, mut visible, mut layer) in &mut roots {
        node.left = Val::Px((left + width) / 2.0);
        // The pause menu's own layer is 50.
        layer.set_if_neq(GlobalZIndex(if paused { 51 } else { 20 }));
        node.width = Val::Px(card_width);
        node.top = Val::Px(top);
        node.max_height = Val::Px(room.max(30.0));
        node.display = if show { Display::Flex } else { Display::None };
        *visible = if show {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
    for mut node in &mut cards {
        node.display = if drawer.open {
            Display::Flex
        } else {
            Display::None
        };
    }
    for (button, mut node) in &mut buttons {
        node.display = if drawer.confinement
            && matches!(button, EvidenceButton::Previous | EvidenceButton::Next)
        {
            Display::None
        } else {
            Display::Flex
        };
    }
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let local = game
        .as_deref()
        .and_then(|game| game.evidence(&seat, drawer.receipt, drawer.confinement));
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let words = local.unwrap_or_else(|| body(&seat, drawer.receipt, drawer.confinement));
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let words = body(&seat, drawer.receipt, drawer.confinement);
    for (mut text, label) in &mut texts {
        text.0 = match label.map(|l| l.0) {
            Some(EvidenceButton::Toggle) => if drawer.open {
                "Close evidence  J"
            } else {
                "Station evidence  J"
            }
            .into(),
            Some(EvidenceButton::Previous) => "Older".into(),
            Some(EvidenceButton::Next) => "Newer".into(),
            Some(EvidenceButton::Section) => if drawer.confinement {
                "Receipts"
            } else {
                "Confinement"
            }
            .into(),
            None => words.clone(),
        };
    }
}

#[allow(clippy::type_complexity)]
fn probe(
    enabled: Res<UiProbe>,
    window: Single<&Window, With<PrimaryWindow>>,
    nodes: Query<
        (
            &ComputedNode,
            &UiGlobalTransform,
            &InheritedVisibility,
            Option<&EvidenceButton>,
            Option<&EvidenceCard>,
            Option<&Children>,
        ),
        Or<(With<EvidenceButton>, With<EvidenceCard>)>,
    >,
    labels: Query<&Text, With<EvidenceButtonText>>,
    texts: Query<
        (
            &Text,
            &ComputedNode,
            &UiGlobalTransform,
            &InheritedVisibility,
        ),
        With<EvidenceBody>,
    >,
    mut previous: Local<String>,
) {
    if !enabled.0 {
        return;
    }
    let bounds = |node: &ComputedNode, at: &UiGlobalTransform| {
        let size = node.size() / window.scale_factor();
        let center = at.translation / window.scale_factor();
        [
            center.x - size.x / 2.0,
            center.y - size.y / 2.0,
            size.x,
            size.y,
        ]
    };
    let mut buttons = Vec::new();
    let mut card = None;
    for (node, at, visible, button, panel, children) in &nodes {
        if !visible.get() || node.size().min_element() <= 0.0 {
            continue;
        }
        if panel.is_some() {
            card = Some(bounds(node, at));
        }
        if button.is_some()
            && let Some(label) =
                children.and_then(|children| children.iter().find_map(|e| labels.get(e).ok()))
        {
            buttons.push(serde_json::json!({"label": label.0.replace("  J", ""), "bounds": bounds(node, at)}));
        }
    }
    let body = texts
        .iter()
        .find(|(_, n, _, v)| v.get() && n.size().min_element() > 0.0)
        .map(|(t, n, at, _)| serde_json::json!({"text": t.0, "bounds": bounds(n, at)}));
    let value = serde_json::json!({"bounds": card, "body": body, "buttons": buttons}).to_string();
    if *previous != value {
        info!("THAW_EVIDENCE {value}");
        *previous = value;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use thaw_protocol::seat::{SeatQuarantinedUntil, SeatServerMessage, SeatStationLogEntry};

    fn seat() -> SeatState {
        let mut seat = SeatState::new(false);
        for message in super::super::fixtures::capture() {
            seat.apply(message);
        }
        seat.end = None;
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.tick = 100;
        obs.station_log = Some(vec![SeatStationLogEntry {
            tick: 80,
            agent_id: 1,
            item: "FuelRod".into(),
            quantity: 3,
            subsystem: "Power".into(),
            buffer_before: Some(59.0),
            buffer_after: Some(62.0),
            buffer_max: Some(100.0),
        }]);
        obs.quarantined_until = Some(
            (0..4)
                .map(|agent_id| SeatQuarantinedUntil {
                    agent_id,
                    until_tick: (agent_id == 1).then_some(150),
                })
                .collect(),
        );
        seat
    }

    fn app(seat: SeatState) -> App {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(SeatRes(seat))
            .init_resource::<SeatDesk>()
            .init_resource::<ButtonInput<KeyCode>>()
            .init_resource::<UiScale>()
            .init_resource::<UiProbe>()
            .init_resource::<Assets<Font>>()
            .init_resource::<Assets<Image>>()
            .init_resource::<Assets<TextureAtlasLayout>>()
            .init_resource::<crate::ui::assets::UiFonts>()
            .init_resource::<crate::ui::assets::UiArt>()
            .add_plugins(SeatEvidencePlugin);
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        app
    }

    #[test]
    fn public_facts_use_named_crew_and_observed_receipt_ticks() {
        let mut seat = seat();
        let words = body(&seat, None, false);
        assert!(words.contains("Kepler delivered 3 fuel rod"), "{words}");
        assert!(words.contains("power buffer: 59.0 to 62.0 of 100.0"));
        assert!(body(&seat, None, true).contains("Kepler: confined until tick 150"));
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        let mut future = obs.station_log.as_ref().unwrap()[0].clone();
        future.tick = 101;
        future.quantity = 999;
        obs.station_log.as_mut().unwrap().push(future);
        assert_eq!(body(&seat, None, false), words);
        seat.latest.as_mut().unwrap().obs.tick = 150;
        assert!(body(&seat, None, true).contains("Kepler: not confined"));
    }

    #[test]
    fn equal_public_facts_have_equal_text_despite_hidden_phase() {
        let a = seat();
        let mut b = a.clone();
        b.latest.as_mut().unwrap().obs.agent.corruption_phase = Some("assimilated".into());
        b.latest.as_mut().unwrap().obs.agent.biosphere_exposure = 999.0;
        assert_eq!(body(&a, None, false), body(&b, None, false));
        assert_eq!(body(&a, None, true), body(&b, None, true));
    }

    #[test]
    fn omitted_buffers_and_absent_evidence_make_no_claim() {
        let mut seat = seat();
        let receipt = &mut seat
            .latest
            .as_mut()
            .unwrap()
            .obs
            .station_log
            .as_mut()
            .unwrap()[0];
        receipt.buffer_before = None;
        assert!(body(&seat, None, false).contains("Buffer change not provided"));
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.station_log = None;
        obs.quarantined_until = None;
        assert!(!offered(&seat));
    }

    #[test]
    fn drawer_gestures_are_local_and_reset_for_focus_and_new_session() {
        let mut app = app(seat());
        app.update();
        assert!(!app.world().resource::<Drawer>().open);
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyJ);
        app.update();
        assert!(app.world().resource::<Drawer>().open);
        let seat = app.world().resource::<SeatRes>();
        assert!(seat.pending.is_empty() && seat.outgoing.is_empty());
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .reset_all();
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Compose;
        app.update();
        assert!(!app.world().resource::<Drawer>().open);
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Idle;
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyJ);
        app.update();
        assert!(app.world().resource::<Drawer>().open);
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .reset_all();
        app.world_mut()
            .resource_mut::<SeatRes>()
            .hello
            .as_mut()
            .unwrap()
            .session_id = "fresh".into();
        app.update();
        assert!(!app.world().resource::<Drawer>().open);
        let end = super::super::fixtures::capture()
            .into_iter()
            .find_map(|m| match m {
                SeatServerMessage::End(end) => Some(end),
                _ => None,
            })
            .unwrap();
        app.world_mut().resource_mut::<SeatRes>().end = Some(end);
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyJ);
        app.update();
        assert!(!app.world().resource::<Drawer>().open);
    }

    #[test]
    fn actual_button_paging_changes_only_the_selected_public_receipt() {
        let mut state = seat();
        let rows = state
            .latest
            .as_mut()
            .unwrap()
            .obs
            .station_log
            .as_mut()
            .unwrap();
        let mut second = rows[0].clone();
        second.quantity = 4;
        second.tick = 90;
        rows.push(second);
        let mut app = app(state);
        app.update();
        let button = app
            .world_mut()
            .query::<(Entity, &EvidenceButton)>()
            .iter(app.world())
            .find(|(_, b)| **b == EvidenceButton::Previous)
            .unwrap()
            .0;
        app.world_mut()
            .entity_mut(button)
            .insert((UiInteraction::Pressed, InheritedVisibility::VISIBLE));
        app.update();
        assert_eq!(app.world().resource::<Drawer>().receipt, Some(0));
        let text = app
            .world_mut()
            .query_filtered::<&Text, With<EvidenceBody>>()
            .single(app.world())
            .unwrap();
        assert!(text.0.contains("delivered 3 fuel rod"));
        assert!(app.world().resource::<SeatRes>().outgoing.is_empty());
    }

    #[test]
    fn narrow_toggle_is_available_and_menu_focus_hides_the_drawer() {
        let mut app = app(seat());
        app.world_mut()
            .query::<&mut Window>()
            .single_mut(app.world_mut())
            .unwrap()
            .resolution
            .set(900.0, 507.0);
        app.update();
        assert_eq!(
            app.world_mut()
                .query_filtered::<&Node, With<EvidenceRoot>>()
                .single(app.world())
                .unwrap()
                .display,
            Display::Flex
        );
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyJ);
        app.update();
        assert!(app.world().resource::<Drawer>().open);
        app.insert_resource(crate::ui::screens::Screen::Paused);
        app.update();
        assert!(!app.world().resource::<Drawer>().open);
        assert_eq!(
            app.world_mut()
                .query_filtered::<&Node, With<EvidenceRoot>>()
                .single(app.world())
                .unwrap()
                .display,
            Display::None
        );
        assert!(app.world().resource::<SeatRes>().outgoing.is_empty());
    }

    /// Before the keyboard is read there is no key to see, and the pause menu
    /// then clears it: J did nothing in a paused game. Asking for that order
    /// has to be refused.
    #[test]
    fn a_paused_game_reads_the_keyboard_first() {
        use bevy::input::InputSystems;
        let mut app = app(seat());
        app.configure_sets(PreUpdate, InputSystems.after(paused_gestures));
        app.world_mut()
            .schedule_scope(PreUpdate, |world, schedule| {
                assert!(schedule.initialize(world).is_err());
            });
    }

    /// The desktop game stops while paused. The drawer stays open there, turns
    /// its pages and opens and closes, and no key files an isolation or gives
    /// any other order until the shift resumes.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    #[test]
    fn a_paused_game_can_be_read_and_takes_no_orders() {
        use super::super::SeatWorldRes;
        use super::super::controls::{SeatSpeed, read_keys};
        use crate::ui::screens::{ResumePlaying, screen_keys};
        use bevy::input::keyboard::{
            Key, KeyboardFocusLost, KeyboardInput, NativeKey, keyboard_input_system,
        };
        use bevy::input::{ButtonState, InputSystems};
        let mut state = seat();
        let log = state.latest.as_mut().unwrap().obs.station_log.as_mut();
        let log = log.unwrap();
        let mut second = log[0].clone();
        (second.tick, second.quantity) = (90, 4);
        log.push(second);
        let mut app = app(state);
        app.insert_resource(crate::expedition::Expedition::sample())
            .insert_resource(Screen::Play)
            .init_resource::<ResumePlaying>()
            .init_resource::<ButtonInput<MouseButton>>()
            .init_resource::<SeatWorldRes>()
            .init_resource::<SeatSpeed>()
            .insert_resource(super::super::SeatLink::new("Nansen", default()))
            .add_message::<KeyboardInput>()
            .add_systems(
                PreUpdate,
                (
                    keyboard_input_system.in_set(InputSystems),
                    (screen_keys, read_keys).chain().after(InputSystems),
                ),
            );
        app.add_message::<KeyboardFocusLost>()
            .init_resource::<ButtonInput<Key>>();
        app.update();
        // Through the keyboard, so the order of the frame's systems counts.
        let press = |app: &mut App, key_code: KeyCode| {
            for state in [ButtonState::Pressed, ButtonState::Released] {
                app.world_mut().write_message(KeyboardInput {
                    key_code,
                    logical_key: Key::Unidentified(NativeKey::Unidentified),
                    state,
                    text: None,
                    repeat: false,
                    window: Entity::PLACEHOLDER,
                });
                app.update();
            }
        };
        let shown = |app: &mut App| {
            let mut roots = app
                .world_mut()
                .query_filtered::<(&Node, &GlobalZIndex), With<EvidenceRoot>>();
            let (node, layer) = roots.single(app.world()).unwrap();
            (node.display == Display::Flex, layer.0)
        };
        let words = |app: &mut App| {
            let mut texts = app
                .world_mut()
                .query_filtered::<&Text, With<EvidenceBody>>();
            texts.single(app.world()).unwrap().0.clone()
        };
        press(&mut app, KeyCode::KeyJ);
        assert_eq!(shown(&mut app), (true, 20));
        press(&mut app, KeyCode::Escape);
        assert_eq!(*app.world().resource::<Screen>(), Screen::Paused);
        assert!(app.world().resource::<Drawer>().open);
        assert_eq!(shown(&mut app), (true, 51));
        assert!(words(&mut app).contains("Kepler delivered 4"));
        let older = app
            .world_mut()
            .query::<(Entity, &EvidenceButton)>()
            .iter(app.world())
            .find(|(_, b)| **b == EvidenceButton::Previous)
            .unwrap()
            .0;
        app.world_mut()
            .entity_mut(older)
            .insert((UiInteraction::Pressed, InheritedVisibility::VISIBLE));
        app.update();
        assert!(words(&mut app).contains("Kepler delivered 3"));
        // Every key but the one that resumes, among them the isolation menu's.
        for key in [
            KeyCode::KeyB,
            KeyCode::KeyO,
            KeyCode::KeyM,
            KeyCode::KeyG,
            KeyCode::KeyP,
            KeyCode::KeyD,
            KeyCode::KeyC,
            KeyCode::KeyI,
            KeyCode::Tab,
            KeyCode::Digit1,
            KeyCode::Enter,
        ] {
            press(&mut app, key);
            let world = app.world();
            assert_eq!(world.resource::<SeatDesk>().mode, Mode::Idle, "{key:?}");
            let seat = world.resource::<SeatRes>();
            assert!(seat.pending.is_empty() && seat.outgoing.is_empty());
            assert!(world.resource::<Drawer>().open, "{key:?}");
        }
        press(&mut app, KeyCode::KeyJ);
        assert!(!app.world().resource::<Drawer>().open);
        press(&mut app, KeyCode::KeyJ);
        assert!(app.world().resource::<Drawer>().open);
        // The menus behind the pause cover it, and closing them brings it back.
        app.insert_resource(Screen::Settings);
        app.update();
        assert!(!shown(&mut app).0);
        app.insert_resource(Screen::Paused);
        app.update();
        assert!(shown(&mut app).0);
        press(&mut app, KeyCode::Escape);
        assert_eq!(*app.world().resource::<Screen>(), Screen::Play);
        assert!(app.world().resource::<Drawer>().open);
        // The same key works once the shift runs again.
        press(&mut app, KeyCode::KeyB);
        assert_ne!(app.world().resource::<SeatDesk>().mode, Mode::Idle);
    }

    #[test]
    fn missions_without_public_evidence_offer_no_drawer_or_gesture() {
        let mut state = seat();
        let obs = &mut state.latest.as_mut().unwrap().obs;
        obs.station_log = None;
        obs.quarantined_until = None;
        let mut app = app(state);
        app.update();
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyJ);
        app.update();
        assert!(!app.world().resource::<Drawer>().open);
        assert_eq!(
            app.world_mut()
                .query_filtered::<&Node, With<EvidenceRoot>>()
                .single(app.world())
                .unwrap()
                .display,
            Display::None
        );
        assert!(app.world().resource::<SeatRes>().outgoing.is_empty());
    }

    #[test]
    fn world_only_frames_hide_the_drawer_root() {
        let mut app = app(seat());
        app.add_plugins(crate::devtools::WorldOnlyPlugin);
        app.update();
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyJ);
        app.update();
        let visibility = app
            .world_mut()
            .query_filtered::<&Visibility, With<EvidenceRoot>>()
            .single(app.world())
            .unwrap();
        assert_eq!(*visibility, Visibility::Hidden);
    }
}
