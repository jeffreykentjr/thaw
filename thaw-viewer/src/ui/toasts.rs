//! The event toast lane: short cards that slide in, stay a few seconds and
//! fade out. It is fed by the same frame diff the sound cues use
//! (`audio::Heard`), so a seat sees toasts only for what its sounds may
//! report (its own action results), and by `ToastQueue::push` for alerts a
//! view derives from its own state (the seat's low reserves).
//!
//! A seek, a jump or a reconnect catch-up clears the lane instead of
//! replaying every historical event, as the cues do.

use bevy::prelude::*;

use super::assets::{Face, UiIcon};
use super::tokens::{color, motion, size, space};
use super::tween::{Ease, Prop, Tween, Tweens};
use super::widgets::UiKit;
use crate::audio::{Cue, Heard};
use crate::live::ViewState;
use crate::playback::Playback;
use crate::replay::ReplayRes;

/// How loud a toast is.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tone {
    Info,
    Good,
    Warn,
    Critical,
}

impl Tone {
    pub fn color(self) -> Color {
        match self {
            Tone::Info => color::ACCENT,
            Tone::Good => color::GOOD,
            Tone::Warn => color::WARN,
            Tone::Critical => color::CRITICAL,
        }
    }
}

#[derive(Clone, Debug, PartialEq)]
pub struct Toast {
    pub icon: UiIcon,
    pub title: String,
    pub body: String,
    pub tone: Tone,
}

impl Toast {
    pub fn new(icon: UiIcon, title: &str, body: &str, tone: Tone) -> Self {
        Toast {
            icon,
            title: title.into(),
            body: body.into(),
            tone,
        }
    }
}

/// The toast a cue shows, if any.
pub fn cue_toast(cue: Cue) -> Option<Toast> {
    use Tone::*;
    Some(match cue {
        Cue::Deposit(None) => Toast::new(UiIcon::Deposit, "Delivery recorded", "", Info),
        Cue::Deposit(Some(lane)) => {
            let lane = ["thermal", "power", "biofilter"][(lane as usize).min(2)];
            Toast::new(
                UiIcon::lane(lane),
                "Supplies delivered",
                &format!("{} reserve rose", super::words::reserve(lane)),
                Good,
            )
        }
        // The seat's own notice names the reserve that ran low.
        Cue::ProcessStart | Cue::RepelCharge | Cue::Low => return None,
        Cue::Process => Toast::new(UiIcon::Process, "Cargo processed", "Check your pack", Info),
        Cue::Gather | Cue::GatherCrystal | Cue::GatherOre | Cue::GatherBiological => {
            let title = match cue {
                Cue::GatherOre => "Ore gathered",
                Cue::GatherCrystal => "Crystal gathered",
                Cue::GatherBiological => "Sample gathered",
                _ => "Load gathered",
            };
            Toast::new(UiIcon::Gather, title, "Stowed in cargo", Info)
        }
        Cue::Critical(lane) => {
            let lane = ["thermal", "power", "biofilter"][(lane as usize).min(2)];
            Toast::new(
                UiIcon::lane(lane),
                &format!("{} nearly out", super::words::reserve(lane)),
                "Bring supplies to the station",
                Critical,
            )
        }
        Cue::Failed(lane) => {
            let lane = ["thermal", "power", "biofilter"][(lane as usize).min(2)];
            Toast::new(
                UiIcon::lane(lane),
                &format!("{} ran out", super::words::reserve(lane)),
                "The hull is losing integrity",
                Critical,
            )
        }
        Cue::PowerDown => Toast::new(UiIcon::Power, "Power lost", "The station is dark", Critical),
        Cue::Ice => Toast::new(
            UiIcon::Thermal,
            "Ice is thawing",
            "The ground is shifting",
            Info,
        ),
        Cue::Front => Toast::new(
            UiIcon::Station,
            "Thaw front at the station",
            "The outpost ground is thawing",
            Warn,
        ),
        Cue::Flood => Toast::new(UiIcon::Alert, "Flood", "Routes may be cut off", Warn),
        Cue::Plague => Toast::new(
            UiIcon::Biofilter,
            "Blight",
            "The biofilter is under strain",
            Warn,
        ),
        Cue::Grazer => Toast::new(
            UiIcon::Grazer,
            "Grazers sighted",
            "Watch the food supply",
            Info,
        ),
        Cue::OreMite => Toast::new(
            UiIcon::Grazer,
            "Ore mites sighted",
            "They feed on the mineral sites",
            Info,
        ),
        Cue::Stalker => Toast::new(
            UiIcon::Stalker,
            "Stalker sighted",
            "Keep your distance",
            Warn,
        ),
        Cue::Leviathan => Toast::new(
            UiIcon::Leviathan,
            "Leviathan sighted",
            "It drains everyone at its site",
            Critical,
        ),
        Cue::Repel => Toast::new(UiIcon::Repel, "Repeller activated", "Pulse delivered", Info),
        Cue::LeviathanRetreat => {
            Toast::new(UiIcon::Repel, "Creature retreating", "Repel observed", Good)
        }
        Cue::Message => Toast::new(
            UiIcon::Message,
            "Team message",
            "Open the log to read it",
            Info,
        ),
        Cue::Rejected => Toast::new(
            UiIcon::Message,
            "Message not delivered",
            "Try again later",
            Warn,
        ),
        Cue::Quarantine => Toast::new(
            UiIcon::Biofilter,
            "Scientist quarantined",
            "Held at the station",
            Warn,
        ),
        // The guide line reports a strike and its cost.
        Cue::Struck | Cue::Win | Cue::Loss => return None,
    })
}

/// Toasts waiting to be shown, pushed by any view.
#[derive(Resource, Default)]
pub struct ToastQueue {
    pending: Vec<Toast>,
    /// Clear what is on screen (a seek).
    clear: bool,
}

impl ToastQueue {
    pub fn push(&mut self, toast: Toast) {
        // The same toast twice in one frame is one toast.
        if !self.pending.contains(&toast) {
            self.pending.push(toast);
        }
    }

    /// Take down what is on screen (a seek); toasts pushed since stay.
    pub fn clear(&mut self) {
        self.clear = true;
    }
}

/// Where the lane sits: its top-left corner in logical pixels. A view's
/// layout sets it.
#[derive(Resource, Clone, Copy, PartialEq)]
pub struct ToastLane {
    pub left: f32,
    pub top: f32,
    pub width: f32,
    /// Cards on screen at once.
    pub max: usize,
    /// Seconds a card stays before it leaves.
    pub life: f32,
}

impl Default for ToastLane {
    fn default() -> Self {
        ToastLane {
            left: space::EDGE,
            top: 180.0,
            width: 300.0,
            max: MAX_TOASTS,
            life: motion::TOAST,
        }
    }
}

#[derive(Component)]
pub struct ToastLaneRoot;

#[derive(Component)]
pub struct ToastCard {
    pub age: f32,
    pub leaving: bool,
    /// The toast's title and line: a repeat of the same toast bumps this
    /// card's count instead of stacking a copy.
    pub key: (String, String),
    pub count: u32,
    /// The card's title text.
    pub title: Entity,
}

/// A toast card's title text.
#[derive(Component)]
pub struct ToastTitle;

/// "Reserve critical", then "Reserve critical ×2" on a repeat.
pub fn counted_title(title: &str, count: u32) -> String {
    if count > 1 {
        format!("{title} ×{count}")
    } else {
        title.to_string()
    }
}

/// Toasts on screen at once by default; older ones leave early.
pub const MAX_TOASTS: usize = 3;

/// Match the receipt to its own pair of public hold readings. The seat
/// may already have newer views by the time the sound reaches the HUD.
fn shipment(frames: &crate::seat::SeatFrames, tick: u64) -> Option<Toast> {
    let i = frames.0.binary_search_by_key(&tick, |f| f.tick).ok()?;
    let before = frames.0[i.checked_sub(1)?].depot.as_ref()?;
    let after = frames.0[i].depot.as_ref()?;
    let mut loaded = after.iter().filter_map(|(good, count, _)| {
        let (_, old, _) = before.iter().find(|(name, ..)| good == name)?;
        (count > old).then(|| (good, count - old))
    });
    let (good, added) = loaded.next()?;
    let body = if loaded.next().is_some() {
        "Several goods added to the hold".into()
    } else {
        let name = match good.as_str() {
            "heat_cell" => "heat".into(),
            "fuel_rod" => "fuel".into(),
            "filter_compound" => "filters".into(),
            item => crate::seat::state::resource_words(item),
        };
        format!("Added {added} {name} to the hold")
    };
    Some(Toast::new(
        UiIcon::Cargo,
        "Transport loaded",
        &body,
        Tone::Good,
    ))
}

/// Read the actual yield or deposit, even when a load spoiled or a teammate
/// changed a different reserve on the same tick. Older receipts without counts
/// use the ordinary cue. Never print arbitrary receipt text.
fn cargo_notice(frames: &crate::seat::SeatFrames, tick: u64, cue: Cue) -> Option<Toast> {
    let i = frames.0.binary_search_by_key(&tick, |f| f.tick).ok()?;
    let line = frames.0[i].cargo_receipt.as_deref()?;
    let (count, good) = match cue {
        Cue::Process => line.strip_prefix("produced ")?.split_once(" units of ")?,
        Cue::Deposit(_) => line.strip_prefix("deposited ")?.split_once(' ')?,
        _ => return None,
    };
    let count = count.parse::<u32>().ok()?;
    let unit = |one, many| if count == 1 { one } else { many };
    let name = match good {
        "HeatCell" => unit("heat cell", "heat cells"),
        "FuelRod" => unit("fuel rod", "fuel rods"),
        "FilterCompound" => unit("filter", "filters"),
        "BuildingMaterial" => unit("building material", "building materials"),
        "glass" => "glass",
        "ceramic" => "ceramic",
        "frostglass" => "frostglass",
        _ => return None,
    };
    let (title, icon, tone) = match cue {
        Cue::Process => ("Cargo processed", UiIcon::Process, Tone::Info),
        _ => ("Supplies delivered", UiIcon::Deposit, Tone::Good),
    };
    Some(Toast::new(icon, title, &format!("{count} {name}"), tone))
}

/// A fresh result on the selected scientist's own view. The executed
/// target can differ from the order currently waiting in the queue.
pub(crate) fn field_receipt(
    before: &crate::replay::Frame,
    after: &crate::replay::Frame,
    own: usize,
) -> Option<Toast> {
    let was = before.agents.get(own)?;
    let me = after.agents.get(own)?;
    let tick = me.last_tick?;
    if !was.own_action_observed
        || !me.own_action_observed
        || me.last_result.as_deref() != Some("success")
        || tick <= before.tick
        || tick > after.tick
    {
        return None;
    }
    let target = me.target.as_deref()?;
    match me.last.as_deref()? {
        "give_raw" => {
            let id = target.strip_prefix("scientist ")?.parse::<usize>().ok()?;
            if own == id {
                return None;
            }
            let recipient = super::words::scientist_name(id);
            let mut body = "Raw cargo".to_string();
            if was.own_inventory_complete
                && me.own_inventory_complete
                && let Some(slot) = crate::fx::beats::removed_stack(&was.carrying, &me.carrying)
                && let Some((kind, count)) = was.carrying[slot].split_once(" x")
                && let Ok(n) = count.parse::<u32>()
                && n > 0
            {
                body = format!("{n} {}", super::words::resource(kind));
            }
            Some(Toast::new(
                UiIcon::Give,
                &format!("Passed to {recipient}"),
                &body,
                Tone::Good,
            ))
        }
        "repair" => {
            let id = target.strip_prefix("structure ")?.parse::<u32>().ok()?;
            let site = after.structures.iter().find(|s| s.id == id)?;
            let title = match site.kind.as_str() {
                "comm_relay" => "Relay repaired",
                "field_station" => "Field station repaired",
                _ => "Structure repaired",
            };
            let state = if site.op { "online" } else { "still offline" };
            let body = format!("{:.0}% integrity, {state}", site.hp * 100.);
            Some(Toast::new(
                UiIcon::Integrity,
                title,
                &body,
                if site.op { Tone::Good } else { Tone::Warn },
            ))
        }
        _ => None,
    }
}

/// Queue a toast for every cue the audio heard this frame. `audio`
/// emits `Heard` only as playback passes a cue at an ordinary speed (none
/// on a seek) and, in seat mode, only for what the seat's own views show.
pub fn feed_from_heard(
    mut heard: MessageReader<Heard>,
    mut queue: ResMut<ToastQueue>,
    seat: Option<Res<crate::seat::SeatRes>>,
    frames: Option<Res<crate::seat::SeatFrames>>,
) {
    let treats = seat.is_some_and(|s| {
        s.latest
            .as_ref()
            .is_some_and(|v| crate::seat::treatment::treats(&v.obs))
    });
    for h in heard.read() {
        let toast = match h.cue {
            Cue::Deposit(_) | Cue::Process => frames
                .as_ref()
                .and_then(|f| match h.cue {
                    Cue::Deposit(_) => {
                        shipment(f, h.tick).or_else(|| cargo_notice(f, h.tick, h.cue))
                    }
                    _ => cargo_notice(f, h.tick, h.cue),
                })
                .or_else(|| cue_toast(h.cue)),
            Cue::Quarantine if treats => Some(Toast::new(
                UiIcon::Biofilter,
                "Treatment started",
                "No deliveries or radio until it ends",
                Tone::Info,
            )),
            cue => cue_toast(cue),
        };
        if let Some(toast) = toast {
            queue.push(toast);
        }
    }
}

/// Take the lane down when the playhead moves back (a seek).
pub fn clear_on_seek(
    playback: Res<Playback>,
    replay: Res<ReplayRes>,
    mut last: Local<Option<(u64, f32)>>,
    mut queue: ResMut<ToastQueue>,
) {
    let now = (replay.generation, playback.tick);
    if let Some((generation, tick)) = *last
        && generation == now.0
        && playback.tick < tick
    {
        queue.clear();
    }
    *last = Some(now);
}

pub fn spawn_lane(mut commands: Commands, lane: Res<ToastLane>) {
    commands.spawn((
        ToastLaneRoot,
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(lane.left),
            top: Val::Px(lane.top),
            width: Val::Px(lane.width),
            flex_direction: FlexDirection::Column,
            row_gap: Val::Px(space::SM),
            ..default()
        },
        GlobalZIndex(40),
    ));
}

/// Show queued toasts, age them, and send the old ones out.
#[allow(clippy::too_many_arguments)]
pub fn run_lane(
    mut commands: Commands,
    time: Res<Time>,
    motion: Res<super::clock::Motion>,
    kit: UiKit,
    lane: Res<ToastLane>,
    mut queue: ResMut<ToastQueue>,
    mut roots: Query<(Entity, &mut Node, Option<&Children>), With<ToastLaneRoot>>,
    mut cards: Query<(Entity, &mut ToastCard, &mut Tweens)>,
    mut titles: Query<&mut Text, With<ToastTitle>>,
    mut sound: MessageWriter<crate::audio::UiSound>,
) {
    let Ok((root, mut node, children)) = roots.single_mut() else {
        return;
    };
    if lane.is_changed() {
        node.left = Val::Px(lane.left);
        node.top = Val::Px(lane.top);
        node.width = Val::Px(lane.width);
    }
    let cleared = queue.clear;
    if queue.clear {
        queue.clear = false;
        if let Some(children) = children {
            for child in children.iter() {
                commands.entity(child).despawn();
            }
        }
    }
    // A still capture keeps its cards: they neither age nor leave.
    let dt = if *motion == super::clock::Motion::Still {
        0.0
    } else {
        time.delta_secs()
    };
    // Every card on screen, oldest first, and which of them are leaving.
    let mut shown: Vec<(Entity, bool)> = Vec::new();
    if let Some(children) = children.filter(|_| !cleared) {
        for child in children.iter() {
            if let Ok((e, mut card, mut tweens)) = cards.get_mut(child) {
                card.age += dt;
                if !card.leaving && card.age >= lane.life {
                    leave(&mut card, &mut tweens);
                }
                shown.push((e, card.leaving));
            }
        }
    }
    let incoming: Vec<Toast> = std::mem::take(&mut queue.pending);
    // A toast already showing counts up on its card (and stays longer)
    // rather than stacking a copy.
    let incoming: Vec<Toast> = incoming
        .into_iter()
        .filter(|toast| {
            let key = (toast.title.clone(), toast.body.clone());
            let Some(&(e, _)) = shown.iter().find(|(e, leaving)| {
                !*leaving && cards.get(*e).is_ok_and(|(_, c, _)| c.key == key)
            }) else {
                return true;
            };
            if let Ok((_, mut card, _)) = cards.get_mut(e) {
                card.count += 1;
                card.age = 0.0;
                if let Ok(mut t) = titles.get_mut(card.title) {
                    t.0 = counted_title(&toast.title, card.count);
                }
            }
            false
        })
        .collect();
    let incoming: Vec<Toast> = incoming.into_iter().rev().take(lane.max).rev().collect();
    // Never more than the lane's cap at once: cards already leaving go
    // first, then the oldest.
    let mut excess = (shown.len() + incoming.len()).saturating_sub(lane.max);
    for leaving_first in [true, false] {
        for (e, leaving) in &shown {
            if excess > 0 && *leaving == leaving_first {
                commands.entity(*e).despawn();
                excess -= 1;
            }
        }
    }
    if !incoming.is_empty() {
        sound.write(crate::audio::UiSound::Toast);
    }
    for toast in incoming {
        let card = spawn_toast(&mut commands, &kit, &toast);
        commands.entity(root).add_child(card);
    }
}

fn leave(card: &mut ToastCard, tweens: &mut Tweens) {
    card.leaving = true;
    tweens.list.push(Tween::fade_out(motion::PANEL));
    tweens
        .list
        .push(Tween::new(Prop::X, 0.0, -40.0, motion::PANEL));
    *tweens = std::mem::take(tweens).then_despawn();
}

/// One toast card: a tone stripe, an icon, a title and a line.
pub fn spawn_toast(commands: &mut Commands, kit: &UiKit, toast: &Toast) -> Entity {
    let tint = toast.tone.color();
    let mut title = Entity::PLACEHOLDER;
    let card = commands
        .spawn((
            Tweens::new([
                Tween::slide_x(-48.0, motion::PANEL),
                Tween::fade_in(motion::PANEL),
                Tween::new(Prop::Scale, 0.92, 1.0, motion::PANEL).ease(Ease::OutBack),
            ]),
            kit.card(Node {
                flex_direction: FlexDirection::Row,
                align_items: AlignItems::Center,
                column_gap: Val::Px(space::MD),
                padding: UiRect::new(
                    Val::Px(space::SM),
                    Val::Px(space::MD),
                    Val::Px(space::SM),
                    Val::Px(space::SM),
                ),
                ..default()
            }),
        ))
        .with_children(|c| {
            c.spawn((
                Node {
                    width: Val::Px(3.0),
                    align_self: AlignSelf::Stretch,
                    border_radius: BorderRadius::all(Val::Px(2.0)),
                    ..default()
                },
                BackgroundColor(tint),
            ));
            c.spawn(kit.icon(toast.icon, 26.0, tint));
            c.spawn(Node {
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(1.0),
                flex_shrink: 1.0,
                ..default()
            })
            .with_children(|t| {
                title = t
                    .spawn((
                        kit.text(toast.title.clone(), Face::Strong, size::BODY, color::INK),
                        ToastTitle,
                    ))
                    .id();
                if !toast.body.is_empty() {
                    t.spawn(kit.text(
                        toast.body.clone(),
                        Face::Body,
                        size::LABEL,
                        color::INK_MUTED,
                    ));
                }
            });
        })
        .id();
    commands.entity(card).insert(ToastCard {
        age: 0.0,
        leaving: false,
        key: (toast.title.clone(), toast.body.clone()),
        count: 1,
        title,
    });
    card
}

pub struct ToastPlugin;

impl Plugin for ToastPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<ToastQueue>()
            .init_resource::<ToastLane>()
            .add_systems(Startup, spawn_lane)
            .add_systems(
                Update,
                (
                    (
                        feed_from_heard,
                        clear_on_seek.run_if(in_state(ViewState::Ready)),
                    ),
                    run_lane,
                )
                    .chain(),
            );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_handoff_names_only_the_observed_recipient_and_a_single_missing_stack() {
        use crate::replay::{AgentFrame, Frame};
        let mut before = Frame {
            tick: 8,
            agents: vec![AgentFrame {
                own_action_observed: true,
                own_inventory_complete: true,
                carrying: vec!["cryo_crystal x2".into(), "geothermal_ore x3".into()],
                ..default()
            }],
            ..default()
        };
        let mut after = before.clone();
        after.tick = 9;
        let me = &mut after.agents[0];
        me.last = Some("give_raw".into());
        me.last_result = Some("success".into());
        me.last_tick = Some(9);
        me.target = Some("scientist 1".into());
        me.carrying.pop();
        let notice = field_receipt(&before, &after, 0).unwrap();
        assert_eq!(notice.title, "Passed to Kepler");
        assert_eq!(notice.body, "3 geothermal ore");
        after.agents[0].carrying.clear();
        assert_eq!(field_receipt(&before, &after, 0).unwrap().body, "Raw cargo");
        assert!(field_receipt(&after, &after, 0).is_none());
        before.agents[0].own_action_observed = false;
        assert!(field_receipt(&before, &after, 0).is_none());
        before.agents[0].own_action_observed = true;
        after.agents[0].last_result = Some("failed".into());
        assert!(field_receipt(&before, &after, 0).is_none());
    }

    #[test]
    fn a_partial_repair_does_not_promise_a_working_relay() {
        use crate::replay::{AgentFrame, Frame, StructureFrame};
        let before = Frame {
            tick: 11,
            agents: vec![AgentFrame {
                own_action_observed: true,
                ..default()
            }],
            ..default()
        };
        let mut after = before.clone();
        after.tick = 12;
        let me = &mut after.agents[0];
        me.last = Some("repair".into());
        me.last_result = Some("success".into());
        me.last_tick = Some(12);
        me.target = Some("structure 7".into());
        after.structures.push(StructureFrame {
            id: 5,
            kind: "comm_relay".into(),
            x: 0.,
            y: 0.,
            hp: 0.25,
            op: false,
        });
        assert!(field_receipt(&before, &after, 0).is_none());
        after.structures[0].id = 7;
        let notice = field_receipt(&before, &after, 0).unwrap();
        assert_eq!(notice.body, "25% integrity, still offline");
        assert_eq!(notice.tone, Tone::Warn);
    }

    #[test]
    fn a_repeated_toast_counts_on_its_title() {
        assert_eq!(counted_title("Reserve critical", 1), "Reserve critical");
        assert_eq!(counted_title("Reserve critical", 3), "Reserve critical ×3");
    }

    #[test]
    fn every_world_cue_has_words_and_the_ending_has_none() {
        for cue in [
            Cue::Deposit(Some(2)),
            Cue::Process,
            Cue::Gather,
            Cue::Critical(0),
            Cue::Failed(0),
            Cue::PowerDown,
            Cue::Ice,
            Cue::Front,
            Cue::Flood,
            Cue::Plague,
            Cue::Grazer,
            Cue::OreMite,
            Cue::Stalker,
            Cue::Leviathan,
            Cue::Repel,
            Cue::Message,
            Cue::Rejected,
            Cue::Quarantine,
        ] {
            let t = cue_toast(cue).unwrap();
            assert!(!t.title.is_empty());
            assert!(!t.title.contains("tick"), "{t:?}");
        }
        assert_eq!(cue_toast(Cue::Win), None);
        assert_eq!(
            cue_toast(Cue::Deposit(Some(2))).unwrap().body,
            "Filter reserve rose"
        );
    }

    #[test]
    fn only_the_matching_receipt_names_the_goods_and_quantity() {
        use crate::seat::model::{SeatFrame, SeatFrames};
        let view = |tick, detail: &str| SeatFrame {
            tick,
            cargo_receipt: Some(detail.into()),
            ..default()
        };
        let frames = SeatFrames(vec![
            view(9, "produced 5 units of BuildingMaterial"),
            view(12, "produced 1 units of FilterCompound"),
            view(13, "deposited 3 HeatCell"),
            view(17, "deposited 3 unknown"),
        ]);
        let notice = |tick, cue| cargo_notice(&frames, tick, cue).map(|t| t.body);
        assert_eq!(
            notice(9, Cue::Process).as_deref(),
            Some("5 building materials")
        );
        assert_eq!(notice(12, Cue::Process).as_deref(), Some("1 filter"));
        assert_eq!(
            notice(13, Cue::Deposit(Some(2))).as_deref(),
            Some("3 heat cells")
        );
        assert_eq!(notice(12, Cue::Deposit(None)), None);
        assert_eq!(notice(17, Cue::Deposit(None)), None);
        assert_eq!(notice(11, Cue::Process), None);
    }

    #[test]
    fn a_shipment_uses_the_hold_at_the_receipt_tick_even_if_a_reserve_also_rose() {
        use crate::seat::model::{SeatFrame, SeatFrames};
        let view = |tick, loaded| SeatFrame {
            tick,
            depot: Some(vec![("frostglass".into(), loaded, 24)]),
            ..default()
        };
        let mut app = App::new();
        app.add_message::<Heard>()
            .init_resource::<ToastQueue>()
            .insert_resource(SeatFrames(vec![
                view(9, 8),
                view(12, 12),
                view(13, 24),
                view(14, 24),
            ]))
            .add_systems(Update, feed_from_heard);
        for (tick, lane) in [(12, None), (13, Some(0)), (14, None)] {
            app.world_mut().write_message(Heard {
                tick,
                cue: Cue::Deposit(lane),
                at: None,
            });
        }
        app.update();
        let notices = &app.world().resource::<ToastQueue>().pending;
        assert_eq!(notices.len(), 3);
        assert_eq!(notices[0].title, "Transport loaded");
        assert_eq!(notices[0].body, "Added 4 frostglass to the hold");
        assert_eq!(notices[1].body, "Added 12 frostglass to the hold");
        assert_eq!(notices[2].title, "Delivery recorded");
        assert_eq!(notices[2].tone, Tone::Info);
    }

    #[test]
    fn the_queue_merges_duplicates_in_a_frame() {
        let mut q = ToastQueue::default();
        q.push(cue_toast(Cue::Gather).unwrap());
        q.push(cue_toast(Cue::Gather).unwrap());
        assert_eq!(q.pending.len(), 1);
        q.clear();
        assert!(q.clear && q.pending.len() == 1);
    }
}
