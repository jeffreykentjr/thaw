//! Research: what each branch needs, what it gives and what it closes.
//!
//! The graph is the one every agent gets at registration, where a hidden
//! effect is already left out. Two branches in one choice group exclude each
//! other, and the simulator commits whichever delivery comes first. The
//! desktop game therefore holds such a delivery until the player has chosen.

use std::collections::{BTreeMap, BTreeSet};

use bevy::prelude::*;
use serde::Deserialize;
use serde_json::{Value, json};

use super::controls::{Blocks, SeatDesk};
use super::desk::Mode;
use super::link::SeatLink;
use super::state::{SeatState, resource_words};
use super::{SeatRes, evidence};
use crate::ui::interaction::{ControlButton, UiInteraction};
use crate::ui::tokens::{color, glass, space};
use crate::ui::{Face, UiKit};

/// The local command that names the branch a delivery may commit.
pub const TOOL: &str = "choose_research";

#[derive(Debug, Clone, Deserialize)]
pub struct Branch {
    pub id: String,
    #[serde(default)]
    prerequisites: Vec<String>,
    trigger: Value,
    #[serde(default)]
    choice_group: Option<String>,
    #[serde(default)]
    effect: Option<Value>,
    #[serde(default)]
    effects: Vec<Value>,
    #[serde(default)]
    hide_effect_until_commit: bool,
}

impl Branch {
    /// The good whose delivery at Nansen commits this node.
    fn item(&self) -> Option<&str> {
        (self.trigger["type"] == "station_deposit")
            .then(|| self.trigger["item"].as_str())
            .flatten()
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Status {
    Done,
    /// Another branch of its group was committed.
    Closed,
    /// Needs earlier research.
    Waiting,
    Open,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Tree {
    nodes: Vec<Branch>,
}

fn has(list: &[String], id: &str) -> bool {
    list.iter().any(|x| x == id)
}

// The browser seat shows the graph. Only the desktop host holds deliveries.
#[cfg_attr(
    not(all(feature = "expedition", not(target_arch = "wasm32"))),
    allow(dead_code)
)]
impl Tree {
    /// `None` without research a delivery can commit.
    pub fn read(value: Option<&Value>) -> Option<Self> {
        let tree = Self::deserialize(value?).ok()?;
        tree.nodes
            .iter()
            .any(|n| n.item().is_some())
            .then_some(tree)
    }

    pub fn node(&self, id: &str) -> Option<&Branch> {
        self.nodes.iter().find(|n| n.id == id)
    }

    /// The branches that committing this one closes.
    pub fn rivals<'a>(&'a self, node: &'a Branch) -> impl Iterator<Item = &'a Branch> {
        self.nodes.iter().filter(move |n| {
            n.id != node.id && n.choice_group.is_some() && n.choice_group == node.choice_group
        })
    }

    /// Whether any branch excludes another.
    pub fn has_choice(&self) -> bool {
        self.nodes.iter().any(|n| self.rivals(n).next().is_some())
    }

    pub fn status(&self, node: &Branch, unlocked: &[String]) -> Status {
        if has(unlocked, &node.id) {
            Status::Done
        } else if self.rivals(node).any(|n| has(unlocked, &n.id)) {
            Status::Closed
        } else if node.prerequisites.iter().all(|p| has(unlocked, p)) {
            Status::Open
        } else {
            Status::Waiting
        }
    }

    /// The branch that delivering `item` would commit although the player
    /// has not chosen it. The simulator commits the first open branch of a
    /// group in the order of the graph.
    pub fn unchosen(&self, item: &str, unlocked: &[String], chosen: &[String]) -> Option<&Branch> {
        let mut taken = BTreeSet::new();
        self.nodes
            .iter()
            .filter(|n| {
                n.item() == Some(item)
                    && self.status(n, unlocked) == Status::Open
                    && n.choice_group.as_ref().is_none_or(|g| taken.insert(g))
            })
            .find(|n| self.rivals(n).next().is_some() && !has(chosen, &n.id))
    }

    /// Whether these goods, delivered in one tick, would commit an unchosen
    /// branch in some order. One delivery can meet the next one's
    /// prerequisite, and the simulator decides who goes first.
    pub fn clash(&self, items: &[String], unlocked: &[String], chosen: &[String]) -> bool {
        (0..items.len()).any(|i| {
            if self.unchosen(&items[i], unlocked, chosen).is_some() {
                return true;
            }
            let mut after = unlocked.to_vec();
            for node in &self.nodes {
                if node.item() == Some(&items[i])
                    && self.status(node, unlocked) == Status::Open
                    && self.status(node, &after) == Status::Open
                {
                    after.push(node.id.clone());
                }
            }
            let mut rest = items.to_vec();
            rest.remove(i);
            self.clash(&rest, &after, chosen)
        })
    }

    /// Choose a branch in place of its rivals. A committed choice stands.
    pub fn choose(&self, id: &str, unlocked: &[String], chosen: &mut Vec<String>) -> bool {
        let Some(node) = self.node(id) else {
            return false;
        };
        let rivals: Vec<_> = self.rivals(node).map(|n| n.id.clone()).collect();
        if rivals.is_empty() || self.status(node, unlocked) != Status::Open {
            return false;
        }
        chosen.retain(|c| c != id && !rivals.contains(c));
        chosen.push(id.into());
        true
    }

    /// Whether a branch is open that the player has yet to choose between.
    fn undecided(&self, unlocked: &[String], chosen: &[String]) -> bool {
        self.nodes.iter().any(|n| {
            self.status(n, unlocked) == Status::Open
                && self.rivals(n).next().is_some()
                && !has(chosen, &n.id)
                && !self.rivals(n).any(|r| has(chosen, &r.id))
        })
    }
}

fn title(id: &str) -> String {
    let words = resource_words(id);
    let mut chars = words.chars();
    chars
        .next()
        .map(|c| c.to_uppercase().chain(chars).collect())
        .unwrap_or_default()
}

fn change(multiplier: f64) -> String {
    format!("{:+.0}%", (multiplier - 1.0) * 100.0)
}

/// One effect as a short line: "Heat drain -50%".
fn effect(value: &Value) -> String {
    let by = change(value["multiplier"].as_f64().unwrap_or(1.0));
    let name = |key: &str| title(value[key].as_str().unwrap_or_default());
    match value["type"].as_str().unwrap_or_default() {
        "drain_multiplier" => {
            let lane = match value["subsystem"].as_str() {
                Some("thermal") => "Heat",
                Some("power") => "Power",
                _ => "Filter",
            };
            format!("{lane} drain {by}")
        }
        "xenoflora_regrowth_multiplier" => format!("Xenoflora regrowth {by}"),
        "resource_regrowth_multiplier" => format!("{} regrowth {by}", name("resource_type")),
        "resource_spread_multiplier" => format!("{} spread {by}", name("resource_type")),
        "recipe_yield_multiplier" => format!("{} yield {by}", name("recipe_id")),
        "movement_speed_multiplier" => format!("Walking speed {by}"),
        "communication_range_multiplier" => format!("Radio range {by}"),
        "gather_yield_multiplier" => format!("{} per gather {by}", name("resource_type")),
        "unlock_recipe" => format!("Opens recipe: {}", name("recipe_id")),
        "unlock_structure" => format!("Opens building: {}", name("structure")),
        other => title(other),
    }
}

/// What a node gives, with anything still hidden said to be.
fn gives(node: &Branch, revealed: &[(String, Vec<Value>)]) -> Vec<String> {
    if let Some((_, effects)) = revealed.iter().find(|(id, _)| *id == node.id) {
        return effects.iter().map(effect).collect();
    }
    if node.hide_effect_until_commit {
        return vec!["Effect unknown until delivered".into()];
    }
    node.effect
        .iter()
        .chain(&node.effects)
        .map(effect)
        .collect()
}

pub struct ResearchPlugin;

impl Plugin for ResearchPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Board>()
            .add_systems(Startup, spawn)
            .add_systems(PreUpdate, gestures.after(super::controls::read_keys))
            .add_systems(Update, (learn, draw).chain());
    }
}

/// Clear of a lesson card beside the station panel.
const BELOW: f32 = 152.0;

/// Branches on screen at once.
const SHOWN: usize = 4;

#[derive(Resource, Default)]
pub struct Board {
    session: String,
    tree: Option<Tree>,
    pub open: bool,
    /// The branch picked and waiting for the same press again.
    pub(crate) picked: Option<String>,
    /// Controls seen to need a node, by node.
    controls: BTreeMap<String, BTreeSet<String>>,
}

#[derive(Component)]
struct Root;
#[derive(Component)]
struct Toggle;
#[derive(Component)]
struct ToggleText;
#[derive(Component)]
struct Card;
#[derive(Component)]
struct Column(usize);
#[derive(Component)]
struct Choose(usize);
#[derive(Component, Clone, Copy)]
enum Line {
    Name(usize),
    Needs(usize),
    Gives(usize),
    Closes(usize),
    Choose(usize),
}

/// A branch as the screen words it.
#[derive(Debug, PartialEq)]
struct Row {
    id: String,
    name: String,
    needs: String,
    gives: String,
    closes: String,
    /// The button's words, when this branch can be chosen now.
    choose: Option<String>,
    status: Status,
}

fn rows(board: &Board, seat: &SeatState) -> Vec<Row> {
    let (Some(tree), Some(view)) = (board.tree.as_ref(), seat.latest.as_ref()) else {
        return Vec::new();
    };
    let obs = &view.obs;
    let unlocked = obs.research_unlocked.as_deref().unwrap_or_default();
    let revealed: Vec<_> = obs
        .research_revealed_effects
        .iter()
        .flatten()
        .map(|r| (r.node_id.clone(), r.effects.clone()))
        .collect();
    let list = |ids: Vec<String>| ids.join(", ");
    tree.nodes
        .iter()
        .filter_map(|n| Some((n, n.item()?)))
        .take(SHOWN)
        .enumerate()
        .map(|(i, (n, item))| {
            let status = tree.status(n, unlocked);
            let rivals = list(tree.rivals(n).map(|r| title(&r.id)).collect());
            let chosen = has(&obs.research_chosen, &n.id);
            let mut gives = gives(n, &revealed);
            if status == Status::Closed && n.hide_effect_until_commit {
                gives = vec!["Effect unknown".into()];
            }
            gives.extend(
                board
                    .controls
                    .get(&n.id)
                    .into_iter()
                    .flatten()
                    .map(|c| format!("Enables control for {c}")),
            );
            Row {
                id: n.id.clone(),
                name: title(&n.id),
                needs: match status {
                    Status::Done => "Researched".into(),
                    Status::Closed => "Closed".into(),
                    Status::Waiting => format!(
                        "Needs {} first",
                        list(
                            n.prerequisites
                                .iter()
                                .filter(|p| !has(unlocked, p))
                                .map(|p| title(p))
                                .collect()
                        )
                    ),
                    Status::Open if chosen => {
                        format!("Chosen. Deliver a {} to Nansen", resource_words(item))
                    }
                    Status::Open => format!("Deliver a {} to Nansen", resource_words(item)),
                },
                gives: gives.join("\n"),
                closes: if rivals.is_empty() || matches!(status, Status::Closed | Status::Done) {
                    String::new()
                } else {
                    format!("Closes {rivals}")
                },
                choose: (status == Status::Open && !rivals.is_empty() && !chosen).then(|| {
                    if board.picked.as_ref() == Some(&n.id) {
                        format!("Press {} again to confirm", i + 1)
                    } else {
                        format!("{}  Select", i + 1)
                    }
                }),
                status,
            }
        })
        .collect()
}

fn allowed(
    board: &Board,
    seat: &SeatState,
    desk: &SeatDesk,
    screen: Option<&crate::ui::screens::Screen>,
) -> bool {
    offered(board, seat, desk, screen) && desk.mode == Mode::Idle
}

/// Whether the key opens the graph, which it does over an open list too.
fn offered(
    board: &Board,
    seat: &SeatState,
    desk: &SeatDesk,
    screen: Option<&crate::ui::screens::Screen>,
) -> bool {
    board.tree.is_some()
        && seat.latest.is_some()
        && seat.end.is_none()
        && matches!(desk.mode, Mode::Idle | Mode::Pick(..))
        && !desk.log_open
        && screen.is_none_or(|s| *s == crate::ui::screens::Screen::Play)
}

/// The first press picks a branch, the second sends the choice.
fn press(
    board: &mut Board,
    seat: &mut SeatState,
    index: usize,
) -> Option<super::SeatClientMessage> {
    let row = rows(board, seat).into_iter().nth(index)?;
    row.choose?;
    if board.picked.as_ref() != Some(&row.id) {
        board.picked = Some(row.id);
        return None;
    }
    let turn = seat.open_turn()?.turn_id;
    let sent = seat
        .answer(turn, TOOL, json!({ "node": row.id }), "key")
        .ok()?;
    board.picked = None;
    Some(sent)
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn gestures(
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    link: Res<SeatLink>,
    screen: Option<Res<crate::ui::screens::Screen>>,
    keys: Res<ButtonInput<KeyCode>>,
    mut board: ResMut<Board>,
    toggles: Query<(&UiInteraction, &InheritedVisibility), (With<Toggle>, Changed<UiInteraction>)>,
    buttons: Query<(&Choose, &UiInteraction, &InheritedVisibility), Changed<UiInteraction>>,
) {
    if desk.mode != Mode::Idle
        && keys.just_pressed(KeyCode::KeyL)
        && offered(&board, &seat, &desk, screen.as_deref())
    {
        desk.close();
        board.open = false;
    }
    if !allowed(&board, &seat, &desk, screen.as_deref()) {
        return;
    }
    let clicked = toggles
        .iter()
        .any(|(i, v)| *i == UiInteraction::Pressed && v.get());
    if clicked || keys.just_pressed(KeyCode::KeyL) {
        board.open = !board.open;
        board.picked = None;
    }
    if !board.open {
        return;
    }
    let digits = [
        [KeyCode::Digit1, KeyCode::Numpad1],
        [KeyCode::Digit2, KeyCode::Numpad2],
        [KeyCode::Digit3, KeyCode::Numpad3],
        [KeyCode::Digit4, KeyCode::Numpad4],
    ];
    let index = digits
        .iter()
        .position(|pair| keys.any_just_pressed(*pair))
        .or_else(|| {
            buttons
                .iter()
                .find(|(_, i, v)| **i == UiInteraction::Pressed && v.get())
                .map(|(c, ..)| c.0)
        });
    if let Some(index) = index
        && let Some(message) = press(&mut board, &mut seat.0, index)
    {
        link.send(&message);
    }
}

/// Follow the session's graph, and note which controls ask for a node. The
/// desktop game shows it only where the player has a branch to choose.
fn learn(
    seat: Res<SeatRes>,
    local: Option<Res<super::hud::LocalPanels>>,
    mut board: ResMut<Board>,
) {
    let Some(hello) = &seat.hello else { return };
    if board.session != hello.session_id {
        *board = Board {
            session: hello.session_id.clone(),
            tree: Tree::read(hello.episode.tech_tree.as_ref())
                .filter(|tree| local.is_none() || tree.has_choice()),
            ..default()
        };
    }
    if board.tree.is_none() {
        return;
    }
    for offer in seat
        .latest
        .iter()
        .flat_map(|v| &v.obs.available_actions.can_interact)
    {
        if let Some(ids) = offer
            .unavailable_reason
            .as_deref()
            .and_then(|r| r.strip_prefix("requires research: "))
        {
            for id in ids.split(", ") {
                if !board
                    .controls
                    .get(id)
                    .is_some_and(|c| c.contains(&offer.name))
                {
                    board
                        .controls
                        .entry(id.into())
                        .or_default()
                        .insert(offer.name.clone());
                }
            }
        }
    }
}

fn spawn(mut commands: Commands, kit: UiKit) {
    commands
        .spawn((
            Root,
            GlobalZIndex(21),
            bevy::ui::FocusPolicy::Pass,
            Visibility::Hidden,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Percent(50.0),
                top: Val::Px(BELOW),
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::Center,
                row_gap: Val::Px(6.0),
                ..default()
            },
            UiTransform::from_translation(Val2::new(Val::Percent(-50.0), Val::ZERO)),
        ))
        .with_children(|root| {
            root.spawn((
                ControlButton,
                Blocks,
                Toggle,
                button(),
                BackgroundColor(glass::FILL),
            ))
            .with_child((kit.text("", Face::Strong, 16.0, color::INK), ToggleText));
            root.spawn((
                Card,
                Blocks,
                UiInteraction::default(),
                kit.panel(Node {
                    display: Display::None,
                    column_gap: Val::Px(28.0),
                    padding: UiRect::all(Val::Px(18.0)),
                    ..default()
                }),
            ))
            .with_children(|card| {
                for i in 0..SHOWN {
                    card.spawn((
                        Column(i),
                        Node {
                            width: Val::Px(230.0),
                            flex_direction: FlexDirection::Column,
                            row_gap: Val::Px(8.0),
                            ..default()
                        },
                    ))
                    .with_children(|c| {
                        c.spawn((kit.text("", Face::Display, 26.0, color::INK), Line::Name(i)));
                        c.spawn((kit.text("", Face::Body, 17.0, color::INK), Line::Needs(i)));
                        c.spawn((kit.text("", Face::Strong, 17.0, color::INK), Line::Gives(i)));
                        c.spawn((
                            kit.text("", Face::Body, 17.0, color::AMBER),
                            Line::Closes(i),
                        ));
                        c.spawn((
                            ControlButton,
                            Blocks,
                            Choose(i),
                            Node {
                                margin: UiRect::top(Val::Auto),
                                ..button()
                            },
                            BackgroundColor(glass::FILL),
                        ))
                        .with_child((
                            kit.text("", Face::Strong, 17.0, color::INK),
                            Line::Choose(i),
                        ));
                    });
                }
            });
        });
}

fn button() -> Node {
    Node {
        min_height: Val::Px(34.0),
        padding: UiRect::axes(Val::Px(space::MD), Val::Px(4.0)),
        align_items: AlignItems::Center,
        justify_content: JustifyContent::Center,
        flex_shrink: 0.0,
        ..default()
    }
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn draw(
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    screen: Option<Res<crate::ui::screens::Screen>>,
    mut board: ResMut<Board>,
    clock: Query<(&ComputedNode, &UiGlobalTransform), With<super::hud::TurnCapsule>>,
    mut roots: Query<(&mut Node, &mut Visibility), With<Root>>,
    mut cards: Query<&mut Node, (With<Card>, Without<Root>)>,
    mut columns: Query<(&Column, &mut Node), (Without<Root>, Without<Card>)>,
    mut buttons: Query<(&Choose, &mut Node), (Without<Root>, Without<Card>, Without<Column>)>,
    mut toggle: Query<(&mut Text, &mut TextColor), (With<ToggleText>, Without<Line>)>,
    mut lines: Query<(&Line, &mut Text, &mut TextColor), Without<ToggleText>>,
) {
    let show = allowed(&board, &seat, &desk, screen.as_deref());
    if !show && board.open {
        board.open = false;
        board.picked = None;
    }
    // Below the clock, and below the evidence button where there is one.
    let mut top = clock
        .iter()
        .map(|(node, at)| {
            (at.translation.y + node.size().y / 2.0) * node.inverse_scale_factor() + space::SM
        })
        .next()
        .unwrap_or(BELOW)
        .max(BELOW);
    if evidence::offered(&seat) {
        top = top.max(170.0) + 38.0;
    }
    for (mut node, mut visible) in &mut roots {
        node.top = Val::Px(top);
        *visible = if show {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
    // A delivery can settle the choice while the other card is selected.
    let rows = rows(&board, &seat);
    if let Some(id) = &board.picked
        && !rows.iter().any(|row| &row.id == id && row.choose.is_some())
    {
        board.picked = None;
    }
    let flag = |on: bool| if on { Display::Flex } else { Display::None };
    for mut node in &mut cards {
        node.display = flag(board.open);
    }
    if !show {
        return;
    }
    let undecided = board.tree.as_ref().is_some_and(|t| {
        seat.latest.as_ref().is_some_and(|v| {
            t.undecided(
                v.obs.research_unlocked.as_deref().unwrap_or_default(),
                &v.obs.research_chosen,
            )
        })
    });
    for (mut text, mut ink) in &mut toggle {
        let pending = board.open && board.picked.is_some();
        text.0 = match (board.open, undecided) {
            (true, _) if pending => "Unconfirmed. L cancels",
            (true, _) => "Close research  L",
            (_, true) => "Choose research  L",
            _ => "Research  L",
        }
        .into();
        ink.0 = if pending || (undecided && !board.open) {
            color::AMBER
        } else {
            color::INK
        };
    }
    for (column, mut node) in &mut columns {
        node.display = flag(rows.get(column.0).is_some());
    }
    for (choose, mut node) in &mut buttons {
        node.display = flag(rows.get(choose.0).is_some_and(|r| r.choose.is_some()));
    }
    for (line, mut text, mut ink) in &mut lines {
        let (Line::Name(i) | Line::Needs(i) | Line::Gives(i) | Line::Closes(i) | Line::Choose(i)) =
            *line;
        let Some(row) = rows.get(i) else { continue };
        text.0 = match line {
            Line::Name(_) => row.name.clone(),
            Line::Needs(_) => row.needs.clone(),
            Line::Gives(_) => row.gives.clone(),
            Line::Closes(_) => row.closes.clone(),
            Line::Choose(_) => row.choose.clone().unwrap_or_default(),
        };
        ink.0 = match (line, row.status) {
            (_, Status::Closed) => color::DIM,
            (Line::Closes(_), Status::Open) => color::AMBER,
            (Line::Closes(_), _) => color::DIM,
            _ => color::INK,
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;

    /// The fixture seat: heat against filters, with the filter branch's
    /// effect hidden.
    fn seat() -> (SeatState, Board) {
        let mut seat = SeatState::new(false);
        for message in fixtures::capture() {
            seat.apply(message);
        }
        seat.end = None;
        let text = fixtures::SERVER
            .iter()
            .find(|(n, _)| *n == "server_hello")
            .unwrap()
            .1;
        let hello: Value = serde_json::from_str(text).unwrap();
        let tree = Tree::read(Some(&hello["episode"]["tech_tree"])).unwrap();
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.research_unlocked = Some(vec!["survey".into()]);
        obs.research_chosen.clear();
        obs.research_revealed_effects = None;
        let board = Board {
            tree: Some(tree),
            ..default()
        };
        (seat, board)
    }

    #[test]
    fn each_branch_says_what_it_needs_gives_and_closes() {
        let (mut seat, mut board) = seat();
        let shown = rows(&board, &seat);
        assert_eq!(shown.len(), 2, "the starting node is not a branch");
        assert_eq!(shown[0].name, "Thermal focus");
        assert_eq!(shown[0].needs, "Deliver a heat cell to Nansen");
        assert_eq!(shown[0].gives, "Heat drain -50%");
        assert_eq!(shown[0].closes, "Closes Biofilter focus");
        assert_eq!(shown[0].choose.as_deref(), Some("1  Select"));
        assert_eq!(shown[1].gives, "Effect unknown until delivered");

        // The first press asks, and picking another branch asks again.
        assert!(press(&mut board, &mut seat, 0).is_none());
        assert_eq!(
            rows(&board, &seat)[0].choose.as_deref(),
            Some("Press 1 again to confirm")
        );
        assert!(press(&mut board, &mut seat, 1).is_none());
        assert_eq!(rows(&board, &seat)[0].choose.as_deref(), Some("1  Select"));

        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.research_chosen = vec!["biofilter_focus".into()];
        let shown = rows(&board, &seat);
        assert_eq!(shown[1].needs, "Chosen. Deliver a filter to Nansen");
        assert!(shown[1].choose.is_none());
        assert!(
            shown[0].choose.is_some(),
            "a choice can change until delivery"
        );

        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.research_unlocked = Some(vec!["survey".into(), "biofilter_focus".into()]);
        obs.research_revealed_effects = Some(vec![thaw_protocol::ResearchEffectReveal {
            node_id: "biofilter_focus".into(),
            effects: vec![
                json!({"type":"drain_multiplier","subsystem":"biofilter","multiplier":0.5}),
            ],
        }]);
        let shown = rows(&board, &seat);
        assert_eq!(shown[1].needs, "Researched");
        assert_eq!(shown[1].gives, "Filter drain -50%");
        assert_eq!(shown[0].needs, "Closed");
        assert!(shown.iter().all(|r| r.choose.is_none()));
    }

    #[test]
    fn the_desktop_game_offers_research_only_where_there_is_a_choice() {
        let offered = |choice: bool, local: bool| {
            let (mut seat, _) = seat();
            let graph = fixtures::SERVER.iter().find(|(n, _)| *n == "server_hello");
            let mut graph: Value = serde_json::from_str(graph.unwrap().1).unwrap();
            let hello = seat.hello.as_mut().unwrap();
            if !choice {
                let nodes = graph["episode"]["tech_tree"]["nodes"].as_array_mut();
                for node in nodes.unwrap() {
                    node.as_object_mut().unwrap().remove("choice_group");
                }
            }
            hello.episode.tech_tree = Some(graph["episode"]["tech_tree"].take());
            let mut app = App::new();
            app.insert_resource(SeatRes(seat))
                .init_resource::<Board>()
                .add_systems(Update, learn);
            if local {
                app.insert_resource(crate::seat::hud::LocalPanels);
            }
            app.update();
            let desk = SeatDesk::default();
            allowed(
                app.world().resource(),
                app.world().resource::<SeatRes>(),
                &desk,
                None,
            )
        };
        assert!(offered(true, true));
        assert!(!offered(false, true));
        assert!(offered(false, false), "the browser seat shows every graph");
    }

    #[test]
    fn only_an_unchosen_exclusive_branch_holds_a_delivery() {
        let (_, board) = seat();
        let tree = board.tree.unwrap();
        let start = vec!["survey".to_string()];
        let mut chosen = vec![];
        let held = |item: &str, unlocked: &[String], chosen: &[String]| {
            tree.unchosen(item, unlocked, chosen).map(|n| n.id.clone())
        };
        assert_eq!(
            held("heat_cell", &start, &chosen).as_deref(),
            Some("thermal_focus")
        );
        assert_eq!(held("fuel_rod", &start, &chosen), None);
        assert_eq!(
            held("heat_cell", &[], &chosen),
            None,
            "its prerequisite is missing"
        );
        assert!(tree.undecided(&start, &chosen));
        assert!(tree.choose("thermal_focus", &start, &mut chosen));
        assert!(!tree.undecided(&start, &chosen));
        assert_eq!(held("heat_cell", &start, &chosen), None);
        assert!(held("filter_compound", &start, &chosen).is_some());
        assert!(tree.choose("biofilter_focus", &start, &mut chosen));
        assert_eq!(chosen, ["biofilter_focus"]);
        let done = vec!["survey".to_string(), "biofilter_focus".to_string()];
        assert_eq!(held("heat_cell", &done, &chosen), None);
        assert!(!tree.choose("thermal_focus", &done, &mut chosen));
        assert!(Tree::read(None).is_none());
    }
}
