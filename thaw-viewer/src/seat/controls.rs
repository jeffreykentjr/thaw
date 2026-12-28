//! The seat's controls on screen (HS-4b, direct input from design section
//! 20): the action bar, the panel with the last call sent and the pick
//! list, the queue and its markers, the call log, the composer card, the
//! targeting marks on the map, and the keys and clicks that drive them.
//!
//! Everything a person does becomes an `Intent` for the desk (`desk.rs`),
//! and the desk's messages go out through `SeatLink::send`. A gesture sends
//! at once; nothing asks for confirmation. The bar is enabled from the open
//! turn's tools and the newest view's `available_actions`, never from the
//! view at the playhead. In the watching mode (`--watch`, `?watch=1`, and
//! every capture unless `--seat-play`) the controls are hidden and nothing
//! is sent.
//!
//! Mouse: a left or right click on a zone or a route moves there; a left
//! click on the seat's scientist (or the zone it stands in) lists the
//! actions there, a right click there gathers; a right click on a queued
//! command's marker or row cancels it. Keys: G gather, P process, D
//! deposit, R repel, W wait until done, E wait for a message (each sends at
//! once; 1 to 9 pick when there are several), M move mode (a click, or a
//! zone id and Enter), T wait ticks (digits and Enter), C message (Enter
//! sends, Esc closes); Shift with any command appends it to the queue, and
//! a plain command replaces it; X cancels the newest queued command and
//! Shift+X clears the queue; H opens the call log; A turns the automatic
//! wait on or off; I interrupts a wait where the arm allows it.
//!
//! The keys of the opt-in mechanics show only while the newest view offers
//! them (`ActionKind::OPT_IN`): S store raw cargo in the station's cache and
//! K take it out (each sends at once, 1 to 9 pick when there are several);
//! U give raw cargo to a teammate in reach, `/` claim and `\` release a
//! note on the team board, `;` share a route in view (each opens its
//! picker, so the target shows before anything is sent); N writes the
//! scientist's team note (Enter posts it, Esc closes). Every letter is
//! taken, so three of them sit on the punctuation keys by the right hand.

use crate::ui::interaction::{ControlButton, UiInteraction};
use std::collections::BTreeSet;

use bevy::ecs::system::SystemParam;
use bevy::input::ButtonState;
use bevy::input::keyboard::KeyboardInput;
use bevy::input::touch::Touches;
use bevy::prelude::*;
use bevy::sprite::Anchor;
use bevy::ui::FocusPolicy;
use bevy::window::PrimaryWindow;
use thaw_protocol::seat::{SeatEpisode, SeatQueuedCommand, SeatRoute};

use super::composer::{self, Field};
use super::desk::{Desk, Env, Intent, Mode, PICK_MAX};
use super::hud::SEAT_FOOTER_HEIGHT;
use super::input::{ActionKind, Gesture, Offer, all_tools, move_speed, turn_tools};
use super::link::SeatLink;
use super::{SeatRes, SeatWorldRes};
use crate::camera::{self, CameraRig, EdgeTarget};
use crate::live::ViewState;
use crate::map::{ZONE_RADIUS, label_font};
use crate::palette;
use crate::replay::ReplayRes;
use crate::ui::shapes::ShapeMaterial;
use crate::ui::tokens::tracking;
use crate::ui::tokens::{color, space};
use crate::ui::widgets::{self, KeyGlyph, Tooltip, UiButton};
use crate::ui::{Face, UiIcon, UiKit};
use crate::view::{PANEL_WIDTH, ScreenScaled, Segment};

/// The primary commands share the bottom HUD deck rather than covering the
/// playable route. Expanded utility commands may rise above it.
pub const BAR_BOTTOM: f32 = 11.0;
/// The widest the key bar's prompt row may run, about the keys' width.
const PROMPT_MAX: f32 = 700.0;
const BAR_HEIGHT: f32 = 54.0;
pub(super) const FIELD_BAR_WIDTH: f32 = 640.0;
const PREVIEW_BOTTOM: f32 = SEAT_FOOTER_HEIGHT + 8.0;
/// Queued commands the panel lists (the runner's queue holds up to three).
const QUEUE_ROWS: usize = 3;
/// Calls the open call log shows.
const LOG_ROWS: usize = 12;
/// The composer card: its bottom edge, its left edge and its size.
pub const COMPOSER_BOTTOM: f32 = PREVIEW_BOTTOM + 134.0;
pub const COMPOSER_LEFT: f32 = 16.0;
pub const COMPOSER_WIDTH: f32 = 540.0;
const COMPOSER_PAD: f32 = 12.0;
const COMPOSER_ROW: f32 = 24.0;
const COMPOSER_LINE: f32 = 20.0;
/// The call line holds two lines of text.
const COMPOSER_CALL: f32 = 22.0;
pub const COMPOSER_LABEL: f32 = 96.0;
/// Field rows in the card; the note is always the last.
pub const COMPOSER_ROWS: usize = 6;
/// The note row's value box in window pixels from the bottom left, as laid
/// out (the web's text field sits on it): left, bottom, width, height.
#[derive(Resource, Default, Clone, Copy, PartialEq, Debug)]
pub struct NoteBox(pub Option<(f32, f32, f32, f32)>);

/// Measure where the composer's note row landed, after `UiScale` and the
/// composer's placement.
fn measure_note_box(
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    slots: Query<(&ComposerSlot, &ComputedNode, &UiGlobalTransform)>,
    mut note: ResMut<NoteBox>,
) {
    let s = window.scale_factor().max(0.1);
    // The label column is in UI pixels; the box is in window pixels.
    let label = COMPOSER_LABEL * scale.0;
    let found = slots
        .iter()
        .find(|(slot, _, _)| slot.0 == COMPOSER_ROWS - 1)
        .filter(|(_, node, _)| node.size().x > 0.0)
        .map(|(_, node, at)| {
            let size = node.size() / s;
            let center = at.translation / s;
            (
                center.x - size.x / 2.0 + label,
                window.height() - (center.y + size.y / 2.0),
                (size.x - label).max(40.0),
                size.y,
            )
        });
    if note.0 != found {
        note.0 = found;
    }
}

/// Pixels within which a click lands on a zone, or on a route.
const ZONE_HIT_PX: f32 = 24.0;
const ROUTE_HIT_PX: f32 = 8.0;
/// Pixels a press may move and still be a click.
const CLICK_PX: f32 = 4.0;
/// A stationary finger selects; a moving finger pans the camera.
const TOUCH_TAP_PX: f32 = 12.0;
/// Browsers may send a compatibility mouse click after a touch tap.
const TOUCH_MOUSE_GUARD_S: f64 = 0.5;
/// Pixels within which a click lands on the seat's scientist, or on a
/// queued command's marker.
const SELF_HIT_PX: f32 = 18.0;
const MARK_HIT_PX: f32 = 12.0;
/// A queue marker's offset from its zone's edge, up and to the right, in
/// pixels, and the spacing of markers on one zone.
const MARK_OUT_PX: f32 = 10.0;
const MARK_STEP_PX: f32 = 34.0;
/// Path segments the preview can draw.
const PATH_SEGMENTS: usize = 12;
const TARGET_Z: f32 = 18.0;

/// The desk as a resource.
#[derive(Resource, Deref, DerefMut)]
pub struct SeatDesk(pub Desk);

impl Default for SeatDesk {
    fn default() -> Self {
        SeatDesk(Desk::new())
    }
}

/// The movement speed the seat's rules state, read once per hello.
#[derive(Resource, Default)]
pub struct SeatSpeed(pub Option<f64>, pub Option<String>);

/// Scripted steps for demos and screenshots (`--seat-keys`), one per
/// frame once the view is up.
#[derive(Resource, Default)]
pub struct SeatScript(pub std::collections::VecDeque<String>);

/// A command key a capture script holds in its hovered look
/// (`hoverkey=move`), since a capture has no real cursor.
#[derive(Resource, Default)]
pub struct HoverKey(pub Option<ActionKind>);

/// The command a `hoverkey=` step names: its label ("move", "gather") or
/// the label's first word ("wait" for the wait key).
fn kind_named(name: &str) -> Option<ActionKind> {
    let name = name.to_ascii_lowercase();
    let kinds = [
        ActionKind::Move,
        ActionKind::Gather,
        ActionKind::Process,
        ActionKind::Deposit,
        ActionKind::Repel,
        ActionKind::WaitDone,
        ActionKind::WaitMessage,
        ActionKind::WaitTicks,
        ActionKind::Message,
        ActionKind::Store,
        ActionKind::Take,
        ActionKind::Give,
        ActionKind::Note,
        ActionKind::Claim,
        ActionKind::Release,
        ActionKind::ShareRoute,
    ];
    kinds
        .iter()
        .find(|k| k.label() == name)
        .or_else(|| {
            kinds
                .iter()
                .find(|k| k.label().split(' ').next() == Some(name.as_str()))
        })
        .copied()
}

/// Hold the scripted key hovered (and every other command key not), after
/// the pointer's own pass and before the keys draw.
fn force_hover_key(hover: Res<HoverKey>, mut chips: Query<(&Chip, &mut UiInteraction)>) {
    let Some(kind) = hover.0 else {
        return;
    };
    for (chip, mut interaction) in &mut chips {
        let want = if *chip == Chip::Kind(kind) {
            UiInteraction::Hovered
        } else {
            UiInteraction::None
        };
        interaction.set_if_neq(want);
    }
}

/// An entry on the action bar.
#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
pub enum Chip {
    Start,
    Here,
    Orders,
    Kind(ActionKind),
    Cancel,
    AutoWait,
    Log,
    Ping,
}

impl Chip {
    fn key(self) -> &'static str {
        match self {
            Chip::Start => "Enter",
            Chip::Here => "B",
            Chip::Orders => "O",
            Chip::Kind(k) => match k {
                ActionKind::Move => "M",
                ActionKind::Gather => "G",
                ActionKind::Process => "P",
                ActionKind::Deposit => "D",
                ActionKind::Repel => "R",
                ActionKind::WaitDone => "W",
                ActionKind::WaitMessage => "E",
                ActionKind::WaitTicks => "T",
                ActionKind::Message => "C",
                ActionKind::Store => "S",
                ActionKind::Take => "K",
                ActionKind::Give => "U",
                ActionKind::Note => "N",
                ActionKind::Claim => "/",
                ActionKind::Release => "\\",
                ActionKind::ShareRoute => ";",
            },
            Chip::Cancel => "X",
            Chip::AutoWait => "A",
            Chip::Log => "H",
            Chip::Ping => "Q",
        }
    }

    fn intent(self) -> Intent {
        match self {
            Chip::Start => Intent::StartMission,
            Chip::Here => Intent::Here,
            Chip::Orders => Intent::Orders,
            Chip::Kind(k) => Intent::Open(k),
            Chip::Cancel => Intent::CancelQueued(None),
            Chip::AutoWait => Intent::AutoWait,
            Chip::Log => Intent::ToggleLog,
            Chip::Ping => Intent::QuickPing,
        }
    }
}

#[derive(Component, Clone, Copy)]
struct ChipLabel(Chip);

#[derive(Component, Clone, Copy)]
struct ChipKey(Chip);

#[derive(Component, Clone, Copy)]
struct ChipIcon(Chip);

#[derive(Component)]
pub(crate) struct ControlsRoot;

#[derive(Component)]
pub(crate) struct ActionBar;

#[derive(Component)]
struct PrimaryChip;

#[derive(Component)]
struct ExtraActions;

#[derive(Component)]
struct MoreActions;

#[derive(Component)]
struct MoreActionsLabel;

#[derive(Resource, Default)]
struct ExtraActionsOpen(bool);

#[derive(Component)]
pub(super) struct PreviewCard;

/// A seat-only action target for the controlled scientist when the station
/// roof hides the ground-level rig. Its position comes from this seat's view.
#[derive(Component)]
struct SelfMarker;

/// A UI box that keeps clicks off the map.
#[derive(Component)]
pub(crate) struct Blocks;

type UiBlockers = Or<(With<Blocks>, With<ControlButton>)>;

#[derive(Component, Clone, Copy, PartialEq, Eq)]
enum ControlText {
    Head,
    Detail,
    Queue(usize),
    LogHead,
    Log(usize),
    Pick(usize),
    CardTitle,
    Label(usize),
    Value(usize),
    Cost,
    CostChip,
    Call,
    Problems,
}

#[derive(Component, Clone, Copy)]
struct PickRow(usize);

/// A queued command's row in the panel: a right click cancels it.
#[derive(Component, Clone, Copy)]
struct QueueRow(usize);

#[derive(Component)]
pub(crate) struct LogBox;

/// A queued move's numbered marker beside its target zone.
#[derive(Component, Clone, Copy)]
struct QueueMark(usize);

#[derive(Component, Clone, Copy)]
struct QueueMarkLabel(usize);

#[derive(Component)]
pub(super) struct ComposerCard;

#[derive(Component, Clone, Copy)]
struct ComposerSlot(usize);

#[derive(Component, Clone, Copy)]
struct TargetRing(u32);

#[derive(Component)]
struct HoverRing;

#[derive(Component)]
struct HoverLabel;

#[derive(Component, Clone, Copy)]
struct PathSeg(usize);

#[derive(SystemParam)]
struct TapInput<'w, 's> {
    touches: Res<'w, Touches>,
    blocked: Local<'s, BTreeSet<u64>>,
    last_touch: Local<'s, Option<f64>>,
}

#[derive(SystemParam)]
struct MapWindow<'w, 's> {
    window: Single<'w, 's, &'static Window, With<PrimaryWindow>>,
    sidebar:
        Query<'w, 's, (&'static ComputedNode, &'static Visibility), With<super::hud::SeatSidebar>>,
    cameras: Query<'w, 's, (&'static Camera, &'static GlobalTransform), With<Camera2d>>,
    names: Query<
        'w,
        's,
        (
            &'static crate::map::ZoneMark,
            &'static GlobalTransform,
            &'static bevy::text::TextLayoutInfo,
            &'static bevy::sprite::Anchor,
            &'static InheritedVisibility,
        ),
        With<Text2d>,
    >,
}

impl MapWindow<'_, '_> {
    /// The zone whose name is written under a window pixel.
    fn named(&self, p: Vec2) -> Option<u32> {
        let (camera, eye) = self.cameras.iter().find(|(c, _)| c.is_active)?;
        let scale = self.window.scale_factor().max(0.1);
        self.names
            .iter()
            .filter(|(.., seen)| seen.get())
            .find(|(_, at, text, anchor, _)| {
                let Ok(pin) = camera.world_to_viewport(eye, at.translation()) else {
                    return false;
                };
                let size = text.size / scale;
                let center = pin - Vec2::new(anchor.0.x, -anchor.0.y) * size;
                Rect::from_center_size(center, size + NAME_PAD).contains(p)
            })
            .map(|(mark, ..)| mark.zone)
    }
}

/// Room around a zone's name that still counts as the name.
const NAME_PAD: Vec2 = Vec2::new(12., 10.);

pub struct SeatControlsPlugin;

impl Plugin for SeatControlsPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<SeatDesk>()
            .init_resource::<NoteBox>()
            .init_resource::<SeatSpeed>()
            .init_resource::<SeatScript>()
            .init_resource::<HoverKey>()
            .init_resource::<ExtraActionsOpen>()
            .init_resource::<UiProbe>()
            .init_resource::<crate::art::player_readiness::PlayerReadiness>()
            .add_systems(Startup, spawn_controls)
            .add_systems(
                PostUpdate,
                (field_feedback, field_hover)
                    .before(bevy::ui::UiSystems::Layout)
                    .run_if(resource_exists::<super::hud::LocalPanels>),
            )
            .add_systems(OnEnter(ViewState::Ready), spawn_targets)
            .add_systems(
                PreUpdate,
                (
                    read_keys,
                    toggle_view,
                    track_speed,
                    run_script.run_if(in_state(ViewState::Ready)),
                    force_hover_key
                        .after(run_script)
                        .before(crate::ui::UiMotion),
                    chip_clicks,
                    toggle_extra_actions,
                    queue_row_clicks,
                    map_pointer.run_if(in_state(ViewState::Ready)),
                )
                    .chain()
                    .in_set(crate::playback::StateWrite::Seat),
            )
            .add_systems(
                Update,
                (
                    place_self_marker,
                    draw_controls,
                    update_action_menu,
                    update_more_button,
                    layout_controls,
                    measure_note_box,
                    compact_keys,
                    draw_targets.run_if(in_state(ViewState::Ready)),
                )
                    .chain()
                    .before(super::flush_outbox),
            );
        app.add_systems(
            PostUpdate,
            (log_visible_controls, place_browser_sound)
                .after(crate::art::geometry::GeometryReadinessUpdate)
                .in_set(PlayerProbe)
                .after(bevy::ui::UiSystems::PostLayout)
                .after(TransformSystems::Propagate),
        );
        #[cfg(target_arch = "wasm32")]
        app.add_systems(
            PreUpdate,
            super::dom::note_field
                .in_set(crate::playback::StateWrite::Seat)
                .before(chip_clicks),
        );
    }
}

/// The key that switches between first person and the isometric seat
/// camera. It is a camera key, not a command: it works while watching too,
/// and never in the composer.
pub const VIEW_KEY: KeyCode = KeyCode::KeyV;

/// Whether the map takes clicks and taps with this camera. First person
/// does not: the hit test reads the isometric ground plane, which an eye
/// level perspective does not show. Commands come from the keys and the
/// command bar instead.
pub fn map_clicks(mode: camera::CameraMode) -> bool {
    !mode.is_ego()
}

/// The view key: first person and back (`CameraRig::toggle_ego`).
fn toggle_view(
    keys: Res<ButtonInput<KeyCode>>,
    mut typed: MessageReader<KeyboardInput>,
    mut desk: ResMut<SeatDesk>,
    mut rig: ResMut<CameraRig>,
) {
    let events: Vec<_> = typed.read().collect();
    let presses = if events.is_empty() {
        usize::from(keys.just_pressed(VIEW_KEY))
    } else {
        events
            .iter()
            .filter(|e| e.key_code == VIEW_KEY && e.state == ButtonState::Pressed && !e.repeat)
            .count()
    };
    if desk.mode != Mode::Compose {
        for _ in 0..presses {
            rig.toggle_ego();
        }
    }
    let off = !map_clicks(rig.mode);
    if desk.map_off != off {
        desk.map_off = off;
    }
}

/// The key for each intent the keyboard gives outside the composer.
pub fn key_intent(code: KeyCode) -> Option<Intent> {
    Some(match code {
        KeyCode::KeyB => Intent::Here,
        KeyCode::KeyO => Intent::Orders,
        KeyCode::Tab => Intent::NextScientist,
        KeyCode::KeyM => Intent::Open(ActionKind::Move),
        KeyCode::KeyG => Intent::Open(ActionKind::Gather),
        KeyCode::KeyP => Intent::Open(ActionKind::Process),
        KeyCode::KeyD => Intent::Open(ActionKind::Deposit),
        KeyCode::KeyR => Intent::Open(ActionKind::Repel),
        KeyCode::KeyW => Intent::Open(ActionKind::WaitDone),
        KeyCode::KeyE => Intent::Open(ActionKind::WaitMessage),
        KeyCode::KeyT => Intent::Open(ActionKind::WaitTicks),
        KeyCode::KeyC => Intent::Open(ActionKind::Message),
        KeyCode::KeyS => Intent::Open(ActionKind::Store),
        KeyCode::KeyK => Intent::Open(ActionKind::Take),
        KeyCode::KeyU => Intent::Open(ActionKind::Give),
        KeyCode::KeyN => Intent::Open(ActionKind::Note),
        KeyCode::Slash => Intent::Open(ActionKind::Claim),
        KeyCode::Backslash => Intent::Open(ActionKind::Release),
        KeyCode::Semicolon => Intent::Open(ActionKind::ShareRoute),
        KeyCode::KeyQ => Intent::QuickPing,
        KeyCode::KeyX => Intent::CancelQueued(None),
        KeyCode::KeyH => Intent::ToggleLog,
        KeyCode::KeyA => Intent::AutoWait,
        KeyCode::KeyI => Intent::Interrupt,
        KeyCode::Enter | KeyCode::NumpadEnter => Intent::Confirm,
        KeyCode::Escape => Intent::Cancel,
        KeyCode::Backspace => Intent::Backspace,
        KeyCode::Digit0 | KeyCode::Numpad0 => Intent::Digit('0'),
        KeyCode::Digit1 | KeyCode::Numpad1 => Intent::Digit('1'),
        KeyCode::Digit2 | KeyCode::Numpad2 => Intent::Digit('2'),
        KeyCode::Digit3 | KeyCode::Numpad3 => Intent::Digit('3'),
        KeyCode::Digit4 | KeyCode::Numpad4 => Intent::Digit('4'),
        KeyCode::Digit5 | KeyCode::Numpad5 => Intent::Digit('5'),
        KeyCode::Digit6 | KeyCode::Numpad6 => Intent::Digit('6'),
        KeyCode::Digit7 | KeyCode::Numpad7 => Intent::Digit('7'),
        KeyCode::Digit8 | KeyCode::Numpad8 => Intent::Digit('8'),
        KeyCode::Digit9 | KeyCode::Numpad9 => Intent::Digit('9'),
        _ => return None,
    })
}

/// A key in the composer: navigation and editing, else text.
pub fn composer_intent(code: KeyCode, shift: bool, text: Option<&str>) -> Vec<Intent> {
    use composer::Key;
    let one = |k| vec![Intent::Composer(k)];
    match code {
        KeyCode::Tab if shift => one(Key::Prev),
        KeyCode::Tab | KeyCode::ArrowDown => one(Key::Next),
        KeyCode::ArrowUp => one(Key::Prev),
        KeyCode::ArrowLeft => one(Key::Left),
        KeyCode::ArrowRight => one(Key::Right),
        KeyCode::Backspace => one(Key::Backspace),
        KeyCode::Enter | KeyCode::NumpadEnter => vec![Intent::Confirm],
        KeyCode::Escape => vec![Intent::Cancel],
        _ => text
            .into_iter()
            .flat_map(str::chars)
            .filter(|c| !c.is_control())
            .map(|c| Intent::Composer(Key::Char(c)))
            .collect(),
    }
}

/// A script step as intents: a key name ("M", "enter", "esc", "tab",
/// "left", "right", "bksp", "shift+M"), "zone=N" and "route=N" (a click),
/// "rclick=N" (a right click on zone N), "here" (a click on the seat's
/// scientist), "hover=N" (a zone under the cursor), or "text=WORDS"
/// (underscores for spaces). `run_script` also takes "more" (the extra
/// actions), "hoverkey=NAME" (a command key held hovered, such as
/// "hoverkey=move"), "view" (the view key: first person and back) and
/// "tick=N" (hold the steps after it until the seat reaches tick N) and
/// "calls=N" (list the calls to zone N on the message key, as the game does
/// on a mission that has them; a recording does not say so).
pub fn script_step(step: &str) -> (Vec<Intent>, bool, Option<u32>) {
    use composer::Key;
    let (shift, step) = match step.strip_prefix("shift+") {
        Some(rest) => (true, rest),
        None => (false, step),
    };
    if let Some(z) = step.strip_prefix("zone=").and_then(|z| z.parse().ok()) {
        return (vec![Intent::Zone(z)], shift, None);
    }
    if let Some(r) = step.strip_prefix("route=").and_then(|r| r.parse().ok()) {
        return (vec![Intent::Route(r)], shift, None);
    }
    if let Some(z) = step.strip_prefix("rclick=").and_then(|z| z.parse().ok()) {
        return (vec![Intent::RightZone(z)], shift, None);
    }
    if let Some(z) = step.strip_prefix("hover=").and_then(|z| z.parse().ok()) {
        return (Vec::new(), shift, Some(z));
    }
    if let Some(t) = step.strip_prefix("text=") {
        let t = t.replace('_', " ");
        return (
            t.chars().map(|c| Intent::Composer(Key::Char(c))).collect(),
            shift,
            None,
        );
    }
    let intents = match step.to_ascii_lowercase().as_str() {
        "enter" => vec![Intent::Confirm],
        "esc" => vec![Intent::Cancel],
        "tab" | "down" => vec![Intent::Composer(Key::Next)],
        "up" => vec![Intent::Composer(Key::Prev)],
        "left" => vec![Intent::Composer(Key::Left)],
        "right" => vec![Intent::Composer(Key::Right)],
        "bksp" => vec![Intent::Backspace],
        "here" => vec![Intent::Here],
        s if s.len() == 1 => {
            let c = s.chars().next().unwrap_or(' ');
            let code = match c {
                'm' => KeyCode::KeyM,
                'g' => KeyCode::KeyG,
                'p' => KeyCode::KeyP,
                'd' => KeyCode::KeyD,
                'r' => KeyCode::KeyR,
                'w' => KeyCode::KeyW,
                'e' => KeyCode::KeyE,
                't' => KeyCode::KeyT,
                'c' => KeyCode::KeyC,
                's' => KeyCode::KeyS,
                'k' => KeyCode::KeyK,
                'u' => KeyCode::KeyU,
                'n' => KeyCode::KeyN,
                '/' => KeyCode::Slash,
                '\\' => KeyCode::Backslash,
                ';' => KeyCode::Semicolon,
                'q' => KeyCode::KeyQ,
                'x' => KeyCode::KeyX,
                'h' => KeyCode::KeyH,
                'a' => KeyCode::KeyA,
                'b' => KeyCode::KeyB,
                'o' => KeyCode::KeyO,
                'i' => KeyCode::KeyI,
                d if d.is_ascii_digit() => return (vec![Intent::Digit(d)], shift, None),
                _ => return (Vec::new(), shift, None),
            };
            key_intent(code).into_iter().collect()
        }
        _ => Vec::new(),
    };
    (intents, shift, None)
}

/// Send what one intent produces.
#[allow(clippy::too_many_arguments)]
pub fn dispatch(
    intent: Intent,
    shift: bool,
    key: bool,
    seat: &mut SeatRes,
    desk: &mut SeatDesk,
    world: &SeatWorldRes,
    speed: Option<f64>,
    link: &SeatLink,
    now: f64,
) {
    let open = |r: u32| world.0.route_ok(r);
    let env = Env {
        speed,
        route_open: &open,
        shift,
        key,
        now,
    };
    for msg in desk.0.handle(intent, &mut seat.0, &env) {
        link.send(&msg);
    }
}

pub(crate) fn controls_live(seat: &SeatRes) -> bool {
    !seat.read_only && seat.hello.is_some() && seat.latest.is_some() && seat.end.is_none()
}

fn track_speed(seat: Res<SeatRes>, mut speed: ResMut<SeatSpeed>) {
    let id = seat.hello.as_ref().map(|h| h.session_id.clone());
    if speed.1 != id {
        speed.0 = seat
            .hello
            .as_ref()
            .and_then(|h| move_speed(&h.system_prompt));
        speed.1 = id;
    }
}

/// The keyboard. In the composer every key goes to the composer and no
/// other system sees it (the camera's Z, the playback keys); elsewhere the
/// action keys map to intents.
#[allow(clippy::too_many_arguments)]
pub(crate) fn read_keys(
    mut keys: ResMut<ButtonInput<KeyCode>>,
    mut typed: MessageReader<KeyboardInput>,
    screen: Option<Res<crate::ui::screens::Screen>>,
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    link: Res<SeatLink>,
    time: Res<Time>,
    consumed: Option<Res<crate::ui::interaction::ConsumedControlKeys>>,
) {
    let now = time.elapsed_secs_f64();
    let events: Vec<KeyboardInput> = typed.read().cloned().collect();
    if !controls_live(&seat)
        || screen.is_some_and(|screen| *screen != crate::ui::screens::Screen::Play)
    {
        return;
    }
    let shift = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
    if desk.mode == Mode::Compose {
        // On the web the composer's keys come from its text field.
        if cfg!(not(target_arch = "wasm32")) {
            for ev in events.iter().filter(|e| e.state == ButtonState::Pressed) {
                if ev.repeat
                    && matches!(
                        ev.key_code,
                        KeyCode::Enter | KeyCode::NumpadEnter | KeyCode::Escape
                    )
                {
                    continue;
                }
                for intent in composer_intent(ev.key_code, shift, ev.text.as_deref()) {
                    dispatch(
                        intent, shift, true, &mut seat, &mut desk, &world, speed.0, &link, now,
                    );
                }
                if desk.mode != Mode::Compose {
                    break;
                }
            }
        }
        keys.reset_all();
        return;
    }
    // Preserve event order and repeated digits even when several keystrokes
    // arrive during one slow rendering frame. ButtonInput is a set, so it
    // cannot represent typing a destination such as 114 in that frame.
    let pressed: Vec<KeyCode> = if events.is_empty() {
        keys.get_just_pressed().copied().collect()
    } else {
        events
            .iter()
            .filter(|event| event.state == ButtonState::Pressed && !event.repeat)
            .map(|event| event.key_code)
            .collect()
    };
    for code in pressed
        .into_iter()
        .filter(|code| !consumed.as_ref().is_some_and(|keys| keys.contains(*code)))
    {
        if let Some(intent) = key_intent(code) {
            dispatch(
                intent, shift, true, &mut seat, &mut desk, &world, speed.0, &link, now,
            );
        }
        if desk.mode == Mode::Compose {
            // The key that opened the composer is not text.
            keys.reset_all();
            break;
        }
    }
}

/// The tick a "tick=N" step waits for.
fn held_until(step: &str) -> Option<u64> {
    step.strip_prefix("tick=").and_then(|t| t.parse().ok())
}

#[allow(clippy::too_many_arguments)]
fn run_script(
    mut script: ResMut<SeatScript>,
    mut extra: ResMut<ExtraActionsOpen>,
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    link: Res<SeatLink>,
    time: Res<Time>,
    mut hover_key: ResMut<HoverKey>,
    mut rig: ResMut<CameraRig>,
) {
    let Some(latest) = seat.latest.as_ref() else {
        return;
    };
    if let Some(due) = script.0.front().and_then(|s| held_until(s))
        && latest.obs.tick < due
    {
        return;
    }
    let Some(step) = script.0.pop_front() else {
        return;
    };
    if step.eq_ignore_ascii_case("more") {
        extra.0 = !extra.0;
        return;
    }
    if step.eq_ignore_ascii_case("view") {
        rig.toggle_ego();
        return;
    }
    if let Some(zone) = step.strip_prefix("calls=") {
        seat.calls = zone.parse().ok();
        return;
    }
    if let Some(name) = step.strip_prefix("hoverkey=") {
        hover_key.0 = kind_named(name);
        return;
    }
    let (intents, shift, hover) = script_step(&step);
    if let Some(z) = hover {
        desk.hover = Some(Gesture::MoveZone(z));
    }
    for intent in intents {
        let key = !matches!(
            intent,
            Intent::Zone(_) | Intent::Route(_) | Intent::RightZone(_) | Intent::Here
        );
        dispatch(
            intent,
            shift,
            key,
            &mut seat,
            &mut desk,
            &world,
            speed.0,
            &link,
            time.elapsed_secs_f64(),
        );
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn chip_clicks(
    chips: Query<(&UiInteraction, &Chip), Changed<UiInteraction>>,
    picks: Query<(&UiInteraction, &PickRow), Changed<UiInteraction>>,
    crew: Query<(&UiInteraction, &super::hud::TeamCard), Changed<UiInteraction>>,
    self_marker: Query<&UiInteraction, (Changed<UiInteraction>, With<SelfMarker>)>,
    keys: Res<ButtonInput<KeyCode>>,
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    link: Res<SeatLink>,
    time: Res<Time>,
) {
    if !controls_live(&seat) {
        return;
    }
    let now = time.elapsed_secs_f64();
    let shift = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
    for (interaction, card) in &crew {
        if *interaction == UiInteraction::Pressed
            && let Some(scientist) = seat
                .hello
                .as_ref()
                .and_then(|h| super::hud::teammate(h, card.0))
                .map(|m| m.agent_id)
        {
            dispatch(
                Intent::SelectScientist(scientist),
                false,
                false,
                &mut seat,
                &mut desk,
                &world,
                speed.0,
                &link,
                now,
            );
        }
    }
    for (i, chip) in &chips {
        if *i == UiInteraction::Pressed {
            dispatch(
                chip.intent(),
                shift,
                false,
                &mut seat,
                &mut desk,
                &world,
                speed.0,
                &link,
                now,
            );
        }
    }
    for (i, row) in &picks {
        if *i == UiInteraction::Pressed {
            dispatch(
                Intent::Pick(row.0 + 1),
                shift,
                false,
                &mut seat,
                &mut desk,
                &world,
                speed.0,
                &link,
                now,
            );
        }
    }
    for i in &self_marker {
        if *i == UiInteraction::Pressed {
            dispatch(
                Intent::Here,
                shift,
                false,
                &mut seat,
                &mut desk,
                &world,
                speed.0,
                &link,
                now,
            );
        }
    }
}

fn toggle_extra_actions(
    buttons: Query<&UiInteraction, (Changed<UiInteraction>, With<MoreActions>)>,
    desk: Res<SeatDesk>,
    mut open: ResMut<ExtraActionsOpen>,
) {
    if desk.mode == Mode::Compose {
        open.0 = false;
    } else if buttons
        .iter()
        .any(|interaction| *interaction == UiInteraction::Pressed)
    {
        open.0 = !open.0;
    }
}

/// Window pixels (y down) of a world point.
fn to_screen(window: &Window, rig: &CameraRig, world: Vec2) -> Vec2 {
    let rel = rig.project_delta(world - rig.center) / rig.scale.max(1e-6);
    Vec2::new(window.width() / 2.0 + rel.x, window.height() / 2.0 - rel.y)
}

fn ping_point_intent(window: &Window, rig: &CameraRig, pixel: Vec2) -> Intent {
    let rel = pixel - Vec2::new(window.width(), window.height()) / 2.0;
    let point = rig.center + rig.unproject_delta(Vec2::new(rel.x, -rel.y) * rig.scale);
    Intent::PingPoint {
        x: f64::from(point.x),
        y: f64::from(point.y),
    }
}

fn dist_to_segment(p: Vec2, a: Vec2, b: Vec2) -> f32 {
    let ab = b - a;
    let t = ((p - a).dot(ab) / ab.length_squared().max(1e-6)).clamp(0.0, 1.0);
    p.distance(a + ab * t)
}

/// What is under a window point: a zone (its disc or its edge marker),
/// else a route.
pub fn hit(
    zones: &[(u32, Vec2)],
    routes: &[(u32, Vec2, Vec2)],
    markers: &[(u32, Vec2)],
    px: Vec2,
    grow: f32,
) -> Option<Gesture> {
    let near = |list: &[(u32, Vec2)], r: f32| {
        list.iter()
            .map(|(id, at)| (*id, at.distance(px)))
            .filter(|(_, d)| *d <= r)
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(id, _)| id)
    };
    if let Some(z) = near(markers, 14.0).or_else(|| near(zones, ZONE_HIT_PX * grow)) {
        return Some(Gesture::MoveZone(z));
    }
    routes
        .iter()
        .map(|(id, a, b)| (*id, dist_to_segment(px, *a, *b)))
        .filter(|(_, d)| *d <= ROUTE_HIT_PX)
        .min_by(|a, b| a.1.total_cmp(&b.1))
        .map(|(id, _)| Gesture::MoveRoute(id))
}

/// Each queued move's marker: (queue index, target zone, its place among
/// the markers on that zone). A move along a route marks the route's far
/// end from the scientist's zone.
pub fn queue_marks(
    queue: &[SeatQueuedCommand],
    episode: &SeatEpisode,
    here: Option<u32>,
) -> Vec<(usize, u32, usize)> {
    let mut out: Vec<(usize, u32, usize)> = Vec::new();
    for (i, q) in queue.iter().enumerate() {
        if q.tool != "move_to" {
            continue;
        }
        let zone = if let Some(z) = q.arguments.get("target_zone").and_then(|v| v.as_u64()) {
            Some(z as u32)
        } else {
            q.arguments
                .get("target_route")
                .and_then(|v| v.as_u64())
                .and_then(|r| episode.routes.iter().find(|x| x.route_id == r as u32))
                .map(|x| {
                    if Some(x.zone_a) == here {
                        x.zone_b
                    } else {
                        x.zone_a
                    }
                })
        };
        if let Some(z) = zone {
            let k = out.iter().filter(|(_, other, _)| *other == z).count();
            out.push((i, z, k));
        }
    }
    out
}

/// A queue marker's offset from its zone's center, in pixels (y up): past
/// the zone's upper right edge, clear of its name below.
fn mark_offset(k: usize, grow: f32) -> Vec2 {
    let r = ZONE_RADIUS * grow;
    Vec2::new(r + MARK_OUT_PX + k as f32 * MARK_STEP_PX, r * 0.7)
}

/// What a click on the map is: the seat's scientist, a queued command's
/// marker, a zone (its disc or its edge marker) or a route.
#[derive(Debug, Clone, PartialEq)]
pub enum MapHit {
    Scientist,
    Mark(usize),
    Target(Gesture),
}

/// The intent of a click on the map, left or right.
pub fn click_intent(hit: &MapHit, right: bool) -> Option<Intent> {
    Some(match (hit, right) {
        (MapHit::Scientist, false) => Intent::Here,
        // The scientist's zone: gather, as a right click on a resource.
        (MapHit::Scientist, true) => Intent::Open(ActionKind::Gather),
        (MapHit::Mark(i), true) => Intent::CancelQueued(Some(*i)),
        (MapHit::Mark(_), false) => return None,
        (MapHit::Target(Gesture::MoveZone(z)), false) => Intent::Zone(*z),
        (MapHit::Target(Gesture::MoveZone(z)), true) => Intent::RightZone(*z),
        (MapHit::Target(Gesture::MoveRoute(r)), _) => Intent::Route(*r),
        _ => return None,
    })
}

/// The intent of a click on open ground, or on one's own scientist with the
/// right button: neither says where to go.
fn map_intent(hit: Option<&MapHit>, right: bool, mode: &Mode) -> Option<Intent> {
    match (hit, mode) {
        (None, Mode::Target) => Some(Intent::Missed),
        (Some(MapHit::Scientist), Mode::Target) if right => Some(Intent::Missed),
        (hit, _) => click_intent(hit?, right),
    }
}

/// A press remembers whether it began in a ping draft, so cancellation
/// cannot turn its eventual release into a move command.
#[derive(Default)]
struct MapPress {
    mouse: Option<(Vec2, bool, bool)>,
    /// Where the pointer last moved to, and when.
    moved: Option<(Vec2, f64)>,
    ping_touches: BTreeSet<u64>,
}

/// Seconds the map keeps showing where a click would go once the pointer
/// rests. A mouse left lying on the map then draws nothing over it.
const HOVER_REST_S: f64 = 3.0;

/// Whether the pointer has lain still for `HOVER_REST_S`, keeping track in
/// `moved` of where it last went and when.
fn at_rest(moved: &mut Option<(Vec2, f64)>, cursor: Option<Vec2>, now: f64) -> bool {
    if moved.map(|(at, _)| at) != cursor {
        *moved = cursor.map(|at| (at, now));
    }
    moved.is_some_and(|(_, since)| now - since > HOVER_REST_S)
}

/// The trails a click can take: those that leave the site the scientist
/// stands at. Nobody on a trail can step onto another.
fn trails_from(routes: &[SeatRoute], here: Option<u32>) -> BTreeSet<u32> {
    routes
        .iter()
        .filter(|r| here.is_some_and(|here| r.zone_a == here || r.zone_b == here))
        .map(|r| r.route_id)
        .collect()
}

/// Hover and click on the map. A click sends at once: a zone or a route
/// moves there, the scientist lists its actions (a right click gathers),
/// and a right click on a queued move's marker cancels it.
#[allow(clippy::too_many_arguments)]
fn map_pointer(
    map_window: MapWindow,
    rig: Res<CameraRig>,
    grow: Res<camera::Grow>,
    mouse: Res<ButtonInput<MouseButton>>,
    mut tap: TapInput,
    keys: Res<ButtonInput<KeyCode>>,
    blocks: Query<&UiInteraction, UiBlockers>,
    markers: Query<(&EdgeTarget, &GlobalTransform, &InheritedVisibility)>,
    replay: Res<ReplayRes>,
    mut press: Local<MapPress>,
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    link: Res<SeatLink>,
    time: Res<Time>,
) {
    let MapWindow {
        window, sidebar, ..
    } = &map_window;
    if !map_clicks(rig.mode) {
        // First person: nothing on screen is the map, so nothing is under
        // the cursor and a click or a tap does nothing. A press begun on
        // the isometric map does not finish in first person.
        press.mouse = None;
        if desk.hover.is_some() && desk.zone_entry.is_empty() {
            desk.hover = None;
        }
        if desk.hover_here {
            desk.hover_here = false;
        }
        let down: Vec<_> = tap.touches.iter().map(|t| t.id()).collect();
        tap.blocked.extend(down);
        let done: Vec<_> = tap
            .touches
            .iter_just_released()
            .chain(tap.touches.iter_just_canceled())
            .map(|t| t.id())
            .collect();
        for id in done {
            tap.blocked.remove(&id);
        }
        return;
    }
    let ping_draft = desk.mode == Mode::Compose
        && desk
            .composer
            .as_ref()
            .is_some_and(|c| c.kind_name() == "ping");
    if !controls_live(&seat) || (desk.mode == Mode::Compose && !ping_draft) {
        press.mouse = None;
        return;
    }
    let over_ui = blocks.iter().any(|i| *i != UiInteraction::None);
    // A focused button stops Bevy's hit test before its parent panel. Keep
    // both in the blocker query, and retain touch capture after a menu closes.
    if over_ui {
        tap.blocked
            .extend(tap.touches.iter_just_pressed().map(|t| t.id()));
    }
    let cursor = window.cursor_position();
    let w = window.width();
    let area = Rect::new(0.0, 0.0, w, window.height() - SEAT_FOOTER_HEIGHT);
    let panel_blocks = |c: Vec2| {
        sidebar.iter().any(|(computed, visibility)| {
            *visibility != Visibility::Hidden && super::hud::sidebar_covers(c, window, computed)
        })
    };
    let point = cursor.filter(|c| area.contains(*c) && !panel_blocks(*c) && !over_ui);
    let zones: Vec<(u32, Vec2)> = replay
        .map
        .zones
        .iter()
        .map(|z| (z.id, to_screen(window, &rig, Vec2::new(z.x, z.y))))
        .collect();
    let here = seat.latest.as_ref().and_then(|v| v.obs.agent.zone);
    let trails = seat
        .hello
        .as_ref()
        .map(|h| trails_from(&h.episode.routes, here))
        .unwrap_or_default();
    let routes: Vec<(u32, Vec2, Vec2)> = replay
        .map
        .routes
        .iter()
        .filter_map(|r| {
            Some((
                r.id.filter(|id| trails.contains(id))?,
                to_screen(window, &rig, Vec2::from(r.a)),
                to_screen(window, &rig, Vec2::from(r.b)),
            ))
        })
        .collect();
    let marks: Vec<(u32, Vec2)> = markers
        .iter()
        .filter(|(_, _, v)| v.get())
        .filter_map(|(t, g, _)| match t {
            EdgeTarget::Zone(z) => Some((*z, to_screen(window, &rig, g.translation().truncate()))),
            _ => None,
        })
        .collect();
    let me = seat
        .hello
        .as_ref()
        .and_then(|h| replay.agent_position(h.seat as usize, replay.last_tick()))
        .map(|p| to_screen(window, &rig, p));
    let queued: Vec<(usize, Vec2)> = match seat.hello.as_ref() {
        Some(h) => queue_marks(&seat.queue, &h.episode, here)
            .into_iter()
            .filter_map(|(i, z, k)| {
                let at = zones.iter().find(|(id, _)| *id == z)?.1;
                let off = mark_offset(k, grow.0);
                Some((i, at + Vec2::new(off.x, -off.y)))
            })
            .collect(),
        None => Vec::new(),
    };
    let hit_at = |p: Vec2| {
        if let Some((i, _)) = queued
            .iter()
            .filter(|(_, at)| at.distance(p) <= MARK_HIT_PX)
            .min_by(|a, b| a.1.distance(p).total_cmp(&b.1.distance(p)))
        {
            return Some(MapHit::Mark(*i));
        }
        if me.is_some_and(|m| m.distance(p) <= SELF_HIT_PX * grow.0) {
            return Some(MapHit::Scientist);
        }
        // A name is as good a target as the ground it names.
        let named = map_window.named(p).map(Gesture::MoveZone);
        match named.or_else(|| hit(&zones, &routes, &marks, p, grow.0)) {
            Some(Gesture::MoveZone(z)) if Some(z) == here => Some(MapHit::Scientist),
            Some(g) => Some(MapHit::Target(g)),
            None => None,
        }
    };
    let under = point.and_then(hit_at);
    let typed = desk.mode == Mode::Target && !desk.zone_entry.is_empty();
    let resting = at_rest(&mut press.moved, cursor, time.elapsed_secs_f64());
    if !typed {
        let want = match &under {
            Some(MapHit::Target(g)) if !resting => Some(g.clone()),
            _ => None,
        };
        if desk.hover != want {
            desk.hover = want;
        }
    }
    let here_hover = matches!(under, Some(MapHit::Scientist));
    if desk.hover_here != here_hover {
        desk.hover_here = here_hover;
    }
    if tap.touches.any_just_pressed() || tap.touches.any_just_released() {
        *tap.last_touch = Some(time.elapsed_secs_f64());
    }
    let recent_touch = tap
        .last_touch
        .is_some_and(|at| time.elapsed_secs_f64() - at < TOUCH_MOUSE_GUARD_S);
    for (button, right) in [(MouseButton::Left, false), (MouseButton::Right, true)] {
        if recent_touch {
            continue;
        }
        if mouse.just_pressed(button) {
            press.mouse = point.map(|p| (p, right, ping_draft));
        }
        if !mouse.just_released(button) {
            continue;
        }
        let start = press.mouse.take();
        let (Some((a, was_right, was_ping)), Some(b)) = (start, point) else {
            continue;
        };
        if was_right != right || was_ping != ping_draft || a.distance(b) > CLICK_PX {
            continue;
        }
        let intent = if ping_draft {
            if right {
                continue;
            }
            Some(ping_point_intent(window, &rig, b))
        } else {
            map_intent(under.as_ref(), right, &desk.mode)
        };
        let Some(intent) = intent else {
            continue;
        };
        let shift = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
        dispatch(
            intent,
            shift,
            false,
            &mut seat,
            &mut desk,
            &world,
            speed.0,
            &link,
            time.elapsed_secs_f64(),
        );
    }
    // Camera gestures and map selections share the same touch stream. Only
    // a single short tap on the map selects a target; drags and pinches do not.
    if tap.touches.iter().count() > 1 {
        let ids: Vec<_> = tap.touches.iter().map(|t| t.id()).collect();
        tap.blocked.extend(ids);
    }
    if ping_draft {
        press
            .ping_touches
            .extend(tap.touches.iter_just_pressed().map(|t| t.id()));
    }
    let released: Vec<_> = tap.touches.iter_just_released().copied().collect();
    for touch in released {
        let was_ping = press.ping_touches.remove(&touch.id());
        let blocked = tap.blocked.remove(&touch.id());
        if was_ping != ping_draft
            || blocked
            || touch.distance().length() > TOUCH_TAP_PX
            || !area.contains(touch.position())
            || over_ui
        {
            continue;
        }
        let intent = if ping_draft {
            Some(ping_point_intent(window, &rig, touch.position()))
        } else {
            map_intent(hit_at(touch.position()).as_ref(), false, &desk.mode)
        };
        let Some(intent) = intent else {
            continue;
        };
        dispatch(
            intent,
            false,
            false,
            &mut seat,
            &mut desk,
            &world,
            speed.0,
            &link,
            time.elapsed_secs_f64(),
        );
    }
    let canceled: Vec<_> = tap.touches.iter_just_canceled().map(|t| t.id()).collect();
    for id in canceled {
        press.ping_touches.remove(&id);
        tap.blocked.remove(&id);
    }
}

/// A right click on a queued command's row in the panel cancels it.
#[allow(clippy::too_many_arguments)]
fn queue_row_clicks(
    rows: Query<(&UiInteraction, &QueueRow)>,
    mouse: Res<ButtonInput<MouseButton>>,
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    link: Res<SeatLink>,
    time: Res<Time>,
) {
    if !controls_live(&seat) || !mouse.just_pressed(MouseButton::Right) {
        return;
    }
    let Some(i) = rows
        .iter()
        .find(|(i, _)| **i != UiInteraction::None)
        .map(|(_, r)| r.0)
    else {
        return;
    };
    dispatch(
        Intent::CancelQueued(Some(i)),
        false,
        false,
        &mut seat,
        &mut desk,
        &world,
        speed.0,
        &link,
        time.elapsed_secs_f64(),
    );
}

impl Chip {
    /// The tile's icon.
    fn icon(self) -> UiIcon {
        match self {
            Chip::Start => UiIcon::Clock,
            Chip::Here => UiIcon::Process,
            Chip::Orders => UiIcon::Station,
            Chip::Kind(k) => match k {
                ActionKind::Move => UiIcon::Move,
                ActionKind::Gather => UiIcon::Gather,
                ActionKind::Process => UiIcon::Process,
                ActionKind::Deposit => UiIcon::Deposit,
                ActionKind::Repel => UiIcon::Repel,
                ActionKind::WaitDone | ActionKind::WaitMessage | ActionKind::WaitTicks => {
                    UiIcon::Wait
                }
                ActionKind::Message => UiIcon::Message,
                ActionKind::Store => UiIcon::Store,
                ActionKind::Take => UiIcon::Take,
                ActionKind::Give => UiIcon::Give,
                ActionKind::Note => UiIcon::Note,
                ActionKind::Claim => UiIcon::Claim,
                ActionKind::Release => UiIcon::Release,
                ActionKind::ShareRoute => UiIcon::Share,
            },
            Chip::Cancel => UiIcon::Alert,
            Chip::AutoWait => UiIcon::Clock,
            Chip::Log => UiIcon::Eye,
            Chip::Ping => UiIcon::Message,
        }
    }

    /// The tile's hover help.
    fn help(self) -> (&'static str, &'static str) {
        match self {
            Chip::Start => (
                "Start mission",
                "Start the continuous mission clock. Enter also starts it.",
            ),
            Chip::Here => (
                "Actions here",
                "Build, repair, maintain, use field controls or send radio phrases.",
            ),
            Chip::Orders => (
                "Crew orders",
                "Assign a supply trip or repeating work. Stop this scientist's order here.",
            ),
            Chip::Kind(k) => match k {
                ActionKind::Move => ("Move", "Walk to a zone. Pick it on the map."),
                ActionKind::Gather => ("Gather", "Collect a resource where you stand."),
                ActionKind::Process => ("Process", "Refine carried cargo at the station."),
                ActionKind::Deposit => ("Deposit", "Refill a station reserve with supplies."),
                ActionKind::Repel => ("Repel", "Drive a creature away from a zone."),
                ActionKind::WaitDone => ("Wait", "Let your current action finish."),
                ActionKind::WaitMessage => ("Wait for word", "Wait until a teammate writes."),
                ActionKind::WaitTicks => ("Wait a bit", "Let a set amount of time pass."),
                ActionKind::Message => ("Message", "Tell the team your plan."),
                ActionKind::Store => (
                    "Store",
                    "Put raw cargo in the station's shared store for a teammate.",
                ),
                ActionKind::Take => ("Take", "Take raw cargo out of the station's shared store."),
                ActionKind::Give => ("Give", "Hand raw cargo to a teammate standing next to you."),
                ActionKind::Note => (
                    "Team note",
                    "Leave one note here that every teammate can read. A new note replaces your last.",
                ),
                ActionKind::Claim => ("Claim", "Take a teammate's note as your task."),
                ActionKind::Release => ("Release", "Give back a note you claimed."),
                ActionKind::ShareRoute => (
                    "Share route",
                    "Show the team a route you can see, open or blocked.",
                ),
            },
            Chip::Cancel => ("Cancel queued", "Drop the newest queued command."),
            Chip::AutoWait => ("Auto-wait", "Wait on your own when nothing is queued."),
            Chip::Log => ("Sent commands", "Show the commands you have sent."),
            Chip::Ping => (
                "Ping",
                "Choose a signal, a visible place and a recipient. Enter sends; Esc closes.",
            ),
        }
    }
}

/// A command key. The primary commands are hexagon keys (the icon, the
/// label under it, the hotkey at the top right); the extra ones are
/// compact glass buttons with the icon, a label that changes with the
/// state ("Cancel 1/3") and the hotkey.
fn chip(
    p: &mut ChildSpawnerCommands,
    which: Chip,
    kit: &UiKit,
    shapes: &mut Assets<ShapeMaterial>,
    primary: bool,
) {
    let (title, body) = which.help();
    if primary {
        let (label, _) = chip_words(which);
        widgets::hex_key(
            p,
            kit,
            shapes,
            KeyGlyph::Icon(which.icon()),
            label,
            Some(which.key()),
            (which, PrimaryChip, Tooltip::new(title, body)),
        );
        return;
    }
    p.spawn((
        ControlButton,
        UiButton::default(),
        Tooltip::new(title, body),
        which,
        Node {
            height: Val::Px(34.0),
            padding: UiRect::horizontal(Val::Px(space::MD)),
            column_gap: Val::Px(space::SM),
            align_items: AlignItems::Center,
            flex_shrink: 0.0,
            border: UiRect::all(Val::Px(1.0)),
            border_radius: BorderRadius::all(Val::Px(3.0)),
            ..default()
        },
        BackgroundColor(Color::NONE),
        BorderColor::all(Color::NONE),
    ))
    .with_children(|c| {
        c.spawn((ChipIcon(which), kit.icon(which.icon(), 16.0, color::INK)));
        c.spawn((
            kit.caps("", Face::Caption, 13.0, color::INK, tracking::MARKER),
            TextLayout::default().with_linebreak(LineBreak::NoWrap),
            ChipLabel(which),
        ));
        c.spawn((
            kit.text(which.key(), Face::Mono, 10.5, color::DIM),
            ChipKey(which),
        ));
    });
}

/// A primary key's fixed label.
fn chip_words(which: Chip) -> (&'static str, ()) {
    let label = match which {
        Chip::Start => "Start",
        Chip::Here => "Actions",
        Chip::Orders => "Orders",
        Chip::Kind(ActionKind::Move) => "Move",
        Chip::Kind(ActionKind::Gather) => "Gather",
        Chip::Kind(ActionKind::Process) => "Process",
        Chip::Kind(ActionKind::Deposit) => "Deposit",
        Chip::Kind(ActionKind::Repel) => "Repel",
        Chip::Kind(ActionKind::WaitDone) => "Wait",
        Chip::Kind(ActionKind::Message) => "Message",
        Chip::Kind(ActionKind::Store) => "Store",
        Chip::Kind(ActionKind::Take) => "Take",
        Chip::Kind(ActionKind::Give) => "Give",
        Chip::Kind(ActionKind::Note) => "Note",
        Chip::Kind(ActionKind::Claim) => "Claim",
        Chip::Kind(ActionKind::Release) => "Release",
        Chip::Kind(ActionKind::ShareRoute) => "Share",
        _ => "",
    };
    (label, ())
}

/// Keep the exact offered action and key index. Shorter names leave room
/// to see the field site beside the list on compact displays.
fn field_choice<'a>(choice: &super::desk::Choice, label: &'a str) -> std::borrow::Cow<'a, str> {
    use super::desk::{CAUGHT, Choice, EXPOSED, SHUT};
    // The Actions list can contain identical loads and all four names at
    // once. Identify the pack slot without consuming a second line per row.
    if let Choice::Do(Gesture::Process { slot, station: 0 }) = choice
        && let Some(raw) = label.strip_suffix(" at the station")
    {
        let raw = raw.strip_prefix("process ").unwrap_or(raw);
        return format!("Process {raw} (slot {slot})").into();
    }
    if matches!(choice, Choice::Do(Gesture::Quarantine(_)))
        && let Some(person) = label
            .strip_prefix("quarantine ")
            .and_then(|s| s.strip_suffix(" (filing takes time)"))
    {
        return format!("File to isolate {person}").into();
    }
    let note = [CAUGHT, SHUT, EXPOSED]
        .into_iter()
        .find(|note| label.ends_with(note))
        .and_then(|_| label.find(" ("))
        .map(|at| &label[at..]);
    match (short_choice(choice, label), note) {
        (short, Some(note)) if short != label => format!("{short}{note}").into(),
        (short, _) => short.into(),
    }
}

fn short_choice<'a>(choice: &super::desk::Choice, label: &'a str) -> &'a str {
    let super::desk::Choice::Do(Gesture::Controller { tool, arguments }) = choice else {
        return label;
    };
    match tool.as_str() {
        "cancel_order" if label == "Stop this order" => label,
        "cancel_order" => "Stop current work",
        "standing_order" if arguments["repeat"] == true => label,
        "standing_order" => match arguments["kind"].as_str() {
            Some("supply_trip") if label.contains(" run to ") => label,
            Some("supply_trip") => match arguments["lane"].as_str() {
                Some("thermal") => "Heat cell run",
                Some("power") => "Fuel rod run",
                Some("biofilter") => "Filter run",
                _ => label,
            },
            Some("process") => "Process all raw cargo",
            Some("deposit") => "Deliver finished supplies",
            _ => label,
        },
        _ => label,
    }
}

fn field_prompt(desk: &Desk, head: String, detail: String, flashing: bool) -> (String, String) {
    // The local controller submits a generic act request. The selected
    // scientist and route already show the order, so suppress that echo.
    if desk.mode == Mode::Idle
        && desk.notice.is_none()
        && (flashing || head == "CHOOSE AN ACTION" || desk.hover_here || desk.hover.is_some())
    {
        return (String::new(), String::new());
    }
    let title = match head.as_str() {
        "CHOOSE AN ACTION" => "",
        "ORDERS FOR THIS SCIENTIST" => "Orders",
        "CHOOSE AN ACTION HERE" => "Local actions",
        "CHOOSE MESSAGE" => "Calls",
        "SELECT DESTINATION" => "Destination",
        "TEAM MESSAGE" => "Team message",
        "TEAM NOTE" => "Team note",
        "WAIT A WHILE" => "Wait",
        _ => &head,
    };
    let note = if desk.notice.is_none() && desk.mode == Mode::Compose {
        if desk.composer.as_ref().is_some_and(|c| c.arrows()) {
            "Tab selects a field. Arrows change it. Esc closes.".to_owned()
        } else {
            "Tab selects a field. Esc closes.".to_owned()
        }
    } else if desk.notice.is_none() && matches!(desk.mode, Mode::Pick(..)) {
        "Click or press a number. Shift queues an action. Esc closes.".to_owned()
    } else {
        detail
    };
    (title.into(), note)
}

#[derive(Component)]
struct FieldKey;

#[derive(Component)]
struct FieldPrompt;

fn command_key(p: &mut ChildSpawnerCommands, kit: &UiKit, cmd: Option<Chip>) {
    let mut b = p.spawn((
        ControlButton,
        UiButton::default(),
        FieldKey,
        BackgroundColor(Color::NONE),
        Node {
            height: Val::Px(42.0),
            align_items: AlignItems::Center,
            padding: UiRect::horizontal(Val::Px(9.0)),
            column_gap: Val::Px(8.0),
            flex_shrink: 0.0,
            ..default()
        },
    ));
    if let Some(which) = cmd {
        let (title, body) = which.help();
        b.insert((which, PrimaryChip, Tooltip::new(title, body)));
    } else {
        b.insert((
            MoreActions,
            Tooltip::new(
                "More commands",
                "Open the queue and communication controls.",
            ),
        ));
    }
    b.with_children(|key| {
        if let Some(which) = cmd {
            key.spawn(kit.text(which.key(), Face::Display, 21.0, color::INK));
            let (label, _) = chip_words(which);
            key.spawn(kit.text(label, Face::Strong, 18.0, color::INK));
        } else {
            key.spawn(kit.text("More", Face::Strong, 18.0, color::INK));
            key.spawn((
                kit.text("+", Face::Display, 20.0, color::INK),
                MoreActionsLabel,
            ));
        }
    });
}

fn field_bar(root: &mut ChildSpawnerCommands, kit: &UiKit, shapes: &mut Assets<ShapeMaterial>) {
    root.spawn((
        ActionBar,
        widgets::TooltipAnchor,
        Blocks,
        UiInteraction::default(),
        BackgroundColor(Color::srgba(0.025, 0.085, 0.10, 0.96)),
        Node {
            position_type: PositionType::Absolute,
            bottom: Val::Px(BAR_BOTTOM),
            // Give wrapped keys a definite line width so the background includes every row.
            width: Val::Px(FIELD_BAR_WIDTH),
            max_width: Val::Percent(94.0),
            flex_direction: FlexDirection::ColumnReverse,
            padding: UiRect::all(Val::Px(6.0)),
            row_gap: Val::Px(5.0),
            align_items: AlignItems::Center,
            ..default()
        },
    ))
    .with_children(|bar| {
        bar.spawn(Node {
            align_items: AlignItems::Center,
            justify_content: JustifyContent::Center,
            column_gap: Val::Px(2.0),
            width: Val::Percent(100.0),
            flex_shrink: 0.0,
            flex_wrap: FlexWrap::Wrap,
            ..default()
        })
        .with_children(|keys| {
            for cmd in [
                Chip::Start,
                Chip::Kind(ActionKind::Move),
                Chip::Kind(ActionKind::Gather),
                Chip::Kind(ActionKind::Deposit),
                Chip::Kind(ActionKind::Process),
                Chip::Kind(ActionKind::Repel),
                Chip::Here,
                Chip::Orders,
                Chip::Kind(ActionKind::Message),
            ] {
                command_key(keys, kit, Some(cmd));
            }
            command_key(keys, kit, None);
        });
        bar.spawn((
            ExtraActions,
            Node {
                display: Display::None,
                width: Val::Px(560.0),
                max_width: Val::Percent(100.0),
                flex_wrap: FlexWrap::Wrap,
                justify_content: JustifyContent::Center,
                column_gap: Val::Px(6.0),
                row_gap: Val::Px(6.0),
                ..default()
            },
        ))
        .with_children(|extra| {
            for kind in [
                ActionKind::Store,
                ActionKind::Take,
                ActionKind::Give,
                ActionKind::Note,
                ActionKind::Claim,
                ActionKind::Release,
                ActionKind::ShareRoute,
                ActionKind::WaitDone,
            ] {
                command_key(extra, kit, Some(Chip::Kind(kind)));
            }
            for which in [
                Chip::Ping,
                Chip::Kind(ActionKind::WaitMessage),
                Chip::Kind(ActionKind::WaitTicks),
                Chip::Cancel,
                Chip::AutoWait,
                Chip::Log,
            ] {
                chip(extra, which, kit, shapes, false);
            }
        });
        bar.spawn((
            FieldPrompt,
            Node {
                max_width: Val::Px(616.0),
                column_gap: Val::Px(12.0),
                align_items: AlignItems::Baseline,
                padding: UiRect::all(Val::Px(5.0)),
                ..default()
            },
        ))
        .with_children(|line| {
            line.spawn((
                kit.text("", Face::Caption, 18.0, color::INK),
                ControlText::Head,
            ));
            line.spawn((
                kit.text("", Face::Body, 17.0, color::INK),
                ControlText::Detail,
            ));
        });
    });
}

#[allow(clippy::type_complexity)]
fn field_hover(
    mut rows: Query<
        (&UiInteraction, Option<&UiButton>, &mut BackgroundColor),
        Or<(With<super::hud::TeamCard>, With<PickRow>)>,
    >,
) {
    for (interaction, button, mut bg) in &mut rows {
        let hot = matches!(interaction, UiInteraction::Hovered | UiInteraction::Pressed)
            && button.is_none_or(|b| !b.disabled);
        bg.set_if_neq(BackgroundColor(if hot {
            Color::WHITE.with_alpha(0.16)
        } else {
            Color::NONE
        }));
    }
}

/// The most urgent key on offer. The guide sends the crew past the ore in
/// The far shore, so a possible gather lights nothing there.
fn suggest(next: Option<Chip>, far_shore: bool, on: impl Fn(Chip) -> bool) -> Option<Chip> {
    let gather = Chip::Kind(ActionKind::Gather);
    [
        Some(Chip::Kind(ActionKind::Repel)),
        next,
        Some(Chip::Start),
        Some(Chip::Kind(ActionKind::Deposit)),
        Some(Chip::Kind(ActionKind::Process)),
        Some(gather),
        Some(Chip::Orders),
        Some(Chip::Kind(ActionKind::Move)),
    ]
    .into_iter()
    .flatten()
    .find(|chip| on(*chip))
    .filter(|chip| !far_shore || *chip != gather || next == Some(gather))
}

/// Only the most urgent available action gets the warm key. Cursor and
/// keyboard selection take precedence once a command is being edited.
#[allow(clippy::type_complexity)]
fn field_feedback(
    desk: Res<SeatDesk>,
    seat: Res<SeatRes>,
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] (expedition, tutor): (
        Option<Res<crate::expedition::Expedition>>,
        Option<Res<crate::expedition::lessons::Tutor>>,
    ),
    mut buttons: Query<
        (
            Option<&Chip>,
            &UiButton,
            &UiInteraction,
            &Children,
            &mut BackgroundColor,
        ),
        With<FieldKey>,
    >,
    mut labels: Query<&mut TextColor>,
    prompts: Query<(&ControlText, &Text)>,
    mut rows: Query<&mut Node, With<FieldPrompt>>,
) {
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let next = tutor.as_deref().and_then(|t| t.key()).or_else(|| {
        let expedition = expedition.as_deref()?;
        if expedition.relay_here(&seat) {
            return Some(Chip::Here);
        }
        if expedition.relay_done(&seat) {
            return Some(Chip::Orders);
        }
        expedition.lesson_key(&seat).map(Chip::Kind)
    });
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let next = None;
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let lesson_elsewhere = tutor.as_deref().is_some_and(|t| t.off_bar());
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let lesson_elsewhere = false;
    let active = seat.latest.as_ref().is_some_and(|v| {
        super::input::in_flight(Some(&v.obs))
            || v.obs.orders.iter().any(|o| o.scientist == v.obs.agent.id)
            || super::treatment::treats(&v.obs) && super::treatment::away(&v.obs, v.obs.agent.id)
    });
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let far_shore = expedition.is_some_and(|e| e.settings.kind() == "far_shore");
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let far_shore = false;
    let suggested = suggest(next, far_shore, |candidate| {
        !active
            && !lesson_elsewhere
            && buttons
                .iter()
                .any(|(chip, b, ..)| chip == Some(&candidate) && !b.disabled)
    });
    let hovered = buttons.iter().any(|(_, b, i, ..)| {
        !b.disabled && matches!(*i, UiInteraction::Hovered | UiInteraction::Pressed)
    });
    for (chip, button, interaction, children, mut bg) in &mut buttons {
        let active = if hovered {
            matches!(
                *interaction,
                UiInteraction::Hovered | UiInteraction::Pressed
            )
        } else if desk.mode == Mode::Idle {
            chip.is_some() && suggested.as_ref() == chip
        } else {
            button.active
        };
        let (fill, ink) = if button.disabled {
            (Color::NONE, color::INK_FAINT)
        } else if active {
            (
                Color::srgb(1.0, 0.72, 0.32),
                Color::srgb(0.045, 0.083, 0.09),
            )
        } else {
            (Color::NONE, color::INK)
        };
        bg.set_if_neq(BackgroundColor(fill));
        for child in children.iter() {
            if let Ok(mut tint) = labels.get_mut(child) {
                tint.set_if_neq(TextColor(ink));
            }
        }
    }
    let idle = prompts.iter().all(|(field, text)| {
        !matches!(field, ControlText::Head | ControlText::Detail) || text.0.is_empty()
    });
    let display = if idle { Display::None } else { Display::Flex };
    for mut prompt in &mut rows {
        if prompt.display != display {
            prompt.display = display;
        }
    }
}

fn research_bar(root: &mut ChildSpawnerCommands, kit: &UiKit, shapes: &mut Assets<ShapeMaterial>) {
    // The action bar.
    root.spawn((
        ActionBar,
        widgets::TooltipAnchor,
        Blocks,
        UiInteraction::default(),
        kit.panel(Node {
            position_type: PositionType::Absolute,
            left: Val::Px(16.0),
            bottom: Val::Px(BAR_BOTTOM),
            min_height: Val::Px(BAR_HEIGHT),
            flex_direction: FlexDirection::ColumnReverse,
            align_items: AlignItems::Center,
            row_gap: Val::Px(space::SM + 2.0),
            padding: UiRect::new(
                Val::Px(space::LG),
                Val::Px(space::LG),
                Val::Px(space::MD),
                Val::Px(space::SM + 2.0),
            ),
            ..default()
        }),
    ))
    .with_children(|bar| {
        bar.spawn(Node {
            flex_direction: FlexDirection::Row,
            flex_wrap: FlexWrap::NoWrap,
            align_items: AlignItems::Center,
            column_gap: Val::Px(space::SM + 2.0),
            row_gap: Val::Px(space::SM),
            ..default()
        })
        .with_children(|primary| {
            chip(primary, Chip::Start, kit, shapes, true);
            for kind in [
                ActionKind::Move,
                ActionKind::Gather,
                ActionKind::Deposit,
                ActionKind::Process,
                ActionKind::Repel,
                ActionKind::Store,
                ActionKind::Take,
                ActionKind::Give,
                ActionKind::Message,
                ActionKind::Note,
                ActionKind::Claim,
                ActionKind::Release,
                ActionKind::ShareRoute,
                ActionKind::WaitDone,
            ] {
                chip(primary, Chip::Kind(kind), kit, shapes, true);
            }
            chip(primary, Chip::Here, kit, shapes, true);
            chip(primary, Chip::Orders, kit, shapes, true);
            let (_, glyph) = widgets::hex_key(
                primary,
                kit,
                shapes,
                KeyGlyph::Text("+"),
                "More",
                None,
                (
                    MoreActions,
                    Tooltip::new("More commands", "Waits, the queue and your sent commands"),
                ),
            );
            primary.commands().entity(glyph).insert(MoreActionsLabel);
        });
        bar.spawn((
            ExtraActions,
            Node {
                display: Display::None,
                width: Val::Percent(100.0),
                flex_direction: FlexDirection::Row,
                flex_wrap: FlexWrap::Wrap,
                column_gap: Val::Px(space::SM + 2.0),
                row_gap: Val::Px(space::SM + 2.0),
                ..default()
            },
        ))
        .with_children(|extra| {
            for which in [
                Chip::Ping,
                Chip::Kind(ActionKind::WaitMessage),
                Chip::Kind(ActionKind::WaitTicks),
                Chip::Cancel,
                Chip::AutoWait,
                Chip::Log,
            ] {
                chip(extra, which, kit, shapes, false);
            }
        });
        // The prompt as one caption row on top of the keys: what is
        // armed or was just sent in ice, the hint after it in dim.
        bar.spawn(Node {
            max_width: Val::Px(PROMPT_MAX),
            column_gap: Val::Px(space::MD),
            align_items: AlignItems::Baseline,
            overflow: Overflow::clip(),
            ..default()
        })
        .with_children(|row| {
            row.spawn((
                kit.caps("", Face::Caption, 13.0, color::ICE, 0.22),
                TextLayout::default().with_linebreak(LineBreak::NoWrap),
                ControlText::Head,
            ));
            row.spawn((
                kit.text("", Face::Body, 13.0, color::DIM),
                TextLayout::default().with_linebreak(LineBreak::NoWrap),
                ControlText::Detail,
            ));
        });
    });
}

fn spawn_controls(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] local: Option<
        Res<crate::expedition::Expedition>,
    >,
    mut commands: Commands,
    kit: UiKit,
    mut shapes: ResMut<Assets<ShapeMaterial>>,
) {
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let local = local.is_some();
    #[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
    let local = false;
    commands
        .spawn((
            ControlsRoot,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(0.0),
                right: Val::Px(0.0),
                top: Val::Px(0.0),
                bottom: Val::Px(0.0),
                ..default()
            },
            FocusPolicy::Pass,
            GlobalZIndex(10),
            Visibility::Hidden,
        ))
        .with_children(|root| {
            if local {
                field_bar(root, &kit, &mut shapes);
            } else {
                research_bar(root, &kit, &mut shapes);
            }

            // The panel: the call log when open, the pick list, the last
            // call sent or what the cursor would send, and the queue.
            let native_node = Node {
                position_type: PositionType::Absolute,
                left: Val::Px(16.0),
                max_width: Val::Px(520.0),
                bottom: Val::Px(PREVIEW_BOTTOM),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(3.0),
                padding: UiRect::axes(Val::Px(space::MD + 2.0), Val::Px(space::SM + 2.0)),
                ..default()
            };
            let mut surface =
                root.spawn((PreviewCard, ZIndex(40), Blocks, UiInteraction::default()));
            if local {
                surface.insert((
                    native_node,
                    BackgroundColor(Color::srgba(0.025, 0.085, 0.10, 0.97)),
                ));
            } else {
                surface.insert(kit.card(native_node));
            }
            surface.with_children(|p| {
                p.spawn((
                    LogBox,
                    Node {
                        flex_direction: FlexDirection::Column,
                        row_gap: Val::Px(2.0),
                        padding: UiRect::bottom(Val::Px(6.0)),
                        display: Display::None,
                        ..default()
                    },
                ))
                .with_children(|l| {
                    l.spawn((
                        kit.caps("", Face::Caption, 13.0, color::DIM, 0.22),
                        ControlText::LogHead,
                        Node {
                            margin: UiRect::bottom(Val::Px(2.0)),
                            ..default()
                        },
                    ));
                    for i in 0..LOG_ROWS {
                        l.spawn((
                            kit.text("", Face::Body, if local { 17.0 } else { 14.0 }, color::DIM),
                            ControlText::Log(i),
                        ));
                    }
                    // Apart from what is queued below it.
                    l.spawn(kit.hairline());
                });
                for i in 0..PICK_MAX {
                    p.spawn((
                        ControlButton,
                        PickRow(i),
                        Node {
                            padding: UiRect::axes(Val::Px(9.0), Val::Px(5.0)),
                            border_radius: if local {
                                BorderRadius::default()
                            } else {
                                BorderRadius::all(Val::Px(4.0))
                            },
                            display: Display::None,
                            ..default()
                        },
                        BackgroundColor(if local { Color::NONE } else { palette::TRACK }),
                    ))
                    .with_children(|r| {
                        r.spawn((
                            kit.text("", Face::Body, if local { 18.0 } else { 15.0 }, color::INK),
                            ControlText::Pick(i),
                        ));
                    });
                }
                for i in 0..QUEUE_ROWS {
                    p.spawn((
                        QueueRow(i),
                        UiInteraction::default(),
                        Node {
                            padding: UiRect::axes(Val::Px(6.0), Val::Px(1.0)),
                            display: Display::None,
                            ..default()
                        },
                    ))
                    .with_children(|r| {
                        r.spawn((
                            kit.text("", Face::Body, if local { 16.0 } else { 13.5 }, color::INK),
                            ControlText::Queue(i),
                        ));
                    });
                }
            });

            // The composer card.
            let native_node = Node {
                position_type: PositionType::Absolute,
                left: Val::Px(COMPOSER_LEFT),
                bottom: Val::Px(COMPOSER_BOTTOM),
                width: Val::Px(COMPOSER_WIDTH),
                flex_direction: FlexDirection::Column,
                padding: UiRect::all(Val::Px(COMPOSER_PAD + 4.0)),
                display: Display::None,
                ..default()
            };
            let mut surface =
                root.spawn((ComposerCard, ZIndex(40), Blocks, UiInteraction::default()));
            if local {
                surface.insert((
                    native_node,
                    BackgroundColor(Color::srgba(0.025, 0.085, 0.10, 0.97)),
                ));
            } else {
                surface.insert(kit.panel(native_node));
            }
            surface.with_children(|card| {
                if local {
                    card.spawn((
                        kit.text("", Face::Display, 24.0, color::INK),
                        ControlText::CardTitle,
                    ));
                } else {
                    card.spawn((
                        kit.caps("", Face::Caption, 13.0, color::ICE, 0.22),
                        ControlText::CardTitle,
                        Node {
                            height: Val::Px(20.0),
                            ..default()
                        },
                    ));
                }
                for i in 0..COMPOSER_ROWS {
                    card.spawn((
                        ComposerSlot(i),
                        Node {
                            height: if local {
                                Val::Auto
                            } else {
                                Val::Px(COMPOSER_ROW)
                            },
                            min_height: Val::Px(COMPOSER_ROW),
                            flex_direction: FlexDirection::Row,
                            align_items: AlignItems::Center,
                            border: UiRect::left(Val::Px(2.0)),
                            ..default()
                        },
                        BackgroundColor(Color::NONE),
                        BorderColor::all(Color::NONE),
                    ))
                    .with_children(|r| {
                        r.spawn(Node {
                            width: Val::Px(COMPOSER_LABEL),
                            padding: UiRect::left(Val::Px(6.0)),
                            flex_shrink: 0.0,
                            ..default()
                        })
                        .with_children(|l| {
                            l.spawn((
                                kit.text(
                                    "",
                                    Face::Body,
                                    if local { 17.0 } else { 14.0 },
                                    color::INK_FAINT,
                                ),
                                ControlText::Label(i),
                            ));
                        });
                        r.spawn((
                            kit.text("", Face::Body, if local { 17.0 } else { 14.0 }, color::INK),
                            ControlText::Value(i),
                        ));
                    });
                }
                // What sending costs: plain words and a small radio chip.
                // The row grows when a narrow card wraps its words.
                card.spawn(Node {
                    min_height: Val::Px(COMPOSER_LINE),
                    align_items: AlignItems::Center,
                    justify_content: JustifyContent::SpaceBetween,
                    column_gap: Val::Px(space::MD),
                    ..default()
                })
                .with_children(|l| {
                    l.spawn((
                        kit.text("", Face::Body, if local { 16.0 } else { 13.5 }, color::DIM),
                        ControlText::Cost,
                    ));
                    if local {
                        l.spawn((
                            kit.text("", Face::Strong, 16.0, color::INK),
                            ControlText::CostChip,
                        ));
                        return;
                    }
                    l.spawn((
                        Node {
                            padding: UiRect::axes(Val::Px(6.0), Val::Px(1.0)),
                            border: UiRect::all(Val::Px(1.0)),
                            border_radius: BorderRadius::all(Val::Px(3.0)),
                            flex_shrink: 0.0,
                            ..default()
                        },
                        BorderColor::all(crate::ui::tokens::glass::HAIR),
                        widgets::Tooltip::new("Radio", "Units this message uses, of those left"),
                    ))
                    .with_child((
                        kit.text("", Face::Mono, 11.0, color::INK),
                        TextLayout::default().with_linebreak(LineBreak::NoWrap),
                        ControlText::CostChip,
                    ));
                });
                for (which, height) in [
                    (ControlText::Call, COMPOSER_CALL),
                    (ControlText::Problems, COMPOSER_LINE),
                ] {
                    if local && matches!(which, ControlText::Call) {
                        continue;
                    }
                    card.spawn(Node {
                        height: if local { Val::Auto } else { Val::Px(height) },
                        min_height: Val::Px(height),
                        overflow: Overflow::clip(),
                        ..default()
                    })
                    .with_children(|l| {
                        l.spawn((
                            kit.text("", Face::Body, if local { 16.0 } else { 13.5 }, color::DIM),
                            which,
                        ));
                    });
                }
            });

            if local {
                // The field bar already has a large, persistent Actions key.
                // The original world hit test on the scientist stays live.
                return;
            }

            // At the outpost the station roof covers the ground-level rig.
            // This badge uses only the controlled scientist's seat position.
            root.spawn((
                ControlButton,
                SelfMarker,
                Blocks,
                Node {
                    position_type: PositionType::Absolute,
                    width: Val::Px(124.0),
                    height: Val::Px(34.0),
                    display: Display::None,
                    justify_content: JustifyContent::Center,
                    align_items: AlignItems::Center,
                    border: UiRect::all(Val::Px(1.0)),
                    border_radius: BorderRadius::all(Val::Px(3.0)),
                    ..default()
                },
                BackgroundColor(crate::ui::tokens::glass::FILL),
                BorderColor::all(color::ICE),
                ZIndex(30),
            ))
            .with_child(kit.caps(
                "You: actions",
                Face::Caption,
                13.0,
                color::ICE,
                tracking::MARKER,
            ));
        });
}

/// Center the action bar at the bottom, between the scientist card and
/// the survey map, and keep the command preview just above it.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn layout_controls(
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    desk: Res<SeatDesk>,
    seat: Res<SeatRes>,
    mut bar: Query<(&ComputedNode, &mut Node, &mut UiTransform), With<ActionBar>>,
    mut preview: Query<
        (&ComputedNode, &mut Node, &mut UiTransform),
        (With<PreviewCard>, Without<ActionBar>),
    >,
    mut composer: Query<
        (&ComputedNode, &mut Node, &mut UiTransform),
        (With<ComposerCard>, Without<PreviewCard>, Without<ActionBar>),
    >,
    comms: Query<
        (&ComputedNode, &Node),
        (
            With<super::hud::CommsPanel>,
            Without<ActionBar>,
            Without<PreviewCard>,
            Without<ComposerCard>,
        ),
    >,
    scientist: Query<
        (&ComputedNode, &Node),
        (
            With<super::hud::ScientistCard>,
            Without<ActionBar>,
            Without<PreviewCard>,
            Without<ComposerCard>,
        ),
    >,
) {
    // Everything here is in UI pixels: the window over `UiScale`.
    let width = window.width() / scale.0.max(0.1);
    let height = window.height() / scale.0.max(0.1);
    let edge = if width < crate::ui::tokens::COMPACT_WIDTH {
        space::EDGE_COMPACT
    } else {
        space::EDGE
    };
    let Ok((computed, mut node, mut shift)) = bar.single_mut() else {
        return;
    };
    let size = computed.size() * computed.inverse_scale_factor();
    center(&mut node, &mut shift, width, size.x, edge);
    let bottom = Val::Px(edge);
    if node.bottom != bottom {
        node.bottom = bottom;
    }
    // The preview and queue card, and the composer in its place, dock in
    // the bottom left above the team channel, so the middle of the frame
    // stays on the scientist.
    let dock = comms
        .iter()
        .find_map(|(c, n)| match n.bottom {
            Val::Px(b) => Some(b + c.size().y * c.inverse_scale_factor() + space::MD),
            _ => None,
        })
        .unwrap_or(edge + size.y.max(BAR_HEIGHT) + 24.0);
    // Every card in the bottom-left column takes the team channel's width
    // and left edge, so the column reads as one stack and stays in the
    // corner, clear of a scientist framed left of center.
    let column = comms
        .iter()
        .map(|(c, _)| c.size().x * c.inverse_scale_factor())
        .next()
        .filter(|w| *w > 0.0);
    let scientist_bottom = scientist.iter().find_map(|(computed, node)| {
        let Val::Px(top) = node.top else { return None };
        Some(top + computed.size().y * computed.inverse_scale_factor())
    });
    // The prompt lives on the key bar, so the card shows only while it
    // has something of its own: the queue, the call log or a pick list.
    let composing = desk.mode == Mode::Compose;
    let has_content =
        desk.log_open || !seat.queue.is_empty() || matches!(desk.mode, Mode::Pick(..));
    for (computed, mut node, mut shift) in &mut preview {
        let display = if composing || !has_content {
            Display::None
        } else {
            Display::Flex
        };
        if node.display != display {
            node.display = display;
        }
        // A long picker cannot stack above the team channel in a short
        // window. Put it beside that channel and above the command deck.
        let clear_top = scientist_bottom.map_or(edge, |bottom| bottom + space::MD);
        let fits = dock + computed.size().y * computed.inverse_scale_factor() <= height - clear_top;
        let (left, bottom) = if fits {
            (edge, dock)
        } else {
            (
                edge * 2.0 + column.unwrap_or(300.0),
                edge + size.y + space::MD,
            )
        };
        dock_left(&mut node, &mut shift, left, bottom);
        let w = column.map_or(Val::Auto, Val::Px);
        if node.width != w {
            node.width = w;
        }
        let max = Val::Px((width - 2.0 * edge).min(520.0));
        if node.max_width != max {
            node.max_width = max;
        }
    }
    // The composer's rows need 300 px, which a compact team channel lacks.
    let composer_width = column
        .map_or(COMPOSER_WIDTH, |c| c.max(300.0))
        .min(width - 2.0 * edge);
    for (computed, mut node, mut shift) in &mut composer {
        let w = Val::Px(composer_width);
        if node.width != w {
            node.width = w;
        }
        let clear_top = scientist_bottom.map_or(edge, |bottom| bottom + space::MD);
        let fits = dock + computed.size().y * computed.inverse_scale_factor() <= height - clear_top;
        let (left, bottom) = if fits {
            (edge, dock)
        } else {
            (
                (edge * 2.0 + column.unwrap_or(300.0)).min(width - composer_width - edge),
                edge + size.y + space::MD,
            )
        };
        dock_left(&mut node, &mut shift, left, bottom);
    }
}

/// Pin a card to the left edge with its bottom at `bottom`.
fn dock_left(node: &mut Node, shift: &mut UiTransform, edge: f32, bottom: f32) {
    let left = Val::Px(edge);
    if node.left != left {
        node.left = left;
    }
    if shift.translation.x != Val::Px(0.0) {
        shift.translation.x = Val::Px(0.0);
    }
    let bottom = Val::Px(bottom);
    if node.bottom != bottom {
        node.bottom = bottom;
    }
}

/// Centers a shrink-to-fit panel of width `w`. The node stays at the edge,
/// so its layout always has the whole row to size itself in, and a
/// transform moves it to the middle. Placing it by `left` instead would feed
/// its width back into the room it has, and the layout could settle one
/// pixel apart from run to run.
fn center(node: &mut Node, shift: &mut UiTransform, width: f32, w: f32, edge: f32) {
    let left = Val::Px(edge);
    if node.left != left {
        node.left = left;
    }
    let x = Val::Px((((width - w) / 2.0).max(edge) - edge).round());
    if shift.translation.x != x {
        shift.translation.x = x;
    }
}

/// Compact keys retain their captions so commands remain discoverable.
#[allow(clippy::type_complexity)]
fn compact_keys(
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    keys: Query<(Entity, &widgets::HexKey)>,
    added: Query<(), Added<widgets::HexKey>>,
    mut nodes: Query<&mut Node>,
    mut last: Local<Option<bool>>,
) {
    let size = Vec2::new(window.width(), window.height()) / scale.0.max(0.1);
    let compact = super::hud::compact_for(size);
    if *last == Some(compact) && added.is_empty() {
        return;
    }
    *last = Some(compact);
    for (entity, key) in &keys {
        if let Ok(mut n) = nodes.get_mut(entity) {
            n.width = Val::Px(if compact { 60.0 } else { 78.0 });
            n.height = Val::Px(if compact { 78.0 } else { 86.0 });
        }
        if let Ok(mut n) = nodes.get_mut(key.hex) {
            n.height = Val::Px(if compact { 62.0 } else { 82.0 });
            n.top = Val::Px(if compact { -2.0 } else { -6.0 });
        }
        if let Ok(mut n) = nodes.get_mut(key.icon) {
            n.margin = UiRect::top(Val::Px(if compact { 15.0 } else { 20.0 }));
        }
        if let Ok(mut n) = nodes.get_mut(key.label) {
            n.display = Display::Flex;
        }
    }
}

type ExtraMenuRow = (With<ExtraActions>, Without<ActionBar>);

fn update_action_menu(open: Res<ExtraActionsOpen>, mut extra: Query<&mut Node, ExtraMenuRow>) {
    for mut node in &mut extra {
        let display = if open.0 { Display::Flex } else { Display::None };
        if node.display != display {
            node.display = display;
        }
    }
}

fn update_more_button(
    open: Res<ExtraActionsOpen>,
    mut label: Query<&mut Text, With<MoreActionsLabel>>,
    mut button: Query<&mut UiButton, With<MoreActions>>,
) {
    for mut text in &mut label {
        let value = if open.0 { "-" } else { "+" };
        if text.0 != value {
            text.0 = value.into();
        }
    }
    for mut b in &mut button {
        if b.active != open.0 {
            b.active = open.0;
        }
    }
}

/// Keep the own-scientist badge above the station roof at every zoom. The
/// controlled position is reconstructed from this seat's own observations.
fn place_self_marker(
    window: Single<&Window, With<PrimaryWindow>>,
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    mut marker: Query<&mut Node, With<SelfMarker>>,
    clock: Query<(&ComputedNode, &UiGlobalTransform), With<super::hud::TurnCapsule>>,
) {
    let Some(mut node) = marker.iter_mut().next() else {
        return;
    };
    // It points at the scientist on the isometric map; in first person
    // the eye is the scientist.
    // The station badge must not cover or intercept a picker row. It adds
    // no useful control while the player is already choosing an action.
    if rig.mode.is_ego() || matches!(desk.mode, Mode::Pick(..) | Mode::Compose) || desk.log_open {
        node.display = Display::None;
        return;
    }
    let at_outpost = seat
        .hello
        .as_ref()
        .zip(seat.latest.as_ref())
        .is_some_and(|(h, v)| {
            v.obs.agent.zone == Some(h.episode.outpost.zone_id)
                && v.obs
                    .agent
                    .location
                    .as_ref()
                    .is_some_and(|loc| loc.kind == "in_zone")
        });
    let p = if controls_live(&seat) && at_outpost {
        seat.hello
            .as_ref()
            .and_then(|h| replay.agent_position(h.seat as usize, replay.last_tick()))
    } else {
        None
    };
    let Some(p) = p else {
        node.display = Display::None;
        return;
    };
    let screen = to_screen(&window, &rig, p);
    node.display = Display::Flex;
    node.left =
        Val::Px((screen.x - 62.0).clamp(8.0, (window.width() - PANEL_WIDTH - 132.0).max(8.0)));
    let mut top = (screen.y - 110.0).clamp(
        48.0,
        (window.height() - SEAT_FOOTER_HEIGHT - 44.0).max(48.0),
    );
    if let Val::Px(left) = node.left {
        for (clock, at) in &clock {
            let factor = clock.inverse_scale_factor();
            let size = clock.size() * factor;
            let center = at.translation * factor;
            if left < center.x + size.x / 2.0 && left + 124.0 > center.x - size.x / 2.0 {
                top = top.max(center.y + size.y / 2.0 + 12.0);
            }
        }
    }
    node.top = Val::Px(top);
}

/// The fields of the composer in their card slots: the note always in the
/// last slot, the others from the top.
pub fn slot_fields(fields: &[Field]) -> [Option<Field>; COMPOSER_ROWS] {
    let mut out = [None; COMPOSER_ROWS];
    let mut i = 0;
    for f in fields {
        if *f == Field::Note {
            out[COMPOSER_ROWS - 1] = Some(*f);
        } else if i < COMPOSER_ROWS - 1 {
            out[i] = Some(*f);
            i += 1;
        }
    }
    out
}

/// The bar entry's label now, and whether it is enabled.
/// A key's look: dimmed when it cannot act, lit when it is armed (or, on
/// an open turn with nothing armed, Move, the key that answers first).
fn chip_look(chip: Chip, on: bool, seat: &SeatRes, desk: &Desk) -> UiButton {
    let lit = match chip {
        Chip::Start => on,
        Chip::Here => matches!(desk.mode, Mode::Pick(None, _)) && !desk.orders_open,
        Chip::Orders => matches!(desk.mode, Mode::Pick(None, _)) && desk.orders_open,
        Chip::Kind(k) => {
            matches!(
                (&desk.mode, k),
                (Mode::Target, ActionKind::Move) | (Mode::Ticks, ActionKind::WaitTicks)
            ) || (desk.mode == Mode::Compose
                && (k == ActionKind::Note)
                    == desk.composer.as_ref().is_some_and(|c| c.board.is_some())
                && matches!(k, ActionKind::Message | ActionKind::Note))
                || matches!(&desk.mode, Mode::Pick(Some(p), _) if *p == k)
                || (k == ActionKind::Move
                    && on
                    && desk.mode == Mode::Idle
                    && seat.open_turn().is_some())
        }
        Chip::Log => desk.log_open,
        Chip::Ping => desk
            .composer
            .as_ref()
            .is_some_and(|c| c.kind_name() == "ping"),
        _ => false,
    };
    UiButton {
        disabled: !on,
        active: lit,
    }
}

fn chip_state(chip: Chip, seat: &SeatRes, desk: &Desk) -> (String, bool) {
    let Some(hello) = seat.hello.as_ref() else {
        return (String::new(), false);
    };
    let turn = seat.open_turn();
    let obs = seat.latest.as_ref().map(|v| &v.obs);
    match chip {
        Chip::Ping => (
            "Ping".into(),
            composer::offered_kinds(hello).iter().any(|k| k == "ping")
                && Offer {
                    tools: &turn_tools(turn),
                    obs,
                    arm: &hello.arm,
                }
                .kind(ActionKind::Message)
                .is_ok(),
        ),
        Chip::Start => (
            "Start mission".into(),
            hello.controller.is_some() && turn_tools(turn).iter().any(|tool| tool == "start_game"),
        ),
        Chip::Here => (
            "Actions".into(),
            !super::desk::context_options(seat, hello, 0).is_empty(),
        ),
        Chip::Orders => (
            "Orders".into(),
            !super::desk::orders_options(seat, hello, 0).is_empty(),
        ),
        Chip::Kind(k) => {
            let tools = turn_tools(turn);
            let offer = Offer {
                tools: &tools,
                obs,
                arm: &hello.arm,
            };
            let label = match k {
                ActionKind::Move => "Move".into(),
                ActionKind::Gather => "Gather".into(),
                ActionKind::Process => "Process".into(),
                ActionKind::Deposit => "Deposit".into(),
                ActionKind::Repel => "Repel".into(),
                ActionKind::WaitTicks => "Wait a bit".into(),
                ActionKind::WaitDone => "Wait".into(),
                ActionKind::WaitMessage => "Wait for word".into(),
                ActionKind::Message => "Message".into(),
                ActionKind::Store => "Store".into(),
                ActionKind::Take => "Take".into(),
                ActionKind::Give => "Give".into(),
                ActionKind::Note => "Note".into(),
                ActionKind::Claim => "Claim".into(),
                ActionKind::Release => "Release".into(),
                ActionKind::ShareRoute => "Share".into(),
            };
            let queueable = turn.is_none() && seat.can_queue(k.tool()).is_ok();
            let on = if k.opt_in() {
                // A key of an opt-in mechanic follows the sim's own offer in
                // the newest view, on the turn and while the world runs: a
                // tool in the list alone never shows it.
                let all = all_tools(&hello.tools);
                turn.map_or(queueable, |_| true)
                    && Offer {
                        tools: if turn.is_some() { &tools } else { &all },
                        obs,
                        arm: &hello.arm,
                    }
                    .kind(k)
                    .is_ok()
            } else {
                k.in_arm(&hello.arm) && (offer.kind(k).is_ok() || queueable)
            };
            (label, on)
        }
        Chip::Cancel => (
            format!("Cancel {}/{}", seat.queue.len(), seat.queue_max()),
            !seat.queue.is_empty(),
        ),
        Chip::AutoWait => {
            let on = seat.auto_wait.unwrap_or(hello.arm.auto_wait_default);
            (format!("Auto {}", if on { "on" } else { "off" }), true)
        }
        Chip::Log => ("Sent".into(), !desk.sent.is_empty() || desk.log_open),
    }
}

/// A queued command as the panel lists it.
pub fn queue_words(
    i: usize,
    q: &SeatQueuedCommand,
    hello: Option<&thaw_protocol::seat::SeatHello>,
) -> String {
    let call = super::input::Call {
        tool: q.tool.clone(),
        arguments: q.arguments.clone(),
    };
    format!("{}. {}", i + 1, call.words(hello))
}

/// The lesson tutor where the expedition has one, else nothing.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
type LessonTutor = crate::expedition::lessons::Tutor;
#[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
#[derive(Resource)]
struct LessonTutor;
#[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
impl LessonTutor {
    fn card_up(&self) -> bool {
        false
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn draw_controls(
    (seat, local, tutor): (
        Res<SeatRes>,
        Option<Res<super::hud::LocalPanels>>,
        Option<Res<LessonTutor>>,
    ),
    desk: Res<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    time: Res<Time>,
    motion: Res<crate::ui::clock::Motion>,
    mut root: Query<&mut Visibility, With<ControlsRoot>>,
    mut preview: Query<&mut BorderColor, (With<PreviewCard>, Without<Chip>)>,
    mut chips: Query<(&Chip, &mut UiButton, Option<&mut Node>), With<PrimaryChip>>,
    mut extra_chips: Query<(&Chip, &mut UiButton), Without<PrimaryChip>>,
    mut chip_texts: Query<(&ChipLabel, &mut Text, &mut TextColor), Without<ChipKey>>,
    mut chip_keys: Query<(&ChipKey, &mut TextColor), Without<ChipLabel>>,
    mut chip_icons: Query<(&ChipIcon, &mut ImageNode), Without<Chip>>,
    mut boxes: Query<
        (
            &mut Node,
            AnyOf<(&PickRow, &QueueRow, &LogBox, &ComposerCard)>,
        ),
        (Without<Chip>, Without<ComposerSlot>),
    >,
    mut slots: Query<
        (
            &ComposerSlot,
            &mut BackgroundColor,
            &mut BorderColor,
            &mut Node,
        ),
        (
            Without<Chip>,
            Without<PreviewCard>,
            Without<PickRow>,
            Without<QueueRow>,
            Without<LogBox>,
            Without<ComposerCard>,
        ),
    >,
    mut texts: Query<
        (&ControlText, &mut Text, &mut TextColor),
        (Without<ChipLabel>, Without<ChipKey>),
    >,
) {
    let live = controls_live(&seat);
    for mut v in &mut root {
        let want = if live {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *v != want {
            *v = want;
        }
    }
    if !live {
        return;
    }
    let Some(hello) = seat.hello.as_ref() else {
        return;
    };
    // A still capture shows the last command's flash whatever the wait.
    let now = match desk.sent.last() {
        Some(sent) if *motion == crate::ui::clock::Motion::Still => sent.at,
        _ => time.elapsed_secs_f64(),
    };
    let preview_color = if desk.notice.is_some() {
        color::WARN
    } else if desk.mode != Mode::Idle {
        color::ACCENT
    } else {
        // A queued or sent command lights only its caption.
        crate::ui::tokens::glass::EDGE
    };
    for mut edge in &mut preview {
        let want = BorderColor::all(preview_color);
        if *edge != want {
            *edge = want;
        }
    }
    // Primary keys that cannot act now fold away, so the bar holds only
    // what the player can do (all show dimmed if none can).
    let any_on = chips.iter().any(|(c, ..)| chip_state(*c, &seat, &desk).1);
    for (chip, mut button, primary) in &mut chips {
        let (_, on) = chip_state(*chip, &seat, &desk);
        if let Some(mut node) = primary {
            let folds = matches!(*chip, Chip::Start | Chip::Orders)
                || matches!(*chip, Chip::Kind(k) if k.opt_in());
            let want = if on || (!any_on && !folds) {
                Display::Flex
            } else {
                Display::None
            };
            if node.display != want {
                node.display = want;
            }
        }
        let want = chip_look(*chip, on, &seat, &desk);
        if *button != want {
            *button = want;
        }
    }
    for (chip, mut button) in &mut extra_chips {
        let (_, on) = chip_state(*chip, &seat, &desk);
        let want = chip_look(*chip, on, &seat, &desk);
        if *button != want {
            *button = want;
        }
    }
    for (label, mut t, mut tc) in &mut chip_texts {
        let (words, on) = chip_state(label.0, &seat, &desk);
        let words = words.to_uppercase();
        if t.0 != words {
            t.0 = words;
        }
        tc.0 = if on { color::INK } else { color::INK_FAINT };
    }
    for (key, mut c) in &mut chip_keys {
        let (_, on) = chip_state(key.0, &seat, &desk);
        c.0 = if on { color::INK } else { color::INK_FAINT };
    }
    for (icon, mut image) in &mut chip_icons {
        let (_, on) = chip_state(icon.0, &seat, &desk);
        let tint = if on { color::INK } else { color::INK_FAINT };
        if image.color != tint {
            image.color = tint;
        }
    }
    let picks: Vec<String> = match &desk.mode {
        Mode::Pick(_, options) => options
            .iter()
            .enumerate()
            .map(|(i, (choice, label))| {
                let label = if local.is_some() {
                    field_choice(choice, label)
                } else {
                    label.as_str().into()
                };
                format!("{}   {label}", i + 1)
            })
            .collect(),
        _ => Vec::new(),
    };
    let composing = desk.mode == Mode::Compose && desk.composer.is_some();
    let log = if desk.log_open {
        // The desktop game's clock counts down, so a time of day means little.
        let now = local.as_ref().and(seat.latest.as_ref()).map(|v| v.obs.tick);
        desk.log_rows(seat.hello.as_ref(), now)
    } else {
        Vec::new()
    };
    for (mut node, (pick, queued, log_box, _card)) in &mut boxes {
        let on = match (pick, queued, log_box) {
            (Some(row), ..) => row.0 < picks.len(),
            (_, Some(row), _) => row.0 < seat.queue.len(),
            (_, _, Some(_)) => desk.log_open,
            _ => composing,
        };
        let want = if on { Display::Flex } else { Display::None };
        if node.display != want {
            node.display = want;
        }
    }
    let open = |r: u32| world.0.route_ok(r);
    let env = Env {
        speed: speed.0,
        route_open: &open,
        shift: false,
        key: true,
        now,
    };
    let (head, detail) = desk.preview(&seat, &env);
    // A lesson card speaks for itself; the start line would name a second key.
    let (head, mut detail) =
        if tutor.as_deref().is_some_and(|t| t.card_up()) && head.starts_with("START MISSION") {
            (String::new(), String::new())
        } else {
            (head, detail)
        };
    // The idle prompt is the caption alone; the keys' tooltips carry the how.
    if head == "CHOOSE AN ACTION" && (local.is_none() || desk.notice.is_none()) {
        detail.clear();
    }
    let flashing = desk.mode == Mode::Idle && desk.notice.is_none() && desk.flash(now).is_some();
    let (head, detail) = if local.is_some() {
        field_prompt(&desk, head, detail, flashing)
    } else {
        (head, detail)
    };
    let c = desk.composer.as_ref();
    let slots_now = c.map(|c| slot_fields(&c.fields())).unwrap_or_default();
    let focused = c.map(|c| c.focused());
    let left = seat
        .latest
        .as_ref()
        .and_then(|v| v.obs.available_actions.can_send_message.as_ref());
    let bandwidth = left.and_then(|s| s.bandwidth_remaining);
    // A team note has one row: the card folds the rows a message would use.
    let board = c.is_some_and(|c| c.board.is_some());
    for (slot, mut bg, mut bar, mut node) in &mut slots {
        let want = if (board || local.is_some()) && slots_now[slot.0].is_none() {
            Display::None
        } else {
            Display::Flex
        };
        if node.display != want {
            node.display = want;
        }
        let on = slots_now[slot.0].is_some() && slots_now[slot.0] == focused;
        bg.0 = if on {
            color::ICE.with_alpha(0.08)
        } else {
            Color::NONE
        };
        // The focused row: an ice bar at its left edge.
        let want = BorderColor::all(if on { color::ICE } else { Color::NONE });
        if *bar != want {
            *bar = want;
        }
    }
    for (which, mut t, mut tc) in &mut texts {
        let value = match *which {
            ControlText::Head => {
                if local.is_some() {
                    tc.0 = color::INK;
                    head.clone()
                } else {
                    tc.0 = if flashing { color::OK } else { color::ICE };
                    head.to_uppercase()
                }
            }
            ControlText::Detail => {
                tc.0 = if desk.notice.is_some() {
                    color::AMBER
                } else {
                    color::DIM
                };
                // Sentence case: "Added to the queue".
                let mut chars = detail.chars();
                chars
                    .next()
                    .map(|c| c.to_uppercase().chain(chars).collect())
                    .unwrap_or_default()
            }
            // "Up next: Move to Outpost (1 of 3)", then the rest in order.
            ControlText::Queue(0) => seat
                .queue
                .first()
                .map(|q| {
                    let words = queue_words(0, q, Some(hello));
                    let words = words.strip_prefix("1. ").unwrap_or(&words);
                    format!(
                        "Up next: {words} ({} of {})",
                        seat.queue.len(),
                        seat.queue_max()
                    )
                })
                .unwrap_or_default(),
            ControlText::Queue(i) => seat
                .queue
                .get(i)
                .map(|q| queue_words(i, q, Some(hello)))
                .unwrap_or_default(),
            ControlText::LogHead => {
                if log.is_empty() {
                    "SENT · NONE YET".into()
                } else {
                    "SENT".into()
                }
            }
            ControlText::Log(i) => {
                // The newest in ink, the older ones dim.
                tc.0 = if i == 0 { color::INK } else { color::DIM };
                log.get(i).cloned().unwrap_or_default()
            }
            ControlText::Pick(i) => {
                tc.0 = match &desk.mode {
                    Mode::Pick(_, options) => match options.get(i).map(|(choice, _)| choice) {
                        Some(super::desk::Choice::Unavailable(_)) | None => color::INK_FAINT,
                        Some(_) => color::INK,
                    },
                    _ => color::INK,
                };
                picks.get(i).cloned().unwrap_or_default()
            }
            ControlText::CardTitle if local.is_some() => {
                if board {
                    "Team note".into()
                } else {
                    "Crew radio".into()
                }
            }
            ControlText::CardTitle => {
                if c.is_some_and(|c| c.board.is_some()) {
                    "TEAM NOTE".into()
                } else {
                    "TEAM MESSAGE".into()
                }
            }
            ControlText::Label(i) => {
                tc.0 = if slots_now[i].is_some() && slots_now[i] == focused {
                    color::ICE
                } else {
                    color::DIM
                };
                slots_now[i]
                    .map(|f| {
                        // The focused row shows by its ice label and band.
                        f.label().to_string()
                    })
                    .unwrap_or_default()
            }
            ControlText::Value(i) => match (slots_now[i], c) {
                (Some(Field::Note), Some(c)) => {
                    let note = c.value(Field::Note, &hello.episode);
                    let shown = if cfg!(target_arch = "wasm32") {
                        String::new()
                    } else if Some(Field::Note) == focused {
                        format!("{note}|")
                    } else {
                        note
                    };
                    format!("{shown}   {} / {}", c.note.len(), c.note_limit())
                }
                (Some(f), Some(c)) => {
                    let v = c.value(f, &hello.episode);
                    if f.typed() && Some(f) == focused {
                        format!("{v}|")
                    } else if Some(f) == focused && c.arrows() {
                        format!("< {v} >")
                    } else {
                        v
                    }
                }
                _ => String::new(),
            },
            ControlText::Cost => c.map_or_else(String::new, |c| {
                if let Some((_, ttl)) = c.board {
                    return format!(
                        "Every teammate sees it · stays up {}",
                        crate::ui::words::span(ttl, crate::ui::words::DEFAULT_TICK_RATE)
                    );
                }
                left.map_or_else(
                    || {
                        if local.is_some() {
                            "Radio unavailable".to_owned()
                        } else {
                            "Takes your turn".to_owned()
                        }
                    },
                    |s| {
                        let names: Vec<String> = s
                            .agents_in_comm_range
                            .iter()
                            .map(|a| crate::ui::words::scientist_name(*a as usize))
                            .collect();
                        if local.is_some() {
                            if names.is_empty() {
                                "No one in range".to_owned()
                            } else {
                                format!("In range   {}", names.join(", "))
                            }
                        } else if names.is_empty() {
                            "Takes your turn · no one can hear it".to_string()
                        } else {
                            format!("Takes your turn · heard by {}", names.join(", "))
                        }
                    },
                )
            }),
            // "4 messages left": how many messages like this one the radio
            // can still carry.
            ControlText::CostChip => c.map_or_else(String::new, |c| {
                let cost = c.cost();
                if c.board.is_some() || cost == 0 {
                    return if local.is_some() {
                        String::new()
                    } else {
                        "No radio used".into()
                    };
                }
                match bandwidth {
                    Some(b) => match (b.max(0.0) / f64::from(cost)).floor() as u64 {
                        0 => "No messages left".into(),
                        1 => "1 message left".into(),
                        n => format!("{n} messages left"),
                    },
                    None => "Uses the radio".into(),
                }
            }),
            ControlText::Call => c.map_or_else(String::new, |c| {
                if c.board.is_some() {
                    return "Draft: your note on the team board, posted where you stand.".into();
                }
                format!(
                    "Draft: {} to {}.",
                    c.kind_name(),
                    c.value(Field::To, &hello.episode)
                )
            }),
            ControlText::Problems => {
                let p = c
                    .map(|c| {
                        c.current_problems(&super::desk::context(
                            hello,
                            seat.latest.as_ref().map(|v| &v.obs),
                            &env,
                        ))
                    })
                    .unwrap_or_default();
                tc.0 = if p.is_empty() {
                    palette::TEXT_FAINT
                } else {
                    palette::WARN
                };
                if local.is_some() && p.len() == 1 && p[0] == "a note needs text" {
                    "Tab to Note and type your message.".into()
                } else if p.is_empty() && board {
                    "Enter to post".into()
                } else if p.is_empty() {
                    "Enter to send".into()
                } else {
                    p.join("; ")
                }
            }
        };
        if t.0 != value {
            t.0 = value;
        }
    }
}

fn spawn_targets(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let ring = meshes.add(Annulus::new(ZONE_RADIUS + 5.0, ZONE_RADIUS + 6.5));
    let hover = meshes.add(Annulus::new(ZONE_RADIUS + 5.0, ZONE_RADIUS + 9.0));
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    let faint = materials.add(palette::OUTPOST.with_alpha(0.45));
    let bright = materials.add(palette::OK);
    let path = materials.add(palette::OK.with_alpha(0.85));
    for z in &replay.map.zones {
        commands.spawn((
            scope.clone(),
            TargetRing(z.id),
            Mesh2d(ring.clone()),
            MeshMaterial2d(faint.clone()),
            Transform::from_xyz(z.x, z.y, TARGET_Z),
            Visibility::Hidden,
            ScreenScaled,
            camera::Grows,
        ));
    }
    commands
        .spawn((
            scope.clone(),
            HoverRing,
            Transform::from_xyz(0.0, 0.0, TARGET_Z + 0.2),
            Visibility::Hidden,
            ScreenScaled,
        ))
        .with_children(|c| {
            c.spawn((Mesh2d(hover), MeshMaterial2d(bright), Transform::default()));
            c.spawn((
                HoverLabel,
                Text2d::new(""),
                label_font(12.0),
                TextColor(palette::OK),
                TextBackgroundColor(palette::BACKGROUND.with_alpha(0.85)),
                Anchor::BOTTOM_CENTER,
                Transform::from_xyz(0.0, ZONE_RADIUS + 14.0, 0.1),
            ));
        });
    for i in 0..QUEUE_ROWS {
        commands
            .spawn((
                scope.clone(),
                QueueMark(i),
                Transform::from_xyz(0.0, 0.0, TARGET_Z + 0.3),
                Visibility::Hidden,
                ScreenScaled,
            ))
            .with_children(|c| {
                // Art: a world marker, "NEXT" then "THEN", in ice capitals
                // with the markers' hard shadow; classic keeps its tag.
                let (words, color, back) = if palette::art() {
                    let w = if i == 0 { "NEXT" } else { "THEN" };
                    (w.to_string(), color::ICE, Color::NONE)
                } else {
                    (
                        format!(" Q{} ", i + 1),
                        palette::BACKGROUND,
                        palette::OUTPOST,
                    )
                };
                c.spawn((
                    QueueMarkLabel(i),
                    Text2d::new(words),
                    label_font(if palette::art() { 13.0 } else { 15.0 }),
                    bevy::text::LetterSpacing::Rem(if palette::art() { 0.14 } else { 0.0 }),
                    bevy::sprite::Text2dShadow {
                        offset: Vec2::new(1.0, -1.0),
                        color: if palette::art() {
                            Color::srgba(0.0, 0.0, 0.0, 0.85)
                        } else {
                            Color::NONE
                        },
                    },
                    TextColor(color),
                    TextBackgroundColor(back),
                    Anchor::CENTER,
                    Transform::from_xyz(0.0, 0.0, 0.1),
                ));
            });
    }
    for i in 0..PATH_SEGMENTS {
        commands.spawn((
            scope.clone(),
            PathSeg(i),
            Mesh2d(quad.clone()),
            MeshMaterial2d(path.clone()),
            Transform::default(),
            Visibility::Hidden,
            Segment {
                a: Vec2::ZERO,
                b: Vec2::ZERO,
                width: 4.0,
                z: TARGET_Z - 0.5,
            },
        ));
    }
}

/// The targeting marks: a ring on every zone in move mode, a bright ring
/// and the call a click would send on the zone under the cursor, the way
/// there along the routes, and a numbered marker beside the target of each
/// queued move.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn draw_targets(
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    world: Res<SeatWorldRes>,
    replay: Res<ReplayRes>,
    grow: Res<camera::Grow>,
    mut rings: Query<(&TargetRing, &mut Visibility), (Without<HoverRing>, Without<PathSeg>)>,
    mut hover: Query<(&mut Transform, &mut Visibility), (With<HoverRing>, Without<PathSeg>)>,
    mut label: Query<&mut Text2d, With<HoverLabel>>,
    mut segs: Query<(&PathSeg, &mut Segment, &mut Visibility), Without<HoverRing>>,
    mut marks: Query<
        (&QueueMark, &mut Transform, &mut Visibility),
        (Without<HoverRing>, Without<PathSeg>, Without<TargetRing>),
    >,
    mut mark_labels: Query<
        (&QueueMarkLabel, &mut Transform),
        (Without<QueueMark>, Without<HoverRing>),
    >,
) {
    let live = controls_live(&seat);
    let choosing = live && desk.mode == Mode::Target;
    let here = seat.latest.as_ref().and_then(|v| v.obs.agent.zone);
    let queued = match (live, seat.hello.as_ref()) {
        (true, Some(h)) => queue_marks(&seat.queue, &h.episode, here),
        _ => Vec::new(),
    };
    for (mark, mut t, mut v) in &mut marks {
        let at = queued
            .iter()
            .find(|(i, _, _)| *i == mark.0)
            .and_then(|(_, z, k)| {
                let zone = replay.map.zones.iter().find(|q| q.id == *z)?;
                Some((Vec2::new(zone.x, zone.y), *k))
            });
        set_vis(&mut v, at.is_some());
        if let Some((p, _)) = at
            && (t.translation.x != p.x || t.translation.y != p.y)
        {
            t.translation.x = p.x;
            t.translation.y = p.y;
        }
        let k = at.map_or(0, |(_, k)| k);
        for (l, mut lt) in &mut mark_labels {
            if l.0 == mark.0 {
                let off = mark_offset(k, grow.0);
                if lt.translation.x != off.x || lt.translation.y != off.y {
                    lt.translation.x = off.x;
                    lt.translation.y = off.y;
                }
            }
        }
    }
    for (ring, mut v) in &mut rings {
        set_vis(&mut v, choosing && Some(ring.0) != here);
    }
    let target = if live {
        desk.move_target().cloned()
    } else {
        None
    };
    let zone_at = |z: u32| {
        replay
            .map
            .zones
            .iter()
            .find(|q| q.id == z)
            .map(|q| Vec2::new(q.x, q.y))
    };
    // Where the ring goes: the zone, or the far end of a route.
    let (ring_at, call) = match &target {
        Some(g @ Gesture::MoveZone(z)) => (zone_at(*z), Some(g.call().words(seat.hello.as_ref()))),
        Some(g @ Gesture::MoveRoute(r)) => {
            let here = seat.latest.as_ref().and_then(|v| v.obs.agent.zone);
            let far = seat.hello.as_ref().and_then(|h| {
                h.episode.routes.iter().find(|q| q.route_id == *r).map(|q| {
                    if Some(q.zone_a) == here {
                        q.zone_b
                    } else {
                        q.zone_a
                    }
                })
            });
            (
                far.and_then(zone_at),
                Some(g.call().words(seat.hello.as_ref())),
            )
        }
        _ => (None, None),
    };
    for (mut t, mut v) in &mut hover {
        set_vis(&mut v, ring_at.is_some());
        if let Some(at) = ring_at {
            t.translation.x = at.x;
            t.translation.y = at.y;
        }
    }
    for mut l in &mut label {
        let want = call.clone().unwrap_or_default();
        if l.0 != want {
            l.0 = want;
        }
    }
    // The way: from the scientist along each route of the path.
    let mut points: Vec<Vec2> = Vec::new();
    if let (Some(g), Some(hello), Some(view)) = (&target, seat.hello.as_ref(), seat.latest.as_ref())
    {
        let open = |r: u32| world.0.route_ok(r);
        let routes = match g {
            Gesture::MoveZone(z) => super::input::way_to(&hello.episode, &view.obs, &open, *z)
                .map(|(_, r)| r)
                .unwrap_or_default(),
            Gesture::MoveRoute(r) => vec![*r],
            _ => Vec::new(),
        };
        if let Some(start) = replay.agent_position(hello.seat as usize, replay.last_tick()) {
            points.push(start);
        }
        let mut at = view.obs.agent.zone;
        for r in routes {
            let Some(q) = hello.episode.routes.iter().find(|q| q.route_id == r) else {
                continue;
            };
            let next = match at {
                Some(z) if z == q.zone_a => q.zone_b,
                Some(z) if z == q.zone_b => q.zone_a,
                // On a route: the zone it is heading for.
                _ => view
                    .obs
                    .agent
                    .location
                    .as_ref()
                    .and_then(|l| l.heading_to_zone)
                    .unwrap_or(q.zone_b),
            };
            if let Some(p) = zone_at(next) {
                points.push(p);
            }
            at = Some(next);
        }
    }
    for (seg, mut s, mut v) in &mut segs {
        match (points.get(seg.0), points.get(seg.0 + 1)) {
            (Some(a), Some(b)) => {
                if s.a != *a || s.b != *b {
                    s.a = *a;
                    s.b = *b;
                }
                set_vis(&mut v, true);
            }
            _ => set_vis(&mut v, false),
        }
    }
}

fn set_vis(v: &mut Visibility, on: bool) {
    let want = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *v != want {
        *v = want;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn field_prompt_suppresses_controller_echo_without_losing_refusals() {
        let mut desk = Desk::new();
        let (header, note) = field_prompt(&desk, "Sent: act".into(), String::new(), true);
        assert!(header.is_empty() && note.is_empty());
        desk.notice = Some("Route closed".into());
        let (_, note) = field_prompt(
            &desk,
            "CHOOSE AN ACTION".into(),
            "Route closed".into(),
            false,
        );
        assert_eq!(note, "Route closed");
    }

    #[test]
    fn the_far_shore_never_lights_gather_on_its_own() {
        let kind = |k| Chip::Kind(k);
        let at_the_pump = |c| {
            [
                kind(ActionKind::Gather),
                Chip::Orders,
                kind(ActionKind::Move),
            ]
            .contains(&c)
        };
        let gather = Some(kind(ActionKind::Gather));
        assert_eq!(suggest(None, false, at_the_pump), gather);
        assert_eq!(suggest(None, true, at_the_pump), None);
        assert_eq!(suggest(gather, true, at_the_pump), gather);
        assert_eq!(
            suggest(None, true, |c| c == Chip::Orders),
            Some(Chip::Orders)
        );
    }

    #[test]
    fn the_radio_form_names_the_arrows_only_where_they_change_something() {
        let mut hello = super::super::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::seat::SeatServerMessage::Hello(h) => Some(h),
                _ => None,
            })
            .unwrap();
        let mut note = |kinds: serde_json::Value| {
            let send = hello.tools.iter_mut().find(|t| t.name == "send_message");
            send.unwrap().parameters["properties"]["kind"]["enum"] = kinds;
            let mut desk = Desk::new();
            desk.mode = Mode::Compose;
            desk.composer = composer::Composer::open(&composer::Context {
                hello: &hello,
                obs: None,
                speed: None,
                route_open: &|_| true,
            });
            let told = |desk: &Desk| field_prompt(desk, String::new(), String::new(), false).1;
            let on_kind = told(&desk);
            desk.composer.as_mut().unwrap().field = 1;
            (on_kind, told(&desk))
        };
        let (with, without) = (
            "Tab selects a field. Arrows change it. Esc closes.",
            "Tab selects a field. Esc closes.",
        );
        let one = note(serde_json::json!(["note"]));
        assert_eq!((one.0.as_str(), one.1.as_str()), (without, with));
        let two = note(serde_json::json!(["note", "claim"]));
        assert_eq!(two.0, with);
    }

    #[test]
    fn local_actions_name_matching_loads_and_fit_the_quarantine_filing() {
        use super::super::desk::Choice;
        for slot in 0..2 {
            let choice = Choice::Do(Gesture::Process { slot, station: 0 });
            assert_eq!(
                field_choice(&choice, "process xenoflora sample x5 at the station"),
                format!("Process xenoflora sample x5 (slot {slot})")
            );
        }
        let filing = Choice::Do(Gesture::Quarantine(3));
        assert_eq!(
            field_choice(&filing, "quarantine Wegener (filing takes time)"),
            "File to isolate Wegener"
        );
        assert_eq!(field_choice(&filing, "Treat Wegener"), "Treat Wegener");
    }

    #[test]
    fn field_orders_keep_distinct_supply_destinations() {
        for (lane, caption) in [
            ("thermal", "Heat cell run"),
            ("power", "Fuel rod run"),
            ("biofilter", "Filter run"),
            ("new", "Other supplies"),
        ] {
            let choice = super::super::desk::Choice::Do(Gesture::Controller {
                tool: "standing_order".into(),
                arguments: serde_json::json!({"kind":"supply_trip","lane":lane}),
            });
            assert_eq!(field_choice(&choice, "Other supplies"), caption);
            let caught = format!("Supply{}", super::super::desk::CAUGHT);
            assert!(field_choice(&choice, &caught).ends_with(super::super::desk::CAUGHT));
            let cost = " (+12% exposure)";
            assert!(field_choice(&choice, &format!("Supply{cost}")).ends_with(cost));
        }
    }

    #[test]
    fn ping_ground_coordinates_round_trip_at_narrow_window_size() {
        let window = Window {
            resolution: bevy::window::WindowResolution::new(900, 507),
            ..default()
        };
        let mut rig = CameraRig::new(camera::CameraMode::Follow, 2.0, true);
        rig.center = Vec2::new(20.0, -30.0);
        rig.scale = 0.8;
        let point = Vec2::new(26.0, -32.0);
        let Intent::PingPoint { x, y } =
            ping_point_intent(&window, &rig, to_screen(&window, &rig, point))
        else {
            panic!("a point");
        };
        assert!((x - f64::from(point.x)).abs() < 0.001);
        assert!((y - f64::from(point.y)).abs() < 0.001);
        assert_eq!(key_intent(KeyCode::KeyQ), Some(Intent::QuickPing));
        assert_eq!(
            composer_intent(KeyCode::KeyQ, false, Some("q")),
            vec![Intent::Composer(composer::Key::Char('q'))]
        );
    }

    fn ready_keyboard_app() -> App {
        use thaw_protocol::seat::SeatController;
        let mut seat = SeatRes(super::super::state::SeatState::new(false));
        for message in super::super::fixtures::session() {
            seat.apply(message);
            if seat.open_turn().is_some() && seat.latest.is_some() {
                break;
            }
        }
        seat.hello.as_mut().unwrap().controller = Some(SeatController {
            name: "player".into(),
            scientists: vec![0],
        });
        let turn = seat.turns.values_mut().next_back().unwrap();
        turn.tools = vec!["start_game".into(), "select_scientist".into()];
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .init_resource::<ButtonInput<KeyCode>>()
            .add_message::<KeyboardInput>()
            .insert_resource(seat)
            .init_resource::<SeatDesk>()
            .init_resource::<SeatWorldRes>()
            .init_resource::<SeatSpeed>()
            .insert_resource(SeatLink::from_capture("ready", Vec::new()))
            .add_systems(Update, read_keys);
        app
    }

    /// The keys of the opt-in mechanics stay off the bar until the seat's
    /// own view offers them, and the real keyboard path then sends the
    /// model's call.
    #[test]
    fn opt_in_keys_follow_the_views_offer_and_send_through_the_keyboard() {
        let mut app = ready_keyboard_app();
        let desk = Desk::default();
        {
            let mut seat = app.world_mut().resource_mut::<SeatRes>();
            let tools: Vec<String> = ActionKind::OPT_IN
                .iter()
                .map(|k| k.tool().to_string())
                .collect();
            for name in &tools {
                seat.hello
                    .as_mut()
                    .unwrap()
                    .tools
                    .push(thaw_protocol::seat::SeatTool {
                        name: name.clone(),
                        description: String::new(),
                        parameters: serde_json::json!({}),
                    });
            }
            seat.turns.values_mut().next_back().unwrap().tools = tools;
        }
        // The tools alone show nothing: this view offers none of them.
        for kind in ActionKind::OPT_IN {
            let (_, on) = chip_state(Chip::Kind(kind), app.world().resource(), &desk);
            assert!(!on, "{kind:?} shows without the view's offer");
        }
        {
            let mut seat = app.world_mut().resource_mut::<SeatRes>();
            let aa = &mut seat.latest.as_mut().unwrap().obs.available_actions;
            aa.can_store_raw = vec![0];
            aa.can_set_team_marker = Some(thaw_protocol::wire::TeamMarkerInfo {
                ttl_ticks: 600,
                max_text_bytes: 64,
            });
        }
        let shown: Vec<ActionKind> = ActionKind::OPT_IN
            .into_iter()
            .filter(|k| chip_state(Chip::Kind(*k), app.world().resource(), &desk).1)
            .collect();
        assert_eq!(shown, vec![ActionKind::Store, ActionKind::Note]);
        assert_eq!(chip_words(Chip::Kind(ActionKind::ShareRoute)).0, "Share");
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyS);
        app.update();
        let sent = &app.world().resource::<SeatDesk>().sent;
        assert_eq!(sent.len(), 1);
        assert_eq!(sent[0].call.tool, "store_raw");
        assert_eq!(sent[0].call.arguments, serde_json::json!({"slot": 0}));
        assert_eq!(sent[0].source, "key");
    }

    #[test]
    fn destination_digits_keep_order_and_repetition_in_one_frame() {
        let mut app = ready_keyboard_app();
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Target;
        for (key_code, text) in [
            (KeyCode::Digit1, "1"),
            (KeyCode::Digit1, "1"),
            (KeyCode::Digit4, "4"),
        ] {
            app.world_mut().write_message(KeyboardInput {
                key_code,
                logical_key: bevy::input::keyboard::Key::Character(text.into()),
                text: Some(text.into()),
                state: ButtonState::Pressed,
                repeat: false,
                window: Entity::PLACEHOLDER,
            });
        }
        app.update();
        assert_eq!(app.world().resource::<SeatDesk>().zone_entry, "114");
    }

    #[test]
    fn ready_enter_uses_the_real_keyboard_system() {
        let mut app = ready_keyboard_app();
        assert!(chip_state(Chip::Start, app.world().resource(), &Desk::default()).1);
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::Enter);
        app.update();
        let sent = &app.world().resource::<SeatDesk>().sent;
        assert_eq!(sent.len(), 1);
        assert_eq!(sent[0].call.tool, "start_game");
        assert!(!chip_state(Chip::Start, app.world().resource(), &Desk::default()).1);
        // A second Enter cannot start the same offered turn twice.
        app.update();
        assert_eq!(app.world().resource::<SeatDesk>().sent.len(), 1);
    }

    #[test]
    fn focused_button_enter_sends_only_the_button_action() {
        use bevy::input_focus::{InputDispatchPlugin, InputFocus, InputFocusPlugin};
        let mut app = ready_keyboard_app();
        app.add_plugins((
            bevy::input::InputPlugin,
            InputFocusPlugin,
            InputDispatchPlugin,
            crate::ui::interaction::InteractionPlugin,
        ))
        .add_systems(Update, chip_clicks.after(read_keys));
        let window = app
            .world_mut()
            .spawn((Window::default(), PrimaryWindow))
            .id();
        let button = app
            .world_mut()
            .spawn((
                Chip::Start,
                UiButton::default(),
                crate::ui::interaction::ControlButton,
            ))
            .id();
        app.insert_resource(InputFocus::from_entity(button));
        app.world_mut().write_message(KeyboardInput {
            key_code: KeyCode::Enter,
            logical_key: bevy::input::keyboard::Key::Enter,
            text: None,
            state: ButtonState::Pressed,
            repeat: false,
            window,
        });
        app.update();
        let sent = &app.world().resource::<SeatDesk>().sent;
        assert_eq!(sent.len(), 1);
        assert_eq!(sent[0].call.tool, "start_game");
        assert_eq!(
            sent[0].source, "click",
            "raw Enter must not also confirm the seat"
        );
        app.update();
        assert_eq!(app.world().resource::<SeatDesk>().sent.len(), 1);
    }

    #[test]
    fn modal_screens_consume_keyboard_events_without_sending_actions() {
        let mut app = ready_keyboard_app();
        app.insert_resource(crate::ui::screens::Screen::Paused);
        app.world_mut().write_message(KeyboardInput {
            key_code: KeyCode::Enter,
            logical_key: bevy::input::keyboard::Key::Enter,
            text: None,
            state: ButtonState::Pressed,
            repeat: false,
            window: Entity::PLACEHOLDER,
        });
        app.update();
        assert!(app.world().resource::<SeatDesk>().sent.is_empty());
        app.insert_resource(crate::ui::screens::Screen::Play);
        app.update();
        assert!(app.world().resource::<SeatDesk>().sent.is_empty());
    }

    #[test]
    fn start_button_works_with_the_context_menu_open() {
        let mut app = ready_keyboard_app();
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Pick(None, Vec::new());
        app.world_mut()
            .spawn((Chip::Start, UiButton::default(), UiInteraction::Pressed));
        app.add_systems(Update, chip_clicks);
        app.update();
        let sent = &app.world().resource::<SeatDesk>().sent;
        assert_eq!(sent.len(), 1);
        assert_eq!(sent[0].call.tool, "start_game");
        assert_eq!(sent[0].source, "click");
    }

    #[test]
    fn choosing_an_action_hides_the_overlapping_station_badge() {
        let mut app = ready_keyboard_app();
        app.insert_resource(CameraRig::new(camera::CameraMode::Scene, 2.7, true))
            .insert_resource(ReplayRes(crate::replay::Replay {
                frames: vec![crate::replay::Frame {
                    tick: 1,
                    agents: vec![crate::replay::AgentFrame {
                        x: Some(0.0),
                        y: Some(0.0),
                        ..default()
                    }],
                    ..default()
                }],
                ..default()
            }))
            .add_systems(Update, place_self_marker);
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        let badge = app.world_mut().spawn((SelfMarker, Node::default())).id();
        app.update();
        assert_eq!(
            app.world().get::<Node>(badge).unwrap().display,
            Display::Flex
        );
        for mode in [Mode::Pick(None, Vec::new()), Mode::Compose] {
            app.world_mut().resource_mut::<SeatDesk>().mode = mode;
            app.update();
            assert_eq!(
                app.world().get::<Node>(badge).unwrap().display,
                Display::None
            );
        }
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Idle;
        app.update();
        assert_eq!(
            app.world().get::<Node>(badge).unwrap().display,
            Display::Flex
        );
    }

    /// The view key switches first person and the isometric seat camera
    /// both ways, turns the map's clicks off and on with it, and is text
    /// in the composer.
    #[test]
    fn the_view_key_toggles_first_person() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .init_resource::<ButtonInput<KeyCode>>()
            .init_resource::<SeatDesk>()
            .add_message::<KeyboardInput>()
            .insert_resource(CameraRig::new(camera::CameraMode::Follow, 2.0, false))
            .add_systems(Update, toggle_view);
        let press = |app: &mut App| {
            let mut keys = app.world_mut().resource_mut::<ButtonInput<KeyCode>>();
            keys.clear();
            keys.release(VIEW_KEY);
            keys.press(VIEW_KEY);
            app.update();
        };
        let mode = |app: &App| app.world().resource::<CameraRig>().mode;
        let map_off = |app: &App| app.world().resource::<SeatDesk>().map_off;
        app.update();
        assert!(!map_off(&app));
        press(&mut app);
        assert_eq!(mode(&app), camera::CameraMode::Ego);
        assert!(map_off(&app));
        press(&mut app);
        assert_eq!(mode(&app), camera::CameraMode::Follow);
        assert!(!map_off(&app));
        // Typing a message: V is a letter, not the view key.
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Compose;
        press(&mut app);
        assert_eq!(mode(&app), camera::CameraMode::Follow);
        assert_eq!(key_intent(VIEW_KEY), None, "the view key is no command");
        assert!(map_clicks(camera::CameraMode::Follow));
        assert!(map_clicks(camera::CameraMode::Scene));
        assert!(!map_clicks(camera::CameraMode::Ego));
    }

    #[test]
    fn view_changes_use_ordered_keyboard_events_even_after_focus_state_clears() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .init_resource::<ButtonInput<KeyCode>>()
            .init_resource::<SeatDesk>()
            .add_message::<KeyboardInput>()
            .insert_resource(CameraRig::new(camera::CameraMode::Follow, 2.0, false))
            .add_systems(Update, toggle_view);
        for _ in 0..2 {
            app.world_mut().write_message(KeyboardInput {
                key_code: VIEW_KEY,
                logical_key: bevy::input::keyboard::Key::Character("v".into()),
                text: Some("v".into()),
                state: ButtonState::Pressed,
                repeat: false,
                window: Entity::PLACEHOLDER,
            });
            app.update();
        }
        assert_eq!(
            app.world().resource::<CameraRig>().mode,
            camera::CameraMode::Follow
        );
        assert!(!app.world().resource::<SeatDesk>().map_off);
    }

    /// A click on a zone moves there on the isometric map, and the same
    /// click does nothing in first person: no command, no hover.
    #[test]
    fn first_person_takes_no_map_clicks() {
        use bevy::window::WindowResolution;
        let msgs = super::super::fixtures::session();
        // The session up to the first turn the seat can answer.
        let mut probe = super::super::state::SeatState::new(false);
        let cut = msgs
            .iter()
            .position(|m| {
                probe.apply(m.clone());
                probe.open_turn().is_some() && probe.latest.is_some()
            })
            .expect("a turn to answer");
        let run = |mode: camera::CameraMode, ui_button: bool| {
            let mut app = App::new();
            app.add_plugins((MinimalPlugins, bevy::state::app::StatesPlugin))
                .init_state::<ViewState>()
                .insert_resource(ReplayRes::default())
                .insert_resource(SeatLink::from_capture("test", msgs[..=cut].to_vec()))
                .insert_resource(SeatRes(super::super::state::SeatState::new(false)))
                .init_resource::<SeatWorldRes>()
                .init_resource::<super::super::model::SeatFrames>()
                .init_resource::<crate::focus::Focus>()
                .init_resource::<SeatDesk>()
                .init_resource::<SeatSpeed>()
                .init_resource::<ButtonInput<KeyCode>>()
                .init_resource::<ButtonInput<MouseButton>>()
                .init_resource::<Touches>()
                .insert_resource(camera::Grow(1.0))
                .insert_resource(CameraRig::new(mode, 2.0, true))
                .add_systems(Update, super::super::ingest)
                .add_systems(PostUpdate, map_pointer);
            app.world_mut().spawn((
                Window {
                    resolution: WindowResolution::new(1440, 860),
                    ..default()
                },
                PrimaryWindow,
            ));
            app.update();
            // The zone farthest from the seat's scientist sits under the
            // window's middle, where the cursor is.
            let (zone, at) = {
                let world = app.world();
                let replay = world.resource::<ReplayRes>();
                let seat = world.resource::<SeatRes>();
                let k = seat.hello.as_ref().unwrap().seat as usize;
                let me = replay.agent_position(k, replay.last_tick()).unwrap();
                replay
                    .map
                    .zones
                    .iter()
                    .map(|z| (z.id, Vec2::new(z.x, z.y)))
                    .max_by(|a, b| a.1.distance(me).total_cmp(&b.1.distance(me)))
                    .unwrap()
            };
            {
                let mut rig = app.world_mut().resource_mut::<CameraRig>();
                rig.center = at;
                rig.scale = 1.0;
            }
            let mut window = app
                .world_mut()
                .query_filtered::<&mut Window, With<PrimaryWindow>>()
                .single_mut(app.world_mut())
                .unwrap();
            window.set_cursor_position(Some(Vec2::new(720.0, 430.0)));
            let button = ui_button.then(|| {
                app.world_mut()
                    .spawn((ControlButton, PickRow(0), UiInteraction::Pressed))
                    .id()
            });
            let mut mouse = app.world_mut().resource_mut::<ButtonInput<MouseButton>>();
            mouse.press(MouseButton::Left);
            app.update();
            let hover = app.world().resource::<SeatDesk>().hover.clone();
            // The UI action closes its menu before the physical release.
            if let Some(button) = button {
                app.world_mut().despawn(button);
            }
            let mut mouse = app.world_mut().resource_mut::<ButtonInput<MouseButton>>();
            mouse.clear();
            mouse.release(MouseButton::Left);
            app.update();
            let desk = app.world().resource::<SeatDesk>();
            (zone, hover, desk.sent.len())
        };
        let (zone, hover, sent) = run(camera::CameraMode::Follow, false);
        assert_eq!(hover, Some(Gesture::MoveZone(zone)));
        assert_eq!(sent, 1, "the isometric map moves on a click");
        let (_, hover, sent) = run(camera::CameraMode::Ego, false);
        assert_eq!(hover, None);
        assert_eq!(sent, 0, "first person sends nothing on a map click");
        let (_, hover, sent) = run(camera::CameraMode::Follow, true);
        assert_eq!(hover, None);
        assert_eq!(
            sent, 0,
            "a closing menu button must not also move on release"
        );
    }

    #[test]
    fn a_trail_is_offered_only_from_the_site_the_scientist_stands_at() {
        let trail = |route_id, zone_a, zone_b| -> SeatRoute {
            serde_json::from_value(serde_json::json!({
                "route_id": route_id, "zone_a": zone_a, "zone_b": zone_b,
                "length": 100.0, "initial_terrain": "frozen", "initial_traversable": true,
            }))
            .unwrap()
        };
        let trails = [trail(1, 100, 107), trail(2, 100, 121), trail(3, 107, 142)];
        assert_eq!(trails_from(&trails, Some(100)), BTreeSet::from([1, 2]));
        assert_eq!(trails_from(&trails, Some(142)), BTreeSet::from([3]));
        // On a trail the scientist stands at no site.
        assert!(trails_from(&trails, None).is_empty());
    }

    #[test]
    fn a_pointer_left_lying_on_the_map_stops_pointing() {
        let mut moved = None;
        let at = Some(Vec2::new(640.0, 300.0));
        assert!(!at_rest(&mut moved, at, 10.0));
        assert!(!at_rest(&mut moved, at, 10.0 + HOVER_REST_S * 0.9));
        assert!(at_rest(&mut moved, at, 10.1 + HOVER_REST_S));
        assert!(!at_rest(&mut moved, Some(Vec2::new(641.0, 300.0)), 20.0));
        assert!(!at_rest(&mut moved, None, 40.0), "off the window");
    }

    /// Every action has a key, and each key maps to its action.
    #[test]
    fn every_action_has_a_key() {
        for k in ActionKind::ALL {
            let code = match Chip::Kind(k).key() {
                "M" => KeyCode::KeyM,
                "G" => KeyCode::KeyG,
                "P" => KeyCode::KeyP,
                "D" => KeyCode::KeyD,
                "R" => KeyCode::KeyR,
                "W" => KeyCode::KeyW,
                "E" => KeyCode::KeyE,
                "T" => KeyCode::KeyT,
                "C" => KeyCode::KeyC,
                "S" => KeyCode::KeyS,
                "K" => KeyCode::KeyK,
                "U" => KeyCode::KeyU,
                "N" => KeyCode::KeyN,
                "/" => KeyCode::Slash,
                "\\" => KeyCode::Backslash,
                ";" => KeyCode::Semicolon,
                other => panic!("no key code for {other}"),
            };
            assert_eq!(key_intent(code), Some(Intent::Open(k)), "{k:?}");
            // The script's letter is the same key.
            assert_eq!(
                script_step(&Chip::Kind(k).key().to_ascii_lowercase()).0,
                vec![Intent::Open(k)]
            );
        }
        assert_eq!(key_intent(KeyCode::KeyQ), Some(Intent::QuickPing));
        assert_eq!(key_intent(KeyCode::KeyX), Some(Intent::CancelQueued(None)));
        assert_eq!(key_intent(KeyCode::KeyH), Some(Intent::ToggleLog));
        assert_eq!(key_intent(KeyCode::KeyA), Some(Intent::AutoWait));
        assert_eq!(key_intent(KeyCode::KeyI), Some(Intent::Interrupt));
        assert_eq!(key_intent(KeyCode::Enter), Some(Intent::Confirm));
        assert_eq!(key_intent(KeyCode::Escape), Some(Intent::Cancel));
        assert_eq!(key_intent(KeyCode::Digit7), Some(Intent::Digit('7')));
        // The keys the seat view already uses stay theirs.
        for code in [
            KeyCode::KeyZ,
            KeyCode::Space,
            KeyCode::KeyL,
            KeyCode::ArrowLeft,
            KeyCode::ArrowRight,
            KeyCode::Home,
            KeyCode::End,
        ] {
            assert_eq!(key_intent(code), None, "{code:?}");
        }
    }

    #[test]
    fn composer_keys_edit_and_type() {
        use composer::Key;
        assert_eq!(
            composer_intent(KeyCode::Tab, false, None),
            vec![Intent::Composer(Key::Next)]
        );
        assert_eq!(
            composer_intent(KeyCode::Tab, true, None),
            vec![Intent::Composer(Key::Prev)]
        );
        assert_eq!(
            composer_intent(KeyCode::KeyM, false, Some("m")),
            vec![Intent::Composer(Key::Char('m'))]
        );
        assert_eq!(
            composer_intent(KeyCode::Enter, false, Some("\r")),
            vec![Intent::Confirm]
        );
        assert_eq!(
            composer_intent(KeyCode::Escape, false, None),
            vec![Intent::Cancel]
        );
    }

    #[test]
    fn a_click_finds_the_zone_then_the_route() {
        let zones = [(0, Vec2::new(100.0, 100.0)), (1, Vec2::new(300.0, 100.0))];
        let routes = [(7, Vec2::new(100.0, 100.0), Vec2::new(300.0, 100.0))];
        let markers = [(5, Vec2::new(600.0, 20.0))];
        assert_eq!(
            hit(&zones, &routes, &markers, Vec2::new(110.0, 105.0), 1.0),
            Some(Gesture::MoveZone(0))
        );
        assert_eq!(
            hit(&zones, &routes, &markers, Vec2::new(200.0, 104.0), 1.0),
            Some(Gesture::MoveRoute(7))
        );
        assert_eq!(
            hit(&zones, &routes, &markers, Vec2::new(598.0, 22.0), 1.0),
            Some(Gesture::MoveZone(5))
        );
        assert_eq!(
            hit(&zones, &routes, &markers, Vec2::new(200.0, 160.0), 1.0),
            None
        );
    }

    #[test]
    fn script_steps_are_the_keys_and_clicks() {
        assert_eq!(
            script_step("M"),
            (vec![Intent::Open(ActionKind::Move)], false, None)
        );
        assert_eq!(
            script_step("shift+zone=3"),
            (vec![Intent::Zone(3)], true, None)
        );
        assert_eq!(script_step("hover=2"), (vec![], false, Some(2)));
        assert_eq!(kind_named("move"), Some(ActionKind::Move));
        assert_eq!(kind_named("Wait"), Some(ActionKind::WaitDone));
        assert_eq!(kind_named("nope"), None);
        assert_eq!(
            script_step("text=a_b"),
            (
                vec![
                    Intent::Composer(composer::Key::Char('a')),
                    Intent::Composer(composer::Key::Char(' ')),
                    Intent::Composer(composer::Key::Char('b'))
                ],
                false,
                None
            )
        );
        assert_eq!(script_step("here").0, vec![Intent::Here]);
        assert_eq!(script_step("rclick=4").0, vec![Intent::RightZone(4)]);
        assert_eq!(
            script_step("shift+x"),
            (vec![Intent::CancelQueued(None)], true, None)
        );
        assert_eq!(script_step("enter").0, vec![Intent::Confirm]);
        assert_eq!(script_step("4").0, vec![Intent::Digit('4')]);
        assert_eq!(script_step("o").0, vec![Intent::Orders]);
        assert_eq!(held_until("tick=1800"), Some(1800));
        assert_eq!(held_until("m"), None);
    }

    #[test]
    fn a_click_on_the_map_acts_at_once() {
        // Left and right on a zone or a route move; left on the scientist
        // lists its actions and right gathers; right on a queued move's
        // marker cancels it, and left on it does nothing.
        let zone = MapHit::Target(Gesture::MoveZone(3));
        let route = MapHit::Target(Gesture::MoveRoute(7));
        assert_eq!(click_intent(&zone, false), Some(Intent::Zone(3)));
        assert_eq!(click_intent(&zone, true), Some(Intent::RightZone(3)));
        assert_eq!(click_intent(&route, false), Some(Intent::Route(7)));
        assert_eq!(click_intent(&route, true), Some(Intent::Route(7)));
        assert_eq!(click_intent(&MapHit::Scientist, false), Some(Intent::Here));
        assert_eq!(
            click_intent(&MapHit::Scientist, true),
            Some(Intent::Open(ActionKind::Gather))
        );
        assert_eq!(
            click_intent(&MapHit::Mark(1), true),
            Some(Intent::CancelQueued(Some(1)))
        );
        assert_eq!(click_intent(&MapHit::Mark(1), false), None);
    }

    #[test]
    fn a_click_while_choosing_a_destination_never_gathers() {
        let own = MapHit::Scientist;
        for right in [false, true] {
            assert_eq!(map_intent(None, right, &Mode::Target), Some(Intent::Missed));
            assert_eq!(map_intent(None, right, &Mode::Idle), None);
        }
        assert_eq!(
            map_intent(Some(&own), true, &Mode::Target),
            Some(Intent::Missed)
        );
        assert_eq!(
            map_intent(Some(&own), true, &Mode::Idle),
            Some(Intent::Open(ActionKind::Gather))
        );
    }

    #[test]
    fn each_queued_move_has_a_marker_beside_its_zone() {
        use serde_json::json;
        use thaw_protocol::seat::SeatServerMessage;
        let episode = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                SeatServerMessage::Hello(h) => Some(h.episode),
                _ => None,
            })
            .unwrap();
        let route = episode
            .routes
            .iter()
            .find(|r| r.zone_a == 0 || r.zone_b == 0)
            .unwrap();
        let far = if route.zone_a == 0 {
            route.zone_b
        } else {
            route.zone_a
        };
        let q = |tool: &str, args: serde_json::Value| SeatQueuedCommand {
            tool: tool.into(),
            arguments: args,
            source: "click".into(),
        };
        let queue = [
            q("move_to", json!({"target_zone": far})),
            q("gather", json!({"resource_node": 9})),
            q("move_to", json!({"target_route": route.route_id})),
        ];
        // The gather has no marker; two moves to one zone sit side by side.
        assert_eq!(
            queue_marks(&queue, &episode, Some(0)),
            vec![(0, far, 0), (2, far, 1)]
        );
        assert!(mark_offset(0, 1.0).x > ZONE_RADIUS);
        assert_eq!(mark_offset(1, 1.0).x - mark_offset(0, 1.0).x, MARK_STEP_PX);
        assert_eq!(queue_words(1, &queue[1], None), "2. Gather");
    }

    #[test]
    fn the_note_sits_in_the_last_slot() {
        let s = slot_fields(&composer::fields("claim"));
        assert_eq!(s[COMPOSER_ROWS - 1], Some(Field::Note));
        assert_eq!(s[0], Some(Field::Kind));
        let s = slot_fields(&composer::fields("note"));
        assert_eq!(
            s,
            [
                Some(Field::Kind),
                Some(Field::To),
                None,
                None,
                None,
                Some(Field::Note)
            ]
        );
    }

    #[test]
    fn a_narrow_action_popup_keeps_the_scientist_card_visible() {
        let mut app = App::new();
        app.insert_resource(UiScale(1.0))
            .insert_resource(SeatRes(super::super::state::SeatState::new(false)))
            .init_resource::<SeatDesk>()
            .add_systems(Update, layout_controls);
        app.world_mut().resource_mut::<SeatDesk>().log_open = true;
        app.world_mut().spawn((
            Window {
                resolution: (900, 507).into(),
                ..default()
            },
            PrimaryWindow,
        ));
        app.world_mut().spawn((
            ActionBar,
            Node::default(),
            UiTransform::default(),
            ComputedNode {
                size: Vec2::new(500.0, 74.0),
                ..default()
            },
        ));
        app.world_mut().spawn((
            super::super::hud::ScientistCard,
            Node {
                top: Val::Px(10.0),
                ..default()
            },
            ComputedNode {
                size: Vec2::new(199.0, 128.0),
                ..default()
            },
        ));
        app.world_mut().spawn((
            super::super::hud::CommsPanel,
            Node {
                bottom: Val::Px(108.0),
                ..default()
            },
            ComputedNode {
                size: Vec2::new(232.0, 219.0),
                ..default()
            },
        ));
        let popup = app
            .world_mut()
            .spawn((
                PreviewCard,
                Node::default(),
                UiTransform::default(),
                ComputedNode {
                    size: Vec2::new(232.0, 108.0),
                    ..default()
                },
            ))
            .id();
        let composer = app
            .world_mut()
            .spawn((
                ComposerCard,
                Node::default(),
                UiTransform::default(),
                ComputedNode {
                    size: Vec2::new(300.0, 286.0),
                    ..default()
                },
            ))
            .id();
        app.update();
        let node = app.world().get::<Node>(popup).unwrap();
        let (Val::Px(left), Val::Px(bottom)) = (node.left, node.bottom) else {
            panic!("popup must have a measured dock");
        };
        let top = 507.0 - bottom - 108.0;
        assert!(
            left >= 209.0 || top >= 138.0 + space::MD,
            "the popup must not obscure the scientist's status"
        );
        app.world_mut().resource_mut::<SeatDesk>().mode = Mode::Compose;
        app.update();
        let node = app.world().get::<Node>(composer).unwrap();
        let (Val::Px(left), Val::Px(bottom)) = (node.left, node.bottom) else {
            panic!("composer dock");
        };
        let top = 507.0 - bottom - 286.0;
        assert!(
            left >= 209.0 || top >= 138.0 + space::MD,
            "composer clears scientist card"
        );
        assert!(
            top >= space::EDGE_COMPACT && bottom >= 74.0 + space::MD,
            "composer stays on screen above commands"
        );
    }
}

/// Opt-in, read-only UI inspection for the real-input selfplay loop.
/// Protects control discoverability, mouse targeting, and capture freshness.
/// The displayed location comes from this seat's replay, never spectator state.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct PlayerProbe;

#[derive(Resource, Default)]
pub struct UiProbe(pub bool);

fn place_browser_sound(
    desk: Res<SeatDesk>,
    window: Single<&Window, With<PrimaryWindow>>,
    menu: Query<(&ComputedNode, &UiGlobalTransform, &InheritedVisibility), With<PreviewCard>>,
) {
    crate::audio::place_menu(picker_bounds(&desk, &window, &menu).unwrap_or([0.0; 4]));
}

fn picker_bounds(
    desk: &SeatDesk,
    window: &Window,
    menu: &Query<(&ComputedNode, &UiGlobalTransform, &InheritedVisibility), With<PreviewCard>>,
) -> Option<[f32; 4]> {
    if matches!(desk.mode, Mode::Pick(..)) {
        menu.iter().find_map(|(node, at, visible)| {
            (visible.get() && node.size().min_element() > 0.0).then(|| {
                let scale = window.scale_factor().max(0.1);
                let size = node.size() / scale;
                let center = at.translation / scale;
                [
                    center.x - size.x / 2.0,
                    center.y - size.y / 2.0,
                    size.x,
                    size.y,
                ]
                .map(|v| v.round())
            })
        })
    } else {
        None
    }
}

type PanelBounds = (
    Option<&'static SelfMarker>,
    Option<&'static super::hud::TurnCapsule>,
    Option<&'static crate::ui::minimap::MinimapCanvas>,
    Option<&'static super::hud::ScientistCard>,
    Option<&'static super::hud::CommsPanel>,
    &'static ComputedNode,
    &'static UiGlobalTransform,
    &'static InheritedVisibility,
);

type ComposerBounds = (
    Option<&'static ComposerCard>,
    Option<&'static ComposerSlot>,
    &'static ComputedNode,
    &'static UiGlobalTransform,
    &'static InheritedVisibility,
);
type ComposerProbe<'w, 's> =
    Query<'w, 's, ComposerBounds, Or<(With<ComposerCard>, With<ComposerSlot>)>>;

#[derive(SystemParam)]
struct DisplayProbe<'w, 's> {
    replay: Res<'w, ReplayRes>,
    playback: Option<Res<'w, crate::playback::Playback>>,
    camera: Query<'w, 's, &'static Transform, With<camera::IsoCamera>>,
    projection: Query<'w, 's, (&'static Camera, &'static GlobalTransform), With<camera::IsoCamera>>,
    actors: Query<
        'w,
        's,
        (
            Entity,
            &'static crate::art::iso_world::IsoAgent,
            &'static GlobalTransform,
        ),
    >,
    shells: Query<'w, 's, (Entity, &'static ChildOf), With<crate::art::iso_world::RigAnimation>>,
    children: Query<'w, 's, &'static Children>,
    model_meshes: Query<'w, 's, (&'static Mesh3d, &'static InheritedVisibility)>,
    meshes: Res<'w, Assets<Mesh>>,
    readiness: Res<'w, crate::art::player_readiness::PlayerReadiness>,
    warmup: Option<Res<'w, super::hud::ViewWarmup>>,
    panels: Query<'w, 's, PanelBounds>,
    composer: ComposerProbe<'w, 's>,
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn log_visible_controls(
    probe: Res<UiProbe>,
    window: Single<&Window, With<PrimaryWindow>>,
    nodes: Query<(
        Option<&Chip>,
        Option<&PickRow>,
        Option<&widgets::HexKey>,
        Option<&super::hud::TeamCard>,
        &ComputedNode,
        &UiGlobalTransform,
        &InheritedVisibility,
        Option<&UiButton>,
    )>,
    labels: Query<(&ControlText, &Text)>,
    chip_labels: Query<(&ChipLabel, &Text)>,
    hud_labels: Query<(&super::hud::SeatText, &Text)>,
    texts: Query<&Text>,
    counters: Query<(&super::hud::SeatText, &crate::ui::tween::CountUp)>,
    desk: Res<SeatDesk>,
    rig: Res<CameraRig>,
    seat: Res<SeatRes>,
    display: DisplayProbe,
    ended: Query<
        (&InheritedVisibility, &ComputedNode, &UiGlobalTransform),
        With<super::hud::EndPanel>,
    >,
    menu: Query<(&ComputedNode, &UiGlobalTransform, &InheritedVisibility), With<PreviewCard>>,
    screen: Option<Res<crate::ui::screens::Screen>>,
    mut previous: Local<String>,
) {
    if !probe.0 {
        return;
    }
    let playing = screen.is_none_or(|s| *s == crate::ui::screens::Screen::Play);
    let mut buttons = Vec::new();
    if playing {
        for (chip, row, hex, crew, node, at, visible, button) in &nodes {
            if !visible.get() || node.size().min_element() <= 0.0 {
                continue;
            }
            let (key, label, enabled) = if let Some(chip) = chip {
                let text = if let Some(hex) = hex {
                    texts.get(hex.label).ok()
                } else {
                    chip_labels
                        .iter()
                        .find(|(c, _)| c.0 == *chip)
                        .map(|(_, text)| text)
                };
                let Some(text) = text else {
                    continue;
                };
                (
                    chip.key().to_string(),
                    text.0.clone(),
                    button.is_some_and(|b| !b.disabled),
                )
            } else if let Some(row) = row {
                let Some((_, text)) = labels
                    .iter()
                    .find(|(c, _)| matches!(c, ControlText::Pick(i) if *i == row.0))
                else {
                    continue;
                };
                let enabled = matches!(&desk.mode, Mode::Pick(_, options) if options.get(row.0).is_some_and(|(c, _)| !matches!(c, super::desk::Choice::Unavailable(_))));
                ((row.0 + 1).to_string(), text.0.clone(), enabled)
            } else if let Some(card) = crew {
                let Some(mate) = seat
                    .hello
                    .as_ref()
                    .and_then(|h| super::hud::teammate(h, card.0))
                else {
                    continue;
                };
                let Some((_, text)) = hud_labels.iter().find(
                    |(which, _)| matches!(which, super::hud::SeatText::TeamName(i) if *i == card.0),
                ) else {
                    continue;
                };
                (
                    format!("crew:{}", mate.agent_id),
                    text.0.clone(),
                    button.is_some_and(|b| !b.disabled),
                )
            } else {
                continue;
            };
            let scale = window.scale_factor().max(0.1);
            let size = node.size() / scale;
            let center = at.translation / scale;
            // Round subpixel layout noise so idle frames do not flood the log.
            let bounds = [
                center.x - size.x / 2.0,
                center.y - size.y / 2.0,
                size.x,
                size.y,
            ]
            .map(|v| v.round());
            let left = bounds[0].max(0.0);
            let top = bounds[1].max(0.0);
            let right = (bounds[0] + bounds[2]).min(window.width());
            let bottom = (bounds[1] + bounds[3]).min(window.height());
            if right <= left || bottom <= top {
                continue;
            }
            let bounds = [left, top, right - left, bottom - top];
            buttons.push(serde_json::json!({"key": key, "label": label, "enabled": enabled, "bounds": bounds}));
        }
    }
    buttons.sort_by_key(|b| b["key"].as_str().unwrap_or_default().to_owned());
    let debrief_bounds = ended.iter().find_map(|(visible, node, at)| {
        if !visible.get() {
            return None;
        }
        let scale = window.scale_factor().max(0.1);
        let size = node.size() / scale;
        let center = at.translation / scale;
        Some([
            center.x - size.x / 2.0,
            center.y - size.y / 2.0,
            size.x,
            size.y,
        ])
    });
    let frame = display
        .playback
        .as_ref()
        .and_then(|p| display.replay.try_frame(p.tick));
    let agent = seat
        .hello
        .as_ref()
        .and_then(|h| frame?.agents.get(h.seat as usize));
    let pose = display.camera.single().ok().map(|t| {
        serde_json::json!({
            "eye": t.translation.to_array(), "forward": t.forward().to_array()
        })
    });
    // A nonblank image can still miss the scientist after a bad follow pan.
    // Selfplay checks this rendered position at startup and reconnect.
    let focused_actor = seat.hello.as_ref().and_then(|h| {
        let (_, _, at) = display
            .actors
            .iter()
            .find(|(_, a, _)| a.index() == h.seat as usize)?;
        let (camera, camera_at) = display.projection.single().ok()?;
        let point = camera.world_to_viewport(camera_at, at.translation()).ok()?;
        Some(point.to_array())
    });
    // A focus ring can appear before the scientist's scene has loaded.
    // Require an actual visible model mesh, excluding the root's rings.
    let focused_model_ready = seat.hello.as_ref().is_some_and(|h| {
        let Some((root, _, _)) = display
            .actors
            .iter()
            .find(|(_, a, _)| a.index() == h.seat as usize)
        else {
            return false;
        };
        display
            .shells
            .iter()
            .filter(|(_, parent)| parent.parent() == root)
            .any(|(shell, _)| {
                display.children.iter_descendants(shell).any(|entity| {
                    display
                        .model_meshes
                        .get(entity)
                        .is_ok_and(|(mesh, visible)| {
                            visible.get() && display.meshes.contains(&mesh.0)
                        })
                })
            })
    });
    let goals = hud_labels.iter().find_map(|(kind, text)| {
        matches!(kind, super::hud::SeatText::ScenarioProgress).then_some(&text.0)
    });
    let end_counters: Vec<_> = counters
        .iter()
        .filter(|(kind, _)| matches!(kind, super::hud::SeatText::EndValue(_)))
        .map(|(_, counter)| counter)
        .collect();
    let debrief_settled = debrief_bounds.is_some()
        && !end_counters.is_empty()
        && end_counters.iter().all(|c| c.elapsed >= c.duration);
    let bounds_for = |which: usize| {
        display
            .panels
            .iter()
            .find_map(|(marker, clock, map, who, comms, node, at, visible)| {
                let tagged = [
                    marker.is_some(),
                    clock.is_some(),
                    map.is_some(),
                    who.is_some(),
                    comms.is_some(),
                ][which];
                if !tagged || !visible.get() || node.size().min_element() <= 0.0 {
                    return None;
                }
                let scale = window.scale_factor().max(0.1);
                let size = node.size() / scale;
                let center = at.translation / scale;
                Some([
                    center.x - size.x / 2.0,
                    center.y - size.y / 2.0,
                    size.x,
                    size.y,
                ])
            })
    };
    let composer = (playing && desk.mode == Mode::Compose).then(|| {
        let mut bounds = None;
        let mut rows = Vec::new();
        for (card, row, node, at, visible) in &display.composer {
            if !visible.get() || node.size().min_element() <= 0.0 { continue; }
            let scale = window.scale_factor().max(0.1);
            let size = node.size() / scale;
            let center = at.translation / scale;
            let rect = [center.x - size.x / 2.0, center.y - size.y / 2.0, size.x, size.y];
            if card.is_some() { bounds = Some(rect); }
            if let Some(row) = row {
                let text = |value: bool| labels.iter().find_map(|(kind, text)| {
                    match kind {
                        ControlText::Label(i) if !value && *i == row.0 => Some(text.0.clone()),
                        ControlText::Value(i) if value && *i == row.0 => Some(text.0.clone()),
                        _ => None,
                    }
                }).unwrap_or_default();
                let label = text(false);
                if label.is_empty() { continue; }
                let focused = desk.composer.as_ref().is_some_and(|c| {
                    slot_fields(&c.fields())[row.0] == Some(c.focused())
                });
                rows.push(serde_json::json!({"slot": row.0, "label": label, "value": text(true), "focused": focused, "bounds": rect}));
            }
        }
        rows.sort_by_key(|r| r["slot"].as_u64());
        serde_json::json!({"bounds": bounds, "rows": rows})
    });
    let value = serde_json::json!({"debrief_settled": debrief_settled, "buttons": buttons, "camera": format!("{:?}", rig.mode).to_lowercase(), "debrief": debrief_bounds.is_some(), "debrief_bounds": debrief_bounds, "menu_bounds": picker_bounds(&desk, &window, &menu),
        "composer": composer,
        "ego_geometry_ready": display.readiness.ready(),
        "view_geometry_ready": display.readiness.ready()
            && !display.warmup.as_ref().is_some_and(|warmup| warmup.preparing()),
        "displayed_tick": frame.map(|f| f.tick), "displayed_zone": agent.and_then(|a| a.zone),
        "pose": pose, "goals": goals, "focused_actor": focused_actor, "focused_model_ready": focused_model_ready,
        "viewport": [window.width(), window.height()]
        , "self_marker_bounds": bounds_for(0), "clock_bounds": bounds_for(1), "minimap_bounds": bounds_for(2), "scientist_card_bounds": bounds_for(3), "team_channel_bounds": bounds_for(4)
    }).to_string();
    if *previous != value {
        info!("THAW_UI {value}");
        *previous = value;
    }
}
