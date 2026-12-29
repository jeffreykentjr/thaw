//! The seat's HUD (HS-4a) in the frosted glass kit (art bible section 9):
//! the scientist card top left, the turn clock top center with the amber
//! alert under it, the station reserve gauges top right, the team channel
//! bottom left, the command keys bottom center (`controls.rs`) and the
//! survey map bottom right; teammates by zone and last-seen zone on the
//! map, the waiting card and the debrief.
//!
//! Everything here reads the seat state and the seat frames, never a
//! teammate's true position or state. The turn clock says "team deciding"
//! and never names who is thinking (finding L5). The panels are spawned
//! once and stay up while the map's views are rebuilt for a growing node
//! table. The look comes from `crate::ui`; the words from `crate::ui::words`.

use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::input::mouse::{MouseScrollUnit, MouseWheel};
use bevy::prelude::*;
use bevy::sprite::Anchor;
use bevy::ui::FocusPolicy;
use bevy::window::PrimaryWindow;
use serde_json::Value;
use thaw_protocol::seat::{
    SeatArm, SeatClock, SeatEnd, SeatHello, SeatObservation, SeatResult, SeatTeammate,
};

use super::SeatRes;
use super::link::SeatLink;
use super::model::{SeatFrame, SeatFrames, TeamPlace};
use super::state::SeatState;
use crate::live::{Conn, ViewState};
use crate::map::label_font;
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Frame, Replay, ReplayRes};
use crate::ui::minimap::{self, MinimapCanvas, MinimapDrawn};
use crate::ui::shapes::{MaterialNode, ShapeMaterial};
use crate::ui::toasts::{Toast, ToastLane, ToastLaneRoot, ToastQueue, Tone};
use crate::ui::tokens::{self, color, glass, motion, size, space, tracking};
use crate::ui::tween::{CountUp, Tween, Tweens};
use crate::ui::widgets::{self, Gauge, Glass, Meter, Pips, Segments};
use crate::ui::{Face, UiIcon, UiKit, words};
use crate::view::ScreenScaled;

/// Team log lines the details pane shows.
const LOG_LINES: usize = 5;
/// Depth of the teammate marks on the map: with the fog layer's ghosts.
const MARK_Z: f32 = 19.0;
const LANES: [&str; 3] = ["thermal", "power", "biofilter"];
/// The seat has no bottom strip; kept for the map area math.
pub(crate) const SEAT_FOOTER_HEIGHT: f32 = 0.0;
/// Panel widths from the target frame, and in a small window.
const WHO_WIDTH: f32 = 360.0;
const RESERVES_WIDTH: f32 = 318.0;
/// The corner panels' width in the compact layout: about 22% of a
/// 1084 px frame.
const WHO_COMPACT: f32 = 240.0;
const COMMS_WIDTH: f32 = 420.0;
const COMMS_WIDTH_COMPACT: f32 = 280.0;
const MINIMAP: f32 = 168.0;
/// The survey map in the compact layout in first person, where it is the
/// only map on screen.
const MINIMAP_EGO_COMPACT: f32 = 112.0;
/// The turn clock capsule's height: the ring and, under it, the
/// secondary line.
const TURN_HEIGHT: f32 = 156.0;
const ALERT_HEIGHT: f32 = 46.0;

mod conditions;
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
mod exposure;
mod ground;
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
mod instrument;

/// Installed only by the native game. Recorded seats keep their full instruments.
#[derive(Resource)]
pub(super) struct LocalPanels;

pub struct SeatHudPlugin;

impl Plugin for SeatHudPlugin {
    fn build(&self, app: &mut App) {
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        instrument::install(app);
        conditions::install(app);
        app.init_resource::<ReceiptCache>()
            .init_resource::<SeatDetailsOpen>()
            .init_resource::<SeatAlerts>()
            .init_resource::<ViewWarmup>()
            .add_systems(Startup, spawn_hud)
            .add_systems(OnEnter(ViewState::Ready), spawn_marks)
            .add_systems(
                Update,
                (
                    update_hud,
                    update_strip,
                    update_cards,
                    count_up_debrief,
                    update_minimap,
                    update_portraits,
                    seat_alerts,
                ),
            )
            .add_systems(Update, (scroll_sidebar, pulse_alert_icon))
            .add_systems(Update, update_view_warmup.before(update_cards))
            .add_systems(
                Update,
                (layout_hud, stack_right, fit_channel, stack_left).chain(),
            )
            .add_systems(
                PostUpdate,
                (stack_left, present_notices)
                    .chain()
                    .after(bevy::ui::UiSystems::Layout)
                    .before(bevy::ui::UiSystems::PostLayout),
            )
            .add_systems(Update, toggle_details)
            .add_systems(Update, update_marks.run_if(in_state(ViewState::Ready)));
    }
}

#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
pub(crate) enum SeatText {
    Integrity,
    AlertText,
    AlertValue,
    Priority,
    Next,
    Clock,
    ClockSub,
    Headline,
    Role,
    SuitRole,
    Place,
    EnergyValue,
    CargoCount,
    Conn,
    ConnectionHelp,
    CommandState,
    Command,
    CommandMeta,
    Buffer(usize),
    Bandwidth,
    Cargo,
    TeamName(usize),
    TeamStatus(usize),
    Log(usize),
    Last,
    MessageWhen,
    MessageText,
    Arm,
    ScenarioProgress,
    Waiting,
    EndTitle,
    EndBody,
    EndLabel(usize),
    EndValue(usize),
}

/// Stat rows the debrief can show.
const END_ROWS: usize = 4;

/// One debrief stat row, hidden when there is no stat for it.
#[derive(Component)]
struct EndRow(usize);

/// The seat's gauges and bars: the station reserves, the scientist's
/// energy segments and the radio meter.
#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
enum SeatMeter {
    Lane(usize),
    Energy,
    Bandwidth,
}

/// The turn clock's ring.
#[derive(Component)]
struct TurnRing;

/// The cargo pips.
#[derive(Component)]
struct CargoPips;

/// The amber alert strip under the turn clock.
#[derive(Component)]
pub(crate) struct AlertStrip;

/// The alert's icon, the one part of the strip that pulses.
#[derive(Component)]
struct AlertIcon;

/// The alert icon breathes on the 1.2 s pulse; the strip stays steady.
fn pulse_alert_icon(
    clock: crate::ui::clock::UiClock,
    mut icons: Query<&mut ImageNode, With<AlertIcon>>,
) {
    let glow = widgets::pulse(clock.elapsed());
    for mut icon in &mut icons {
        let tint = color::AMBER.with_alpha(0.55 + 0.45 * glow);
        if icon.color != tint {
            icon.color = tint;
        }
    }
}

/// The team channel, which scrolls when its log is open in a short window.
#[derive(Component)]
pub(crate) struct CommsPanel;

/// Every seat panel: hidden until the first view.
#[derive(Component)]
pub(crate) struct SeatPanel;

/// The top-right reserves panel. The map's wheel and clicks skip it.
#[derive(Component)]
pub(crate) struct SeatSidebar;

/// The window's size in UI pixels (after `UiScale`).
fn logical(window: &Window, scale: f32) -> Vec2 {
    Vec2::new(window.width(), window.height()) / scale.max(0.1)
}

/// Whether the HUD uses its compact layout at this size in UI pixels: a
/// narrow or a short window (a 900x506 browser pane is 1084x610 after
/// `UiScale`).
pub(crate) fn compact_for(size: Vec2) -> bool {
    size.x < tokens::COMPACT_WIDTH || size.y < 760.0
}

/// A node shown only in the compact layout (true) or only in the full one.
#[derive(Component, Clone, Copy)]
pub(crate) struct CompactOnly(pub bool);

/// The gap from the window edge to the HUD, in UI pixels.
fn edge_for(width: f32) -> f32 {
    if width < tokens::COMPACT_WIDTH {
        space::EDGE_COMPACT
    } else {
        space::EDGE
    }
}

/// Where the corner panels and the command bar can reach during a shift, in
/// window pixels (y down). The crew panel is given room for a long message,
/// its reply and a warning.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
pub(crate) fn overview_panels(window: Vec2) -> [Rect; 4] {
    let scale = crate::ui::widgets::ui_scale_for(window.y);
    let size = window / scale;
    let compact = compact_for(size);
    let e = edge_for(size.x);
    let bar = super::controls::FIELD_BAR_WIDTH;
    let crew = if compact {
        COMMS_WIDTH_COMPACT
    } else {
        RADIO_WIDTH
    };
    let floor = size.y - over_keys(over_bar(size, compact), true, e, 0.);
    let (who, station) = if compact {
        (278., 278.)
    } else {
        (WHO_WIDTH, RESERVES_WIDTH)
    };
    [
        Rect::new(0., 0., e + who, e + 150.),
        Rect::new(size.x - e - station, 0., size.x, e + 310.),
        Rect::new(0., floor - 250., e + crew, size.y),
        Rect::new(
            (size.x - bar) / 2.,
            size.y - e - 60.,
            (size.x + bar) / 2.,
            size.y,
        ),
    ]
    .map(|r| Rect::from_corners(r.min * scale, r.max * scale))
}

/// The local game's crew panel, outside the compact layout.
const RADIO_WIDTH: f32 = 356.0;

/// A tall, narrow window can fit the full radio but leave too little
/// space beside it for the centered command bar.
fn over_bar(size: Vec2, compact: bool) -> bool {
    let bar = super::controls::FIELD_BAR_WIDTH;
    compact || size.x < bar + 2.0 * (edge_for(size.x) + RADIO_WIDTH + space::MD)
}

pub(crate) fn sidebar_covers(cursor: Vec2, window: &Window, computed: &ComputedNode) -> bool {
    // Sizes in window pixels: physical over the window's scale factor.
    let s = 1.0 / window.scale_factor().max(0.1);
    let width = computed.size().x * s;
    let height = computed.size().y * s;
    let e = space::EDGE;
    cursor.x >= window.width() - width - e && cursor.y < e + height
}

#[derive(Component)]
struct SeatScrollHint;

/// The wildlife shortcut follows the measured scientist card on small screens.
#[derive(Component)]
pub(crate) struct ScientistCard;

/// Panels placed by `layout_hud`.
#[derive(Component, Clone, Copy, PartialEq, Eq)]
pub(crate) enum Slot {
    Who,
    Turn,
    Alert,
    Reserves,
    Scenario,
    Menu,
    Comms,
    Minimap,
}

/// Whether the team channel's log and details are open.
#[derive(Resource, Default)]
pub(crate) struct SeatDetailsOpen(pub bool);

#[derive(Component)]
struct SeatDetailsButton;

#[derive(Component)]
struct SeatDetailsPane;

#[derive(Component)]
struct RoleIcon;

#[derive(Component)]
pub(crate) struct TeamCard(pub usize);

/// Continuous sessions include the whole roster. The selected scientist has
/// their own card, leaving these rows for the other crew members.
pub(crate) fn teammate(hello: &SeatHello, index: usize) -> Option<&SeatTeammate> {
    hello
        .teammates
        .iter()
        .filter(|mate| mate.agent_id != hello.seat)
        .nth(index)
}

#[derive(Component)]
struct TeamIcon(usize);

#[derive(Component)]
pub(crate) struct WaitingCard;

/// Present a loading screen on live view entry until the renderer reports
/// complete geometry, materials and pipelines. Later work does not restart it.
#[derive(Resource, Default)]
pub(crate) struct ViewWarmup {
    entry: Option<(u64, Option<crate::camera::CameraMode>)>,
    timeline: Option<u64>,
    pending: bool,
}

impl ViewWarmup {
    pub(crate) fn preparing(&self) -> bool {
        self.pending
    }

    fn observe(&mut self, generation: u64, camera: Option<crate::camera::CameraMode>, ready: bool) {
        let entry = (generation, camera);
        if self.entry != Some(entry) {
            self.pending = camera.is_some();
        } else if camera.is_none() || ready {
            self.pending = false;
        }
        self.entry = Some(entry);
    }
}

#[allow(clippy::too_many_arguments)]
fn update_view_warmup(
    link: Res<SeatLink>,
    replay: Res<ReplayRes>,
    rig: Option<Res<crate::camera::CameraRig>>,
    ready: Option<Res<crate::art::player_readiness::PlayerReadiness>>,
    mut warmup: ResMut<ViewWarmup>,
    local: Option<Res<LocalPanels>>,
    seat: Res<SeatRes>,
    screen: Option<Res<crate::ui::screens::Screen>>,
    state: Res<State<ViewState>>,
    probe: Option<Res<super::controls::UiProbe>>,
) {
    let camera = rig.filter(|_| !link.capture).map(|rig| rig.mode);
    // A discovered resource refreshes the installed scene in place. Keep
    // the clock and controls together while the new detail is built.
    let timeline = replay.timeline();
    let same_shift = warmup.timeline.replace(timeline) == Some(timeline);
    let playing = local.is_some()
        && replay.live
        && camera.is_some()
        && *state.get() == ViewState::Ready
        && screen.is_some_and(|s| *s == crate::ui::screens::Screen::Play)
        && super::controls::controls_live(&seat)
        && !probe.is_some_and(|p| p.0);
    if playing
        && same_shift
        && !warmup.pending
        && let Some((generation, previous)) = &mut warmup.entry
        && *previous == camera
    {
        *generation = replay.generation;
    }
    warmup.observe(
        replay.generation,
        camera,
        ready.is_some_and(|ready| ready.ready()),
    );
}

#[derive(Component)]
pub(crate) struct EndCard;

#[derive(Component)]
pub(crate) struct EndPanel;

#[derive(Component)]
pub(super) struct TurnCapsule;

#[derive(Component)]
pub(crate) struct ScenarioProgressCard;

#[derive(Resource, Default)]
struct ReceiptCache {
    session_id: String,
    turn_id: Option<u64>,
    words: String,
}

/// Stacks the right column under reserves and scenario progress as they
/// size: the alert when it shows, then the menu button.
fn stack_right(
    mut slots: Query<(&Slot, &mut Node, &ComputedNode, &Visibility)>,
    strip: Query<&Visibility, With<AlertStrip>>,
) {
    let Some((top, height)) = slots.iter().find_map(|(slot, node, computed, _)| {
        let Val::Px(top) = node.top else { return None };
        (*slot == Slot::Reserves)
            .then(|| (top, computed.size().y * computed.inverse_scale_factor()))
    }) else {
        return;
    };
    let scenario = slots.iter().find_map(|(slot, node, computed, vis)| {
        let Val::Px(top) = node.top else { return None };
        (*slot == Slot::Scenario && *vis != Visibility::Hidden)
            .then(|| (top, computed.size().y * computed.inverse_scale_factor()))
    });
    let alert = strip.iter().any(|v| *v != Visibility::Hidden);
    let below_reserves = top + height + space::MD;
    let below = scenario.map_or(below_reserves, |(_, height)| {
        below_reserves + height + space::MD
    });
    let menu = below + if alert { ALERT_HEIGHT + space::MD } else { 0.0 };
    for (slot, mut node, _, _) in &mut slots {
        let want = match slot {
            Slot::Scenario => below_reserves,
            Slot::Alert => below,
            Slot::Menu => menu,
            _ => continue,
        };
        if node.top != Val::Px(want) {
            node.top = Val::Px(want);
        }
    }
}

/// Keep the scrollable channel below the scientist card as its text changes.
fn fit_channel(
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    mut slots: Query<(&Slot, &mut Node, &ComputedNode)>,
) {
    let size = logical(&window, scale.0);
    let Some(who_bottom) = slots.iter().find_map(|(slot, node, computed)| {
        let Val::Px(top) = node.top else { return None };
        (*slot == Slot::Who).then(|| top + computed.size().y * computed.inverse_scale_factor())
    }) else {
        return;
    };
    for (slot, mut node, _) in &mut slots {
        if *slot != Slot::Comms {
            continue;
        }
        let Val::Px(bottom) = node.bottom else {
            continue;
        };
        let height = (size.y - bottom - who_bottom - space::MD)
            .max(0.0)
            .min(size.y * 0.6);
        if node.max_height != Val::Px(height) {
            node.max_height = Val::Px(height);
        }
    }
}

type CommandPanels = Or<(
    With<super::controls::PreviewCard>,
    With<super::controls::ComposerCard>,
)>;

/// Place notices below the measured scientist card. In a short window the
/// crew occupies that gap, so use the right column below mission progress.
fn stack_left(
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    slots: Query<(&Slot, &Node, &ComputedNode, &Visibility)>,
    roots: Query<&ComputedNode, With<ToastLaneRoot>>,
    lists: Query<(&Node, &ComputedNode, Option<&InheritedVisibility>), CommandPanels>,
    mut lane: ResMut<ToastLane>,
) {
    let size = logical(&window, scale.0);
    let edge = edge_for(size.x);
    if let Some(bottom) = slots.iter().find_map(|(slot, node, computed, vis)| {
        let Val::Px(top) = node.top else { return None };
        (*slot == Slot::Who && *vis != Visibility::Hidden)
            .then(|| top + computed.size().y * computed.inverse_scale_factor())
    }) {
        let mut top = bottom + space::MD;
        let mut left = edge;
        let height = roots
            .iter()
            .map(|c| c.size().y * c.inverse_scale_factor())
            .next()
            // An empty lane has zero height. A measured short receipt can
            // fit here even when the initial card estimate would not.
            .unwrap_or(64.0 * lane.max as f32);
        let crew_top = slots.iter().find_map(|(slot, node, computed, vis)| {
            let Val::Px(bottom) = node.bottom else {
                return None;
            };
            (*slot == Slot::Comms && *vis != Visibility::Hidden)
                .then(|| size.y - bottom - computed.size().y * computed.inverse_scale_factor())
        });
        // The radio composer replaces the orders, log and queue panel.
        // Either can move beside the crew in a short window. Leave notices
        // on the left when a panel no longer occupies that column.
        let list_tops = lists.iter().filter_map(|(node, computed, seen)| {
            let Val::Px(bottom) = node.bottom else {
                return None;
            };
            if matches!(node.left, Val::Px(x) if x >= edge + lane.width) {
                return None;
            }
            let tall = computed.size().y * computed.inverse_scale_factor();
            (tall > 0. && node.display != Display::None && seen.is_none_or(|v| v.get()))
                .then_some(size.y - bottom - tall)
        });
        let below = crew_top.into_iter().chain(list_tops);
        if below
            .min_by(f32::total_cmp)
            .is_some_and(|panel| top + height + space::MD > panel)
        {
            let right_bottom = slots
                .iter()
                .filter(|(slot, node, _, vis)| {
                    matches!(
                        slot,
                        Slot::Reserves | Slot::Scenario | Slot::Alert | Slot::Menu
                    ) && **vis != Visibility::Hidden
                        && node.display != Display::None
                })
                .filter_map(|(_, node, computed, _)| {
                    let Val::Px(top) = node.top else { return None };
                    Some(top + computed.size().y * computed.inverse_scale_factor())
                })
                .max_by(f32::total_cmp);
            if let Some(bottom) = right_bottom {
                left = size.x - edge - lane.width;
                top = bottom + space::MD;
            }
        }
        if lane.top != top || lane.left != left {
            lane.top = top;
            lane.left = left;
        }
    }
}

/// Use this frame's measured card height before clipping and rendering.
/// Moving the complete subtree keeps text, glass and picking together.
fn present_notices(
    lane: Res<ToastLane>,
    mut roots: Query<(Entity, &ComputedNode, &mut Node), With<ToastLaneRoot>>,
    children: Query<&Children>,
    mut transforms: Query<&mut UiGlobalTransform>,
) {
    let Ok((root, computed, mut node)) = roots.single_mut() else {
        return;
    };
    let inverse_scale = computed.inverse_scale_factor();
    if inverse_scale <= 0.0 || computed.size().x <= 0.0 {
        return;
    }
    if node.left == Val::Px(lane.left) && node.top == Val::Px(lane.top) {
        return;
    }
    let Ok(global) = transforms.get(root) else {
        return;
    };
    let current = global.translation - computed.size() * 0.5;
    // This top-level lane uses the UI layout's default pixel rounding.
    let wanted = (Vec2::new(lane.left, lane.top) / inverse_scale).round();
    let delta = wanted - current;
    if node.left != Val::Px(lane.left) {
        node.left = Val::Px(lane.left);
    }
    if node.top != Val::Px(lane.top) {
        node.top = Val::Px(lane.top);
    }
    if delta == Vec2::ZERO {
        return;
    }
    let shift = bevy::math::Affine2::from_translation(delta);
    for entity in std::iter::once(root).chain(children.iter_descendants(root)) {
        if let Ok(mut global) = transforms.get_mut(entity) {
            *global = UiGlobalTransform::from(shift * bevy::math::Affine2::from(*global));
        }
    }
}

/// Place the panels for the window. In the compact layout (`compact_for`)
/// the corner panels narrow and drop their large parts, the team channel
/// rises over the command keys, and the survey map folds away.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn layout_hud(
    local: Option<Res<LocalPanels>>,
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    mut slots: Query<(&Slot, &mut Node), (Without<MinimapCanvas>, Without<CompactOnly>)>,
    mut canvases: Query<(&mut MinimapCanvas, &mut Node), (Without<Slot>, Without<CompactOnly>)>,
    mut only: Query<(&CompactOnly, &mut Node), (Without<Slot>, Without<MinimapCanvas>)>,
    added: Query<(), Added<CompactOnly>>,
    seat: Res<SeatRes>,
    rig: Option<Res<crate::camera::CameraRig>>,
    mut lane: ResMut<ToastLane>,
    command_bar: Query<&ComputedNode, With<super::controls::ActionBar>>,
    mut last: Local<Option<(Vec2, bool, bool, bool, f32)>>,
) {
    let local = local.is_some();
    let size = logical(&window, scale.0);
    // The command keys take the bottom middle only while they show.
    let keys = super::controls::controls_live(&seat);
    // In first person the survey map is the only map, so it stays in the
    // compact layout too, smaller.
    let ego = rig.is_some_and(|r| r.mode.is_ego());
    let ended = seat.end.is_some();
    let key_height = command_bar
        .iter()
        .map(|node| node.size().y * node.inverse_scale_factor())
        .next()
        .unwrap_or(0.0);
    if *last == Some((size, keys, ego, ended, key_height)) && added.is_empty() {
        return;
    }
    *last = Some((size, keys, ego, ended, key_height));
    let compact = compact_for(size);
    for (o, mut node) in &mut only {
        let want = if o.0 == compact {
            Display::Flex
        } else {
            Display::None
        };
        if node.display != want {
            node.display = want;
        }
    }
    let e = edge_for(size.x);
    let top = if compact { e } else { space::EDGE_TOP };
    let stack_over_keys = compact || (local && over_bar(size, compact));
    for (slot, mut node) in &mut slots {
        match slot {
            Slot::Who => {
                node.left = Val::Px(e);
                node.top = Val::Px(top);
                // Even without the portrait the cargo pips, count and
                // sample total need more space than the reserve gauges.
                node.width = Val::Px(if compact { 278.0 } else { WHO_WIDTH });
                node.min_height = if compact || local {
                    Val::Auto
                } else {
                    Val::Px(132.0)
                };
            }
            Slot::Turn => {
                node.top = Val::Px(top - 8.0);
            }
            Slot::Alert => {
                // Under the reserves panel; `stack_right` sets its top.
                node.right = Val::Px(e);
                node.width = Val::Px(if compact { WHO_COMPACT } else { RESERVES_WIDTH });
            }
            Slot::Reserves => {
                node.right = Val::Px(e);
                node.top = Val::Px(top);
                node.width = Val::Px(if local && compact {
                    278.0
                } else if compact {
                    WHO_COMPACT
                } else {
                    RESERVES_WIDTH
                });
                // As tall as its gauges and their labels, and no more.
                node.min_height = Val::Auto;
            }
            Slot::Scenario => {
                node.right = Val::Px(e);
                node.width = Val::Px(if compact { WHO_COMPACT } else { RESERVES_WIDTH });
            }
            Slot::Menu => {
                node.right = Val::Px(e);
                node.display = if compact {
                    Display::None
                } else {
                    Display::Flex
                };
            }
            Slot::Comms => {
                node.left = Val::Px(e);
                node.bottom = Val::Px(over_keys(stack_over_keys, keys, e, key_height));
                node.width = Val::Px(if local && !compact {
                    RADIO_WIDTH
                } else if compact {
                    COMMS_WIDTH_COMPACT
                } else {
                    COMMS_WIDTH
                });
            }
            Slot::Minimap => {
                node.right = Val::Px(e);
                // In the compact layout the command keys can span the
                // width, so the first-person map rises over them as the
                // team channel does.
                node.bottom = Val::Px(over_keys(stack_over_keys, keys, e, key_height));
                // The debrief replaces navigation. Free this corner for
                // browser sound controls while the result is displayed.
                node.display = if ended || ((compact || local) && !ego) {
                    Display::None
                } else {
                    Display::Flex
                };
            }
        }
    }
    let map = minimap_size(compact, ego);
    for (mut canvas, mut node) in &mut canvases {
        canvas.size = map;
        node.width = Val::Px(map);
        node.height = Val::Px(map);
    }
    *lane = ToastLane {
        left: e,
        top: top + if compact { 124.0 } else { 168.0 },
        width: if compact { WHO_COMPACT } else { WHO_WIDTH },
        max: if compact {
            1
        } else {
            crate::ui::toasts::MAX_TOASTS
        },
        ..default()
    };
}

/// The bottom of a bottom-corner panel: on the edge, or in the compact
/// layout while the command keys show, over them (in a small window they
/// can span the whole width).
fn over_keys(compact: bool, keys: bool, edge: f32, key_height: f32) -> f32 {
    if compact && keys {
        // Composer instructions can wrap and make the deck taller. Use
        // its measured height so a radio line never sits behind it.
        edge + (key_height + space::MD).max(96.0)
    } else {
        edge
    }
}

/// The survey map's size: full in the full layout, folded away in the
/// compact one except in first person, where it is the only map.
fn minimap_size(compact: bool, ego: bool) -> f32 {
    if compact && ego {
        MINIMAP_EGO_COMPACT
    } else {
        MINIMAP
    }
}

fn toggle_details(
    local: Option<Res<LocalPanels>>,
    buttons: Query<(&UiInteraction, &Children), With<SeatDetailsButton>>,
    changed: Query<&UiInteraction, (Changed<UiInteraction>, With<SeatDetailsButton>)>,
    mut open: ResMut<SeatDetailsOpen>,
    mut panes: Query<&mut Node, With<SeatDetailsPane>>,
    mut texts: Query<&mut Text>,
) {
    if changed.iter().any(|i| *i == UiInteraction::Pressed) {
        open.0 = !open.0;
    }
    if !open.is_changed() {
        return;
    }
    for mut pane in &mut panes {
        pane.display = if open.0 { Display::Flex } else { Display::None };
    }
    for (_, children) in &buttons {
        for child in children.iter() {
            if let Ok(mut label) = texts.get_mut(child) {
                label.0 = if local.is_some() {
                    if open.0 { "Close".into() } else { "Log".into() }
                } else if open.0 {
                    "HIDE LOG".into()
                } else {
                    "LOG".into()
                };
            }
        }
    }
}

fn row() -> Node {
    Node {
        flex_direction: FlexDirection::Row,
        justify_content: JustifyContent::SpaceBetween,
        align_items: AlignItems::Center,
        width: Val::Percent(100.0),
        column_gap: Val::Px(space::SM),
        ..default()
    }
}

fn hbox(gap: f32) -> Node {
    Node {
        flex_direction: FlexDirection::Row,
        align_items: AlignItems::Center,
        column_gap: Val::Px(gap),
        ..default()
    }
}

fn column(gap: f32) -> Node {
    Node {
        flex_direction: FlexDirection::Column,
        row_gap: Val::Px(gap),
        width: Val::Percent(100.0),
        ..default()
    }
}

/// A panel's entrance: fade up with a 6 px rise.
fn enter(delay: f32) -> Tweens {
    Tweens::new([
        Tween::fade_in(motion::PANEL).delay(delay),
        Tween::slide_y(motion::RISE, motion::PANEL).delay(delay),
    ])
}

/// A round portrait frame: `px` across, an ice ring and a soft outer
/// ring, holding the role's portrait (set by `update_hud`).
fn portrait(px: f32, ring: f32, marker: impl Bundle) -> impl Bundle {
    (
        Node {
            width: Val::Px(px),
            height: Val::Px(px),
            flex_shrink: 0.0,
            justify_content: JustifyContent::Center,
            align_items: AlignItems::Center,
            border: UiRect::all(Val::Px(ring)),
            border_radius: BorderRadius::MAX,
            ..default()
        },
        BackgroundColor(Color::srgba(0.1, 0.16, 0.22, 0.9)),
        BorderColor::all(color::ICE),
        BoxShadow::new(
            color::ICE.with_alpha(0.15),
            Val::ZERO,
            Val::ZERO,
            Val::Px(4.0),
            Val::ZERO,
        ),
        children![(
            marker,
            ImageNode::default(),
            Node {
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                ..default()
            },
        )],
    )
}

#[allow(clippy::too_many_lines)]
fn spawn_hud(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] local: Option<
        Res<crate::expedition::Expedition>,
    >,
    mut commands: Commands,
    kit: UiKit,
    mut shapes: ResMut<Assets<ShapeMaterial>>,
) {
    // Before the first view: who we are waiting for.
    commands.spawn((
        WaitingCard,
        GlobalZIndex(1000),
        FocusPolicy::Block,
        super::controls::Blocks,
        Node {
            position_type: PositionType::Absolute,
            width: Val::Percent(100.0),
            height: Val::Percent(100.0),
            flex_direction: FlexDirection::Column,
            justify_content: JustifyContent::Center,
            align_items: AlignItems::Center,
            ..default()
        },
        BackgroundColor(color::SCRIM),
        children![(
            kit.panel(Node {
                width: Val::Px(460.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::MD),
                padding: UiRect::all(Val::Px(28.0)),
                ..default()
            }),
            children![
                kit.caps(
                    "Thaw",
                    Face::Display,
                    size::HERO * 0.75,
                    color::INK,
                    tracking::TITLE
                ),
                kit.text(
                    "Arrhenius b. One crew. Station Nansen.",
                    Face::Strong,
                    size::NAME,
                    color::DIM
                ),
                (
                    kit.text("", Face::Body, size::BODY, color::DIM),
                    SeatText::Waiting,
                    // A slow breath while the link comes up.
                    Tweens::new([
                        Tween::new(crate::ui::tween::Prop::Opacity, 1.0, 0.45, 1.2).ping_pong()
                    ]),
                ),
                kit.text(
                    "CSA expedition: gather resources, process supplies, and follow your shared mission goals.",
                    Face::Body,
                    size::LABEL,
                    color::INK_FAINT
                ),
            ],
        )],
    ));

    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    if local.is_some() {
        commands.insert_resource(LocalPanels);
        instrument::spawn(&mut commands, &kit);
        return;
    }

    let absolute = || Node {
        position_type: PositionType::Absolute,
        flex_direction: FlexDirection::Column,
        ..default()
    };

    // Scientist card, top left: portrait, role, place, energy and cargo.
    commands
        .spawn((
            SeatPanel,
            Slot::Who,
            ScientistCard,
            super::controls::Blocks,
            UiInteraction::default(),
            enter(0.0),
            kit.panel(Node {
                width: Val::Px(WHO_WIDTH),
                min_height: Val::Px(132.0),
                flex_direction: FlexDirection::Row,
                column_gap: Val::Px(14.0),
                padding: UiRect::new(Val::Px(16.0), Val::Px(18.0), Val::Px(16.0), Val::Px(14.0)),
                ..absolute()
            }),
            Visibility::Hidden,
        ))
        .with_children(|p| {
            p.spawn((portrait(98.0, 2.0, RoleIcon), CompactOnly(false)));
            p.spawn(Node {
                flex_direction: FlexDirection::Column,
                flex_grow: 1.0,
                ..default()
            })
            .with_children(|c| {
                c.spawn((kit.caption("Field scientist"), SeatText::SuitRole));
                c.spawn((
                    kit.caps("", Face::Display, size::TITLE, color::INK, tracking::TITLE),
                    SeatText::Role,
                    Node {
                        margin: UiRect::vertical(Val::Px(2.0)),
                        ..default()
                    },
                ));
                c.spawn(hbox(6.0)).with_children(|r| {
                    r.spawn(kit.icon(UiIcon::Pin, 13.0, color::ICE));
                    r.spawn((
                        kit.text("", Face::Body, size::LABEL, color::DIM),
                        SeatText::Place,
                    ));
                });
                c.spawn(Node {
                    margin: UiRect::top(Val::Px(9.0)),
                    ..row()
                })
                .with_children(|r| {
                    r.spawn(kit.icon(UiIcon::Energy, 16.0, color::OK));
                    widgets::segments(r, 10, color::OK, SeatMeter::Energy);
                    r.spawn((
                        kit.text("", Face::MonoBold, size::LABEL - 1.0, color::INK),
                        SeatText::EnergyValue,
                    ));
                });
                c.spawn(Node {
                    margin: UiRect::top(Val::Px(8.0)),
                    ..row()
                })
                .with_children(|r| {
                    r.spawn(hbox(8.0)).with_children(|l| {
                        l.spawn(kit.icon(UiIcon::Cargo, 16.0, color::ICE));
                        widgets::pips(l, &kit, CargoPips);
                    });
                    r.spawn(hbox(6.0)).with_children(|l| {
                        l.spawn(kit.caps("Cargo", Face::Caption, size::CAPTION, color::DIM, 0.1));
                        l.spawn((
                            kit.text("", Face::MonoBold, size::LABEL - 1.0, color::INK),
                            SeatText::CargoCount,
                        ));
                    });
                });
            });
        });

    // The turn clock, top center: the ring, what is up and the mission
    // clock; the time left and why the turn opened under it.
    commands
        .spawn((
            SeatPanel,
            Slot::Turn,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(0.0),
                right: Val::Px(0.0),
                justify_content: JustifyContent::Center,
                ..default()
            },
            FocusPolicy::Pass,
            Visibility::Hidden,
        ))
        .with_children(|band| {
            band.spawn((
                super::controls::Blocks,
                UiInteraction::default(),
                enter(0.05),
                TurnCapsule,
                kit.panel(Node {
                    width: Val::Px(300.0),
                    height: Val::Px(TURN_HEIGHT),
                    flex_direction: FlexDirection::Column,
                    align_items: AlignItems::Center,
                    padding: UiRect::all(Val::Px(1.0)),
                    border_radius: BorderRadius::new(
                        Val::Px(64.0),
                        Val::Px(64.0),
                        Val::Px(8.0),
                        Val::Px(8.0),
                    ),
                    ..default()
                }),
            ))
            .with_children(|c| {
                c.spawn((
                    TurnRing,
                    MaterialNode(shapes.add(ShapeMaterial::ring(0.0))),
                    Node {
                        position_type: PositionType::Absolute,
                        top: Val::Px(3.0),
                        width: Val::Px(128.0),
                        height: Val::Px(128.0),
                        ..default()
                    },
                ));
                // The caption (Condensed 13 px, .22em) sits inside the
                // ring over the mono 36 clock, clear of the arc.
                c.spawn((
                    kit.caps("", Face::Caption, 13.0, color::ICE, 0.22),
                    SeatText::Headline,
                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                    Node {
                        position_type: PositionType::Absolute,
                        top: Val::Px(38.0),
                        ..default()
                    },
                ));
                c.spawn((
                    kit.text("", Face::MonoBold, size::CLOCK, color::INK),
                    SeatText::Clock,
                    Node {
                        position_type: PositionType::Absolute,
                        top: Val::Px(54.0),
                        ..default()
                    },
                ));
                // The secondary line inside the capsule's glass.
                c.spawn((
                    kit.caps("", Face::Mono, size::MONO_SMALL, color::DIM, 0.02),
                    SeatText::ClockSub,
                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                    Node {
                        position_type: PositionType::Absolute,
                        bottom: Val::Px(7.0),
                        ..default()
                    },
                ));
            });
        });

    // The amber alert, under the station reserves so the center stays
    // clear.
    commands
        .spawn((
            SeatPanel,
            Slot::Alert,
            Node {
                position_type: PositionType::Absolute,
                ..default()
            },
            FocusPolicy::Pass,
            Visibility::Hidden,
        ))
        .with_children(|band| {
            band.spawn((
                AlertStrip,
                kit.glass(
                    Glass::Alert,
                    Node {
                        width: Val::Percent(100.0),
                        height: Val::Px(ALERT_HEIGHT),
                        flex_direction: FlexDirection::Row,
                        align_items: AlignItems::Center,
                        column_gap: Val::Px(space::MD),
                        padding: UiRect::horizontal(Val::Px(space::LG)),
                        ..default()
                    },
                ),
            ))
            .with_children(|a| {
                a.spawn((kit.icon(UiIcon::Alert, 22.0, color::AMBER), AlertIcon));
                a.spawn((
                    kit.caps(
                        "",
                        Face::Caption,
                        size::ALERT,
                        color::AMBER,
                        tracking::ALERT,
                    ),
                    SeatText::AlertText,
                    Node {
                        flex_grow: 1.0,
                        ..default()
                    },
                ));
                a.spawn((
                    kit.text("", Face::MonoBold, size::BODY + 1.0, color::AMBER),
                    SeatText::AlertValue,
                ));
            });
        });

    // Station reserves, top right: three gauges and the integrity.
    commands
        .spawn((
            SeatPanel,
            SeatSidebar,
            Slot::Reserves,
            super::controls::Blocks,
            UiInteraction::default(),
            enter(0.1),
            kit.panel(Node {
                width: Val::Px(RESERVES_WIDTH),
                padding: UiRect::new(Val::Px(16.0), Val::Px(16.0), Val::Px(14.0), Val::Px(16.0)),
                ..absolute()
            }),
            Visibility::Hidden,
        ))
        .with_children(|p| {
            p.spawn(row()).with_children(|r| {
                r.spawn((
                    kit.caption("Reserves"),
                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                ));
                // The shield value names itself: "INTEGRITY 100".
                r.spawn(Node {
                    align_items: AlignItems::Center,
                    column_gap: Val::Px(space::SM),
                    ..default()
                })
                .with_children(|c| {
                    // The compact panel has room for the shield and value only.
                    c.spawn((
                        kit.caption("Integrity"),
                        TextLayout::default().with_linebreak(LineBreak::NoWrap),
                        CompactOnly(false),
                    ));
                    widgets::stat_chip(
                        c,
                        &kit,
                        UiIcon::Integrity,
                        color::OK,
                        "",
                        SeatText::Integrity,
                    );
                });
            });
            p.spawn((
                Node {
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(6.0),
                    margin: UiRect::top(Val::Px(8.0)),
                    width: Val::Percent(100.0),
                    ..default()
                },
                CompactOnly(true),
            ))
            .with_children(|rows| {
                for (i, lane) in LANES.iter().enumerate() {
                    widgets::icon_meter(
                        rows,
                        &kit,
                        UiIcon::lane(lane),
                        tokens::lane_color(lane),
                        SeatMeter::Lane(i),
                    );
                }
            });
            p.spawn((
                Node {
                    margin: UiRect::top(Val::Px(10.0)),
                    justify_content: JustifyContent::SpaceBetween,
                    ..row()
                },
                CompactOnly(false),
            ))
            .with_children(|g| {
                for (i, lane) in LANES.iter().enumerate() {
                    widgets::gauge(
                        g,
                        &kit,
                        &mut shapes,
                        UiIcon::lane(lane),
                        tokens::lane_color(lane),
                        words::lane(lane),
                        SeatMeter::Lane(i),
                    );
                }
            });
        });

    // Configured delivery and construction objectives, from the acting
    // scientist's filtered observation. The card stays absent otherwise.
    commands
        .spawn((
            SeatPanel,
            SeatSidebar,
            ScenarioProgressCard,
            Slot::Scenario,
            kit.panel(Node {
                width: Val::Px(RESERVES_WIDTH),
                padding: UiRect::new(Val::Px(14.0), Val::Px(14.0), Val::Px(10.0), Val::Px(12.0)),
                ..absolute()
            }),
            Visibility::Hidden,
        ))
        .with_children(|p| {
            p.spawn((
                kit.caps(
                    "MISSION GOALS",
                    Face::Caption,
                    size::CAPTION,
                    color::ICE,
                    0.12,
                ),
                TextLayout::default().with_linebreak(LineBreak::NoWrap),
            ));
            p.spawn((
                kit.text("", Face::Body, size::BODY, color::INK),
                SeatText::ScenarioProgress,
                TextLayout::default().with_linebreak(LineBreak::WordBoundary),
                Node {
                    margin: UiRect::top(Val::Px(7.0)),
                    ..default()
                },
            ));
        });

    // The menu, under the reserves.
    commands
        .spawn((
            SeatPanel,
            Slot::Menu,
            Node {
                position_type: PositionType::Absolute,
                ..default()
            },
            Visibility::Hidden,
        ))
        .with_children(|m| {
            // A small glass chip in the kit: frost, edge and highlight,
            // the caption in tracked caps and its key in mono.
            m.spawn((
                ControlButton,
                widgets::UiButton::default(),
                crate::ui::screens::MenuButton,
                super::controls::Blocks,
                widgets::Tooltip::new("Menu", "Pause, sound settings and quit"),
                kit.glass(
                    widgets::Glass::Quiet,
                    Node {
                        height: Val::Px(32.0),
                        padding: UiRect::horizontal(Val::Px(space::MD)),
                        column_gap: Val::Px(space::MD),
                        align_items: AlignItems::Center,
                        border_radius: BorderRadius::all(Val::Px(3.0)),
                        ..default()
                    },
                ),
            ))
            .with_children(|b| {
                b.spawn(kit.caps("Menu", Face::Caption, 13.0, color::INK, 0.22));
                b.spawn(kit.text("Esc", Face::Mono, 10.0, color::DIM));
            });
        });

    // Team channel, bottom left: teammates as last known and the latest
    // message; the log and details open above them.
    commands
        .spawn((
            SeatPanel,
            CommsPanel,
            Slot::Comms,
            super::controls::Blocks,
            UiInteraction::default(),
            enter(0.15),
            kit.panel(Node {
                width: Val::Px(COMMS_WIDTH),
                max_height: Val::Percent(60.0),
                padding: UiRect::axes(Val::Px(18.0), Val::Px(14.0)),
                overflow: Overflow::scroll_y(),
                ..absolute()
            }),
            ScrollPosition::default(),
            Visibility::Hidden,
        ))
        .with_children(|p| {
            p.spawn(row()).with_children(|r| {
                r.spawn((
                    kit.caption("Team channel"),
                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                ));
                r.spawn((
                    ControlButton,
                    SeatDetailsButton,
                    widgets::Tooltip::new(
                        "Log and details",
                        "Your commands, cargo and the team log",
                    ),
                    Node {
                        padding: UiRect::axes(Val::Px(6.0), Val::Px(2.0)),
                        border: UiRect::all(Val::Px(1.0)),
                        border_radius: BorderRadius::all(Val::Px(2.0)),
                        ..default()
                    },
                    BorderColor::all(glass::HAIR),
                    children![(
                        kit.caps("Log", Face::Caption, 11.5, color::DIM, 0.12),
                        TextLayout::default().with_linebreak(LineBreak::NoWrap),
                    )],
                ));
            });
            p.spawn((
                SeatDetailsPane,
                Node {
                    display: Display::None,
                    flex_shrink: 0.0,
                    margin: UiRect::top(Val::Px(space::SM)),
                    ..column(3.0)
                },
            ))
            .with_children(|detail| {
                let line = |which: SeatText, color: Color| {
                    (kit.text("", Face::Body, size::LABEL, color), which)
                };
                detail.spawn(kit.caption("Last command"));
                detail.spawn(line(SeatText::Last, color::INK));
                detail.spawn(line(SeatText::CommandState, color::DIM));
                detail.spawn(line(SeatText::Command, color::INK));
                detail.spawn(line(SeatText::CommandMeta, color::DIM));
                detail.spawn(line(SeatText::Priority, color::INK));
                detail.spawn(line(SeatText::Next, color::DIM));
                detail.spawn(kit.caption("Radio"));
                widgets::icon_meter(
                    detail,
                    &kit,
                    UiIcon::Radio,
                    color::ICE,
                    SeatMeter::Bandwidth,
                );
                detail.spawn(line(SeatText::Bandwidth, color::DIM));
                detail.spawn(kit.caption("Cargo"));
                detail.spawn(line(SeatText::Cargo, color::INK));
                detail.spawn(kit.caption("Reserves"));
                for i in 0..LANES.len() {
                    detail.spawn(line(SeatText::Buffer(i), color::DIM));
                }
                detail.spawn(kit.caption("Team log"));
                for i in 0..LOG_LINES {
                    detail.spawn(line(SeatText::Log(i), color::DIM));
                }
                detail.spawn(line(SeatText::Arm, color::INK_FAINT));
                detail.spawn(kit.hairline());
            });
            for i in 0..3 {
                p.spawn((
                    ControlButton,
                    widgets::UiButton {
                        disabled: true,
                        ..default()
                    },
                    TeamCard(i),
                    widgets::Tooltip::default(),
                    BorderColor::all(glass::HAIR),
                    Node {
                        margin: UiRect::top(Val::Px(10.0)),
                        padding: UiRect::all(Val::Px(3.0)),
                        border: UiRect::all(Val::Px(1.0)),
                        border_radius: BorderRadius::all(Val::Px(4.0)),
                        ..hbox(12.0)
                    },
                ))
                .with_children(|card| {
                    card.spawn(portrait(44.0, 1.5, TeamIcon(i)));
                    card.spawn(Node {
                        flex_direction: FlexDirection::Column,
                        flex_shrink: 1.0,
                        ..default()
                    })
                    .with_children(|t| {
                        t.spawn((
                            kit.caps("", Face::Caption, size::NAME, color::INK, 0.02),
                            SeatText::TeamName(i),
                        ));
                        t.spawn((
                            kit.text("", Face::Body, size::LABEL, color::DIM),
                            SeatText::TeamStatus(i),
                        ));
                    });
                });
            }
            p.spawn(kit.hairline());
            p.spawn(Node {
                align_items: AlignItems::Start,
                ..hbox(10.0)
            })
            .with_children(|m| {
                m.spawn((
                    kit.art.icon(UiIcon::Message, color::ICE),
                    Node {
                        width: Val::Px(18.0),
                        height: Val::Px(18.0),
                        margin: UiRect::top(Val::Px(1.0)),
                        flex_shrink: 0.0,
                        ..default()
                    },
                ));
                m.spawn(Node {
                    flex_direction: FlexDirection::Column,
                    flex_shrink: 1.0,
                    ..default()
                })
                .with_children(|t| {
                    t.spawn((
                        kit.caps("", Face::Mono, 11.5, color::DIM, 0.02),
                        SeatText::MessageWhen,
                    ));
                    t.spawn((
                        kit.text("", Face::Body, size::BODY - 1.0, color::INK),
                        SeatText::MessageText,
                    ));
                });
            });
            p.spawn((
                kit.text("", Face::Body, size::CAPTION, color::INK_FAINT),
                SeatText::Conn,
                Node {
                    margin: UiRect::top(Val::Px(space::XS)),
                    ..default()
                },
            ));
            p.spawn((
                kit.text("", Face::Body, size::CAPTION, color::AMBER),
                SeatText::ConnectionHelp,
            ));
        });

    // The survey map, bottom right.
    minimap::spawn_minimap(
        &mut commands,
        &kit,
        MINIMAP,
        (
            SeatPanel,
            Slot::Minimap,
            super::controls::Blocks,
            UiInteraction::default(),
            enter(0.2),
            Visibility::Hidden,
        ),
    );

    // The team channel can run past a short window; a hint says more is
    // below when it scrolls.
    commands.spawn((
        SeatScrollHint,
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(space::EDGE),
            bottom: Val::Px(4.0),
            ..default()
        },
        Visibility::Hidden,
        children![kit.caps(
            "Scroll for more",
            Face::Caption,
            size::CAPTION,
            color::DIM,
            0.12
        )],
    ));

    // After `end`: the debrief, a centered glass panel over a flat scrim.
    commands
        .spawn((
            EndCard,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(0.0),
                top: Val::Px(0.0),
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                flex_direction: FlexDirection::Column,
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                ..default()
            },
            BackgroundColor(color::SCRIM),
            GlobalZIndex(20),
            Visibility::Hidden,
        ))
        .with_children(|screen| {
            screen
                .spawn((
                    EndPanel,
                    kit.panel(Node {
                        width: Val::Px(440.0),
                        max_width: Val::Percent(92.0),
                        flex_direction: FlexDirection::Column,
                        row_gap: Val::Px(space::XS + 2.0),
                        padding: UiRect::axes(Val::Px(space::XL + 4.0), Val::Px(space::XL)),
                        ..default()
                    }),
                ))
                .with_children(|p| {
                    p.spawn(kit.caption("Expedition debrief"));
                    p.spawn((
                        kit.caps("", Face::Display, size::TITLE, color::INK, tracking::TITLE),
                        SeatText::EndTitle,
                    ));
                    p.spawn((
                        kit.text("", Face::Body, size::BODY, color::DIM),
                        SeatText::EndBody,
                    ));
                    p.spawn(kit.hairline());
                    for i in 0..END_ROWS {
                        p.spawn((EndRow(i), row())).with_children(|r| {
                            r.spawn((
                                kit.caps(
                                    "",
                                    Face::Caption,
                                    size::LABEL,
                                    color::DIM,
                                    tracking::GAUGE,
                                ),
                                SeatText::EndLabel(i),
                            ));
                            r.spawn((
                                kit.text("", Face::MonoBold, size::NAME, color::INK),
                                SeatText::EndValue(i),
                            ));
                        });
                    }
                });
        });
}

/// Mission seconds a number of ticks costs, to a tenth: "0.3 s".
fn tick_cost(ticks: u32) -> String {
    format!("{:.1} s", ticks as f32 / words::DEFAULT_TICK_RATE)
}

/// The session's rules in words, for the details pane: "commands cost
/// 0.3 s each, fog of war, radio".
pub fn arm_words(arm: &SeatArm) -> String {
    let clock = match arm.clock.as_str() {
        "assigned" => format!(
            "commands cost {} each",
            tick_cost(arm.assigned_latency_ticks.unwrap_or(0))
        ),
        "replay" => "the clock runs while you think".to_string(),
        "paused" => "the clock waits for you".to_string(),
        other => format!("{} clock", other.replace('_', " ")),
    };
    let mut parts = vec![clock];
    if arm.pace_tps > 0.0 {
        parts.push(format!(
            "shown at {:.0}x speed",
            arm.pace_tps / words::DEFAULT_TICK_RATE as f64
        ));
    }
    if arm.fogged {
        parts.push("fog of war".into());
    }
    if arm.messaging {
        parts.push("radio".into());
    }
    parts.join(", ")
}

/// The clock plate's headline and its color. It names no teammate: the
/// runner's clock state says only whether the seat, the world or the team
/// is next.
pub fn headline(clock: Option<&SeatClock>, end: Option<&SeatEnd>) -> (String, Color) {
    if end.is_some() {
        return ("Mission over".into(), color::WARN);
    }
    match clock.map(|c| c.state.as_str()) {
        Some("your_turn") => ("Your turn".into(), color::GOOD),
        Some("running") => ("In motion".into(), color::INK),
        Some("waiting_on_team") => ("Team deciding".into(), color::WARN),
        Some("paused_disconnected") => ("Connection lost".into(), color::CRITICAL),
        Some("ended") => ("Mission over".into(), color::WARN),
        Some(other) => {
            let words = other.replace('_', " ");
            let mut c = words.chars();
            let cap = c
                .next()
                .map(|f| f.to_uppercase().chain(c).collect())
                .unwrap_or_default();
            (cap, color::INK)
        }
        None => ("Joining the expedition".into(), color::INK_FAINT),
    }
}

/// An action name as an "-ing" word.
fn doing(action: &str) -> String {
    match action {
        "move" | "move_to" => "Moving".into(),
        "gather" => "Gathering".into(),
        "process" => "Processing".into(),
        "deposit" => "Delivering".into(),
        "build" => "Building".into(),
        "repair" => "Repairing".into(),
        "interact" => "Operating a field control".into(),
        "wait" | "wait_for" | "advance_ticks" => "Waiting".into(),
        "repel" => "Repelling".into(),
        "quarantine" => "In quarantine".into(),
        other => {
            let words = other.replace('_', " ");
            let mut c = words.chars();
            c.next()
                .map(|f| f.to_uppercase().chain(c).collect())
                .unwrap_or_default()
        }
    }
}

/// What the seat's own scientist is doing, while the world runs:
/// "Moving to Zone 2".
fn own_action(replay: &Replay, frame: &Frame, seat: usize) -> Option<String> {
    let a = frame.agents.get(seat)?;
    if a.action == "noop" || a.action.is_empty() {
        return None;
    }
    Some(match &a.target {
        Some(t) if a.action == "move" || a.action == "move_to" => {
            format!("{} to {}", doing(&a.action), replay.target_label(t))
        }
        Some(t) if a.action == "build" => {
            // Orders and briefings call a comm relay the relay.
            let name = crate::adapter::snake_case(t).replace('_', " ");
            format!("Building the {}", name.trim_start_matches("comm "))
        }
        Some(t) => format!("{} at {}", doing(&a.action), replay.target_label(t)),
        None => doing(&a.action),
    })
}

#[cfg(test)]
#[test]
fn a_build_is_named_as_what_goes_up() {
    for (target, words) in [
        ("FieldStation", "Building the field station"),
        ("CommRelay", "Building the relay"),
    ] {
        let mut frame = Frame::default();
        frame.agents.push(crate::replay::AgentFrame {
            action: "build".into(),
            target: Some(target.into()),
            ..default()
        });
        let said = own_action(&Replay::default(), &frame, 0);
        assert_eq!(said.as_deref(), Some(words));
    }
}

/// The scientist who files a treatment is giving it.
fn care_words(state: &SeatState, words: String) -> String {
    match &state.latest {
        Some(view) if super::treatment::treats(&view.obs) => {
            words.replace("In quarantine", "Giving treatment")
        }
        _ => words,
    }
}

/// Standing-order feedback is available only for explicitly granted crew.
fn order_words(state: &SeatState, scientist: u32) -> Option<String> {
    let controller = state.hello.as_ref()?.controller.as_ref()?;
    if !controller.scientists.contains(&scientist) {
        return None;
    }
    let order = state
        .latest
        .as_ref()?
        .obs
        .orders
        .iter()
        .find(|o| o.scientist == scientist)?;
    let phase = match order.phase.as_str() {
        "traveling" => "traveling",
        "recovering" => "resting",
        "watching" => "watching the gauges",
        waiting if waiting.starts_with("waiting") => waiting,
        "outbound" => "traveling to supplies",
        "returning" | "returning with part of a pack" => "returning to station",
        "gathering" => "gathering supplies",
        "processing" => "making supplies",
        "delivering" | "depositing" => "delivering supplies",
        "building" => "constructing",
        "maintaining" => "maintaining equipment",
        "starting treatment" => "starting treatment",
        "storing" => "storing raw goods",
        "taking" => "collecting stored goods",
        "done" => "finished",
        _ => "working",
    };
    Some(format!("{}: {phase}", words::order(&order.description)))
}

/// The command details describe only this seat's turn and its own visible
/// action.
fn command_words(
    state: &SeatState,
    replay: &Replay,
    frame: &Frame,
    seat: usize,
    arm: &SeatArm,
) -> (&'static str, String, String) {
    let meta = arm
        .assigned_latency_ticks
        .filter(|_| arm.clock == "assigned")
        .map(|ticks| format!("Each command costs {}", tick_cost(ticks)))
        .unwrap_or_default();
    if state.end.is_some() {
        return ("MISSION OVER", "See the debrief".into(), meta);
    }
    if state.hello.as_ref().is_some_and(|h| h.controller.is_some()) {
        let order = order_words(state, seat as u32);
        let environment = state
            .latest
            .as_ref()
            .and_then(|v| conditions::surroundings(&v.obs, arm.pace_tps as f32))
            .unwrap_or_else(|| "B: actions   Tab: scientist".into());
        return if let Some(order) = order {
            ("ORDER UNDER WAY", order, environment.clone())
        } else {
            (
                "CREW CONTROL",
                own_action(replay, frame, seat)
                    .map(|w| care_words(state, w))
                    .unwrap_or_else(|| "B: actions   Tab: scientist".into()),
                environment,
            )
        };
    }
    if state.open_turn().is_some() {
        return if state.read_only {
            (
                "RECORDED TURN",
                format!("{} choosing a command", words::scientist_name(seat)),
                meta,
            )
        } else {
            ("YOUR TURN", "Choose a command".into(), meta)
        };
    }
    if !state.pending.is_empty() {
        return (
            "COMMAND SENT",
            "Waiting for the station to confirm".into(),
            meta,
        );
    }
    if let Some(action) = own_action(replay, frame, seat) {
        return ("UNDER WAY", action, meta);
    }
    match state.clock.as_ref().map(|clock| clock.state.as_str()) {
        Some("waiting_on_team") => ("TEAM CLOCK", "The team is deciding".into(), meta),
        Some("paused_disconnected") => ("CONNECTION PAUSED", "Reconnecting".into(), meta),
        _ => ("WORLD IN MOTION", "No action in progress".into(), meta),
    }
}

/// Why a turn opened, in words.
fn turn_reason(reason: &str) -> String {
    match reason {
        "start" => "The expedition begins".into(),
        "command_landed" => "Your last command is in".into(),
        "wait_ended" => "Wait over".into(),
        "answered" => "Your answer went through".into(),
        "refused" => "That command was refused".into(),
        other => other.replace('_', " "),
    }
}

/// The turn clock's line under the ring: the scientist's action while the
/// world runs, and why the turn opened.
pub fn detail(state: &SeatState, own: Option<String>) -> String {
    let mut parts = Vec::new();
    if let Some(own) = own.filter(|_| {
        state.end.is_none() && state.clock.as_ref().is_some_and(|c| c.state == "running")
    }) {
        parts.push(own);
    }
    if let Some(turn) = state.open_turn() {
        parts.push(turn_reason(&turn.reason));
    }
    parts.join(" · ")
}

fn scientist_heading(hello: &SeatHello, scientist: usize) -> String {
    let name = words::scientist_name(scientist).to_uppercase();
    if hello
        .controller
        .as_ref()
        .is_none_or(|c| c.scientists.len() == 1)
    {
        format!("{name} (YOU)")
    } else {
        name
    }
}

/// One teammate's line in the team panel, from the seat frame only:
/// "Engineer: last seen at Moss Hollow, 4 s ago".
pub fn team_words(
    replay: &Replay,
    hello: &SeatHello,
    frame: &SeatFrame,
    agent: u32,
    now: u64,
) -> Option<String> {
    hello.teammates.iter().find(|t| t.agent_id == agent)?;
    let rate = words::DEFAULT_TICK_RATE;
    let mark = frame.team.iter().find(|m| m.agent == agent);
    let place = match mark.map(|m| &m.place) {
        Some(TeamPlace::InZone(z)) => format!("in view at {}", replay.target_label_zone(*z)),
        Some(TeamPlace::OnRoute) => "in view, on a route".into(),
        Some(TeamPlace::LastSeen { zone, tick }) => {
            let ago = tick.map(|t| format!(", {}", words::ago(now, t, rate)));
            match zone {
                Some(z) => format!(
                    "last seen at {}{}",
                    replay.target_label_zone(*z),
                    ago.unwrap_or_default()
                ),
                None => format!("last seen on a route{}", ago.unwrap_or_default()),
            }
        }
        Some(TeamPlace::Unknown) | None => "not in view".into(),
    };
    let action = mark
        .and_then(|m| m.action.as_deref())
        .filter(|a| !a.is_empty() && !matches!(*a, "idle" | "noop"))
        .map(|a| format!(", {}", doing(a).to_lowercase()))
        .unwrap_or_default();
    Some(format!(
        "{}: {place}{action}",
        words::scientist_name(agent as usize)
    ))
}

/// The debrief's headline for an outcome.
fn end_title(outcome: Option<&str>) -> (&'static str, Color) {
    match outcome {
        Some("win" | "success" | "victory") => ("Mission accomplished", color::INK),
        Some("loss" | "station_lost") => ("Station lost", color::AMBER),
        Some("max_steps_reached" | "max steps reached") => ("Mission complete", color::INK),
        _ => ("Mission ended", color::INK),
    }
}

/// The debrief's stat rows: a label and its final value.
pub fn end_rows(end: &SeatEnd) -> Vec<(String, String)> {
    end_stats(end)
        .into_iter()
        .map(|(label, value, format)| (label, format(value)))
        .collect()
}

/// The debrief body: the outcome, how long the station held and the score.
pub fn end_words(end: &SeatEnd) -> String {
    let outcome = match end.outcome.as_str() {
        "win" | "success" | "victory" => "the crew completed its objective".to_string(),
        "loss" | "station_lost" => "the station was lost".to_string(),
        "max_steps_reached" | "max steps reached" => "the mission clock ran out".to_string(),
        other => other.replace('_', " "),
    };
    let mut lines = vec![format!("Outcome: {outcome}")];
    if let Some(s) = end.survival_ticks {
        lines.push(format!(
            "Held for {} of mission time",
            words::mission_clock(s as f64, words::DEFAULT_TICK_RATE)
        ));
    }
    if let Some(score) = end.score.as_object() {
        let number = |k: &str| score.get(k).and_then(Value::as_f64);
        if let Some(v) = number("deposits") {
            lines.push(format!("Deliveries: {v:.0}"));
        }
        if let Some(v) = number("coverage") {
            let pct = if v <= 1.0 { v * 100.0 } else { v };
            lines.push(format!("Map surveyed: {pct:.0}%"));
        }
        if let Some(v) = number("total_reward") {
            lines.push(format!("Score: {v:.1}"));
        }
    }
    if end.reveal_token.is_some() {
        lines.push("Open the reveal link to watch the whole expedition.".into());
    }
    lines.join("\n")
}

fn set(t: &mut Text, value: String) {
    if t.0 != value {
        t.0 = value;
    }
}

fn set_vis(vis: &mut Visibility, on: bool) {
    let target = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != target {
        *vis = target;
    }
}

/// Keep the sidebar's recent seat-visible messages reachable when it is short.
/// The camera already ignores wheel input outside the map area.
type SidebarScrollQuery<'w, 's> = Query<
    'w,
    's,
    (
        &'static ComputedNode,
        &'static UiGlobalTransform,
        &'static mut ScrollPosition,
        &'static Visibility,
    ),
    (With<CommsPanel>, Without<SeatScrollHint>),
>;

fn scroll_sidebar(
    window: Single<&Window, With<PrimaryWindow>>,
    mut wheel: MessageReader<MouseWheel>,
    mut sidebar: SidebarScrollQuery,
    mut hints: Query<&mut Visibility, (With<SeatScrollHint>, Without<CommsPanel>)>,
) {
    let Ok((computed, transform, mut scroll, visibility)) = sidebar.single_mut() else {
        return;
    };
    let max = ((computed.content_size().y - computed.size().y) * computed.inverse_scale_factor())
        .max(0.0);
    let hovering = window
        .cursor_position()
        .is_some_and(|cursor| computed.contains_point(*transform, cursor * window.scale_factor()));
    for event in wheel.read() {
        if hovering {
            scroll.0.y = scroll_offset(scroll.0.y, max, event.unit, event.y);
        }
    }
    for mut hint in &mut hints {
        set_vis(
            &mut hint,
            *visibility != Visibility::Hidden && max > 2.0 && scroll.0.y < 2.0,
        );
    }
}

fn scroll_offset(current: f32, max: f32, unit: MouseScrollUnit, y: f32) -> f32 {
    let pixels = match unit {
        MouseScrollUnit::Line => y * 24.0,
        MouseScrollUnit::Pixel => y,
    };
    (current - pixels).clamp(0.0, max)
}

fn frac(v: f32, max: f32) -> f32 {
    if max > 0.0 {
        (v / max).clamp(0.0, 1.0)
    } else {
        0.0
    }
}

/// Goods loaded on the transport. The standard supplies and custom cargo
/// arrive through separate parts of the same public seat observation.
pub(crate) fn hold_counts(obs: &SeatObservation) -> Vec<(String, u64, u64)> {
    let Some(hold) = &obs.extraction else {
        return Vec::new();
    };
    let mut counts = Vec::new();
    for (name, value) in [
        ("Heat", &hold.heat_cells),
        ("Fuel", &hold.fuel_rods),
        ("Filters", &hold.filter_compound),
    ] {
        if let Some(value) = value
            && let Some(required) = value["required"].as_u64()
            && required > 0
            && let Some(stored) = value["stored"].as_u64()
        {
            counts.push((name.into(), stored, required));
        }
    }
    for g in obs.scenario_item_progress.iter().flatten() {
        if matches!(g.item, thaw_protocol::types::ItemType::Custom(_)) && g.required > 0 {
            counts.push((
                scenario_item_words(&g.item),
                g.delivered.into(),
                g.required.into(),
            ));
        }
    }
    counts
}

/// Goods past the goal keep arriving; the goal itself is done.
fn delivery_words(progress: &thaw_protocol::wire::ScenarioItemProgress) -> String {
    let item = scenario_item_words(&progress.item);
    if progress.delivered >= progress.required {
        format!("Delivered {item}")
    } else {
        format!(
            "Deliver {item}  {}/{}",
            progress.delivered, progress.required
        )
    }
}

/// The public team counters for configured delivery and structure goals.
/// This deliberately uses only the current seat's filtered observation.
fn scenario_progress_words(
    obs: &SeatObservation,
    episode: &thaw_protocol::seat::SeatEpisode,
) -> Option<String> {
    let mut lines = Vec::new();
    if obs.extraction.is_some() {
        lines.extend(
            hold_counts(obs)
                .into_iter()
                .map(|(name, have, need)| format!("Hold: {name}  {}/{need}", have.min(need))),
        );
    } else if episode.scenario_goal_groups.is_empty() {
        if let Some(items) = &obs.scenario_item_progress {
            lines.extend(items.iter().map(delivery_words));
        }
        if let Some(structures) = &obs.scenario_structure_progress {
            lines.extend(
                structures
                    .iter()
                    .map(|progress| scenario_structure_progress_words(progress, episode)),
            );
        }
    } else {
        use thaw_protocol::seat::SeatScenarioGoal;

        for group in &episode.scenario_goal_groups {
            let group_lines = group
                .goals
                .iter()
                .filter_map(|goal| match goal {
                    SeatScenarioGoal::DeliverItemQuantity { item } => obs
                        .scenario_item_progress
                        .as_ref()?
                        .iter()
                        .find(|progress| progress.item == *item)
                        .map(delivery_words),
                    SeatScenarioGoal::BuildStructure { structure, zone_id } => obs
                        .scenario_structure_progress
                        .as_ref()?
                        .iter()
                        .find(|progress| {
                            progress.structure == *structure && progress.zone_id == *zone_id
                        })
                        .map(|progress| scenario_structure_progress_words(progress, episode)),
                    SeatScenarioGoal::CleanZonePollution { zone_id, max_level } => Some(format!(
                        "Clean zone {}: pollution {} <= {:.2}",
                        zone_id,
                        obs.scenario_pollution_progress
                            .as_deref()
                            .unwrap_or_default()
                            .iter()
                            .find(|p| p.zone_id == *zone_id)
                            .map(|p| format!("{:.2}", p.current_level))
                            .unwrap_or_else(|| "unobserved".into()),
                        max_level
                    )),
                    SeatScenarioGoal::MaintainStructureHealth {
                        structure,
                        zone_id,
                        min_health_fraction,
                    } => Some(format!(
                        "Keep {} at {}: health {}, target {:.0}%",
                        crate::seat::state::resource_words(&format!("{structure:?}")),
                        episode
                            .zones
                            .iter()
                            .find(|zone| zone.zone_id == *zone_id)
                            .and_then(|zone| zone.name.as_deref())
                            .unwrap_or("the field site"),
                        obs.scenario_structure_health_progress
                            .as_deref()
                            .unwrap_or_default()
                            .iter()
                            .find(|p| p.structure == *structure && p.zone_id == *zone_id)
                            .map(|p| format!("{:.0}%", p.health_fraction * 100.0))
                            .unwrap_or_else(|| "unobserved".into()),
                        min_health_fraction * 100.0
                    )),
                    SeatScenarioGoal::SurviveTicks { ticks } => {
                        Some(format!("Survive: {}/{} ticks", obs.tick.min(*ticks), ticks))
                    }
                    SeatScenarioGoal::RepelLeviathan { max_ticks } => Some(format!(
                        "Repel the leviathan within {} ticks; use observed strike windows",
                        max_ticks
                    )),
                    SeatScenarioGoal::MaintainThroughput {
                        min_rate,
                        for_ticks,
                    } => Some(format!(
                        "Maintain throughput of at least {min_rate} for {for_ticks} ticks"
                    )),
                    SeatScenarioGoal::RecoverFromPlague {
                        resource_type,
                        recovery_ticks,
                    } => Some(format!(
                        "Restore 80% of the delivery rate within {recovery_ticks} ticks after plague on {}",
                        crate::seat::state::resource_words(resource_type)
                    )),
                    SeatScenarioGoal::CompleteResearch { node_ids }
                    | SeatScenarioGoal::CompleteAnyResearch { node_ids } => {
                        let unlocked = obs.research_unlocked.as_deref().unwrap_or_default();
                        let completed = node_ids
                            .iter()
                            .filter(|node_id| unlocked.contains(node_id))
                            .count();
                        let names = node_ids
                            .iter()
                            .map(|node_id| crate::seat::state::resource_words(node_id))
                            .collect::<Vec<_>>()
                            .join(", ");
                        if matches!(goal, SeatScenarioGoal::CompleteAnyResearch { .. }) {
                            Some(format!(
                                "Research any of {}  {}/1",
                                names,
                                usize::from(completed > 0)
                            ))
                        } else {
                            Some(format!(
                                "Research {}  {}/{}",
                                names,
                                completed,
                                node_ids.len()
                            ))
                        }
                    }
                })
                .collect::<Vec<_>>();

            if group.any_of && group_lines.len() > 1 {
                lines.push("Complete either:".to_string());
                lines.extend(group_lines.into_iter().map(|line| format!("  {line}")));
            } else {
                lines.extend(group_lines);
            }
        }
    }
    if episode.scenario_goal_groups.is_empty()
        && let Some(pollution) = &obs.scenario_pollution_progress
    {
        lines.extend(pollution.iter().map(|progress| {
            format!(
                "Clean zone {} pollution  {:.2} / {:.2} max",
                progress.zone_id, progress.current_level, progress.max_level,
            )
        }));
    }
    (!lines.is_empty()).then(|| lines.join("\n"))
}

fn scenario_structure_progress_words(
    progress: &thaw_protocol::wire::ScenarioStructureProgress,
    episode: &thaw_protocol::seat::SeatEpisode,
) -> String {
    let structure = crate::seat::state::resource_words(&format!("{:?}", progress.structure));
    let zone = episode
        .zones
        .iter()
        .find(|zone| zone.zone_id == progress.zone_id)
        .and_then(|zone| zone.name.as_deref())
        .map(str::to_string)
        .unwrap_or_else(|| format!("zone {}", progress.zone_id));
    let status = if progress.built { "built" } else { "not built" };
    format!("Build {structure} in {zone}  {status}")
}

fn scenario_item_words(item: &thaw_protocol::types::ItemType) -> String {
    use thaw_protocol::types::ItemType;

    match item {
        ItemType::Custom(id) => {
            let words = crate::seat::state::resource_words(id);
            let mut chars = words.chars();
            chars
                .next()
                .map(|first| first.to_uppercase().chain(chars).collect())
                .unwrap_or_default()
        }
        _ => crate::seat::state::resource_words(&format!("{item:?}")),
    }
}

fn repair_hint(obs: &SeatObservation) -> Option<String> {
    let targets = &obs.available_actions.can_repair;
    if targets.is_empty() {
        return None;
    }
    let choices = targets
        .iter()
        .map(|target| {
            format!(
                "{} using 1 {}",
                super::state::resource_words(&target.structure_type),
                super::state::resource_words(&target.material_item),
            )
        })
        .collect::<Vec<_>>()
        .join("; ");
    Some(format!("Next: repair {choices}"))
}

/// A short prompt built only from the scientist's own observation. It is
/// guidance for using the offered actions, not a separate source of world
/// knowledge.
/// `map_clicks` is false in first person, where the map takes no clicks.
fn priority_words(
    state: &SeatState,
    obs: &SeatObservation,
    map_clicks: bool,
) -> (String, String, Color) {
    let lanes = [
        ("Thermal", &obs.base.subsystems.thermal),
        ("Power", &obs.base.subsystems.power),
        ("Filter", &obs.base.subsystems.biofilter),
    ];
    let lowest = lanes.into_iter().min_by(|a, b| {
        let ratio = |s: &thaw_protocol::seat::SeatSubsystem| {
            if s.buffer_max > 0.0 {
                s.buffer / s.buffer_max
            } else {
                1.0
            }
        };
        ratio(a.1).total_cmp(&ratio(b.1))
    });
    let (goal, color) = if obs.base.integrity <= 30.0 {
        ("Station integrity critical".into(), color::CRITICAL)
    } else if let Some((name, _)) = lanes.into_iter().find(|(_, s)| !s.operational) {
        (format!("{name} offline"), color::CRITICAL)
    } else if let Some((name, lane)) =
        lowest.filter(|(_, s)| s.buffer_max > 0.0 && s.buffer / s.buffer_max <= 0.30)
    {
        (
            format!(
                "{name} reserve low: {:.0}%",
                100.0 * lane.buffer / lane.buffer_max
            ),
            color::WARN,
        )
    } else {
        ("Keep the station supplied".into(), color::INK)
    };
    let next = if state.end.is_some() {
        "Session closed. See the outcome over the map".into()
    } else if state.read_only {
        "Watch this scientist's next decision".into()
    } else if state.open_turn().is_none() {
        if state.queue_max() > 0 {
            "Action underway. Shift+click to queue a command".into()
        } else {
            "Action underway. Watch for your next turn".into()
        }
    } else if let Some(hint) = repair_hint(obs) {
        hint
    } else if !obs.available_actions.can_deposit.is_empty() {
        "Next: deposit cargo at the station (D)".into()
    } else if !obs.available_actions.can_process.is_empty() {
        "Next: process cargo at the station (P)".into()
    } else if obs
        .agent
        .inventory
        .iter()
        .filter(|s| s.item.is_some())
        .count()
        >= obs.agent.inventory.len().saturating_sub(1)
        && obs.agent.inventory.iter().any(|s| s.item.is_some())
        && obs.available_actions.can_move
    {
        "Next: return cargo to the outpost (M)".into()
    } else if !obs.available_actions.can_gather.is_empty() {
        "Next: gather a resource here (G)".into()
    } else if obs.available_actions.can_move && !map_clicks {
        "Next: move to a zone to explore (M)".into()
    } else if obs.available_actions.can_move {
        "Next: click a zone to explore".into()
    } else {
        "Next: wait for the current action (W)".into()
    };
    (goal, next, color)
}

/// A player's receipt for the seat's own result: "Move to Zone 2: under
/// way". The result content is the same observation the controller
/// receives at the next turn.
fn receipt_words(result: &SeatResult, replay: &Replay) -> String {
    let zone = |key: &str| {
        result
            .arguments
            .get(key)
            .and_then(Value::as_u64)
            .map(|z| replay.target_label_zone(z as u32).to_string())
    };
    let target = match result.tool.as_str() {
        "move_to" => zone("target_zone")
            .map(|z| format!(" to {z}"))
            .or_else(|| zone("target_route").map(|_| " along a route".to_string())),
        "repel" => zone("zone").map(|z| format!(" at {z}")),
        _ => None,
    };
    let mut out = words::verb(&result.tool).to_string();
    if let Some(target) = target {
        out.push_str(&target);
    }
    let content: Option<Value> = serde_json::from_str(&result.content).ok();
    let status = content
        .as_ref()
        .and_then(|v| v.pointer("/action/result"))
        .and_then(Value::as_str);
    if let Some(status) = status {
        let status = match status {
            "pending" | "started" => "under way",
            "success" => "done",
            "failure" | "failed" => "failed",
            other => other,
        };
        // A wait result may report the action that was already underway.
        if result.tool == "wait_for" || result.tool == "advance_ticks" {
            out.push_str(&format!(": current action {status}"));
        } else {
            out.push_str(&format!(": {status}"));
        }
    }
    out
}

/// The playhead, or the newest frame before playback starts.
fn now(replay: &Replay, pb: Option<&Playback>) -> f32 {
    pb.map_or(replay.last_tick(), |p| p.tick)
}

/// Show each load separately where samples spoil. Two half loads do
/// not last as long as one full one.
fn road_cargo(carried: &[String]) -> String {
    carried
        .iter()
        .map(|item| {
            let Some((name, amount)) = item.rsplit_once(" x") else {
                return item.clone();
            };
            let short = match name {
                "xenoflora_sample" => "Sample",
                "geothermal_ore" => "Ore",
                "cryo_crystal" => "Crystal",
                _ => return crate::hud::cargo_summary(std::slice::from_ref(item)),
            };
            format!("{short} {amount}")
        })
        .collect::<Vec<_>>()
        .join(", ")
}

/// Pips count occupied slots. The number beside a good counts its units,
/// so a partly spoiled load shrinks even before it frees a slot.
fn cargo_count(carried: &[String], slots: usize) -> String {
    let fill = format!("{}/{slots}", carried.len());
    let (mut raw, mut ready, mut material) = (0u64, 0u64, 0u64);
    let mut first = None;
    let mut mixed = false;
    let mut goods = Vec::new();
    for item in carried {
        let Some((name, quantity)) = item.rsplit_once(" x") else {
            return fill;
        };
        let Ok(n) = quantity.parse::<u32>() else {
            return fill;
        };
        mixed |= *first.get_or_insert(name) != name;
        match name {
            "geothermal_ore" | "cryo_crystal" | "xenoflora_sample" | "obsidian" | "moon_ice"
            | "silica" => raw += u64::from(n),
            "building_material" | "glass" | "ceramic" => material += u64::from(n),
            "heat_cell" | "fuel_rod" | "filter_compound" | "frostglass" => {
                ready += u64::from(n);
                if !goods.contains(&name) {
                    goods.push(name);
                }
            }
            _ => return fill,
        }
    }
    let name = |good: &str, n: u64| -> String {
        let name = match good {
            "geothermal_ore" => "ore",
            "cryo_crystal" => "crystal",
            "xenoflora_sample" if n == 1 => "sample",
            "xenoflora_sample" => "samples",
            "moon_ice" => "ice",
            "heat_cell" => "heat",
            "fuel_rod" => "fuel",
            "filter_compound" if n == 1 => "filter",
            "filter_compound" => "filters",
            "building_material" => "material",
            good => good,
        };
        format!("{n} {name}")
    };
    let Some(first) = first else { return fill };
    if !mixed {
        return format!("{fill}  {}", name(first, raw + ready + material));
    }
    // What can be delivered comes first.
    let mut words = Vec::new();
    match goods[..] {
        [] => {}
        [good] => words.push(name(good, ready)),
        _ => words.push(format!("{ready} ready")),
    }
    if material > 0 && ready > 0 && raw > 0 {
        return format!("{fill} {} + more", words[0]);
    }
    if raw > 0 {
        words.push(format!("{raw} raw"));
    }
    if material > 0 {
        let part = if material == 1 { "part" } else { "parts" };
        words.push(format!("{material} {part}"));
    }
    format!("{fill}  {}", words.join(" "))
}

fn seat_inventory_slots(seat: &SeatState, shared_default: u32) -> usize {
    seat.latest
        .as_ref()
        .map_or(shared_default as usize, |view| {
            view.obs.agent.inventory.len()
        })
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_hud(
    seat: Res<SeatRes>,
    (link, local): (Res<SeatLink>, Option<Res<LocalPanels>>),
    replay: Res<ReplayRes>,
    frames: Res<SeatFrames>,
    (pb, rig): (Option<Res<Playback>>, Option<Res<crate::camera::CameraRig>>),
    mut receipt: ResMut<ReceiptCache>,
    mut panels: Query<
        &mut Visibility,
        (
            With<SeatPanel>,
            Without<AlertStrip>,
            Without<ScenarioProgressCard>,
        ),
    >,
    mut scenario_panels: Query<&mut Visibility, With<ScenarioProgressCard>>,
    mut alert: Query<
        (&mut Visibility, &mut BorderColor),
        (
            With<AlertStrip>,
            Without<SeatPanel>,
            Without<ScenarioProgressCard>,
        ),
    >,
    mut team_cards: Query<(
        &TeamCard,
        &mut Node,
        &mut widgets::UiButton,
        &mut widgets::Tooltip,
    )>,
    mut texts: Query<(&SeatText, &mut Text, &mut TextColor)>,
    mut gauges: Query<(&SeatMeter, &mut Gauge), (Without<Meter>, Without<Segments>)>,
    mut meters: Query<(&SeatMeter, &mut Meter), (Without<Gauge>, Without<Segments>)>,
    mut segments: Query<(&SeatMeter, &mut Segments), (Without<Gauge>, Without<Meter>)>,
    mut pips: Query<&mut Pips, With<CargoPips>>,
) {
    let has_view = !replay.frames.is_empty() && seat.hello.is_some();
    crate::audio::show_debrief(has_view && seat.end.is_some());
    for mut vis in &mut panels {
        set_vis(&mut vis, has_view);
    }
    for mut vis in &mut scenario_panels {
        set_vis(&mut vis, false);
    }
    let Some(hello) = seat.hello.as_ref().filter(|_| has_view) else {
        for (mut vis, _) in &mut alert {
            set_vis(&mut vis, false);
        }
        return;
    };
    let tick = now(&replay, pb.as_deref());
    let frame = replay.frame(tick);
    let sf = frames.at(tick);
    let k = hello.seat as usize;
    let me = frame.agents.get(k);
    let inventory_slots = seat_inventory_slots(&seat, hello.episode.inventory_slots);
    let max_energy = hello.episode.max_energy as f32;
    let bw_max = hello.episode.bandwidth_budget.max as f32;
    let bw = me.and_then(|a| a.bandwidth).map(|b| b as f32);
    let rate = if local.is_some() {
        seat.clock
            .as_ref()
            .map_or(words::DEFAULT_TICK_RATE, |clock| clock.pace_tps as f32)
    } else {
        words::DEFAULT_TICK_RATE
    };

    let buffer = |i: usize| -> (f32, f32) {
        let lane = LANES[i];
        let v = frame
            .buffers
            .as_ref()
            .and_then(|b| b.get(lane))
            .copied()
            .unwrap_or(0.0);
        let max = replay.subsystems.get(lane).map_or(0.0, |s| s.buffer_max);
        (v, max)
    };
    let health = frame.base_health.unwrap_or(0.0);
    let (conn, conn_color) = if link.taken_over {
        ("Seat open in another tab".into(), color::CRITICAL)
    } else if link.capture {
        (String::new(), color::INK_FAINT)
    } else {
        let label = match &link.conn {
            Conn::Open => String::new(),
            Conn::Connecting => "Connecting to the expedition".into(),
            Conn::Retrying { attempt, delay_ms } => format!(
                "Reconnecting in {:.1} s, attempt {attempt}",
                *delay_ms as f32 / 1000.0
            ),
        };
        (label, color::AMBER)
    };
    let now_tick = tick.max(0.0) as u64;
    let log: Vec<_> = seat.log.iter().rev().take(LOG_LINES).collect();
    let map_clicks = rig.is_none_or(|r| super::controls::map_clicks(r.mode));
    let priority = seat
        .latest
        .as_ref()
        .map(|v| priority_words(&seat, &v.obs, map_clicks));
    let alert_words = seat.latest.as_ref().and_then(|v| alert_words(&v.obs));
    let scenario_words = seat
        .latest
        .as_ref()
        .and_then(|v| scenario_progress_words(&v.obs, &hello.episode));
    for mut vis in &mut scenario_panels {
        set_vis(&mut vis, scenario_words.is_some());
    }
    let (command_state, command, command_meta) =
        command_words(&seat, &replay, frame, k, &hello.arm);
    let last_result = seat
        .results
        .values()
        .rev()
        .find(|r| !matches!(r.source.as_str(), "auto" | "timeout"))
        .or_else(|| seat.last_result());
    if receipt.session_id != hello.session_id || receipt.turn_id != last_result.map(|r| r.turn_id) {
        receipt.session_id.clone_from(&hello.session_id);
        receipt.turn_id = last_result.map(|r| r.turn_id);
        receipt.words = last_result
            .map(|r| receipt_words(r, &replay))
            .unwrap_or_default();
    }
    let connection_help = if link.taken_over {
        "This seat is open in another tab. Return to that tab."
    } else if !link.capture && !matches!(&link.conn, Conn::Open) {
        if seat.pending.is_empty() {
            "Reconnecting to your seat. Keep this tab open."
        } else {
            "Reconnecting. Your sent command is kept for resume."
        }
    } else {
        ""
    };
    for (card, mut node, mut button, mut tooltip) in &mut team_cards {
        node.display = if teammate(hello, card.0).is_some() {
            Display::Flex
        } else {
            Display::None
        };
        let mate = teammate(hello, card.0);
        button.disabled = mate.is_none_or(|m| !seat.can_select_scientist(m.agent_id));
        *tooltip = if let Some(mate) = mate.filter(|_| !button.disabled) {
            widgets::Tooltip::new(
                format!("Control {}", words::scientist_name(mate.agent_id as usize)),
                "Select this scientist. Their existing order keeps running.",
            )
        } else if let Some(m) = mate.filter(|m| m.kind.as_deref() == Some("scripted")) {
            widgets::Tooltip::new(
                words::role_name(m.agent_id as usize),
                "Works independently and reports through the radio.",
            )
        } else {
            widgets::Tooltip::default()
        };
    }
    for (mut vis, mut border) in &mut alert {
        set_vis(&mut vis, alert_words.is_some() && seat.end.is_none());
        let edge = BorderColor::all(color::AMBER.with_alpha(0.7));
        if *border != edge {
            *border = edge;
        }
    }
    let carried = me.map_or(Vec::new(), |a| a.carrying.clone());
    let latest = seat.log.iter().rev().find(|line| line.from.is_some());
    for (which, mut t, mut c) in &mut texts {
        match *which {
            SeatText::Integrity => {
                set(&mut t, format!("{health:.0}"));
                c.0 = if health <= 30.0 {
                    color::AMBER
                } else {
                    color::INK
                };
            }
            SeatText::AlertText => {
                if let Some((text, _)) = &alert_words {
                    set(&mut t, text.to_uppercase());
                }
            }
            SeatText::AlertValue => {
                if let Some((_, value)) = &alert_words {
                    set(&mut t, value.clone());
                }
            }
            SeatText::Role => set(&mut t, scientist_heading(hello, k)),
            SeatText::SuitRole => set(&mut t, words::role_name(k).to_uppercase()),
            SeatText::Conn => {
                set(&mut t, conn.clone());
                c.0 = conn_color;
            }
            SeatText::ConnectionHelp => set(&mut t, connection_help.into()),
            SeatText::CommandState => set(&mut t, command_state.into()),
            SeatText::Command => set(&mut t, command.clone()),
            SeatText::CommandMeta => set(&mut t, command_meta.clone()),
            SeatText::Priority => {
                if let Some((goal, _, tone)) = &priority {
                    set(&mut t, goal.clone());
                    c.0 = *tone;
                }
            }
            SeatText::Next => {
                if let Some((_, next, _)) = &priority {
                    set(&mut t, next.clone());
                }
            }
            SeatText::ScenarioProgress => {
                set(&mut t, scenario_words.clone().unwrap_or_default());
            }
            SeatText::Buffer(i) => {
                let (v, max) = buffer(i);
                set(
                    &mut t,
                    format!("{}: {v:.1} of {max:.0}", words::lane(LANES[i])),
                );
            }
            SeatText::Place => {
                let place = sf.map_or_else(|| "Location unknown".into(), |f| f.place.clone());
                let place = if local.is_some() {
                    if let Some(travel) = place
                        .strip_prefix("on the way to ")
                        .and_then(|text| text.strip_suffix(" along"))
                    {
                        format!("To {travel}")
                    } else {
                        place
                    }
                } else {
                    place
                };
                let mut chars = place.chars();
                let cap = chars
                    .next()
                    .map(|f| f.to_uppercase().chain(chars).collect())
                    .unwrap_or_default();
                set(&mut t, cap);
            }
            SeatText::EnergyValue => set(
                &mut t,
                format!(
                    "{:.0}/{max_energy:.0}",
                    me.and_then(|a| a.energy).unwrap_or(0.0)
                ),
            ),
            SeatText::CargoCount => set(&mut t, cargo_count(&carried, inventory_slots)),
            SeatText::Bandwidth => set(
                &mut t,
                bw.map_or_else(
                    || "No radio this session".into(),
                    |b| format!("{b:.0} of {bw_max:.0} message units left"),
                ),
            ),
            SeatText::Cargo => {
                let words = if carried.is_empty() {
                    "Empty".to_string()
                } else if seat.water {
                    road_cargo(&carried)
                } else {
                    crate::hud::cargo_summary(&carried)
                };
                set(&mut t, words);
            }
            SeatText::TeamName(i) => {
                if let Some(mate) = teammate(hello, i) {
                    set(
                        &mut t,
                        words::scientist_name(mate.agent_id as usize).to_uppercase(),
                    );
                    c.0 = palette::agent_color(mate.agent_id as usize);
                }
            }
            SeatText::TeamStatus(i) => {
                let line = teammate(hello, i)
                    .and_then(|mate| {
                        order_words(&seat, mate.agent_id).or_else(|| {
                            team_words(&replay, hello, sf?, mate.agent_id, now_tick).map(|l| {
                                l.split_once(": ")
                                    .map(|(_, rest)| rest.to_string())
                                    .unwrap_or(l)
                            })
                        })
                    })
                    .map(|l| {
                        let mut chars = l.chars();
                        chars
                            .next()
                            .map(|f| f.to_uppercase().chain(chars).collect())
                            .unwrap_or_default()
                    });
                let line = line.unwrap_or_else(|| "Not in view".into());
                let line =
                    match teammate(hello, i).filter(|m| m.kind.as_deref() == Some("scripted")) {
                        Some(m) => format!("{} · {line}", words::role_name(m.agent_id as usize)),
                        None => line,
                    };
                set(&mut t, line);
            }
            SeatText::Log(i) => {
                let (value, tone) = match log.get(i) {
                    Some(l) => (
                        format!("{}  {}", words::mission_clock(l.tick as f64, rate), l.text),
                        if l.warn {
                            color::AMBER
                        } else if let Some(from) = l.from {
                            palette::agent_color(from as usize)
                        } else {
                            color::DIM
                        },
                    ),
                    None if i == 0 => ("No messages yet".into(), color::INK_FAINT),
                    None => (String::new(), color::INK_FAINT),
                };
                set(&mut t, value);
                c.0 = tone;
            }
            SeatText::MessageWhen => set(
                &mut t,
                match latest {
                    Some(m) => format!(
                        "{} · {}",
                        words::mission_clock(m.tick as f64, rate),
                        m.from
                            .map(|a| words::scientist_name(a as usize).to_uppercase())
                            .unwrap_or_default()
                    ),
                    None => "RADIO".into(),
                },
            ),
            SeatText::MessageText => match latest {
                Some(m) => {
                    // The line names its sender; the header already does.
                    let body = m
                        .text
                        .split_once(": ")
                        .map(|(_, rest)| rest)
                        .unwrap_or(&m.text);
                    let mut excerpt: String = body.chars().take(96).collect();
                    if body.chars().count() > 96 {
                        excerpt.push_str("...");
                    }
                    let mut chars = excerpt.chars();
                    let excerpt: String = chars
                        .next()
                        .map(|f| f.to_uppercase().chain(chars).collect())
                        .unwrap_or_default();
                    set(&mut t, excerpt);
                    c.0 = color::INK;
                }
                None => {
                    set(&mut t, "No word from the team yet".into());
                    c.0 = color::INK_FAINT;
                }
            },
            SeatText::Last => set(
                &mut t,
                if receipt.words.is_empty() {
                    "No command resolved yet".into()
                } else {
                    receipt.words.clone()
                },
            ),
            SeatText::Arm => set(&mut t, arm_words(&hello.arm)),
            _ => {}
        }
    }
    for (which, mut gauge) in &mut gauges {
        if let SeatMeter::Lane(i) = *which {
            let (v, max) = buffer(i);
            let f = frac(v, max);
            if gauge.target != f {
                gauge.target = f;
            }
        }
    }
    for (which, mut meter) in &mut meters {
        if let SeatMeter::Lane(i) = *which {
            let (v, max) = buffer(i);
            let f = frac(v, max);
            let label = words::percent(f);
            if meter.target != f {
                meter.target = f;
            }
            if meter.label != label {
                meter.label = label;
            }
        }
        if *which == SeatMeter::Bandwidth {
            let f = frac(bw.unwrap_or(0.0), bw_max);
            let label = format!("{:.0}", bw.unwrap_or(0.0));
            if meter.target != f {
                meter.target = f;
            }
            if meter.label != label {
                meter.label = label;
            }
        }
    }
    for (which, mut bar) in &mut segments {
        if *which == SeatMeter::Energy {
            let f = frac(me.and_then(|a| a.energy).unwrap_or(0.0), max_energy);
            if bar.target != f {
                bar.target = f;
            }
        }
    }
    for mut p in &mut pips {
        let want = Pips {
            filled: carried.len(),
            capacity: inventory_slots.min(widgets::MAX_PIPS),
        };
        if p.filled != want.filled || p.capacity != want.capacity {
            *p = want;
        }
    }
}

/// Put each role's portrait in the scientist card and the team rows.
#[allow(clippy::type_complexity)]
fn update_portraits(
    seat: Res<SeatRes>,
    kit: UiKit,
    mut icons: Query<
        (&mut ImageNode, Option<&TeamIcon>, Option<&RoleIcon>),
        Or<(With<TeamIcon>, With<RoleIcon>)>,
    >,
) {
    let Some(hello) = seat.hello.as_ref() else {
        return;
    };
    let k = hello.seat as usize;
    for (mut image, team, role) in &mut icons {
        let agent = match (team, role) {
            (Some(TeamIcon(i)), _) => match teammate(hello, *i) {
                Some(mate) => mate.agent_id as usize,
                None => continue,
            },
            (_, Some(_)) => k,
            _ => continue,
        };
        let face = kit.art.portrait(agent);
        if image.image != face {
            image.image = face;
        }
    }
}

/// The alert strip's words from the seat's own observation: the most
/// urgent of a failing station, a system offline or a low reserve, and
/// its value ("Filter reserve low", "25%").
fn alert_words(obs: &SeatObservation) -> Option<(String, String)> {
    if obs.base.integrity <= 30.0 {
        return Some((
            "Station integrity critical".into(),
            format!("{:.0}", obs.base.integrity),
        ));
    }
    let lanes = [
        ("Heat", &obs.base.subsystems.thermal),
        ("Power", &obs.base.subsystems.power),
        ("Filter", &obs.base.subsystems.biofilter),
    ];
    if let Some((name, _)) = lanes.iter().find(|(_, s)| !s.operational) {
        return Some((format!("{name} offline"), "0%".into()));
    }
    lanes
        .iter()
        .filter(|(_, s)| s.buffer_max > 0.0)
        .map(|(n, s)| (n, s.buffer / s.buffer_max))
        .filter(|(_, f)| *f <= tokens::LOW_FRACTION as f64)
        .min_by(|a, b| a.1.total_cmp(&b.1))
        .map(|(name, f)| (format!("{name} reserve low"), words::percent(f as f32)))
}

#[allow(clippy::type_complexity)]
fn update_strip(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] local: Option<
        Res<crate::expedition::Expedition>,
    >,
    seat: Res<SeatRes>,
    replay: Res<ReplayRes>,
    pb: Option<Res<Playback>>,
    mut texts: Query<(
        &SeatText,
        &mut Text,
        &mut TextColor,
        &mut TextFont,
        Option<&mut bevy::text::LetterSpacing>,
    )>,
    rings: Query<&MaterialNode<ShapeMaterial>, With<TurnRing>>,
    mut shapes: ResMut<Assets<ShapeMaterial>>,
) {
    let Some(hello) = seat.hello.as_ref() else {
        return;
    };
    if replay.frames.is_empty() {
        return;
    }
    let tick = now(&replay, pb.as_deref());
    let rate = words::DEFAULT_TICK_RATE;
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let rate = local.map_or(rate, |game| game.settings.pace() as f32);
    let own = own_action(&replay, replay.frame(tick), hello.seat as usize);
    // A watcher sees a recorded seat's turn, not "your" turn: there are no
    // keys to answer it with.
    let ready = hello.controller.is_some()
        && super::input::turn_tools(seat.open_turn())
            .iter()
            .any(|tool| tool == "start_game");
    let (head, head_color) = if ready {
        ("Mission ready".to_string(), color::GOOD)
    } else if seat.clock.is_none() && seat.open_turn().is_some() {
        ("Your turn".to_string(), color::GOOD)
    } else {
        headline(seat.clock.as_ref(), seat.end.as_ref())
    };
    let (head, head_color) = if seat.read_only && head == "Your turn" {
        ("Recorded turn".to_string(), color::DIM)
    } else {
        (head, head_color)
    };
    let head_color = if head_color == color::GOOD {
        color::ICE
    } else {
        head_color
    };
    let line = detail(&seat, own);
    let mission = words::mission_clock(tick as f64, rate);
    let left = words::time_left(tick as f64, hello.episode.max_ticks, rate);
    // The mission clock reads the turn number first (art bible 9): this
    // seat's turns so far. Before the first turn it shows the time.
    let turn_no = if hello.controller.is_some() {
        0
    } else {
        seat.turns
            .values()
            .filter(|t| t.tick as f32 <= tick)
            .count()
    };
    let clock = if turn_no > 0 {
        turn_no.to_string()
    } else {
        mission.clone()
    };
    // One clock, one secondary line: the time left, or without a limit
    // what the scientist is doing (the scientist card carries the rest).
    // After the end the clock holds how long the station held, not a
    // countdown.
    let ended = seat.end.as_ref();
    let sub = match ended {
        Some(end) => format!(
            "Held {}",
            words::mission_clock(end.survival_ticks.map_or(tick as f64, |t| t as f64), rate)
        ),
        // The time as the small secondary line, then what is left.
        None => match left {
            Some(l) if turn_no > 0 => format!("{mission} · {l}"),
            Some(l) => l,
            None if turn_no > 0 => mission.clone(),
            None => line,
        },
    };
    let head = head.to_uppercase();
    // A long caption ("MISSION OVER") steps down to 11 px at .16em to fit
    // inside the ring.
    let (caption_size, caption_track) = if head.chars().count() > 9 {
        (11.0, 0.16)
    } else {
        (13.0, 0.22)
    };
    for (which, mut t, mut c, mut font, mut track) in &mut texts {
        match which {
            SeatText::Headline => {
                set(&mut t, head.clone());
                c.0 = head_color;
                if font.font_size != bevy::text::FontSize::Px(caption_size) {
                    font.font_size = bevy::text::FontSize::Px(caption_size);
                }
                let want = bevy::text::LetterSpacing::Rem(caption_track);
                if let Some(track) = track.as_mut()
                    && **track != want
                {
                    **track = want;
                }
            }
            SeatText::ClockSub => set(&mut t, sub.clone()),
            SeatText::Clock => set(&mut t, clock.clone()),
            _ => {}
        }
    }
    // The ring is full once the mission is over.
    let f = if ended.is_some() {
        1.0
    } else {
        frac(
            tick,
            hello
                .episode
                .max_ticks
                .map_or(replay.last_tick(), |m| m as f32),
        )
    };
    for ring in &rings {
        if let Some(mut m) = shapes.get_mut(&ring.0)
            && (m.u.params.y - f).abs() > 1e-4
        {
            m.set_value(f);
        }
    }
}

#[allow(clippy::type_complexity)]
/// Count the debrief's stats up from zero when the end arrives.
fn count_up_debrief(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] local: Option<
        Res<crate::expedition::Expedition>,
    >,
    mut commands: Commands,
    seat: Res<SeatRes>,
    values: Query<(Entity, &SeatText)>,
    mut shown: Local<Option<String>>,
) {
    let key = seat
        .end
        .as_ref()
        .map(|e| format!("{}:{:?}:{}", e.outcome, e.survival_ticks, e.score));
    if *shown == key {
        return;
    }
    shown.clone_from(&key);
    let Some(end) = seat.end.as_ref() else {
        return;
    };
    let stats = end_stats(end);
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let stats = if let Some(game) = local.as_deref() {
        let mut stats = stats;
        if let Some(ticks) = end.survival_ticks
            && let Some(held) = stats.first_mut()
        {
            held.1 = ticks as f32 / game.settings.pace() as f32;
        }
        stats
    } else {
        stats
    };
    for (entity, which) in &values {
        if let SeatText::EndValue(i) = which
            && let Some((_, value, format)) = stats.get(*i)
        {
            commands
                .entity(entity)
                .insert(CountUp::new(*value, motion::COUNT, *format));
        }
    }
}

/// The debrief stats as numbers and how each reads: held time, deliveries,
/// map surveyed and score, for `end_rows` and the count-ups.
type EndStat = (String, f32, fn(f32) -> String);

fn end_stats(end: &SeatEnd) -> Vec<EndStat> {
    let mut stats: Vec<EndStat> = Vec::new();
    if let Some(s) = end.survival_ticks {
        stats.push((
            "Held for".into(),
            words::seconds(s as f64, words::DEFAULT_TICK_RATE) as f32,
            |v| words::clock(v.round() as u64),
        ));
    }
    if let Some(score) = end.score.as_object() {
        let number = |k: &str| score.get(k).and_then(Value::as_f64);
        if let Some(v) = number("deposits") {
            stats.push(("Deliveries".into(), v as f32, |v| format!("{v:.0}")));
        }
        if let Some(v) = number("coverage") {
            let pct = if v <= 1.0 { v * 100.0 } else { v };
            stats.push(("Map surveyed".into(), pct as f32, |v| format!("{v:.0}%")));
        }
        if let Some(v) = number("total_reward") {
            stats.push(("Score".into(), v as f32, |v| format!("{v:.1}")));
        }
    }
    stats
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn update_cards(
    seat: Res<SeatRes>,
    link: Res<SeatLink>,
    replay: Res<ReplayRes>,
    load: Option<Res<crate::asset_source::ArtLoad>>,
    warmup: Option<Res<ViewWarmup>>,
    mut waiting: Query<
        (&mut Visibility, Option<&mut BackgroundColor>),
        (With<WaitingCard>, Without<EndCard>),
    >,
    mut ended: Query<&mut Visibility, (With<EndCard>, Without<WaitingCard>)>,
    mut end_rows_q: Query<(&EndRow, &mut Node)>,
    mut texts: Query<(&SeatText, &mut Text, &mut TextColor)>,
) {
    let has_view = !replay.frames.is_empty() && seat.hello.is_some();
    let preparing = has_view && seat.end.is_none() && warmup.is_some_and(|warmup| warmup.pending);
    for (mut vis, background) in &mut waiting {
        set_vis(&mut vis, !has_view || preparing);
        if let Some(mut background) = background {
            background.0 = color::SCRIM.with_alpha(if preparing { 1.0 } else { 0.72 });
        }
    }
    for mut vis in &mut ended {
        set_vis(&mut vis, has_view && seat.end.is_some());
    }
    let (title, tone) = end_title(seat.end.as_ref().map(|end| end.outcome.as_str()));
    let rows = seat.end.as_ref().map(end_rows).unwrap_or_default();
    for (r, mut node) in &mut end_rows_q {
        let want = if r.0 < rows.len() {
            Display::Flex
        } else {
            Display::None
        };
        if node.display != want {
            node.display = want;
        }
    }
    for (which, mut t, mut c) in &mut texts {
        match which {
            SeatText::Waiting => {
                let (label, _) = link.conn.label();
                let value = if let Some(load) = load.as_deref().filter(|load| !load.complete()) {
                    c.0 = if load.failed.is_some() {
                        color::CRITICAL
                    } else {
                        color::DIM
                    };
                    load.message()
                } else if preparing {
                    "Preparing view".into()
                } else if link.taken_over {
                    link.status.clone()
                } else {
                    format!("{label}\n{}", link.status)
                };
                set(&mut t, value);
            }
            SeatText::EndTitle => {
                set(&mut t, title.into());
                c.0 = tone;
            }
            SeatText::EndBody => {
                if let Some(end) = &seat.end {
                    let first = end_words(end)
                        .lines()
                        .next()
                        .unwrap_or_default()
                        .to_string();
                    let first = first.strip_prefix("Outcome: ").unwrap_or(&first);
                    let mut chars = first.chars();
                    let line: String = chars
                        .next()
                        .map(|f| f.to_uppercase().chain(chars).collect())
                        .unwrap_or_default();
                    set(&mut t, format!("{line}."));
                }
            }
            SeatText::EndLabel(i) => {
                if let Some((label, _)) = rows.get(*i) {
                    set(&mut t, label.to_uppercase());
                }
            }
            _ => {}
        }
    }
}

/// Redraw the survey map when what the seat knows changes.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_minimap(
    mut commands: Commands,
    kit: UiKit,
    seat: Res<SeatRes>,
    replay: Res<ReplayRes>,
    frames: Res<SeatFrames>,
    world: Res<super::SeatWorldRes>,
    pb: Option<Res<Playback>>,
    rig: Option<Res<crate::camera::CameraRig>>,
    fog: Option<Res<crate::overlay_fog::FogView>>,
    anchors: Option<Res<crate::fx::station::StationAnchors>>,
    mut canvases: Query<(Entity, &MinimapCanvas, &mut MinimapDrawn)>,
) {
    let Some(hello) = seat.hello.as_ref() else {
        return;
    };
    if replay.frames.is_empty() {
        return;
    }
    let tick = now(&replay, pb.as_deref());
    let k = hello.seat as usize;
    let me = replay
        .frame(tick)
        .agents
        .get(k)
        .and_then(|a| Some((k, Vec2::new(a.x?, a.y?))));
    let mut marks =
        minimap::seat_minimap(&replay.map, frames.at(tick), me, |id| world.0.route_ok(id));
    // In first person the seat's mark shows which way the eye looks: the
    // camera's own heading, from this seat's positions up to the playhead.
    if rig.is_some_and(|r| r.mode.is_ego()) {
        minimap::with_heading(
            &mut marks,
            crate::ego::heading_in(
                &replay,
                crate::ego::EgoInputs {
                    fog: fog.as_deref(),
                    anchors: anchors.as_deref(),
                },
                k,
                tick,
            ),
        );
    }
    for (entity, canvas, mut drawn) in &mut canvases {
        if drawn.0 != marks || drawn.1 != canvas.size {
            minimap::draw_minimap(&mut commands, &kit, entity, canvas.size, &marks);
            drawn.0.clone_from(&marks);
            drawn.1 = canvas.size;
        }
    }
}

/// Which seat alerts are showing, so each fires once when it starts.
#[derive(Resource, Default)]
struct SeatAlerts {
    session: String,
    low: [bool; 3],
    integrity: bool,
    /// A view has been read: the first view's state is not news.
    seen: bool,
}

/// Toasts from the seat's own observation: a reserve running low, the
/// station's integrity critical. Nothing a teammate sees.
fn seat_alerts(seat: Res<SeatRes>, mut alerts: ResMut<SeatAlerts>, mut queue: ResMut<ToastQueue>) {
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    if alerts.session != hello.session_id {
        *alerts = SeatAlerts {
            session: hello.session_id.clone(),
            ..default()
        };
    }
    let subsystems = &view.obs.base.subsystems;
    for (i, lane) in [
        &subsystems.thermal,
        &subsystems.power,
        &subsystems.biofilter,
    ]
    .into_iter()
    .enumerate()
    {
        // The alert strip under the turn clock carries low reserves; a toast
        // marks only the moment one drops.
        let low = lane.buffer_max > 0.0 && lane.buffer / lane.buffer_max <= 0.30;
        if low && !alerts.low[i] && alerts.seen {
            queue.push(Toast::new(
                UiIcon::lane(LANES[i]),
                &format!("{} reserve low", words::reserve(LANES[i])),
                &format!(
                    "{} left. Bring supplies to the station",
                    words::percent((lane.buffer / lane.buffer_max) as f32)
                ),
                Tone::Warn,
            ));
        }
        alerts.low[i] = low;
    }
    let critical = view.obs.base.integrity <= 30.0;
    if critical && !alerts.integrity && alerts.seen {
        queue.push(Toast::new(
            UiIcon::Integrity,
            "Station failing",
            "Integrity is critical",
            Tone::Critical,
        ));
    }
    alerts.integrity = critical;
    alerts.seen = true;
}

/// A teammate's mark on the map: a hollow ring at the zone it was last
/// seen in, or a badge beside the seat's scientist while it is in view on
/// a route (the seat is told no point on the route).
#[derive(Component)]
struct TeamMarkRoot(u32);

#[derive(Component)]
struct TeamMarkRing(u32);

#[derive(Component)]
struct TeamMarkLabel(u32);

fn spawn_marks(
    mut commands: Commands,
    seat: Res<SeatRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(hello) = seat.hello.as_ref() else {
        return;
    };
    let scope = DespawnOnExit(ViewState::Ready);
    let hollow = meshes.add(Annulus::new(8.0, 10.5));
    for mate in &hello.teammates {
        let color = palette::agent_color(mate.agent_id as usize);
        commands
            .spawn((
                scope.clone(),
                TeamMarkRoot(mate.agent_id),
                Transform::from_xyz(0.0, 0.0, MARK_Z),
                Visibility::Hidden,
                ScreenScaled,
            ))
            .with_children(|c| {
                c.spawn((
                    TeamMarkRing(mate.agent_id),
                    Mesh2d(hollow.clone()),
                    MeshMaterial2d(materials.add(color.with_alpha(0.7))),
                    Transform::default(),
                ));
                c.spawn((
                    TeamMarkLabel(mate.agent_id),
                    Text2d::new(""),
                    label_font(11.0),
                    TextColor(color.with_alpha(0.9)),
                    TextBackgroundColor(Color::BLACK.with_alpha(0.55)),
                    Anchor::CENTER_LEFT,
                    Transform::from_xyz(13.0, 0.0, 0.1),
                ));
            });
    }
}

/// Where a teammate's mark goes and what it says, from the seat frame.
/// Pixel offsets are applied under the screen-scaled root.
pub fn mark_for(
    replay: &Replay,
    frame: &SeatFrame,
    agent: u32,
    now: u64,
) -> Option<(Vec2, bool, String)> {
    let mark = frame.team.iter().find(|m| m.agent == agent)?;
    match &mark.place {
        TeamPlace::LastSeen {
            zone: Some(z),
            tick,
        } => {
            let zone = replay.map.zones.iter().find(|q| q.id == *z)?;
            let ago = tick.map_or(String::new(), |t| {
                format!(", {}", words::ago(now, t, words::DEFAULT_TICK_RATE))
            });
            Some((
                Vec2::new(zone.x, zone.y),
                true,
                format!(
                    " {} last seen here{ago} ",
                    words::scientist_name(agent as usize)
                ),
            ))
        }
        // The restricted observation has no route position for this teammate.
        // The sidebar already reports their status; pinning a world badge to
        // the selected scientist obscures that scientist and suggests a
        // position that the seat does not actually know.
        TeamPlace::OnRoute => None,
        _ => None,
    }
}

#[allow(clippy::type_complexity)]
fn update_marks(
    seat: Res<SeatRes>,
    replay: Res<ReplayRes>,
    frames: Res<SeatFrames>,
    pb: Res<Playback>,
    mut roots: Query<(&TeamMarkRoot, &mut Transform, &mut Visibility), Without<TeamMarkLabel>>,
    mut rings: Query<(&TeamMarkRing, &mut Visibility), Without<TeamMarkRoot>>,
    mut labels: Query<
        (&TeamMarkLabel, &mut Text2d, &mut Transform),
        (Without<TeamMarkRoot>, Without<TeamMarkRing>),
    >,
) {
    let Some(hello) = seat.hello.as_ref() else {
        return;
    };
    let frame = frames.at(pb.tick);
    let now = pb.tick.max(0.0) as u64;
    let marks: Vec<(u32, Option<(Vec2, bool, String)>)> = hello
        .teammates
        .iter()
        .map(|mate| {
            let m = frame.and_then(|f| mark_for(&replay, f, mate.agent_id, now));
            (mate.agent_id, m)
        })
        .collect();
    let find = |a: u32| {
        marks
            .iter()
            .find(|(k, _)| *k == a)
            .and_then(|(_, m)| m.as_ref())
    };
    for (root, mut t, mut vis) in &mut roots {
        match find(root.0) {
            Some((at, _, _)) => {
                t.translation.x = at.x;
                t.translation.y = at.y;
                set_vis(&mut vis, true);
            }
            None => set_vis(&mut vis, false),
        }
    }
    for (ring, mut vis) in &mut rings {
        set_vis(&mut vis, find(ring.0).is_some_and(|m| m.1));
    }
    for (label, mut text, mut t) in &mut labels {
        if let Some((_, ring, words)) = find(label.0) {
            if text.0 != *words {
                text.0 = words.clone();
            }
            // A badge sits under the seat's scientist, a row per teammate;
            // a ring's label beside the ring.
            let slot = hello
                .teammates
                .iter()
                .position(|m| m.agent_id == label.0)
                .unwrap_or(0) as f32;
            let want = if *ring {
                Vec3::new(13.0, 0.0, 0.1)
            } else {
                Vec3::new(14.0, -30.0 - 16.0 * slot, 0.1)
            };
            if t.translation != want {
                t.translation = want;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn notices_follow_a_wrapping_scientist_card_at_ui_scale() {
        let mut app = App::new();
        app.init_resource::<ToastLane>()
            .insert_resource(UiScale(0.8))
            .add_systems(Update, stack_left);
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        let card = app
            .world_mut()
            .spawn((
                Slot::Who,
                Node {
                    top: Val::Px(24.0),
                    ..default()
                },
                ComputedNode {
                    size: Vec2::new(200.0, 160.0),
                    inverse_scale_factor: 1.25,
                    ..default()
                },
                Visibility::Inherited,
            ))
            .id();
        app.update();
        assert_eq!(app.world().resource::<ToastLane>().top, 224.0 + space::MD);
        app.world_mut()
            .get_mut::<ComputedNode>(card)
            .unwrap()
            .size
            .y = 220.0;
        app.update();
        assert_eq!(app.world().resource::<ToastLane>().top, 299.0 + space::MD);
    }

    #[test]
    fn short_window_notices_leave_the_crew_and_goals_clear() {
        let mut app = App::new();
        app.init_resource::<ToastLane>()
            .insert_resource(UiScale(1.0))
            .add_systems(Update, stack_left);
        let window = app
            .world_mut()
            .spawn((
                Window {
                    resolution: bevy::window::WindowResolution::new(900, 506),
                    ..default()
                },
                PrimaryWindow,
            ))
            .id();
        app.world_mut().resource_mut::<ToastLane>().width = 240.0;
        app.world_mut().resource_mut::<ToastLane>().max = 1;
        for (slot, top, bottom, height) in [
            (Slot::Who, Val::Px(12.0), Val::Auto, 126.0),
            (Slot::Scenario, Val::Px(90.0), Val::Auto, 70.0),
            (Slot::Comms, Val::Auto, Val::Px(108.0), 218.0),
        ] {
            app.world_mut().spawn((
                slot,
                Node {
                    top,
                    bottom,
                    ..default()
                },
                ComputedNode {
                    size: Vec2::new(240.0, height),
                    ..default()
                },
                Visibility::Inherited,
            ));
        }
        app.update();
        let lane = app.world().resource::<ToastLane>();
        assert_eq!(lane.left, 900.0 - edge_for(900.0) - 240.0);
        assert_eq!(lane.top, 160.0 + space::MD);
        app.world_mut()
            .get_mut::<Window>(window)
            .unwrap()
            .resolution
            .set(900.0, 900.0);
        app.update();
        let lane = app.world().resource::<ToastLane>();
        assert_eq!(lane.left, edge_for(900.0));
        assert_eq!(lane.top, 138.0 + space::MD);
    }
    #[test]
    fn measured_short_receipts_fit_below_the_scientist_without_covering_the_crew() {
        let mut app = App::new();
        app.init_resource::<ToastLane>()
            .insert_resource(UiScale(1.0))
            .add_systems(Update, stack_left);
        app.world_mut().spawn((
            Window {
                resolution: (640, 480).into(),
                ..default()
            },
            PrimaryWindow,
        ));
        {
            let mut lane = app.world_mut().resource_mut::<ToastLane>();
            lane.width = 200.0;
            lane.max = 1;
        }
        for (slot, top, bottom, height) in [
            (Slot::Who, Val::Px(10.0), Val::Auto, 128.0),
            (Slot::Comms, Val::Auto, Val::Px(127.0), 145.0),
            (Slot::Alert, Val::Px(120.0), Val::Auto, 38.0),
        ] {
            app.world_mut().spawn((
                slot,
                Node {
                    top,
                    bottom,
                    ..default()
                },
                ComputedNode {
                    size: Vec2::new(200.0, height),
                    ..default()
                },
                Visibility::Inherited,
            ));
        }
        let root = app
            .world_mut()
            .spawn((ToastLaneRoot, ComputedNode::default()))
            .id();
        // Preposition the empty lane before the first receipt is drawn.
        for height in [0.0, 44.0] {
            app.world_mut()
                .get_mut::<ComputedNode>(root)
                .unwrap()
                .size
                .y = height;
            app.update();
            let lane = app.world().resource::<ToastLane>();
            assert_eq!(lane.left, edge_for(640.0));
            assert_eq!(lane.top, 138.0 + space::MD);
            assert!(lane.top + height + space::MD <= 208.0);
        }
        // A genuinely taller notice still leaves the crew's panel clear.
        app.world_mut()
            .get_mut::<ComputedNode>(root)
            .unwrap()
            .size
            .y = 70.0;
        app.update();
        let lane = app.world().resource::<ToastLane>();
        assert_eq!(lane.left, 640.0 - edge_for(640.0) - 200.0);
        assert_eq!(lane.top, 158.0 + space::MD);
        // So does a short one, while the order list is up.
        app.world_mut()
            .get_mut::<ComputedNode>(root)
            .unwrap()
            .size
            .y = 44.0;
        app.update();
        assert_eq!(app.world().resource::<ToastLane>().left, edge_for(640.0));
        let panel = app
            .world_mut()
            .spawn((
                super::super::controls::PreviewCard,
                InheritedVisibility::VISIBLE,
                Node {
                    bottom: Val::Px(280.0),
                    ..default()
                },
                ComputedNode {
                    size: Vec2::new(200.0, 40.0),
                    ..default()
                },
            ))
            .id();
        app.update();
        assert_eq!(
            app.world().resource::<ToastLane>().left,
            640.0 - edge_for(640.0) - 200.0
        );
        // Writing a rally occupies the same space as the order picker.
        app.world_mut()
            .entity_mut(panel)
            .remove::<super::super::controls::PreviewCard>()
            .insert(super::super::controls::ComposerCard);
        app.update();
        assert_eq!(
            app.world().resource::<ToastLane>().left,
            640.0 - edge_for(640.0) - 200.0
        );
        // A side-by-side composer frees the gap on the left again.
        app.world_mut().get_mut::<Node>(panel).unwrap().left = Val::Px(232.);
        app.update();
        assert_eq!(app.world().resource::<ToastLane>().left, edge_for(640.0));
    }

    #[test]
    fn growing_receipts_move_the_complete_subtree_in_the_current_layout_frame() {
        use bevy::app::{HierarchyPropagatePlugin, PropagateSet};
        use bevy::camera::{ComputedCameraValues, RenderTargetInfo, Viewport};
        use bevy::ui::update::{propagate_ui_target_cameras, update_clipping_system};
        use bevy::ui::{
            ComputedUiRenderTargetInfo, ComputedUiTargetCamera, UiSystems, ui_layout_system,
            ui_surface::UiSurface,
        };
        fn apply_lane(lane: Res<ToastLane>, mut roots: Query<&mut Node, With<ToastLaneRoot>>) {
            for mut node in &mut roots {
                node.left = Val::Px(lane.left);
                node.top = Val::Px(lane.top);
            }
        }
        for scale in [1.0, 0.8] {
            let mut app = App::new();
            app.add_plugins(MinimalPlugins)
                .insert_resource(UiScale(scale))
                .init_resource::<UiSurface>()
                .init_resource::<bevy::text::TextPipeline>()
                .init_resource::<bevy::text::FontCx>()
                .init_resource::<bevy::text::RemSize>()
                .init_resource::<bevy::text::ScaleCx>()
                .add_plugins(HierarchyPropagatePlugin::<ComputedUiTargetCamera>::new(
                    PostUpdate,
                ))
                .add_plugins(HierarchyPropagatePlugin::<ComputedUiRenderTargetInfo>::new(
                    PostUpdate,
                ))
                .add_systems(Update, (stack_left, apply_lane).chain())
                .add_systems(
                    PostUpdate,
                    (
                        ApplyDeferred,
                        propagate_ui_target_cameras,
                        ui_layout_system.in_set(UiSystems::Layout),
                    )
                        .chain(),
                )
                .add_systems(
                    PostUpdate,
                    (stack_left, present_notices)
                        .chain()
                        .after(UiSystems::Layout)
                        .before(UiSystems::PostLayout),
                )
                .add_systems(
                    PostUpdate,
                    update_clipping_system.in_set(UiSystems::PostLayout),
                );
            app.configure_sets(
                PostUpdate,
                PropagateSet::<ComputedUiTargetCamera>::default()
                    .after(propagate_ui_target_cameras)
                    .before(UiSystems::Layout),
            );
            app.configure_sets(
                PostUpdate,
                PropagateSet::<ComputedUiRenderTargetInfo>::default()
                    .after(propagate_ui_target_cameras)
                    .before(UiSystems::Layout),
            );
            app.world_mut().spawn((
                Window {
                    resolution: (640, 480).into(),
                    ..default()
                },
                PrimaryWindow,
            ));
            app.world_mut().spawn((
                Camera2d,
                Camera {
                    computed: ComputedCameraValues {
                        target_info: Some(RenderTargetInfo {
                            physical_size: UVec2::new(640, 480),
                            scale_factor: 1.0,
                        }),
                        ..default()
                    },
                    viewport: Some(Viewport {
                        physical_size: UVec2::new(640, 480),
                        ..default()
                    }),
                    ..default()
                },
            ));
            app.insert_resource(ToastLane {
                width: 200.0 / scale,
                max: 1,
                ..default()
            });
            for (slot, top, bottom, height) in [
                (Slot::Who, Val::Px(10.0 / scale), Val::Auto, 128.0),
                (Slot::Comms, Val::Auto, Val::Px(127.0 / scale), 145.0),
                (Slot::Alert, Val::Px(120.0 / scale), Val::Auto, 38.0),
            ] {
                app.world_mut().spawn((
                    slot,
                    Node {
                        position_type: PositionType::Absolute,
                        top,
                        bottom,
                        width: Val::Px(200.0 / scale),
                        height: Val::Px(height / scale),
                        ..default()
                    },
                    Visibility::Inherited,
                ));
            }
            let root = app
                .world_mut()
                .spawn((
                    ToastLaneRoot,
                    Node {
                        position_type: PositionType::Absolute,
                        width: Val::Px(200.0 / scale),
                        flex_direction: FlexDirection::Column,
                        overflow: Overflow::clip(),
                        ..default()
                    },
                ))
                .id();
            for _ in 0..3 {
                app.update();
            }
            let child = app
                .world_mut()
                .spawn((
                    Node {
                        height: Val::Px(44.0 / scale),
                        width: Val::Px(200.0 / scale),
                        flex_shrink: 0.0,
                        ..default()
                    },
                    ChildOf(root),
                ))
                .id();
            let nested = app
                .world_mut()
                .spawn((
                    Node {
                        width: Val::Px(40.0 / scale),
                        height: Val::Px(10.0 / scale),
                        margin: UiRect {
                            left: Val::Px(5.0 / scale),
                            top: Val::Px(7.0 / scale),
                            ..default()
                        },
                        ..default()
                    },
                    ChildOf(child),
                ))
                .id();
            for height in [44.0, 70.0, 44.0, 70.0] {
                app.world_mut().get_mut::<Node>(child).unwrap().height = Val::Px(height / scale);
                // One update is the regression: no extra settling frame.
                app.update();
                let edge = edge_for(640.0 / scale) * scale;
                let wanted = if height == 44.0 {
                    Vec2::new(edge, 138.0 + space::MD * scale).round()
                } else {
                    Vec2::new(640.0 - edge - 200.0, 158.0 + space::MD * scale).round()
                };
                for (entity, offset) in [
                    (root, Vec2::ZERO),
                    (child, Vec2::ZERO),
                    (nested, Vec2::new(5.0, 7.0)),
                ] {
                    let computed = app.world().get::<ComputedNode>(entity).unwrap();
                    let global = app.world().get::<UiGlobalTransform>(entity).unwrap();
                    let actual = global.translation - computed.size() * 0.5;
                    assert!(
                        actual.distance(wanted + offset) < 0.001,
                        "scale {scale}, height {height}: {actual:?} vs {:?}",
                        wanted + offset
                    );
                }
                let clip = app.world().get::<bevy::ui::CalculatedClip>(child).unwrap();
                assert!(clip.contains_point(wanted + Vec2::splat(0.5)));
                assert!(clip.contains_point(wanted + Vec2::new(199.5, height - 0.5)));
                assert!(!clip.contains_point(wanted + Vec2::new(-0.5, 0.5)));
                assert!(!clip.contains_point(wanted + Vec2::new(200.5, height - 0.5)));
                let before = *app.world().get::<UiGlobalTransform>(nested).unwrap();
                app.update();
                assert_eq!(
                    app.world().get::<UiGlobalTransform>(nested).unwrap(),
                    &before,
                    "the next layout must not move the notice again"
                );
            }
        }
    }

    use crate::seat::fixtures;
    use crate::seat::model::{self, SeatWorld};
    use thaw_protocol::seat::{SeatRepairTarget, SeatServerMessage};

    #[test]
    fn view_entry_waits_for_readiness_and_rearms_only_on_entry_or_session_change() {
        use crate::camera::CameraMode::{Ego, Scene};
        let mut warmup = ViewWarmup::default();
        warmup.observe(1, None, false);
        assert!(!warmup.pending);
        warmup.observe(1, Some(Scene), false);
        assert!(
            warmup.pending,
            "initial scene preparation also needs coverage"
        );
        warmup.observe(1, Some(Scene), true);
        assert!(!warmup.pending);
        warmup.observe(1, Some(Ego), true);
        assert!(warmup.pending, "a previous view cannot release a new entry");
        for _ in 0..100 {
            warmup.observe(1, Some(Ego), false);
            assert!(warmup.pending, "elapsed frames cannot replace readiness");
        }
        warmup.observe(1, Some(Ego), true);
        assert!(!warmup.pending);
        warmup.observe(1, Some(Ego), false);
        assert!(
            !warmup.pending,
            "ordinary work must not restart the entry screen"
        );
        warmup.observe(1, Some(Scene), false);
        assert!(warmup.pending, "the returning scene must also be prepared");
        warmup.observe(1, Some(Scene), true);
        assert!(!warmup.pending);
        warmup.observe(1, None, false);
        assert!(!warmup.pending, "captures never use live preparation");
        warmup.observe(2, Some(Scene), false);
        assert!(warmup.pending, "a new session cannot inherit old readiness");
    }

    #[test]
    fn a_discovery_keeps_live_controls_open_only_after_local_view_entry() {
        use crate::camera::{CameraMode, CameraRig};
        use crate::ui::screens::Screen;

        let (mut seat, mut replay, _) = session_state(Some(60));
        replay.live = true;
        seat.end = None;
        seat.read_only = false;
        let mut app = App::new();
        app.insert_resource(SeatRes(seat))
            .insert_resource(ReplayRes(replay))
            .insert_resource(SeatLink::new("Nansen", default()))
            .insert_resource(LocalPanels)
            .insert_resource(Screen::Play)
            .insert_resource(State::new(ViewState::Ready))
            .init_resource::<CameraRig>()
            .init_resource::<ViewWarmup>()
            .add_systems(Update, (update_view_warmup, update_cards).chain());
        let cover = app
            .world_mut()
            .spawn((WaitingCard, Visibility::Hidden))
            .id();
        let check = |app: &mut App, blocked| {
            app.update();
            assert_eq!(app.world().resource::<ViewWarmup>().preparing(), blocked);
            assert_eq!(
                *app.world().get::<Visibility>(cover).unwrap() != Visibility::Hidden,
                blocked
            );
        };
        let discover = |app: &mut App| {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            replay.generation += 1;
            replay.discoveries += 1;
        };
        check(&mut app, true);
        discover(&mut app);
        check(&mut app, true);
        // Stand in for the first complete render. Subsequent frames have
        // unfinished constructors and still need working orders.
        app.world_mut().resource_mut::<ViewWarmup>().pending = false;
        discover(&mut app);
        check(&mut app, false);
        check(&mut app, false);
        discover(&mut app);
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Ego;
        check(&mut app, true);
        app.world_mut().resource_mut::<ViewWarmup>().pending = false;
        app.world_mut().resource_mut::<SeatRes>().read_only = true;
        discover(&mut app);
        check(&mut app, true);
        app.world_mut().resource_mut::<ViewWarmup>().pending = false;
        app.world_mut().resource_mut::<SeatRes>().read_only = false;
        app.world_mut().resource_mut::<ReplayRes>().generation += 1;
        check(&mut app, true);
        app.world_mut().resource_mut::<ViewWarmup>().pending = false;
        app.insert_resource(super::super::controls::UiProbe(true));
        discover(&mut app);
        check(&mut app, true);
    }

    #[test]
    fn the_actual_waiting_card_covers_preparation_and_preserves_loading_failures() {
        let (mut state, replay, _) = session_state(Some(60));
        state.end = None;
        assert!(!replay.frames.is_empty());
        assert!(state.hello.is_some());
        let mut app = App::new();
        app.insert_resource(SeatRes(state))
            .insert_resource(SeatLink::from_capture("warmup", Vec::new()))
            .insert_resource(ReplayRes(replay))
            .insert_resource(ViewWarmup {
                pending: true,
                ..default()
            })
            .add_systems(Update, update_cards);
        let card = app
            .world_mut()
            .spawn((
                WaitingCard,
                Visibility::Hidden,
                BackgroundColor(color::SCRIM),
            ))
            .id();
        let text = app
            .world_mut()
            .spawn((SeatText::Waiting, Text::default(), TextColor(color::DIM)))
            .id();
        app.update();
        assert_ne!(
            *app.world().get::<Visibility>(card).unwrap(),
            Visibility::Hidden
        );
        assert_eq!(
            app.world().get::<BackgroundColor>(card).unwrap().0.alpha(),
            1.0
        );
        assert_eq!(app.world().get::<Text>(text).unwrap().0, "Preparing view");
        app.world_mut().resource_mut::<ViewWarmup>().pending = false;
        app.update();
        assert_eq!(
            *app.world().get::<Visibility>(card).unwrap(),
            Visibility::Hidden
        );
        app.world_mut().resource_mut::<ViewWarmup>().pending = true;
        app.insert_resource(crate::asset_source::ArtLoad {
            done: 9,
            total: 9,
            failed: Some("assets/terrain/rime_field_v1_f32.bin"),
            ..default()
        });
        app.update();
        assert!(
            app.world()
                .get::<Text>(text)
                .unwrap()
                .0
                .contains("World loading failed")
        );
        assert_eq!(
            app.world().get::<TextColor>(text).unwrap().0,
            color::CRITICAL
        );
    }

    #[test]
    fn the_actual_seat_waiting_card_displays_required_loading_failure() {
        let mut app = App::new();
        app.insert_resource(SeatRes(super::super::state::SeatState::new(true)))
            .insert_resource(SeatLink::from_capture("empty", Vec::new()))
            .insert_resource(ReplayRes::default())
            .insert_resource(crate::asset_source::ArtLoad {
                done: 9,
                total: 9,
                failed: Some("assets/terrain/rime_field_v1_f32.bin"),
                ..default()
            })
            .add_systems(Update, update_cards);
        let card = app
            .world_mut()
            .spawn((WaitingCard, Visibility::Hidden))
            .id();
        let text = app
            .world_mut()
            .spawn((SeatText::Waiting, Text::default(), TextColor(color::DIM)))
            .id();
        app.update();
        assert_ne!(
            *app.world().get::<Visibility>(card).unwrap(),
            Visibility::Hidden
        );
        assert!(
            app.world()
                .get::<Text>(text)
                .unwrap()
                .0
                .contains("World loading failed")
        );
        assert_eq!(
            app.world().get::<TextColor>(text).unwrap().0,
            color::CRITICAL
        );
        assert!(app.world().resource::<SeatRes>().hello.is_none());
        assert!(app.world().resource::<ReplayRes>().frames.is_empty());
    }

    // Bevy rejects a system whose queries can touch the same component
    // mutably, but only when the system first runs. Initializing it here
    // catches an overlap that only a seat capture would otherwise hit.
    #[test]
    fn update_hud_queries_are_disjoint() {
        let mut world = bevy::ecs::world::World::new();
        let mut system = bevy::ecs::system::IntoSystem::into_system(update_hud);
        bevy::ecs::system::System::initialize(&mut system, &mut world);
    }

    #[test]
    fn bottom_corner_panels_rise_over_the_keys_only_when_compact() {
        // The first-person survey map sat under a full-width command bar
        // at 640x480; it now rises with the team channel.
        assert_eq!(over_keys(true, true, 12.0, 0.0), 108.0);
        assert_eq!(over_keys(true, false, 12.0, 140.0), 12.0);
        assert_eq!(over_keys(false, true, 24.0, 140.0), 24.0);
        assert_eq!(over_keys(true, true, 12.0, 140.0), 152.0 + space::MD);
    }

    #[test]
    fn samples_in_the_same_pack_can_spoil_at_different_times() {
        assert_eq!(
            road_cargo(&["xenoflora_sample x2".into(), "xenoflora_sample x5".into()]),
            "Sample 2, Sample 5"
        );
    }

    #[test]
    fn the_cargo_count_tells_ore_from_finished_goods() {
        let pack = |items: &[&str]| {
            let items: Vec<String> = items.iter().map(|i| i.to_string()).collect();
            cargo_count(&items, 4)
        };
        assert_eq!(pack(&[]), "0/4");
        assert_eq!(pack(&["building_material x2"]), "1/4  2 material");
        assert_eq!(pack(&["ceramic x1"]), "1/4  1 ceramic");
        assert_eq!(pack(&["filter_compound x1"]), "1/4  1 filter");
        assert_eq!(
            pack(&["filter_compound x2", "filter_compound x3"]),
            "2/4  5 filters"
        );
        assert_eq!(
            pack(&["xenoflora_sample x5", "xenoflora_sample x3"]),
            "2/4  8 samples"
        );
        assert_eq!(
            pack(&["building_material x2", "geothermal_ore x5"]),
            "2/4  5 raw 2 parts"
        );
        assert_eq!(
            pack(&["geothermal_ore x5", "cryo_crystal x5"]),
            "2/4  10 raw"
        );
        assert_eq!(
            pack(&["geothermal_ore x5", "heat_cell x4"]),
            "2/4  4 heat 5 raw"
        );
        assert_eq!(
            pack(&["heat_cell x4", "fuel_rod x2", "building_material x1"]),
            "3/4  6 ready 1 part"
        );
        assert_eq!(
            pack(&[
                "building_material x2",
                "xenoflora_sample x5",
                "filter_compound x2"
            ]),
            "3/4 2 filters + more"
        );
    }

    #[test]
    fn cargo_capacity_comes_from_the_acting_seat_view() {
        let (mut seat, _, _) = session_state(None);
        let shared_default = seat.hello.as_ref().unwrap().episode.inventory_slots;
        let mut before_view = seat.clone();
        before_view.latest = None;
        assert_eq!(
            seat_inventory_slots(&before_view, shared_default),
            shared_default as usize
        );
        let slot = thaw_protocol::seat::SeatSlot {
            slot: 0,
            item: None,
            quantity: 0.0,
            quality: 0.0,
        };
        seat.latest.as_mut().unwrap().obs.agent.inventory = vec![slot; 3];
        assert_eq!(seat_inventory_slots(&seat, shared_default), 3);
    }

    #[test]
    fn the_hold_lists_the_goods_owed_including_custom_cargo() {
        let (mut seat, _, _) = session_state(None);
        let episode = &seat.hello.as_ref().unwrap().episode;
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.extraction = Some(thaw_protocol::seat::SeatExtraction {
            heat_cells: Some(serde_json::json!({"stored": 8, "required": 20})),
            fuel_rods: Some(serde_json::json!({"stored": 4, "required": 18})),
            filter_compound: Some(serde_json::json!({"stored": 0, "required": 0})),
            ticks_until_extraction: Some(300),
        });
        obs.scenario_item_progress = Some(vec![thaw_protocol::wire::ScenarioItemProgress {
            item: thaw_protocol::types::ItemType::Custom("frostglass".into()),
            delivered: 12,
            required: 24,
        }]);
        assert_eq!(
            scenario_progress_words(obs, episode).as_deref(),
            Some("Hold: Heat  8/20\nHold: Fuel  4/18\nHold: Frostglass  12/24")
        );
    }

    #[test]
    fn goals_met_never_count_past_what_was_asked() {
        let (mut seat, _, _) = session_state(None);
        let mut episode = seat.hello.as_ref().unwrap().episode.clone();
        episode.scenario_goal_groups = Vec::new();
        let fuel = thaw_protocol::types::ItemType::FuelRod;
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        let progress = |delivered| {
            Some(vec![thaw_protocol::wire::ScenarioItemProgress {
                item: fuel.clone(),
                delivered,
                required: 6,
            }])
        };
        let grouped = {
            let mut e = episode.clone();
            e.scenario_goal_groups = vec![thaw_protocol::seat::SeatScenarioGoalGroup {
                any_of: false,
                goals: vec![thaw_protocol::seat::SeatScenarioGoal::DeliverItemQuantity {
                    item: fuel.clone(),
                }],
            }];
            e
        };
        for (delivered, line) in [
            (5, "Deliver fuel rod  5/6"),
            (6, "Delivered fuel rod"),
            (21, "Delivered fuel rod"),
        ] {
            obs.scenario_item_progress = progress(delivered);
            for episode in [&episode, &grouped] {
                let words = scenario_progress_words(obs, episode).unwrap();
                assert!(words.ends_with(line), "{delivered}: {words}");
            }
        }

        obs.scenario_item_progress = None;
        obs.extraction = Some(thaw_protocol::seat::SeatExtraction {
            heat_cells: Some(serde_json::json!({"stored": 23, "required": 20})),
            fuel_rods: None,
            filter_compound: None,
            ticks_until_extraction: Some(300),
        });
        assert_eq!(
            scenario_progress_words(obs, &episode).as_deref(),
            Some("Hold: Heat  20/20")
        );
    }

    #[test]
    fn scenario_progress_uses_the_latest_seat_view_and_hides_when_absent() {
        let (mut seat, _, _) = session_state(None);
        let hello = seat.hello.as_mut().unwrap();
        if let Some(zone) = hello.episode.zones.iter_mut().find(|z| z.zone_id == 3) {
            zone.name = Some("Meltwater Basin".into());
        } else {
            hello.episode.zones.push(thaw_protocol::seat::SeatZone {
                zone_id: 3,
                name: Some("Meltwater Basin".into()),
                position: thaw_protocol::seat::SeatPoint { x: 0.0, y: 0.0 },
                initial_terrain: "ice".into(),
            });
        }
        let episode = hello.episode.clone();
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.scenario_item_progress = Some(vec![
            thaw_protocol::wire::ScenarioItemProgress {
                item: thaw_protocol::types::ItemType::FuelRod,
                delivered: 1,
                required: 2,
            },
            thaw_protocol::wire::ScenarioItemProgress {
                item: thaw_protocol::types::ItemType::Custom("frostglass".into()),
                delivered: 3,
                required: 5,
            },
        ]);
        obs.scenario_structure_progress =
            Some(vec![thaw_protocol::wire::ScenarioStructureProgress {
                structure: thaw_protocol::types::StructureType::CommRelay,
                zone_id: 3,
                built: false,
            }]);
        assert_eq!(
            scenario_progress_words(obs, &episode).as_deref(),
            Some(
                "Deliver fuel rod  1/2\nDeliver Frostglass  3/5\nBuild comm relay in Meltwater Basin  not built"
            )
        );

        obs.scenario_item_progress = None;
        obs.scenario_structure_progress = None;
        assert_eq!(scenario_progress_words(obs, &episode), None);
    }

    #[test]
    fn scenario_progress_marks_required_goals_as_all_of() {
        let (mut seat, _, _) = session_state(None);
        let episode = &mut seat.hello.as_mut().unwrap().episode;
        episode.scenario_goal_groups = vec![
            thaw_protocol::seat::SeatScenarioGoalGroup {
                any_of: false,
                goals: vec![thaw_protocol::seat::SeatScenarioGoal::DeliverItemQuantity {
                    item: thaw_protocol::types::ItemType::FuelRod,
                }],
            },
            thaw_protocol::seat::SeatScenarioGoalGroup {
                any_of: false,
                goals: vec![thaw_protocol::seat::SeatScenarioGoal::BuildStructure {
                    structure: thaw_protocol::types::StructureType::CommRelay,
                    zone_id: 3,
                }],
            },
        ];
        let mut episode = episode.clone();
        if let Some(zone) = episode.zones.iter_mut().find(|z| z.zone_id == 3) {
            zone.name = Some("Meltwater Basin".into());
        }
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.scenario_item_progress = Some(vec![thaw_protocol::wire::ScenarioItemProgress {
            item: thaw_protocol::types::ItemType::FuelRod,
            delivered: 1,
            required: 2,
        }]);
        obs.scenario_structure_progress =
            Some(vec![thaw_protocol::wire::ScenarioStructureProgress {
                structure: thaw_protocol::types::StructureType::CommRelay,
                zone_id: 3,
                built: false,
            }]);

        assert_eq!(
            scenario_progress_words(obs, &episode).as_deref(),
            Some("Deliver fuel rod  1/2\nBuild comm relay in Meltwater Basin  not built")
        );
    }

    #[test]
    fn scenario_progress_labels_alternate_goals_as_either_or() {
        let (mut seat, _, _) = session_state(None);
        let episode = &mut seat.hello.as_mut().unwrap().episode;
        episode.scenario_goal_groups = vec![thaw_protocol::seat::SeatScenarioGoalGroup {
            any_of: true,
            goals: vec![
                thaw_protocol::seat::SeatScenarioGoal::BuildStructure {
                    structure: thaw_protocol::types::StructureType::CommRelay,
                    zone_id: 3,
                },
                thaw_protocol::seat::SeatScenarioGoal::DeliverItemQuantity {
                    item: thaw_protocol::types::ItemType::FuelRod,
                },
                thaw_protocol::seat::SeatScenarioGoal::CompleteResearch {
                    node_ids: vec!["power_focus".to_string()],
                },
            ],
        }];
        let mut episode = episode.clone();
        if let Some(zone) = episode.zones.iter_mut().find(|zone| zone.zone_id == 3) {
            zone.name = Some("Meltwater Basin".into());
        } else {
            episode.zones.push(thaw_protocol::seat::SeatZone {
                zone_id: 3,
                name: Some("Meltwater Basin".into()),
                position: thaw_protocol::seat::SeatPoint { x: 0.0, y: 0.0 },
                initial_terrain: "frozen".into(),
            });
        }
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.scenario_item_progress = Some(vec![thaw_protocol::wire::ScenarioItemProgress {
            item: thaw_protocol::types::ItemType::FuelRod,
            delivered: 0,
            required: 1,
        }]);
        obs.scenario_structure_progress =
            Some(vec![thaw_protocol::wire::ScenarioStructureProgress {
                structure: thaw_protocol::types::StructureType::CommRelay,
                zone_id: 3,
                built: false,
            }]);
        obs.research_unlocked = Some(vec!["survey".to_string(), "power_focus".to_string()]);

        assert_eq!(
            scenario_progress_words(obs, &episode).as_deref(),
            Some(
                "Complete either:\n  Build comm relay in Meltwater Basin  not built\n  Deliver fuel rod  0/1\n  Research power focus  1/1"
            )
        );
    }

    #[test]
    fn all_mission_kinds_survive_an_alternate_group_without_invented_progress() {
        use thaw_protocol::seat::{SeatScenarioGoal as Goal, SeatScenarioGoalGroup};
        let (mut seat, _, _) = session_state(None);
        let mut episode = seat.hello.as_ref().unwrap().episode.clone();
        episode.scenario_goal_groups = vec![SeatScenarioGoalGroup {
            any_of: true,
            goals: vec![
                Goal::MaintainThroughput {
                    min_rate: 0.5,
                    for_ticks: 20,
                },
                Goal::RecoverFromPlague {
                    resource_type: "XenofloraSample".into(),
                    recovery_ticks: 60,
                },
                Goal::CompleteAnyResearch {
                    node_ids: vec!["survey".into(), "power_focus".into()],
                },
            ],
        }];
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.research_unlocked = Some(vec!["survey".into(), "power_focus".into()]);
        let words = scenario_progress_words(obs, &episode).unwrap();
        assert!(words.starts_with("Complete either:"));
        assert!(words.contains("Maintain throughput of at least 0.5 for 20 ticks"));
        assert!(words.contains("within 60 ticks after plague"));
        assert!(words.contains("Research any of survey, power focus  1/1"));
        obs.research_unlocked = None;
        assert!(
            scenario_progress_words(obs, &episode)
                .unwrap()
                .contains("  0/1")
        );
    }

    #[test]
    fn structure_health_goals_use_player_names_and_a_plain_target() {
        use thaw_protocol::seat::{SeatScenarioGoal, SeatScenarioGoalGroup};
        use thaw_protocol::types::StructureType;
        let (mut seat, _, _) = session_state(None);
        let mut episode = seat.hello.as_ref().unwrap().episode.clone();
        episode
            .zones
            .iter_mut()
            .find(|zone| zone.zone_id == 2)
            .unwrap()
            .name = Some("Meltwater Basin".into());
        episode.scenario_goal_groups = vec![SeatScenarioGoalGroup {
            any_of: false,
            goals: vec![SeatScenarioGoal::MaintainStructureHealth {
                structure: StructureType::CommRelay,
                zone_id: 2,
                min_health_fraction: 0.8,
            }],
        }];
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.scenario_structure_health_progress =
            Some(vec![thaw_protocol::wire::ScenarioStructureHealthProgress {
                structure: StructureType::CommRelay,
                zone_id: 2,
                present: true,
                health_fraction: 0.65,
                required_fraction: 0.8,
            }]);
        assert_eq!(
            scenario_progress_words(obs, &episode).unwrap(),
            "Keep comm relay at Meltwater Basin: health 65%, target 80%"
        );
    }

    #[test]
    fn pollution_goal_progress_uses_only_visible_seat_entries() {
        let (mut seat, _, _) = session_state(None);
        let mut episode = seat.hello.as_ref().unwrap().episode.clone();
        if let Some(zone) = episode.zones.iter_mut().find(|zone| zone.zone_id == 2) {
            zone.name = Some("Private Basin".into());
        }
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.scenario_pollution_progress =
            Some(vec![thaw_protocol::wire::ScenarioPollutionProgress {
                zone_id: 2,
                current_level: 0.31,
                max_level: 0.25,
            }]);

        let words = scenario_progress_words(obs, &episode).unwrap();
        assert_eq!(words, "Clean zone 2 pollution  0.31 / 0.25 max");
        assert!(!words.contains("Private Basin"));

        let mut grouped = episode.clone();
        grouped.scenario_goal_groups = vec![thaw_protocol::seat::SeatScenarioGoalGroup {
            any_of: false,
            goals: vec![thaw_protocol::seat::SeatScenarioGoal::CleanZonePollution {
                zone_id: 2,
                max_level: 0.25,
            }],
        }];
        let grouped_words = scenario_progress_words(obs, &grouped).unwrap();
        assert_eq!(grouped_words.matches("Clean zone").count(), 1);
        assert!(grouped_words.contains("0.31 <= 0.25"));

        // The simulator omits hidden targets from this filtered list. An
        // empty list must not reveal a goal or leave an empty progress card.
        obs.scenario_pollution_progress = Some(Vec::new());
        assert_eq!(scenario_progress_words(obs, &episode), None);
        obs.scenario_pollution_progress = None;
        assert_eq!(scenario_progress_words(obs, &episode), None);
    }

    #[test]
    fn repair_hint_names_the_offered_material_and_keeps_the_default_readable() {
        let (mut seat, _, _) = session_state(Some(1000));
        seat.read_only = false;
        let next_seq = seat.last_seq + 1;
        seat.apply(thaw_protocol::seat::SeatServerMessage::Turn(
            thaw_protocol::seat::SeatTurn {
                seq: next_seq,
                turn_id: 99,
                tick: 1000,
                reason: "command_landed".into(),
                tools: vec!["wait_for".into()],
                queue_len: 0,
                reminder_in_s: 60.0,
                timeout_in_s: 600.0,
                reminded: false,
            },
        ));
        assert!(seat.open_turn().is_some());
        {
            let obs = &mut seat.latest.as_mut().unwrap().obs;
            obs.available_actions.can_repair = vec![SeatRepairTarget {
                structure_id: 8,
                structure_type: "CommRelay".into(),
                material_item: "building_material".into(),
            }];
        }
        let obs = &seat.latest.as_ref().unwrap().obs;
        assert_eq!(
            repair_hint(obs).as_deref(),
            Some("Next: repair comm relay using 1 building material")
        );
        assert_eq!(
            priority_words(&seat, obs, true).1,
            "Next: repair comm relay using 1 building material"
        );

        seat.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_repair[0]
            .material_item = "glass".into();
        let obs = &seat.latest.as_ref().unwrap().obs;
        assert_eq!(
            repair_hint(obs).as_deref(),
            Some("Next: repair comm relay using 1 glass")
        );
        assert_eq!(
            priority_words(&seat, obs, true).1,
            "Next: repair comm relay using 1 glass"
        );

        seat.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_repair
            .push(SeatRepairTarget {
                structure_id: 9,
                structure_type: "FieldStation".into(),
                material_item: "ceramic".into(),
            });
        let obs = &seat.latest.as_ref().unwrap().obs;
        assert_eq!(
            repair_hint(obs).as_deref(),
            Some("Next: repair comm relay using 1 glass; field station using 1 ceramic")
        );
    }

    #[test]
    fn repair_hint_is_absent_without_a_legal_target_for_this_seat() {
        let (seat, _, _) = session_state(None);
        let obs = &seat.latest.as_ref().unwrap().obs;
        assert!(obs.available_actions.can_repair.is_empty());
        assert_eq!(repair_hint(obs), None);
    }

    #[test]
    fn sidebar_scroll_keeps_messages_reachable_without_overshooting() {
        assert_eq!(scroll_offset(0.0, 160.0, MouseScrollUnit::Line, -3.0), 72.0);
        assert_eq!(
            scroll_offset(72.0, 160.0, MouseScrollUnit::Pixel, -200.0),
            160.0
        );
        assert_eq!(
            scroll_offset(160.0, 160.0, MouseScrollUnit::Line, 20.0),
            0.0
        );
    }

    fn session_state(until: Option<u64>) -> (SeatState, Replay, SeatFrames) {
        let msgs = crate::seat::link::capture_until(fixtures::session(), until);
        let mut s = SeatState::new(true);
        let mut replay = Replay::default();
        let mut world = SeatWorld::default();
        let mut frames = SeatFrames::default();
        for m in msgs {
            if let state::Change::View(v) = s.apply(m.clone()) {
                let hello = s.hello.as_ref().unwrap();
                model::grow_nodes(&mut replay, &v.obs);
                let (f, sf) = model::frames_from_view(&replay, &mut world, hello, v.tick, &v.obs);
                replay.push_frame(f);
                frames.push(sf);
            } else if let SeatServerMessage::Hello(h) = &m {
                let (r, w) = model::replay_from_hello(h);
                replay = r;
                world = w;
            }
        }
        (s, replay, frames)
    }

    use crate::seat::state;

    #[test]
    fn the_strip_never_names_a_teammate() {
        let (s, replay, _) = session_state(None);
        let names: Vec<String> = s
            .hello
            .as_ref()
            .unwrap()
            .teammates
            .iter()
            .map(|t| t.name.clone())
            .collect();
        for state_name in [
            "your_turn",
            "running",
            "waiting_on_team",
            "paused_disconnected",
            "ended",
        ] {
            let clock = SeatClock {
                seq: 1,
                tick: 10,
                state: state_name.into(),
                pace_tps: 120.0,
            };
            let (head, _) = headline(Some(&clock), None);
            let mut st = s.clone();
            st.clock = Some(clock);
            st.end = None;
            let line = detail(&st, None);
            for n in &names {
                assert!(!head.contains(n.as_str()) && !line.contains(n.as_str()));
            }
            assert!(!line.contains("tick") && !line.contains("turn 1"), "{line}");
        }
        let clock = SeatClock {
            seq: 1,
            tick: 10,
            state: "waiting_on_team".into(),
            pace_tps: 120.0,
        };
        assert_eq!(headline(Some(&clock), None).0, "Team deciding");
        let _ = replay;
    }

    #[test]
    fn command_card_uses_only_own_seat_and_clock() {
        let (seat, replay, _) = session_state(Some(3244));
        let hello = seat.hello.as_ref().unwrap();
        let tick = replay.last_tick();
        let (state, command, meta) = command_words(
            &seat,
            &replay,
            replay.frame(tick),
            hello.seat as usize,
            &hello.arm,
        );
        assert!(!state.is_empty() && !command.is_empty());
        assert_eq!(meta, "Each command costs 0.3 s");
        assert!(!command.contains("Scientist") && !command.contains("S0"));
        for teammate in &hello.teammates {
            assert!(!command.contains(&teammate.name));
        }
    }

    #[test]
    fn team_lines_and_marks_come_from_the_seat_frame() {
        let (s, replay, frames) = session_state(None);
        let hello = s.hello.as_ref().unwrap();
        let mut kinds = std::collections::BTreeSet::new();
        for f in &frames.0 {
            let line = team_words(&replay, hello, f, 1, f.tick).unwrap();
            assert!(line.starts_with("Kepler: "), "{line}");
            assert!(!line.contains("ticks"), "{line}");
            kinds.insert(
                line.split(": ")
                    .nth(1)
                    .unwrap()
                    .split([',', ' '])
                    .take(2)
                    .collect::<Vec<_>>()
                    .join(" "),
            );
            if let Some((at, ring, _)) = mark_for(&replay, f, 1, f.tick) {
                assert!(ring);
                assert!(replay.map.zones.iter().any(|z| z.x == at.x && z.y == at.y));
            }
        }
        assert!(kinds.contains("in view"), "{kinds:?}");
        assert!(kinds.contains("last seen"), "{kinds:?}");
    }

    #[test]
    fn unseen_companions_are_not_claimed_to_be_silent() {
        let (state, replay, frames) = session_state(None);
        let hello = state.hello.as_ref().unwrap();
        let mut frame = frames.0[0].clone();
        frame.team.clear();
        assert_eq!(
            team_words(&replay, hello, &frame, 1, frame.tick).as_deref(),
            Some("Kepler: not in view")
        );
        assert_eq!(scientist_heading(hello, 0), "FOURIER (YOU)");
        let mut commander = hello.clone();
        commander.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![0, 1, 2, 3],
        });
        assert_eq!(scientist_heading(&commander, 0), "FOURIER");
    }

    #[test]
    fn crew_rows_keep_the_other_three_scientists_after_selection() {
        let (state, _, _) = session_state(None);
        let mut hello = state.hello.unwrap();
        hello.teammates = (0..4)
            .map(|agent_id| SeatTeammate {
                agent_id,
                name: words::scientist_name(agent_id as usize),
                kind: Some("human".into()),
            })
            .collect();
        for selected in 0..4 {
            hello.seat = selected;
            let visible: Vec<_> = (0..3)
                .map(|i| teammate(&hello, i).unwrap().agent_id)
                .collect();
            assert_eq!(
                visible,
                (0..4)
                    .filter(|agent| *agent != selected)
                    .collect::<Vec<_>>()
            );
            assert!(teammate(&hello, 3).is_none());
        }
    }

    #[test]
    fn order_feedback_requires_the_scientists_grant() {
        use thaw_protocol::seat::{SeatController, SeatOrder};
        let (mut state, _, _) = session_state(None);
        state.latest.as_mut().unwrap().obs.orders.push(SeatOrder {
            scientist: 1,
            description: "Supply power".into(),
            phase: "returning".into(),
            started_tick: 0,
        });
        assert_eq!(order_words(&state, 1), None);
        state.hello.as_mut().unwrap().controller = Some(SeatController {
            name: "player".into(),
            scientists: vec![0],
        });
        assert_eq!(order_words(&state, 1), None);
        state
            .hello
            .as_mut()
            .unwrap()
            .controller
            .as_mut()
            .unwrap()
            .scientists
            .push(1);
        assert_eq!(
            order_words(&state, 1).as_deref(),
            Some("Supply power: returning to station")
        );
        state.latest.as_mut().unwrap().obs.orders[0].phase = "internal_future_phase".into();
        assert_eq!(
            order_words(&state, 1).as_deref(),
            Some("Supply power: working")
        );
    }

    #[test]
    fn teammate_activity_uses_readable_actions_and_suppresses_idle_commands() {
        let (s, replay, frames) = session_state(None);
        let hello = s.hello.as_ref().unwrap();
        let mut frame = frames
            .0
            .iter()
            .find(|f| f.team.iter().any(|m| m.agent == 1))
            .unwrap()
            .clone();
        for (action, expected) in [
            ("noop", ""),
            ("idle", ""),
            ("gather", ", gathering"),
            ("deposit", ", delivering"),
            ("repair", ", repairing"),
        ] {
            frame.team.iter_mut().find(|m| m.agent == 1).unwrap().action = Some(action.into());
            let line = team_words(&replay, hello, &frame, 1, frame.tick).unwrap();
            if expected.is_empty() {
                assert!(!line.contains(action), "{line}");
            } else {
                assert!(line.ends_with(expected), "{line}");
            }
        }
    }

    #[test]
    fn the_end_card_reads_the_end_message() {
        let (s, _, _) = session_state(None);
        let body = end_words(s.end.as_ref().unwrap());
        assert!(
            body.starts_with("Outcome: the mission clock ran out\nHeld for 1:43 of mission time"),
            "{body}"
        );
        assert!(body.contains("Score: 12.6"), "{body}");
        let (early, _, _) = session_state(Some(1000));
        assert!(early.end.is_none());
    }

    #[test]
    fn the_receipt_uses_only_seat_messages() {
        let (seat, replay, _) = session_state(Some(18));
        let receipt = receipt_words(seat.last_result().unwrap(), &replay);
        assert_eq!(receipt, "Move to Zone 2: under way");
    }

    #[test]
    fn the_debrief_rows_are_mono_stats() {
        let (s, _, _) = session_state(None);
        let rows = end_rows(s.end.as_ref().unwrap());
        assert_eq!(rows[0], ("Held for".to_string(), "1:43".to_string()));
        assert!(
            rows.iter().any(|(l, v)| l == "Score" && v == "12.6"),
            "{rows:?}"
        );
    }

    #[test]
    fn the_arm_reads_as_words() {
        let (s, _, _) = session_state(Some(10));
        assert_eq!(
            arm_words(&s.hello.as_ref().unwrap().arm),
            "commands cost 0.3 s each, fog of war, radio"
        );
    }
}
