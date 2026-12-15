//! Nansen's suit radio and life support instruments for the local game.
//! The only source of field readings is the selected scientist's seat.
use super::*;
use crate::expedition::Expedition;
use crate::seat::controls::{Blocks, ControlsRoot};
use crate::ui::screens::{MenuButton, Screen};
use thaw_protocol::seat::{SeatEpisode, SeatScenarioGoal};

const PAPER: Color = Color::srgb(0.98, 0.99, 1.0);
const MUTED: Color = Color::srgb(0.78, 0.85, 0.87);
const CASE: Color = Color::srgba(0.025, 0.085, 0.10, 0.94);
const WARNING: Color = Color::srgb(1.0, 0.69, 0.27);
const RAIL: Color = Color::srgb(0.22, 0.31, 0.34);

pub(super) fn install(app: &mut App) {
    app.add_systems(
        Update,
        (readings, reveal).run_if(resource_exists::<LocalPanels>),
    )
    .add_systems(
        PostUpdate,
        dim_instruments
            .run_if(resource_exists::<LocalPanels>)
            .before(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate),
    );
}

#[derive(Component)]
enum Dial {
    Time,
    Scientist,
    Role,
    Meter(usize),
    Fault,
    Tasks,
    Name(usize),
    Report,
    Result,
    Channel,
}

#[derive(Component)]
struct Fill(usize);

#[derive(Component)]
enum Signal {
    Message,
    Fault,
    Commander,
}

fn corner() -> impl Bundle {
    (
        SeatPanel,
        Blocks,
        UiInteraction::default(),
        Visibility::Hidden,
        BackgroundColor(CASE),
    )
}

fn plate() -> Node {
    Node {
        position_type: PositionType::Absolute,
        flex_direction: FlexDirection::Column,
        padding: UiRect::axes(Val::Px(16.0), Val::Px(12.0)),
        row_gap: Val::Px(5.0),
        ..default()
    }
}

fn pilot(commands: &mut Commands, kit: &UiKit) {
    commands
        .spawn((
            corner(),
            Slot::Who,
            ScientistCard,
            Node {
                column_gap: Val::Px(12.0),
                flex_direction: FlexDirection::Row,
                align_items: AlignItems::Center,
                ..plate()
            },
        ))
        .with_children(|p| {
            p.spawn((
                RoleIcon,
                ImageNode::default(),
                CompactOnly(false),
                Node {
                    width: Val::Px(78.0),
                    height: Val::Px(78.0),
                    flex_shrink: 0.0,
                    ..default()
                },
            ));
            p.spawn(Node {
                flex_grow: 1.0,
                ..column(2.0)
            })
            .with_children(|p| {
                p.spawn(hbox(9.0)).with_children(|r| {
                    r.spawn((kit.text("", Face::Display, 30.0, PAPER), Dial::Scientist));
                    r.spawn((kit.text("", Face::Body, 17.0, MUTED), Dial::Role));
                });
                p.spawn((kit.text("", Face::Body, 17.0, MUTED), SeatText::Place));
                p.spawn(Node {
                    margin: UiRect::top(Val::Px(4.0)),
                    ..hbox(6.0)
                })
                .with_children(|r| {
                    r.spawn(kit.icon(UiIcon::Energy, 19.0, PAPER));
                    r.spawn((
                        kit.text("", Face::Strong, 18.0, PAPER),
                        SeatText::EnergyValue,
                    ));
                    r.spawn(Node {
                        width: Val::Px(10.0),
                        ..default()
                    });
                    r.spawn(kit.icon(UiIcon::Cargo, 19.0, PAPER));
                    r.spawn((
                        kit.text("", Face::Strong, 18.0, PAPER),
                        SeatText::CargoCount,
                    ));
                });
            });
        });
}

fn bank(p: &mut ChildSpawnerCommands, kit: &UiKit) {
    for (i, name) in ["Heat", "Power", "Filter"].iter().enumerate() {
        p.spawn(hbox(8.0)).with_children(|r| {
            r.spawn(kit.icon(UiIcon::lane(LANES[i]), 18.0, MUTED));
            r.spawn((
                kit.text(*name, Face::Strong, 17.0, PAPER),
                Node {
                    width: Val::Px(52.0),
                    ..default()
                },
            ));
            r.spawn((
                Node {
                    height: Val::Px(9.0),
                    flex_grow: 1.0,
                    ..default()
                },
                BackgroundColor(RAIL),
            ))
            .with_children(|track| {
                track.spawn((
                    Fill(i),
                    Node {
                        height: Val::Percent(100.0),
                        ..default()
                    },
                    BackgroundColor(PAPER),
                ));
                // Each cut is a tenth. A wider cut marks half full.
                for j in 1..10 {
                    track.spawn((
                        Node {
                            position_type: PositionType::Absolute,
                            left: Val::Percent(10.0 * j as f32),
                            top: Val::Px(0.0),
                            bottom: Val::Px(0.0),
                            width: Val::Px(if j == 5 { 3.0 } else { 1.5 }),
                            ..default()
                        },
                        BackgroundColor(CASE),
                    ));
                }
            });
            r.spawn((
                Dial::Meter(i),
                kit.text("", Face::Strong, 18.0, PAPER),
                TextLayout::justify(Justify::Right),
                Node {
                    width: Val::Px(52.0),
                    ..default()
                },
            ));
        });
    }
}

fn station(commands: &mut Commands, kit: &UiKit) {
    commands
        .spawn((corner(), Slot::Reserves, SeatSidebar, plate()))
        .with_children(|p| {
            p.spawn(row()).with_children(|r| {
                r.spawn(Node {
                    flex_direction: FlexDirection::Column,
                    ..default()
                })
                .with_children(|l| {
                    l.spawn(kit.text("Nansen", Face::Display, 27.0, PAPER));
                    l.spawn(hbox(6.0)).with_children(|a| {
                        a.spawn(kit.icon(UiIcon::Integrity, 16.0, MUTED));
                        a.spawn(kit.text("Integrity", Face::Body, 16.0, MUTED));
                        a.spawn((kit.text("", Face::Strong, 17.0, PAPER), SeatText::Integrity));
                    });
                });
                r.spawn((kit.text("", Face::Display, 52.0, PAPER), Dial::Time));
            });
            bank(p, kit);
            p.spawn((
                kit.text("", Face::Strong, 18.0, WARNING),
                Signal::Fault,
                Dial::Fault,
            ));
            p.spawn((
                Node {
                    height: Val::Px(1.0),
                    margin: UiRect::vertical(Val::Px(5.0)),
                    ..default()
                },
                BackgroundColor(RAIL),
            ));
            p.spawn((kit.text("", Face::Body, 17.0, PAPER), Dial::Tasks));
        });
    commands.spawn((
        SeatPanel,
        Slot::Menu,
        Blocks,
        MenuButton,
        ControlButton,
        Visibility::Hidden,
        widgets::Tooltip::new("Pause", "Resume, save, restart or change settings"),
        Node {
            position_type: PositionType::Absolute,
            padding: UiRect::axes(Val::Px(12.0), Val::Px(6.0)),
            ..hbox(8.0)
        },
        BackgroundColor(CASE),
        children![
            kit.icon(UiIcon::Pause, 15.0, PAPER),
            kit.text("Esc", Face::Strong, 17.0, PAPER)
        ],
    ));
}

fn channel(commands: &mut Commands, kit: &UiKit) {
    commands
        .spawn((
            corner(),
            Slot::Comms,
            CommsPanel,
            ScrollPosition::default(),
            Node {
                overflow: Overflow::scroll_y(),
                max_height: Val::Percent(60.0),
                ..plate()
            },
        ))
        .with_children(|p| {
            p.spawn(row()).with_children(|r| {
                r.spawn(hbox(7.0)).with_children(|l| {
                    l.spawn(kit.icon(UiIcon::Radio, 19.0, MUTED));
                    l.spawn(kit.text("Crew", Face::Display, 23.0, PAPER));
                    l.spawn((
                        kit.text("Tab to switch", Face::Body, 16.0, MUTED),
                        Signal::Commander,
                    ));
                });
                r.spawn((
                    ControlButton,
                    SeatDetailsButton,
                    widgets::Tooltip::new(
                        "Log and details",
                        "Read the crew log or inspect your cargo and commands.",
                    ),
                    Node {
                        padding: UiRect::axes(Val::Px(6.0), Val::Px(3.0)),
                        ..default()
                    },
                    children![kit.text("Log", Face::Strong, 17.0, PAPER)],
                ));
            });
            p.spawn((
                SeatDetailsPane,
                Node {
                    display: Display::None,
                    ..column(4.0)
                },
            ))
            .with_children(|pane| {
                for field in [SeatText::Command, SeatText::Cargo, SeatText::Bandwidth] {
                    pane.spawn((kit.text("", Face::Body, 17.0, PAPER), field));
                }
                for i in 0..3 {
                    pane.spawn((kit.text("", Face::Strong, 17.0, MUTED), Dial::Name(i)));
                    pane.spawn((
                        kit.text("", Face::Body, 17.0, PAPER),
                        SeatText::TeamStatus(i),
                    ));
                }
                for i in 0..LOG_LINES {
                    pane.spawn((kit.text("", Face::Body, 17.0, PAPER), SeatText::Log(i)));
                }
            });
            p.spawn(Node {
                justify_content: JustifyContent::SpaceBetween,
                ..hbox(3.0)
            })
            .with_children(|c| {
                for i in 0..3 {
                    c.spawn((
                        TeamCard(i),
                        ControlButton,
                        widgets::UiButton::default(),
                        widgets::Tooltip::default(),
                        Node {
                            padding: UiRect::vertical(Val::Px(3.0)),
                            ..hbox(3.0)
                        },
                    ))
                    .with_children(|b| {
                        b.spawn((
                            ImageNode::default(),
                            TeamIcon(i),
                            CompactOnly(false),
                            Node {
                                width: Val::Px(30.),
                                height: Val::Px(30.),
                                ..default()
                            },
                        ));
                        b.spawn((kit.text("", Face::Caption, 18.0, PAPER), Dial::Name(i)));
                    });
                }
            });
            p.spawn((Signal::Message, column(2.0))).with_children(|m| {
                m.spawn((kit.text("", Face::Strong, 16.0, MUTED), Dial::Channel));
                m.spawn((kit.text("", Face::Body, 18.0, PAPER), SeatText::MessageText));
            });
        });
}

pub(super) fn spawn(commands: &mut Commands, kit: &UiKit) {
    pilot(commands, kit);
    station(commands, kit);
    channel(commands, kit);
    minimap::spawn_minimap(
        commands,
        kit,
        MINIMAP,
        (
            SeatPanel,
            Slot::Minimap,
            Blocks,
            UiInteraction::default(),
            Visibility::Hidden,
        ),
    );
    commands
        .spawn((
            EndCard,
            Visibility::Hidden,
            GlobalZIndex(20),
            BackgroundColor(color::SCRIM),
            Node {
                position_type: PositionType::Absolute,
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                ..default()
            },
        ))
        .with_children(|s| {
            s.spawn((
                EndPanel,
                BackgroundColor(CASE),
                Node {
                    width: Val::Px(540.0),
                    max_width: Val::Percent(92.0),
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(12.0),
                    padding: UiRect::all(Val::Px(30.0)),
                    ..default()
                },
            ))
            .with_children(|d| {
                d.spawn((kit.text("", Face::Display, 46., PAPER), Dial::Result));
                d.spawn((kit.text("", Face::Body, 20., MUTED), Dial::Report));
                crate::expedition::debrief_buttons(d, kit);
            });
        });
}

/// The launch missions use named locations and real shift time. If a
/// mod supplies other goals, keep its complete seat description.
fn objectives(
    obs: &SeatObservation,
    episode: &SeatEpisode,
    pace: f32,
    game: &Expedition,
) -> String {
    let site = |id| {
        episode
            .zones
            .iter()
            .find(|zone| zone.zone_id == id)
            .and_then(|z| z.name.as_deref())
            .unwrap_or("field site")
    };
    let mut tasks = Vec::new();
    for (index, group) in episode.scenario_goal_groups.iter().enumerate() {
        let mut alternatives = Vec::new();
        for goal in &group.goals {
            if let Some(tick) = game.goal_tick(index) {
                let label = match goal {
                    SeatScenarioGoal::DeliverItemQuantity { item } => {
                        format!("Delivered {}", scenario_item_words(item))
                    }
                    SeatScenarioGoal::BuildStructure { .. } => "Built relay".into(),
                    SeatScenarioGoal::CompleteResearch { .. } => "Thermal research".into(),
                    SeatScenarioGoal::RepelLeviathan { .. } => "Repelled leviathan".into(),
                    _ => String::new(),
                };
                if !label.is_empty() {
                    alternatives.push(format!(
                        "{label}   {}",
                        words::mission_clock(tick as f64, pace)
                    ));
                    continue;
                }
            }
            let next = match goal {
                SeatScenarioGoal::DeliverItemQuantity { item } => {
                    let item_name = scenario_item_words(item);
                    match obs
                        .scenario_item_progress
                        .iter()
                        .flatten()
                        .find(|g| g.item == *item)
                    {
                        Some(g) if g.delivered >= g.required => format!("Delivered {item_name}"),
                        Some(g) => format!("Deliver {item_name}   {}/{}", g.delivered, g.required),
                        None => format!("Deliver {item_name}"),
                    }
                }
                SeatScenarioGoal::CleanZonePollution { zone_id, max_level } => {
                    let reading = obs
                        .scenario_pollution_progress
                        .iter()
                        .flatten()
                        .find(|p| p.zone_id == *zone_id)
                        .map(|p| format!("   {:.2}", p.current_level))
                        .unwrap_or_default();
                    format!(
                        "{} pollution{reading}\nTarget {max_level:.2} or lower",
                        site(*zone_id)
                    )
                }
                SeatScenarioGoal::BuildStructure { structure, zone_id } => {
                    let built = obs
                        .scenario_structure_progress
                        .iter()
                        .flatten()
                        .any(|p| p.zone_id == *zone_id && p.structure == *structure && p.built);
                    let name = crate::seat::state::resource_words(&format!("{structure:?}"));
                    if built {
                        format!("Built {name}")
                    } else {
                        format!("Build {name} at {}", site(*zone_id))
                    }
                }
                SeatScenarioGoal::MaintainStructureHealth {
                    structure,
                    zone_id,
                    min_health_fraction,
                } => {
                    let name = crate::seat::state::resource_words(&format!("{structure:?}"));
                    let current = obs
                        .scenario_structure_health_progress
                        .iter()
                        .flatten()
                        .find(|p| p.zone_id == *zone_id && p.structure == *structure)
                        .map(|p| format!("   {:.0}%", p.health_fraction * 100.0))
                        .unwrap_or_default();
                    format!(
                        "Keep {name} at {:.0}% or more{current}",
                        min_health_fraction * 100.0
                    )
                }
                SeatScenarioGoal::CompleteResearch { node_ids } if node_ids.len() == 1 => {
                    let name = crate::seat::state::resource_words(&node_ids[0]);
                    if obs
                        .research_unlocked
                        .iter()
                        .flatten()
                        .any(|id| id == &node_ids[0])
                    {
                        format!("Researched {name}")
                    } else {
                        format!("Research {name}")
                    }
                }
                SeatScenarioGoal::SurviveTicks { ticks } => {
                    format!("Hold for {}", words::mission_clock(*ticks as f64, pace))
                }
                SeatScenarioGoal::RepelLeviathan { max_ticks } => format!(
                    "Repel the leviathan within {} of arrival",
                    words::span(*max_ticks, pace)
                ),
                _ => return scenario_progress_words(obs, episode).unwrap_or_default(),
            };
            alternatives.push(next);
        }
        tasks.push(alternatives.join(if group.any_of { " or " } else { "\n" }));
    }
    if tasks.is_empty() {
        return scenario_progress_words(obs, episode).unwrap_or_default();
    }
    tasks.join("\n")
}

fn debrief(end: &SeatEnd, pace: f32) -> String {
    let mut lines = Vec::new();
    if let Some(tick) = end.survival_ticks {
        lines.push(format!(
            "Station held for {}",
            words::mission_clock(tick as f64, pace)
        ));
    }
    if let Some(coverage) = end.score["coverage"].as_f64() {
        lines.push(format!("{:.0}% of the map surveyed", 100.0 * coverage));
    }
    if let Some(summary) = end.score["timeline"].as_str().filter(|s| !s.is_empty()) {
        lines.push(format!("\n{summary}"));
    }
    lines.join("\n")
}

fn reveal(seat: Res<SeatRes>, game: Res<Expedition>, mut signals: Query<(&Signal, &mut Node)>) {
    let Some(view) = seat.latest.as_ref() else {
        return;
    };
    let radio = seat.log.iter().rev().any(|l| l.from.is_some());
    for (signal, mut node) in &mut signals {
        let on = match signal {
            Signal::Message => radio,
            Signal::Commander => !game.settings.crew(),
            Signal::Fault => alert_words(&view.obs).is_some(),
        };
        let display = if on { Display::Flex } else { Display::None };
        if node.display != display {
            node.display = display;
        }
    }
}

fn readings(
    seat: Res<SeatRes>,
    game: Res<Expedition>,
    mut labels: Query<(&Dial, &mut Text, &mut TextColor)>,
    mut rails: Query<(&Fill, &mut Node, &mut BackgroundColor)>,
) {
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    let obs = &view.obs;
    let systems = &obs.base.subsystems;
    let lanes = [&systems.thermal, &systems.power, &systems.biofilter];
    let fractions = lanes.map(|s| frac(s.buffer as f32, s.buffer_max as f32));
    let ink = |i: usize| {
        if lanes[i].operational && fractions[i] > tokens::LOW_FRACTION {
            PAPER
        } else {
            WARNING
        }
    };
    let pace = game.settings.pace() as f32;
    for (Fill(i), mut node, mut paint) in &mut rails {
        let width = Val::Percent(100.0 * fractions[*i]);
        if node.width != width {
            node.width = width;
        }
        paint.set_if_neq(BackgroundColor(ink(*i)));
    }
    for (dial, mut label, mut color) in &mut labels {
        let text = match *dial {
            Dial::Scientist => words::scientist_name(hello.seat as usize),
            Dial::Role => words::role_name(hello.seat as usize),
            Dial::Time => {
                let left = hello.episode.max_ticks.map(|t| t.saturating_sub(obs.tick));
                color.set_if_neq(TextColor(
                    if left.is_some_and(|t| t as f32 <= pace * 15.0) {
                        WARNING
                    } else {
                        PAPER
                    },
                ));
                words::mission_clock(left.unwrap_or(obs.tick) as f64, pace)
            }
            Dial::Meter(i) => {
                color.set_if_neq(TextColor(ink(i)));
                if lanes[i].operational {
                    words::percent(fractions[i])
                } else {
                    "Off".into()
                }
            }
            Dial::Fault => alert_words(obs).map(|(label, _)| label).unwrap_or_default(),
            Dial::Tasks => objectives(obs, &hello.episode, pace, &game),
            Dial::Name(i) => teammate(hello, i)
                .map(|m| words::scientist_name(m.agent_id as usize))
                .unwrap_or_default(),
            Dial::Channel => seat
                .log
                .iter()
                .rev()
                .find_map(|l| {
                    l.from.map(|id| {
                        format!(
                            "{}   {}",
                            words::scientist_name(id as usize),
                            words::mission_clock(l.tick as f64, pace)
                        )
                    })
                })
                .unwrap_or_default(),
            Dial::Report => seat
                .end
                .as_ref()
                .map(|end| debrief(end, pace))
                .unwrap_or_default(),
            Dial::Result => match seat.end.as_ref().map(|e| e.outcome.as_str()) {
                Some("win") if game.settings.kind() == "far_shore" => "Shore survey complete",
                Some("win") => "Mission accomplished",
                Some("loss") => "Station lost",
                Some("partial") => "Mission incomplete",
                _ => "Shift over",
            }
            .into(),
        };
        set(&mut label, text);
    }
}

/// The pause menu and the report replace all instruments, even messages
/// already en route. The normal seat systems restore visibility on resume.
#[allow(clippy::type_complexity)]
fn dim_instruments(
    screen: Res<Screen>,
    seat: Res<SeatRes>,
    mut layers: Query<
        (&mut Visibility, Has<EndCard>, Has<ToastLaneRoot>),
        Or<(
            With<SeatPanel>,
            With<ControlsRoot>,
            With<EndCard>,
            With<ToastLaneRoot>,
        )>,
    >,
) {
    let play = *screen == Screen::Play;
    for (mut visibility, report, toast) in &mut layers {
        if !play || (!report && seat.end.is_some()) {
            visibility.set_if_neq(Visibility::Hidden);
        } else if toast {
            visibility.set_if_neq(Visibility::Inherited);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pause_and_report_do_not_leave_play_controls_above_the_map() {
        let mut app = App::new();
        app.insert_resource(SeatRes(SeatState::new(false)))
            .insert_resource(Screen::Paused)
            .add_systems(Update, dim_instruments);
        let panel = app
            .world_mut()
            .spawn((SeatPanel, Visibility::Inherited))
            .id();
        let controls = app
            .world_mut()
            .spawn((ControlsRoot, Visibility::Inherited))
            .id();
        let report = app.world_mut().spawn((EndCard, Visibility::Inherited)).id();
        app.update();
        for entity in [panel, controls, report] {
            assert_eq!(
                app.world().get::<Visibility>(entity),
                Some(&Visibility::Hidden)
            );
            app.world_mut()
                .entity_mut(entity)
                .insert(Visibility::Inherited);
        }
        app.insert_resource(Screen::Play);
        app.world_mut().resource_mut::<SeatRes>().end = Some(SeatEnd {
            seq: 1,
            outcome: "win".into(),
            survival_ticks: Some(2400),
            score: serde_json::json!({"coverage":1.0}),
            reveal_token: None,
        });
        app.update();
        for entity in [panel, controls] {
            assert_eq!(
                app.world().get::<Visibility>(entity),
                Some(&Visibility::Hidden)
            );
        }
        assert_eq!(
            app.world().get::<Visibility>(report),
            Some(&Visibility::Inherited)
        );
    }
}
