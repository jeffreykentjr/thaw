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
    Replay,
    /// Turn the lessons on or off mid-shift, without a restart.
    Lessons,
    Mode,
    Pace,
    Save,
    Load,
    Retry,
    Watch,
    Home,
    /// Let the crew work out the clock once the goals are met.
    End,
}
#[derive(Component)]
enum Label {
    Number,
    Board,
    Case,
    Guide,
    Replay,
    Lessons,
    Name,
    Switch,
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

/// How wide the pause menu is.
pub const MENU_WIDTH: f32 = 615.;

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
                width: Val::Px(MENU_WIDTH),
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
                station_key(row, kit, "Y", Page, Select::Replay, label(Label::Replay));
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

pub fn debrief_buttons<R: Component>(
    parent: &mut ChildSpawnerCommands,
    kit: &UiKit,
    outcome: impl Component,
    report: impl Fn(usize) -> R,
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
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(14.),
                ..measure()
            },
        ))
        .with_children(|p| {
            p.spawn(Node {
                column_gap: Val::Px(36.),
                ..default()
            })
            .with_children(|row| {
                for column in [0, 1] {
                    row.spawn((
                        kit.text("", Face::Body, 20., ICE),
                        TextLayout::default().with_linebreak(LineBreak::NoWrap),
                        report(column),
                    ));
                }
            });
            p.spawn((kit.text("", Face::Body, 20., ICE), report(2)));
        });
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
            key(row, kit, "Retry", "R", Page, Select::Retry);
            key(row, kit, "Watch shift", "W", Page, Select::Watch);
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
    let mut lines = Vec::new();
    if campaign.kind() == "send_home"
        && let Some(view) = &seat.latest
    {
        let cargo = crate::seat::hud::hold_counts(&view.obs);
        let totals = cargo
            .iter()
            .map(|(name, stored, need)| format!("{name} {}/{need}", stored.min(need)))
            .collect::<Vec<_>>()
            .join("    ");
        let tanks = &view.obs.base.subsystems;
        let full = |r: &thaw_protocol::seat::SeatSubsystem| {
            100. * r.buffer / r.buffer_max.max(f64::EPSILON)
        };
        lines.push(format!("Hold    {totals}"));
        lines.push(format!(
            "Reserves    Heat {:.0}%    Power {:.0}%    Filter {:.0}%    Integrity {:.0}%",
            full(&tanks.thermal),
            full(&tanks.power),
            full(&tanks.biofilter),
            view.obs.base.integrity
        ));
        if end.outcome != "win" {
            if view.obs.base.integrity <= 0. {
                lines.push("Nansen fell before departure. Keep some loads for the tanks.".into());
            } else if cargo
                .iter()
                .any(|(name, have, need)| name == "Frostglass" && have < need)
            {
                lines.push("Bring back the moon ice before the ridge thaws.".into());
            } else {
                lines.push("The hold went out short. Use Deliver to in Orders to share loads with the transport.".into());
            }
        }
        return lines.join("\n");
    }
    if end.outcome == "win" {
        if campaign.challenge.is_some() {
            // Challenges close with a single radio line instead of a story scene.
            let letter = campaign.mission().dispatch();
            lines.push(format!("{}    “{}”", letter.sender, letter.reply));
        } else if expanded && let Some(scene) = campaign.scene(campaign.mission().id) {
            lines.push(scene.finding);
        } else if let Some(tick) = end.survival_ticks {
            let time = crate::ui::words::mission_clock(tick as f64, campaign.pace() as f32);
            lines.push(format!("Nansen held for {time}."));
        }
    } else {
        if let Some(cause) = end.score["cause"].as_str() {
            lines.push(cause.into());
        }
        lines.push(
            end.score["retry"]
                .as_str()
                .unwrap_or("Try Calm for more time at the controls.")
                .into(),
        );
        if campaign.level() != super::campaign::Difficulty::Calm
            && !lines.iter().any(|l| l.contains("Calm"))
        {
            lines.push("Calm, in Shift setup, gives you more time to decide.".into());
        }
    }
    // The open report gives these in full.
    if !expanded && let Some(headline) = end.score["headline"].as_str() {
        lines.push(headline.into());
    }
    if !expanded && let Some(who) = end.score["reveal"].as_str().and_then(|r| r.lines().next()) {
        lines.push(who.into());
    }
    lines.join("\n")
}

pub fn pause_buttons(parent: &mut ChildSpawnerCommands, kit: &UiKit) {
    instrument(parent, kit, |p| {
        p.spawn(kit.text("Shift paused", Face::Display, 56., color::INK));
        p.spawn((kit.text("", Face::Strong, 20., KEYS), Label::Name));
        p.spawn(kit.hairline());
        for (left, right) in [
            ("O    Orders", None),
            ("M    Move", Some("V        Helmet view")),
            ("G    Gather", Some("P        Process")),
            ("D    Deposit", Some("B        Local actions")),
            ("I    Stop order", Some("Z        Overview")),
            ("H    Sent commands", Some("F        Hold to speed up")),
        ] {
            p.spawn(pair()).with_children(|row| {
                row.spawn((
                    kit.text(left, Face::Strong, 18., KEYS),
                    Node {
                        width: Val::Px(183.),
                        ..default()
                    },
                ));
                if let Some(right) = right {
                    row.spawn(kit.text(right, Face::Strong, 18., KEYS));
                } else {
                    row.spawn((kit.text("", Face::Strong, 18., KEYS), Label::Switch));
                }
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
        // Resuming is the menu's own action, so it restores playback too.
        key(
            p,
            kit,
            "End shift",
            "Fast-forward. Win if Nansen holds.",
            StationKey::Pause,
            (Select::End, MenuAction::Resume),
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
        station_key(
            p,
            kit,
            "",
            StationKey::Pause,
            Select::Lessons,
            (kit.text("", Face::Strong, 19., color::INK), Label::Lessons),
        );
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
            crate::intent::KeepClear,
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

/// The briefing, with the shift clock's reading when each surge is due and
/// what a load costs.
fn objective(c: &super::Campaign) -> String {
    const PART: &str = "fills part of the exposure gauge";
    const TWICE: &str = "twice this shift";
    let mut due = c.surges().into_iter().filter_map(|(from, _)| {
        let left = crate::ui::words::time_left(from as f64, c.length(), c.pace() as f32)?;
        Some(left.trim_end_matches(" left").to_string())
    });
    let mut told = task(c).to_string();
    if c.kind() == "far_shore"
        && let Some(&(_, shut, open)) = c.closures().first()
    {
        let clock = |tick| crate::ui::words::time_left(tick as f64, c.length(), c.pace() as f32);
        if let (Some(from), Some(until)) = (clock(shut), clock(open)) {
            let from = from.trim_end_matches(" left");
            told.push_str(&format!(" Snow cuts the way home from {from} to {until}."));
        }
    }
    if c.kind() == "cold_chain" && c.level() == super::campaign::Difficulty::Hard {
        told.push_str(" Both orders need a whole load.");
    }
    if c.kind() == "send_home" {
        if c.level() == super::campaign::Difficulty::Hard {
            told = told.replace("heat, fuel and", "heat, fuel, filters and");
        }
        if let Some(when) = c.ice_melt()
            && let Some(left) =
                crate::ui::words::time_left(when as f64, c.length(), c.pace() as f32)
        {
            told += &format!(
                " The ice melts with {left}. Send everyone once or take two full packs yourself and get treated. The others supply power, filters and heat. In Orders, Deliver to sets the split for everyone."
            );
        }
    }
    if c.kind() == "changing_habitat" && !c.closures().is_empty() {
        told = told.replace(
            ", with two icefalls to follow.",
            ". An icefall follows on that trail, then snow shuts the one to Rime Shelf for a while. Vent Ridge has ore too, farther off.",
        );
    }
    if c.kind() == "flood_recovery"
        && let Some((_, first, drained)) = c.closures().first()
    {
        let clock = |tick| crate::ui::words::mission_clock(tick as f64, c.pace() as f32);
        told += &format!(
            " Expect water {} into the shift, for {}. Supply orders can take the bridge.",
            clock(*first),
            clock(drained - first)
        );
    }
    // What the mission file asks for of an item.
    let owed = |item: &str| {
        let config: toml::Table = c.mission().text(c.level()).ok()?.parse().ok()?;
        let goals = config["scenario"]["success_criteria"].as_array()?;
        let goal = goals
            .iter()
            .find(|g| g.get("item").and_then(toml::Value::as_str) == Some(item))?;
        goal.get("quantity")?.as_integer()
    };
    if c.kind() == "cut_road"
        && let [(_, first, drained), (_, second, _)] = c.closures()[..]
    {
        let left = |tick: u64| {
            let left = crate::ui::words::time_left(tick as f64, c.length(), c.pace() as f32);
            left.unwrap_or_default().replace(" left", "")
        };
        if let (Some(filters), Some(heat)) = (owed("FilterCompound"), owed("HeatCell")) {
            told = told.replace("Nansen is short of filters, and the samples for them spoil in the pack.", &format!("Deliver {filters} filters and {heat} heat cells. The samples spoil in your pack."));
        }
        told = told.replace(
            "expects water across it twice this shift, and nobody can cross while it’s up.",
            &format!(
                "expects water across it from {} to {} on the shift clock, and again from {}. Press O then 7 to bring samples to the bench. Margulis can work at Moss Hollow if you build a field station, or with Wegener at Nansen.",
                left(first), left(drained), left(second)
            ),
        );
    }
    if let (Some(a), Some(b)) = (due.next(), due.next()) {
        told = told.replace(TWICE, &format!("{TWICE}, with {a} and {b} left"));
    }
    if let Some(due) = c.landing() {
        const SETTLE: &str = "will settle on Nansen";
        if let Some(left) =
            crate::ui::words::time_left(due.tick as f64, c.length(), c.pace() as f32)
        {
            told = told.replace(SETTLE, &format!("{SETTLE} with {left}"));
        }
        let quick = crate::ui::words::span(due.by - due.tick, c.pace() as f32);
        told = told.replace("Move it at once", &format!("You have {quick} to move it"));
        if let (Some(fuel), Some(filters)) = (owed("FuelRod"), owed("FilterCompound")) {
            told = told.replace(
                "Deliver fuel rods and filters",
                &format!("Deliver {fuel} fuel rods and {filters} filters"),
            );
        }
        if due.signals == 4 {
            told = told.replace("three signals", "all four of you signaling");
        }
        if let Some(share) = c.weak_hull() {
            told = told.replace(
                "The roof won’t last long",
                &format!("The roof is already down to {share:.0}% and won’t last long"),
            );
        }
    }
    if let Some((.., share)) = c.dig_cost() {
        let share = format!("fills about {:.0}% of the exposure gauge", share * 100.);
        told = told.replace(PART, &share);
    }
    told
}

fn task(c: &super::Campaign) -> &'static str {
    match (c.kind(), c.crew()) {
        ("far_shore", true) => {
            "There’s a far shore past Meltwater Basin. Heat and fuel power the controls on Vent Ridge and Outer Ridge. Kepler hauls fuel. Meet Margulis at Moss Hollow, signal together on the water, then bring filters home. Keep Nansen running until morning."
        }
        ("first_supply", true) => {
            "Deliver 8 heat cells, 6 fuel rods and 8 filters to Nansen. Kepler brings the fuel. Gather ore at Rime Shelf, bring it home, press P to process and D to deliver. Moss Hollow has samples for filters."
        }
        ("night_shift", true) if c.level() == super::campaign::Difficulty::Hard => {
            "Keep Nansen running and deliver 16 heat cells by morning. That’s four loads from Rime Shelf. Margulis hauls filters. Snow will shut the power trail twice, and Kepler needs help before the second storm."
        }
        ("night_shift", true) if c.level() == super::campaign::Difficulty::Calm => {
            "Keep Nansen running and deliver 8 heat cells by morning. Two full loads from Rime Shelf will do. Margulis hauls filters. Help Kepler with power before snow closes the trail."
        }
        ("night_shift", true) => {
            "Keep Nansen running and deliver 12 heat cells by morning. That’s three loads from Rime Shelf. Power is falling fastest. Help Kepler before snow closes the trail."
        }
        ("one_more_reading", true) => {
            "Keep Nansen running until morning. Margulis hauls filters. Heat and power are yours. A stalker hunts at Glass Basin. It goes for anyone who stands still too long. Outer Ridge has better crystal and no stalker, and it is a longer walk."
        }
        ("field_emergency", true) if c.level() == super::campaign::Difficulty::Hard => {
            "Keep Nansen running until morning. Heat is yours. A leviathan will settle over the station early, and nobody can stay under it for long. It takes all four of you signaling together to drive it off. While it is overhead, a rally brings the crew back early. Otherwise, they wait at the sites until it leaves."
        }
        ("research_fieldwork", true) => match c.level() {
            super::campaign::Difficulty::Hard => {
                "There’s no crystal in the west, and Nansen is living on the power it has. The Desk will fund a pump or a culture bench. Either one clears a trail to more crystal, once someone goes and opens it. The other waits a year. Margulis hauls filters. Heat is yours. Bring fuel with Kepler before heavy snow closes the new trail for good."
            }
            _ => {
                "There’s no crystal in the west, and Nansen is living on the power it has. The Desk will fund a pump or a culture bench. Either one clears a trail to more crystal, once someone goes and opens it. The other waits a year. Snow will shut the new trail for a while, a little past halfway. Heat is yours. Margulis hauls filters, and Kepler hauls power once there’s a way to it."
            }
        },
        ("reconnect_expedition", true) => {
            "Keep Nansen running until morning. Kepler hauls power, Margulis hauls filters and heat is yours, from Outer Ridge. A leviathan settled on Glass Basin twice last night, a third of the way through and at two thirds. It takes all four of you to drive it off, so they have to hear you call. A relay at Outer Ridge would carry your voice home."
        }
        ("changing_habitat", true) => {
            "By our survey the good crystal at Glass Basin melts partway through the shift, with two icefalls to follow. Kepler is hauling power alone and can’t say whether he’ll have enough in by then. Heat and filters are owed too, and digging ore fouls the air they clean."
        }
        ("living_colony", true) => {
            "A bank of xenoflora seeds its neighbor while at least half of it is left. Moss Hollow is full. Meltwater Basin, beyond it, is bare. Nansen has asked for more filters than either one holds. Kepler hauls power. Heat and filters are yours."
        }
        ("flood_recovery", true) => {
            "Bring heat from Split vent and filters from Moss Hollow. Kepler supplies power. When the causeway floods, return by Ice bridge and the spur."
        }
        _ => c.mission().task,
    }
}

type Speakers<'w, 's> = Query<
    'w,
    's,
    (&'static mut ImageNode, &'static mut Visibility),
    (With<Speaker>, Without<Hint>),
>;

type DeskView<'w, 's> = (
    Res<'w, SeatRes>,
    Res<'w, crate::seat::controls::SeatDesk>,
    Res<'w, Details>,
    Option<Res<'w, crate::seat::evidence::Drawer>>,
    Local<'s, super::reports::Lines>,
);

fn update(
    exp: Res<Expedition>,
    (seat, desk, details, evidence, mut lines): DeskView,
    screen: Res<Screen>,
    mut labels: Query<(&Label, &mut Text)>,
    mut hint: Query<&mut Visibility, (With<Hint>, Without<Speaker>)>,
    (kit, mut speakers, tutor): (UiKit, Speakers, Option<Res<super::lessons::Tutor>>),
    mut choices: Query<(&Select, &mut Node)>,
) {
    if !exp.is_changed()
        && !screen.is_changed()
        && !seat.is_changed()
        && !desk.is_changed()
        && !details.is_changed()
        && !tutor.as_ref().is_some_and(|t| t.is_changed())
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
        // The lesson card speaks for itself. One voice at a time, except that
        // Dewar's remark is about the time this line is counting.
        let card = tutor.as_ref().and_then(|t| t.shown);
        let line = if exp.settings.kind() == "conflicting_reports" {
            lines.read(
                &seat,
                &exp.record,
                evidence.is_some_and(|d| d.open),
                exp.settings.pace() as f32,
                card.is_some(),
            )
        } else {
            None
        };
        let help = if card.is_some_and(|id| id != super::lessons::LessonId::Linger) {
            String::new()
        } else if let Some(text) = line {
            text.into()
        } else {
            super::guide::coach(&seat, &exp, &desk)
        };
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
    for (mut speaker, mut shown) in &mut speakers {
        let face = kit.art.speaker(&letter.sender);
        shown.set_if_neq(if face.is_some() {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        });
        if let Some(face) = face
            && speaker.image != face
        {
            speaker.image = face;
        }
    }
    for (choice, mut button) in &mut choices {
        let visible = match choice {
            Select::Lessons => !exp.watching,
            Select::Save => {
                !exp.watching
                    && seat.end.is_none()
                    && seat.clock.as_ref().is_some_and(|c| c.state == "running")
            }
            Select::End => exp.can_end && seat.end.is_none(),
            Select::Load => exp.has_save,
            Select::Log => has_log(c),
            Select::Case => c.case_count() > 1,
            Select::Mode => c.supports_crew() && c.supports_commander(),
            Select::Replay => c.lessons.as_ref().is_some_and(|s| !s.is_empty()),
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
                let team = if c.supports_crew() && c.supports_commander() {
                    ""
                } else if c.supports_crew() {
                    "   ·   Crew"
                } else if c.kind() == "aftershock" {
                    "   ·   Solo"
                } else {
                    "   ·   Commander"
                };
                let status = if let Some(best) = c.best() {
                    let time = crate::ui::words::mission_clock(best.ticks as f64, c.pace() as f32);
                    let medal = c
                        .best_medal(best)
                        .map(|m| format!("   ·   {} medal", m.name()))
                        .unwrap_or_default();
                    format!("   ·   Best {time}{medal}")
                } else if !c.won_elsewhere() && c.completed.iter().any(|id| id == ch.id) {
                    "   ·   Completed".into()
                } else {
                    String::new()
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
                    shift_terms(c, exp.duration)
                };
                format!("{board} {} of {count}{team}{clock}{status}", index + 1)
            }
            Label::Name => ch.title.into(),
            Label::Switch
                if seat
                    .latest
                    .as_ref()
                    .is_some_and(|v| super::can_switch_scientists(&v.obs)) =>
            {
                "Tab    Switch scientist".into()
            }
            Label::Switch => String::new(),
            Label::Dispatch => format!("{}    “{}”", letter.sender, c.opening()),
            Label::Goal => exp.error.clone().unwrap_or_else(|| objective(c)),
            Label::Board => if c.challenge.is_some() {
                "Story"
            } else {
                "Challenges"
            }
            .into(),
            Label::Case => format!("Seed {}", c.seed().unwrap_or_default()),
            Label::Guide => if c.guided {
                "Lessons on"
            } else {
                "Lessons off"
            }
            .into(),
            Label::Replay => "Replay lessons".into(),
            Label::Lessons => if c.guided {
                "Turn off lessons"
            } else {
                "Turn on lessons"
            }
            .into(),
            Label::Crew if c.kind() == "aftershock" => "Fourier alone".into(),
            Label::Crew if c.crew() => "Crew: play Fourier".into(),
            Label::Crew => "Commander: all four".into(),
            Label::Pace => c.level().name().into(),
        };
        if text.0 != value {
            text.0 = value;
        }
    }
}

/// How long the shift lasts and how hard it is, for the title's mission line.
fn shift_terms(c: &super::Campaign, ticks: u64) -> String {
    let secs = (ticks as f64 / c.pace()).ceil() as u64;
    format!(
        "   ·   {}:{:02}   ·   {}",
        secs / 60,
        secs % 60,
        c.level().name()
    )
}

fn has_log(c: &super::Campaign) -> bool {
    super::campaign::CHAPTERS
        .iter()
        .any(|story| c.scene(story.id).is_some())
}

fn choose_mission(c: &mut super::Campaign, index: usize) -> bool {
    let (current, count) = c.position();
    if index == current || index >= count {
        return false;
    }
    if c.challenge.is_some() {
        c.board(Some(index));
    } else {
        c.chapter = index;
    }
    true
}

fn mission_shortcut(key: &KeyCode) -> Option<Select> {
    let crate::seat::desk::Intent::Digit(digit) = crate::seat::controls::key_intent(*key)? else {
        return None;
    };
    // 0 is the tenth, where it sits on the keyboard.
    Some(Select::Mission((digit.to_digit(10)? as usize + 9) % 10))
}

/// What a key does on the results screen. There is no shift left to pause.
fn report_key(keys: &ButtonInput<KeyCode>) -> Option<Select> {
    if keys.any_just_pressed([KeyCode::KeyN, KeyCode::Escape]) {
        Some(Select::Home)
    } else if keys.just_pressed(KeyCode::KeyW) {
        Some(Select::Watch)
    } else {
        keys.just_pressed(KeyCode::KeyR).then_some(Select::Retry)
    }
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
            (KeyCode::KeyY, Select::Replay),
            (KeyCode::KeyX, Select::Board),
            (KeyCode::KeyP, Select::Pace),
            (KeyCode::KeyL, Select::Load),
            (KeyCode::KeyJ, Select::Log),
        ]
        .into_iter()
        .find_map(|(k, s)| keys.just_pressed(k).then_some(s))
        .or_else(|| keys.get_just_pressed().find_map(mission_shortcut))
    } else if *screen == Screen::Play && seat.end.is_some() {
        let action = report_key(&keys);
        // The title screen would take the same press as its own.
        keys.reset(KeyCode::Escape);
        action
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
        Select::Case | Select::Guide | Select::Replay | Select::Mode | Select::Pace
    ) {
        details.set_if_neq(Details(true));
    }
    if matches!(action, Select::Home | Select::Retry | Select::Load) {
        details.set_if_neq(Details(false));
    }
    if exp.watching && matches!(action, Select::Save | Select::Lessons | Select::End) {
        return;
    }
    if matches!(action, Select::Retry | Select::Home | Select::Load) {
        exp.watching = false;
    }
    let has_save = exp.has_save;
    let c = &mut exp.settings;
    match action {
        Select::Lessons => {
            // Mid-shift: keep playing, only the lessons change.
            c.guided = !c.guided;
            if let Err(e) = c.save() {
                warn!("Cannot save campaign: {e}");
            }
            return;
        }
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
        Select::Board => c.board(c.challenge.is_none().then_some(0)),
        Select::Case if c.case_count() > 1 => {
            c.case = (c.case % c.case_count() + 1) % c.case_count()
        }
        Select::Case => return,
        Select::Guide => c.guided = !c.guided,
        Select::Replay => {
            c.lessons = Some(Default::default());
            c.guided = true;
        }
        Select::Mode if c.supports_crew() && c.supports_commander() => c.companions = !c.companions,
        Select::Mode => return,
        Select::Pace => c.next_difficulty(),
        Select::Save => {
            exp.saving = true;
            return;
        }
        Select::End => {
            exp.ending = true;
            return;
        }
        Select::Load if has_save => {
            exp.loading = true;
            return;
        }
        Select::Load => return,
        Select::Watch => {
            if seat.end.is_some() {
                details.0 = false;
                exp.watching = true;
                exp.restart = true;
                *screen = Screen::Play;
            }
            return;
        }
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

/// Cover the last shift from the moment another is asked for, before its
/// scene arrives.
fn show_cover(
    exp: Res<Expedition>,
    screen: Res<Screen>,
    seat: Res<SeatRes>,
    mut view: Query<&mut Visibility, With<Cover>>,
    waiting: Query<&Visibility, (With<crate::seat::hud::WaitingCard>, Without<Cover>)>,
) {
    let shown = seat.hello.as_ref().map(|h| h.session_id.as_str());
    let changing = *screen == Screen::Play
        && (exp.restart || exp.loading || shown != Some(exp.session.as_str()));
    let wanted = if changing {
        Visibility::Inherited
    } else if let Ok(&visibility) = waiting.single() {
        visibility
    } else {
        return;
    };
    for mut cover in &mut view {
        cover.set_if_neq(wanted);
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
pub(super) fn press_menu_key(w: &mut World) {
    w.run_system_cached(choose).unwrap();
}

#[cfg(test)]
pub(super) fn press_save(w: &mut World) {
    let id = w.spawn((Select::Save, UiInteraction::Pressed)).id();
    press_menu_key(w);
    w.despawn(id);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn first_supply_names_the_orders_and_the_crew_member_doing_the_work() {
        let mut c = super::super::Campaign::default();
        assert!(c.select("first_supply"));
        for difficulty in super::super::campaign::Difficulty::ALL {
            c.difficulty = difficulty;
            let mission: toml::Table = c.mission().text(c.level()).unwrap().parse().unwrap();
            let goals = mission["scenario"]["success_criteria"].as_array().unwrap();
            for crew in [true, false] {
                c.companions = crew;
                let told = objective(&c);
                assert_eq!(told.contains("Kepler"), crew);
                assert_eq!(told.contains("Tab"), !crew);
                for goal in goals {
                    let unit = match goal["item"].as_str().unwrap() {
                        "HeatCell" => "heat cells",
                        "FuelRod" => "fuel rods",
                        "FilterCompound" => "filters",
                        _ => unreachable!(),
                    };
                    let qty = goal["quantity"].as_integer().unwrap();
                    assert!(told.contains(&format!("{qty} {unit}")), "{told}");
                }
            }
        }
    }

    #[test]
    fn dewar_names_the_fastest_reserve_and_the_morning_order_matches_the_shift() {
        let mut c = super::super::Campaign::default();
        assert!(c.select("night_shift"));
        for difficulty in super::super::campaign::Difficulty::ALL {
            c.difficulty = difficulty;
            let text = c.mission().text(c.level()).unwrap();
            let mission: toml::Table = text.parse().unwrap();
            let drain = |lane: &str| mission["outpost"][lane]["drain_rate"].as_float().unwrap();
            let filters = drain("biofilter") > drain("power");
            assert_eq!(c.opening().contains("filters"), filters);
            assert_eq!(c.opening().contains("Power"), !filters);
            let goals = mission["scenario"]["success_criteria"].as_array().unwrap();
            let cells = goals
                .iter()
                .find(|g| g.get("item").and_then(toml::Value::as_str) == Some("HeatCell"));
            let quantity = cells.unwrap()["quantity"].as_integer().unwrap();
            assert!(task(&c).contains(&format!("{quantity} heat cells")));
        }
    }

    #[test]
    fn a_loss_above_calm_offers_calm() {
        let mut seat = SeatRes(crate::seat::state::SeatState::new(false));
        let tip = "Press O then 2 for a power run before the gauge turns amber.";
        let mut shown = |difficulty, outcome: &str| {
            seat.end = Some(thaw_protocol::SeatEnd {
                seq: 2,
                outcome: outcome.into(),
                survival_ticks: Some(1996),
                score: serde_json::json!({ "retry": tip }),
                reveal_token: None,
            });
            let mut campaign = super::super::Campaign {
                difficulty,
                ..default()
            };
            assert!(campaign.select("night_shift"));
            let text = summary(&seat, &campaign, false);
            assert_eq!(text.contains(tip), outcome == "loss");
            text.contains("Calm, in Shift setup")
        };
        use super::super::campaign::Difficulty::{Calm, Hard, Standard};
        assert!(shown(Standard, "loss") && shown(Hard, "loss"));
        assert!(!shown(Calm, "loss") && !shown(Standard, "win"));
    }

    #[test]
    fn esc_leaves_the_results_for_the_title() {
        let press = |key| {
            let mut keys = ButtonInput::default();
            keys.press(key);
            report_key(&keys)
        };
        assert!(matches!(press(KeyCode::Escape), Some(Select::Home)));
        assert!(matches!(press(KeyCode::KeyR), Some(Select::Retry)));
        assert!(matches!(press(KeyCode::KeyW), Some(Select::Watch)));
        assert!(press(KeyCode::KeyB).is_none());
    }

    fn expedition() -> Expedition {
        Expedition {
            restart: false,
            duration: 2400,
            ..Expedition::new(default())
        }
    }

    #[test]
    fn setup_and_report_open_only_outside_live_play() {
        let mut app = App::new();
        app.insert_resource(expedition())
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
    fn the_title_line_gives_the_time_and_the_difficulty() {
        let mut c = super::super::Campaign::default();
        for difficulty in super::super::campaign::Difficulty::ALL {
            c.difficulty = difficulty;
            let line = shift_terms(&c, (90. * c.pace()) as u64);
            assert_eq!(line, format!("   ·   1:30   ·   {}", difficulty.name()));
        }
    }

    #[test]
    fn the_loading_picture_covers_the_last_shift_as_soon_as_another_starts() {
        let mut seat = crate::seat::state::SeatState::new(false);
        for message in crate::seat::fixtures::session() {
            seat.apply(message);
        }
        seat.hello.as_mut().unwrap().session_id = "local-1".into();
        let mut world = World::new();
        let mut exp = expedition();
        exp.session = "local-1".into();
        world.insert_resource(exp);
        world.insert_resource(SeatRes(seat));
        world.insert_resource(Screen::Play);
        world.spawn((crate::seat::hud::WaitingCard, Visibility::Hidden));
        let cover = world.spawn((Cover, Visibility::Hidden)).id();
        let covered = |world: &mut World| {
            world.run_system_cached(show_cover).unwrap();
            *world.get::<Visibility>(cover).unwrap() != Visibility::Hidden
        };
        assert!(!covered(&mut world), "a running shift is in view");
        // Browsing prepares the next shift behind the title.
        world.resource_mut::<Expedition>().session = "local-2".into();
        *world.resource_mut::<Screen>() = Screen::Title;
        assert!(!covered(&mut world));
        *world.resource_mut::<Screen>() = Screen::Play;
        assert!(covered(&mut world), "the last shift is still in view");
        let mut seat = world.resource_mut::<SeatRes>();
        seat.hello.as_mut().unwrap().session_id = "local-2".into();
        assert!(!covered(&mut world));
        world.resource_mut::<Expedition>().restart = true;
        assert!(covered(&mut world), "a retry has not begun yet");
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
    fn case_selection_wraps_on_shorter_boards() {
        let mut c = super::super::Campaign::default();
        assert!(c.select("station_receipts_681"));
        assert_eq!(c.case_count(), 3);
        assert!(choose_mission(&mut c, 0));
        assert_eq!(c.seed(), Some("714"));
        assert!(c.select("station_receipts_681"));
        c.browse(false);
        assert_eq!(c.seed(), Some("714"));
        assert!(c.select("station_receipts_681"));
        c.board(None);
        c.board(Some(0));
        assert_eq!(c.seed(), Some("714"));
    }

    #[test]
    fn number_keys_follow_the_current_list_and_keep_the_challenge_seed_choice() {
        let mut c = super::super::Campaign::default();
        let Some(Select::Mission(tenth)) = mission_shortcut(&KeyCode::Numpad0) else {
            panic!()
        };
        assert!(choose_mission(&mut c, tenth));
        assert_eq!(c.mission().id, "cut_road");
        c.challenge = Some(0);
        c.case = 1;
        assert!(!choose_mission(&mut c, tenth));
        let Some(Select::Mission(channel)) = mission_shortcut(&KeyCode::Digit2) else {
            panic!()
        };
        assert!(choose_mission(&mut c, channel));
        assert_eq!(c.mission().id, "station_receipts_693");
        assert!(!choose_mission(&mut c, channel));
        // Browsing past challenges with fewer cases keeps the choice.
        for forward in [true, true, false, false] {
            c.browse(forward);
        }
        assert_eq!(c.mission().id, "station_receipts_693");
        c.challenge = None;
        assert_eq!(c.mission().id, "cut_road");
        assert!(!choose_mission(
            &mut c,
            super::super::campaign::CHAPTERS.len()
        ));
    }

    /// The guide's countdown to the water only repeats these times.
    #[test]
    fn the_cut_road_briefing_gives_the_times_of_the_water() {
        use super::super::campaign::Difficulty;
        for (level, times, quota) in [
            (
                Difficulty::Calm,
                ["2:04", "1:44", "0:40"],
                "16 filters and 6 heat cells",
            ),
            (
                Difficulty::Standard,
                ["1:02", "0:45", "0:20"],
                "18 filters and 10 heat cells",
            ),
            (
                Difficulty::Hard,
                ["1:04", "0:45", "0:42"],
                "12 filters and 12 heat cells",
            ),
        ] {
            let mut c = super::super::Campaign {
                difficulty: level,
                ..Default::default()
            };
            assert!(c.select("cut_road"));
            let told = objective(&c);
            assert!(told.contains(quota), "{told}");
            let [from, to, again] = times;
            let line = format!("from {from} to {to} on the shift clock, and again from {again}.");
            assert!(told.contains(&line), "{level:?}: {told}");
        }
    }

    /// The countdown on the map only repeats these times.
    /// Calm has a second icefall where the others have snow.
    #[test]
    fn the_briefing_says_which_trails_the_weather_takes() {
        use crate::expedition::{Campaign, campaign::Difficulty};
        for difficulty in [Difficulty::Calm, Difficulty::Standard, Difficulty::Hard] {
            let mut c = Campaign {
                difficulty,
                ..Campaign::default()
            };
            assert!(c.select("changing_habitat"));
            let said = super::objective(&c);
            let snow = c.closures().iter().any(|(route, ..)| *route == 0);
            assert_eq!(snow, difficulty != Difficulty::Calm);
            assert_eq!(said.contains("snow shuts the one to Rime Shelf"), snow);
            assert_eq!(said.contains("two icefalls"), !snow);
        }
    }

    #[test]
    fn the_briefing_says_when_the_leviathan_lands_and_how_many_it_takes() {
        use crate::expedition::{Campaign, campaign::Difficulty};
        for (difficulty, due, takes, owed, quick) in [
            (
                Difficulty::Calm,
                "1:25",
                "takes three signals close",
                16,
                "10 s",
            ),
            (
                Difficulty::Standard,
                "0:45",
                "takes three signals close",
                16,
                "4 s",
            ),
            (
                Difficulty::Hard,
                "0:43",
                "takes all four of you signaling close",
                24,
                "4 s",
            ),
        ] {
            let mut c = Campaign {
                difficulty,
                ..Campaign::default()
            };
            assert!(c.select("three_signals"));
            let said = super::objective(&c);
            let lands = format!("will settle on Nansen with {due} left.");
            assert!(said.contains(&lands), "{difficulty:?}: {said}");
            assert!(said.contains(takes), "{difficulty:?}: {said}");
            let deliver = format!("Deliver {owed} fuel rods and {owed} filters.");
            assert!(said.contains(&deliver), "{difficulty:?}: {said}");
            let move_it = format!("You have {quick} to move it.");
            assert!(said.contains(&move_it), "{difficulty:?}: {said}");
            // Hard is the longest: six lines on the title at 1280x720, which
            // fit. Look at the title again before raising this.
            assert!(said.chars().count() <= 460, "{}", said.chars().count());
            let weak = said.contains("The roof is already down to 50% and won’t last long");
            assert_eq!(weak, difficulty == Difficulty::Hard, "{said}");
        }
        // On the others it comes unannounced.
        let mut c = Campaign::default();
        for id in ["field_emergency", "reconnect_expedition", "far_shore"] {
            assert!(c.select(id));
            assert_eq!(c.landing(), None, "{id}");
        }
    }

    #[test]
    fn the_briefing_gives_the_times_the_surges_start() {
        use crate::expedition::{Campaign, campaign::Difficulty};
        for (difficulty, due) in [
            (Difficulty::Calm, "with 3:34 and 2:54 left"),
            (Difficulty::Standard, "with 1:17 and 0:43 left"),
            (Difficulty::Hard, "with 1:17 and 0:44 left"),
        ] {
            let mut c = Campaign {
                difficulty,
                ..Campaign::default()
            };
            assert!(c.select("basin_breathes"));
            assert!(!c.supports_crew());
            let said = super::objective(&c);
            assert!(said.contains(due), "{difficulty:?}: {said}");
            assert!(said.contains("surges twice"));
            assert!(said.contains("gets into you twice as fast"));
            let load = match difficulty {
                Difficulty::Calm => "about 25%",
                _ => "about 37%",
            };
            assert!(said.contains(load), "{difficulty:?}: {said}");
            let text = c.mission().text(difficulty).unwrap();
            let config: toml::Table = text.parse().unwrap();
            let events = config["disasters"].as_array().unwrap();
            assert_eq!(events.len(), 2);
            // Exposure climbs with the ground's activity.
            let zones = config["map"]["zones"].as_array().unwrap();
            let green = (zones.iter())
                .find(|z| z["zone_id"].as_integer() == Some(135))
                .unwrap();
            let thaw = green["initial_thaw_level"].as_float().unwrap() as f32;
            let calm = crate::worldstate::thaw_activity(thaw);
            let value = |table: &str, key: &str| {
                let v = &config[table][key];
                v.as_float().or(v.as_integer().map(|n| n as f64)).unwrap() as f32
            };
            let load = value("corruption", "base_rate") * value("params", "gather_duration") * calm
                / value("corruption", "onset_threshold");
            assert!(said.contains(&format!("about {:.0}%", load * 100.)));
            for (event, (from, zones)) in events.iter().zip(c.surges()) {
                assert_eq!(event["effect"]["type"].as_str(), Some("biosphere_surge"));
                assert_eq!(event["trigger"]["tick"].as_integer(), Some(from as i64));
                assert_eq!(zones, [100, 135]);
                let boost = event["effect"]["activity_boost"].as_float().unwrap() as f32;
                let faster = (calm + boost).min(1.0) / calm;
                assert!((faster - 2.0).abs() < 0.05, "{difficulty:?}: {faster}");
            }
        }
    }
}
