//! Nansen's suit radio and life support instruments for the local game.
//! The only source of field readings is the selected scientist's seat.
use super::*;
use crate::expedition::Expedition;
use crate::fauna_close_view::{CloseCard, CloseChip};
use crate::seat::controls::{Blocks, ControlsRoot};
use crate::seat::state::call_words;
use crate::ui::screens::{MenuButton, Screen};
use serde_json::{Value, json};
use thaw_protocol::seat::{SeatEpisode, SeatScenarioGoal};

pub(super) const PAPER: Color = Color::srgb(0.98, 0.99, 1.0);
pub(super) const MUTED: Color = Color::srgb(0.78, 0.85, 0.87);
const CASE: Color = Color::srgba(0.025, 0.085, 0.10, 0.94);
pub(super) const WARNING: Color = Color::srgb(1.0, 0.69, 0.27);
pub(super) const RAIL: Color = Color::srgb(0.22, 0.31, 0.34);

pub(super) fn install(app: &mut App) {
    exposure::install(app);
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
    Order,
    Meter(usize),
    Fault,
    Tasks,
    Name(usize),
    /// A column of the shift report, or the notes under it.
    Report(usize),
    Result,
    Channel,
    /// The player's latest call and what became of it.
    Sent,
}

#[derive(Component)]
struct Fill(usize);

#[derive(Component)]
enum Signal {
    Message,
    Sent,
    Fault,
    Commander,
    Order,
    /// Only the clock is left, and the player may end the shift.
    Finish,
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
        .spawn((corner(), Slot::Who, ScientistCard, plate()))
        .with_children(|p| {
            p.spawn(hbox(12.0)).with_children(|p| {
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
                        flex_wrap: FlexWrap::Wrap,
                        row_gap: Val::Px(4.0),
                        ..hbox(22.0)
                    })
                    .with_children(|r| {
                        // Each value stays on one line with its icon. A long
                        // load moves below the energy instead of breaking.
                        for (icon, value) in [
                            (UiIcon::Energy, SeatText::EnergyValue),
                            (UiIcon::Cargo, SeatText::CargoCount),
                        ] {
                            r.spawn(Node {
                                flex_shrink: 0.0,
                                ..hbox(6.0)
                            })
                            .with_children(|r| {
                                r.spawn(kit.icon(icon, 19.0, PAPER));
                                r.spawn((
                                    kit.text("", Face::Strong, 18.0, PAPER),
                                    TextLayout::default().with_linebreak(LineBreak::NoWrap),
                                    value,
                                ));
                            });
                        }
                    });
                });
            });
            exposure::own(p, kit);
            p.spawn((
                kit.text("", Face::Strong, 17.0, WARNING),
                conditions::Condition::HelmetSurge,
            ));
            p.spawn((
                kit.text("", Face::Strong, 17.0, WARNING),
                conditions::Condition::Weather,
            ));
            p.spawn((
                kit.text("", Face::Strong, 17.0, WARNING),
                conditions::Condition::Noise,
            ));
            // The standing order, and the key that ends it.
            p.spawn((
                Signal::Order,
                Node {
                    width: Val::Percent(100.0),
                    ..row()
                },
            ))
            .with_children(|r| {
                r.spawn((
                    kit.text("", Face::Strong, 17.0, PAPER),
                    Dial::Order,
                    Node {
                        flex_shrink: 1.0,
                        ..default()
                    },
                ));
                r.spawn((
                    kit.text("Press I to stop", Face::Strong, 17.0, MUTED),
                    Node {
                        flex_shrink: 0.0,
                        ..default()
                    },
                ));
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
                kit.text("", Face::Strong, 17.0, WARNING),
                conditions::Condition::Filters,
            ));
            p.spawn((
                kit.text("", Face::Strong, 17.0, WARNING),
                conditions::Condition::Processing,
            ));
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
            p.spawn((
                kit.text(
                    "Esc    End shift\nWin if Nansen holds.",
                    Face::Strong,
                    17.0,
                    PAPER,
                ),
                Signal::Finish,
            ));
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
                        exposure::Slot(i),
                        Node {
                            width: Val::Auto,
                            ..column(2.0)
                        },
                    ))
                    .with_children(|c| {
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
                        exposure::mate(c, kit, i);
                    });
                }
            });
            exposure::crew(p, kit);
            p.spawn((Signal::Message, column(2.0))).with_children(|m| {
                m.spawn((kit.text("", Face::Strong, 16.0, MUTED), Dial::Channel));
                m.spawn((kit.text("", Face::Body, 18.0, PAPER), SeatText::MessageText));
            });
            p.spawn((
                Signal::Sent,
                kit.text("", Face::Body, 18.0, PAPER),
                Dial::Sent,
            ));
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
            EndPanel,
            Visibility::Hidden,
            GlobalZIndex(20),
            Node {
                position_type: PositionType::Absolute,
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                ..default()
            },
        ))
        .with_children(|s| {
            crate::expedition::debrief_buttons(s, kit, Dial::Result, Dial::Report);
        });
}

/// The launch missions use named locations and real shift time. If a
/// mod supplies other goals, keep its complete seat description.
fn objectives(
    obs: &SeatObservation,
    episode: &SeatEpisode,
    pace: f32,
    achieved: impl Fn(usize) -> bool,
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
            if achieved(index) {
                let label = match goal {
                    SeatScenarioGoal::DeliverItemQuantity { item } => {
                        format!("Delivered {}", scenario_item_words(item))
                    }
                    SeatScenarioGoal::BuildStructure { .. } => "Built relay".into(),
                    SeatScenarioGoal::CompleteResearch { .. } => "Thermal research".into(),
                    SeatScenarioGoal::RepelLeviathan { .. } => "Repelled leviathan".into(),
                    SeatScenarioGoal::CompleteAnyResearch { node_ids } => node_ids
                        .iter()
                        .find(|id| obs.research_unlocked.iter().flatten().any(|u| u == *id))
                        .map(|id| format!("Funded the {}", crate::seat::state::resource_words(id)))
                        .unwrap_or_default(),
                    _ => String::new(),
                };
                if !label.is_empty() {
                    alternatives.push(label);
                    continue;
                }
            }
            let next = match goal {
                SeatScenarioGoal::DeliverItemQuantity { item } => {
                    match obs
                        .scenario_item_progress
                        .iter()
                        .flatten()
                        .find(|g| g.item == *item)
                    {
                        Some(g) => delivery_words(g),
                        None => format!("Deliver {}", scenario_item_words(item)),
                    }
                }
                SeatScenarioGoal::CleanZonePollution { zone_id, max_level } => {
                    let reading = obs
                        .scenario_pollution_progress
                        .iter()
                        .flatten()
                        .find(|p| p.zone_id == *zone_id)
                        .map(|p| format!("   {}% dirty", conditions::dirt(p.current_level.into())))
                        .unwrap_or_default();
                    format!(
                        "{} air{reading}\nTarget {}% or less",
                        site(*zone_id),
                        conditions::dirt((*max_level).into())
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
                SeatScenarioGoal::CompleteAnyResearch { node_ids } => {
                    let names: Vec<_> = (node_ids.iter())
                        .map(|id| crate::seat::state::resource_words(id))
                        .collect();
                    format!("Fund the {}", names.join(" or the "))
                }
                // The clock beside this already counts a whole shift down.
                SeatScenarioGoal::SurviveTicks { ticks }
                    if episode.max_ticks.is_none_or(|end| *ticks >= end) =>
                {
                    "Hold until 0:00".into()
                }
                SeatScenarioGoal::SurviveTicks { ticks } => {
                    let left = ticks.saturating_sub(obs.tick);
                    match left {
                        0 => "Held long enough".into(),
                        _ => format!("Hold {} more", words::mission_clock(left as f64, pace)),
                    }
                }
                SeatScenarioGoal::RepelLeviathan { max_ticks } => format!(
                    "Repel the leviathan within {} of arrival",
                    words::span(*max_ticks, pace)
                ),
                SeatScenarioGoal::RecoverFromPlague {
                    resource_type,
                    recovery_ticks,
                } => format!(
                    "Restore 80% of the delivery rate within {} of the {} blight",
                    words::mission_clock(*recovery_ticks as f64, pace),
                    crate::seat::state::resource_words(resource_type)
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

/// The selected scientist's order. The line at the top says when it is held
/// up, and stays quiet while it runs.
fn own_order(obs: &SeatObservation) -> Option<String> {
    let order = obs.orders.iter().find(|o| o.scientist == obs.agent.id)?;
    Some(words::order(&order.description))
}

/// The report as a column of names, a column of values and the prose below.
/// The host separates a name from its value with a tab.
fn debrief(end: &SeatEnd, pace: f32) -> [String; 3] {
    let mut rows = String::new();
    if let Some(tick) = end.survival_ticks {
        let time = words::mission_clock(tick as f64, pace);
        rows += &format!("Station held\t{time}\n");
    }
    if let Some(result) = end.score["result"].as_str() {
        rows += &format!("{result}\n");
    }
    if let Some(coverage) = end.score["coverage"].as_f64() {
        rows += &format!("Map surveyed\t{:.0}%\n", 100.0 * coverage);
    }
    if let Some(timeline) = end.score["timeline"].as_str().filter(|s| !s.is_empty()) {
        rows += &format!("\n{timeline}");
    }
    let (names, values): (Vec<_>, Vec<_>) = rows
        .trim_end()
        .lines()
        .map(|row| row.split_once('\t').unwrap_or((row, "")))
        .unzip();
    let notes = end.score["reveal"].as_str().unwrap_or_default();
    [names.join("\n"), values.join("\n"), notes.into()]
}

/// How long a message or call stays on the panel. The log keeps them all.
const SHOWN: u64 = 600;

/// The latest message from a teammate while it is still news: who sent it
/// and at which tick.
fn last_heard(seat: &SeatRes) -> Option<(u32, u64)> {
    let now = seat.latest.as_ref()?.obs.tick;
    let (from, tick) = seat
        .log
        .iter()
        .rev()
        .find_map(|l| Some((l.from?, l.tick)))?;
    (now < tick + SHOWN).then_some((from, tick))
}

/// The latest call from this desk, what the simulator's receipt says became
/// of it, and whether it failed.
fn last_call(seat: &SeatRes) -> Option<(String, bool)> {
    let episode = &seat.hello.as_ref()?.episode;
    let now = seat.latest.as_ref()?.obs.tick;
    let (r, args) = seat
        .results
        .values()
        .rev()
        .find(|r| r.tool == "send_message")
        .map(|r| (r, &r.arguments))?;
    if now > r.decided_tick? + SHOWN {
        return None;
    }
    let (zone, text) = (&args["zone"], |key: &str| args[key].as_str().unwrap_or(""));
    let words = match text("kind") {
        "ping" => call_words(args, Some(episode)),
        "threat" => call_words(
            &json!({"FaunaAlert": {"zone_id": zone, "fauna_type": args["fauna_type"]}}),
            Some(episode),
        ),
        "count" => Some("Signal now".into()),
        "rally" => call_words(&json!({"Rally": {"zone_id": zone}}), Some(episode)),
        "claim" => call_words(
            &json!({"Intent": {"zone_id": zone, "resource_type": args["resource_type"]}}),
            Some(episode),
        ),
        "sighting" => Some(format!(
            "{} sighted",
            words::resource(text("resource_type"))
        )),
        _ => Some(text("note").to_string()),
    }?;
    let content: Value = serde_json::from_str(&r.content).unwrap_or_default();
    let receipt = &content["sent"][0];
    let mut ids: Vec<_> = receipt["delivered_to"]
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(Value::as_u64)
        .collect();
    ids.sort_unstable();
    let reached: Vec<_> = ids
        .into_iter()
        .map(|id| words::scientist_name(id as usize))
        .collect();
    let (fate, failed) = match receipt["status"].as_str() {
        None | Some("queued") => ("Sent.".to_string(), false),
        Some("delivered") if !reached.is_empty() => {
            (format!("Reached {}.", reached.join(", ")), false)
        }
        Some("corrupted") => (format!("Reached {}, garbled.", reached.join(", ")), true),
        Some("delivered" | "out_of_range") => ("Lost. Nobody was in range.".into(), true),
        Some("dropped") => ("Lost on the way.".into(), true),
        Some(_) => ("Not sent.".into(), true),
    };
    Some((format!("You: {words}\n{fate}"), failed))
}

fn reveal(seat: Res<SeatRes>, game: Res<Expedition>, mut signals: Query<(&Signal, &mut Node)>) {
    let Some(view) = seat.latest.as_ref() else {
        return;
    };
    let radio = last_heard(&seat).is_some();
    let sent = last_call(&seat);
    for (signal, mut node) in &mut signals {
        let on = match signal {
            Signal::Message => radio,
            Signal::Sent => sent.is_some(),
            Signal::Order => own_order(&view.obs).is_some(),
            Signal::Finish => game.can_end,
            Signal::Commander => crate::expedition::can_switch_scientists(&view.obs),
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
            Dial::Order => own_order(obs).unwrap_or_default(),
            Dial::Meter(i) => {
                color.set_if_neq(TextColor(ink(i)));
                if lanes[i].operational {
                    words::percent(fractions[i])
                } else {
                    "Off".into()
                }
            }
            Dial::Fault => alert_words(obs).map(|(label, _)| label).unwrap_or_default(),
            Dial::Tasks => objectives(obs, &hello.episode, pace, |i| game.goal_tick(i).is_some()),
            Dial::Name(i) => teammate(hello, i)
                .map(|m| {
                    let name = words::scientist_name(m.agent_id as usize);
                    match game.walk_home(m.agent_id, obs.tick) {
                        Some(0.) => format!("{name}\nHome"),
                        Some(left) => format!("{name}\n~{:.0}s walk", left.ceil()),
                        None => name,
                    }
                })
                .unwrap_or_default(),
            // The clock above counts down, so say how long ago this came.
            Dial::Channel => last_heard(&seat)
                .map(|(id, tick)| {
                    format!(
                        "{}   {}",
                        words::scientist_name(id as usize),
                        words::ago(obs.tick, tick, pace)
                    )
                })
                .unwrap_or_default(),
            Dial::Sent => match last_call(&seat) {
                Some((words, failed)) => {
                    color.set_if_neq(TextColor(if failed { WARNING } else { PAPER }));
                    words
                }
                None => String::new(),
            },
            Dial::Report(part) => seat
                .end
                .as_ref()
                .map(|end| std::mem::take(&mut debrief(end, pace)[part]))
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
            With<CloseChip>,
            With<CloseCard>,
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
    fn blight_uses_the_shift_clock_and_keeps_other_delivery_progress() {
        use thaw_protocol::seat::SeatScenarioGoalGroup;
        use thaw_protocol::types::ItemType;
        let mut seat = SeatState::new(false);
        for message in crate::seat::fixtures::session() {
            seat.apply(message);
        }
        let episode = &mut seat.hello.as_mut().unwrap().episode;
        episode.scenario_goal_groups = vec![SeatScenarioGoalGroup {
            any_of: false,
            goals: vec![
                SeatScenarioGoal::RecoverFromPlague {
                    resource_type: "CryoCrystal".into(),
                    recovery_ticks: 1550,
                },
                SeatScenarioGoal::DeliverItemQuantity {
                    item: ItemType::FuelRod,
                },
            ],
        }];
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.scenario_item_progress = Some(vec![thaw_protocol::wire::ScenarioItemProgress {
            item: ItemType::FuelRod,
            delivered: 4,
            required: 12,
        }]);
        for (pace, window) in [(15., "1:43"), (30., "0:51")] {
            let text = objectives(obs, episode, pace, |_| false);
            assert!(text.contains(&format!("within {window} of the cryo crystal blight")));
            assert!(text.contains("4/12"));
            assert!(!text.contains("ticks"));
        }
    }

    #[test]
    fn menus_and_report_hide_play_controls_and_wildlife() {
        let mut app = App::new();
        app.insert_resource(SeatRes(SeatState::new(false)))
            .insert_resource(Screen::Play)
            .add_systems(Update, dim_instruments);
        let chip = app.world_mut().spawn((CloseChip, Visibility::Visible)).id();
        let card = app.world_mut().spawn((CloseCard, Visibility::Visible)).id();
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
        for entity in [chip, card] {
            assert_eq!(
                app.world().get::<Visibility>(entity),
                Some(&Visibility::Visible)
            );
        }
        for screen in [Screen::Paused, Screen::Title] {
            app.insert_resource(screen);
            app.update();
            for entity in [panel, controls, report, chip, card] {
                assert_eq!(
                    app.world().get::<Visibility>(entity),
                    Some(&Visibility::Hidden)
                );
                app.world_mut()
                    .entity_mut(entity)
                    .insert(Visibility::Inherited);
            }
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
        for entity in [panel, controls, chip, card] {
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
