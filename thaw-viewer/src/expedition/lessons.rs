//! Lessons taught on screen, one new thing at a time, by the crew on the radio.
//!
//! Each lesson is one thing to do: a short radio line, one key, and one
//! highlighted target (a place on the map or a chip on the action bar). The
//! first one asks for an action within seconds of the shift starting, and
//! the goal is said after the first delivery, once it means something.
//! Lessons about the view wait until the scientist is gathering or
//! processing, when nothing else needs the player. A target the player has not acted on for a while gets a pulsing
//! pointer; the game never acts for them.
//!
//! Every lesson is a pure check over what the player's seat can see. A lesson
//! clears on its real effect (ore in the pack, the camera moved, the heat
//! reserve rose), never on the key press alone, and a player who does a step
//! before it is taught simply passes it. Nothing here blocks the game. The
//! radio lines live in `lessons.json`; `docs/play/tutorial.md` gives the
//! patterns and how to add a lesson.
use super::{
    Expedition,
    campaign::{Landing, WARNING},
    guide::{begun, cargo, hearing, leviathan, missing, rally},
};
use crate::seat::treatment;
use crate::{
    camera::CameraRig,
    seat::{
        SeatRes,
        controls::{Chip, SeatDesk},
        input::{self, ActionKind},
    },
    ui::{
        Face, UiKit,
        screens::Screen,
        tokens::{color, space},
    },
};
use bevy::{input::mouse::MouseWheel, prelude::*, ui::UiGlobalTransform, window::PrimaryWindow};
use serde::{Deserialize, Serialize};
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::LazyLock,
};
use thaw_protocol::{SeatEpisode, SeatObservation};

/// A lesson's durable name. Saved in the player's profile, so a variant is
/// never renamed once shipped.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum LessonId {
    /// Retired: the goal is now part of `Delivered`.
    Goal,
    Look,
    Helmet,
    /// Retired: the shift no longer waits for a Start key.
    Start,
    Go,
    Gather,
    Return,
    Process,
    Deliver,
    Delivered,
    Crew,
    Time,
    Save,
    Commander,
    Reserves,
    Weather,
    Colony,
    Leviathan,
    Landing,
    Count,
    Missed,
    Funding,
    // Profiles from 0.1 may list the repair lesson, which taught the same relay.
    #[serde(alias = "repair")]
    Relay,
    Evidence,
    Linger,
    Treat,
    Loads,
    LastTrail,
    Next,
}

/// What the player's seat shows this frame, plus the few local facts a
/// lesson can check: the camera, the open panels and the time controls.
pub(super) struct Ctx<'a> {
    pub kind: &'a str,
    pub crew: bool,
    pub obs: Option<&'a SeatObservation>,
    pub ep: Option<&'a SeatEpisode>,
    pub started: bool,
    /// The player has taken the camera (a drag pans into the free camera),
    /// and the follow zoom (the wheel changes it).
    pub view: (bool, f32),
    pub ego: bool,
    pub orders_open: bool,
    pub evidence_open: bool,
    pub fast: bool,
    pub paused: bool,
    pub repelled: bool,
    pub south_open: bool,
    /// The leviathan the briefing gave a time for.
    pub landing: Option<Landing>,
    pub called: usize,
    pub gathered: usize,
    /// Signals have come too far apart to move it.
    pub missed: bool,
    /// Ticks the selected scientist has stood in one place.
    pub still: u64,
}

impl Ctx<'_> {
    /// The landing is close, and there is still time to walk home for it.
    fn landing_soon(&self) -> bool {
        self.landing.zip(self.obs).is_some_and(|(l, o)| {
            self.called + 1 < l.signals as usize
                && (l.tick.saturating_sub(WARNING)..l.tick).contains(&o.tick)
        })
    }
    /// Enough scientists are under the animal to signal, including
    /// Fourier only if home. The count itself goes out over the radio.
    fn enough(&self) -> bool {
        self.landing.zip(self.obs).is_some_and(|(l, o)| {
            (l.tick..=l.by).contains(&o.tick)
                && self.gathered >= l.signals as usize
                && !super::guide::signaling(o)
                && o.visible_fauna.iter().any(|f| {
                    f.zone_id == Some(l.zone) && f.fauna_type.as_deref() == Some("leviathan")
                })
        })
    }
    fn has(&self, item: &str) -> bool {
        self.obs.is_some_and(|o| cargo(o, item))
    }
    /// Someone at the station carries half the exposure it takes to turn them.
    fn worn_at_home(&self) -> bool {
        let onset = self.ep.and_then(|e| e.exposure.as_ref()).map(|e| e.onset);
        let (Some(o), Some(onset)) = (self.obs, onset) else {
            return false;
        };
        o.controlled_scientists
            .iter()
            .any(|s| s.zone == self.home() && s.exposure.is_some_and(|level| level >= 0.5 * onset))
    }
    fn treating(&self) -> bool {
        self.obs.is_some_and(|o| {
            (o.quarantined_until.iter().flatten())
                .any(|q| q.until_tick.is_some_and(|until| until > o.tick))
        })
    }
    /// The filters are on their way, or already home.
    fn filters_sent(&self) -> bool {
        self.has("XenofloraSample")
            || self.has("FilterCompound")
            || self.obs.is_some_and(|o| {
                begun(o, "FilterCompound")
                    || o.orders
                        .iter()
                        .any(|o| o.description.starts_with("Supply filtration"))
            })
    }
    /// The first heat cell has reached the station.
    fn heat_in(&self) -> bool {
        self.obs
            .is_some_and(|o| begun(o, "HeatCell") || !missing(o, "HeatCell"))
    }
    fn delivery_line(&self) -> String {
        let mut line = text(LessonId::Delivered).line.clone();
        let Some(obs) = self.obs else { return line };
        let mut due = Vec::new();
        for goal in obs.scenario_item_progress.iter().flatten() {
            let left = goal.required.saturating_sub(goal.delivered);
            if left == 0 {
                continue;
            }
            match goal.item.observation_id().as_str() {
                "HeatCell" => due.push(format!("{left} heat cells")),
                "FilterCompound" => due.push(format!("{left} filters")),
                _ => {}
            }
        }
        if !due.is_empty() {
            line.push_str(&format!(" We still need {}.", due.join(" and ")));
        }
        line
    }
    fn needs_relay(&self) -> bool {
        let Some((o, ep)) = self.obs.zip(self.ep) else {
            return false;
        };
        let crew = ep.agent_count.saturating_sub(1) as usize;
        hearing(o) < crew
            && !super::guide::can_raise(o)
            && leviathan(o).is_some_and(|zone| rally(o, zone).answered < crew)
    }
    fn can_signal(&self) -> bool {
        let Some(o) = self.obs.filter(|o| o.agent.energy > 0.) else {
            return false;
        };
        let Some(zone) = input::repel_zone(&o.available_actions) else {
            return false;
        };
        if !matches!(self.kind, "field_emergency" | "reconnect_expedition") {
            return true;
        }
        o.available_actions
            .can_repel
            .as_ref()
            .and_then(|r| r["repel_threshold"].as_u64())
            .is_some_and(|n| rally(o, zone).ready + 1 >= n as usize)
    }
    fn home(&self) -> Option<u32> {
        self.ep.map(|e| e.outpost.zone_id)
    }
    fn zone(&self) -> Option<u32> {
        self.obs.and_then(|o| o.agent.zone)
    }
    /// Where the scientist is walking to, as the sim reports it or as
    /// commanded.
    fn heading(&self) -> Option<u32> {
        self.obs
            .and_then(|o| o.agent.location.as_ref())
            .and_then(|l| l.heading_to_zone.or(l.commanded_target_zone))
    }
    fn busy(&self) -> bool {
        input::in_flight(self.obs)
    }
    /// Gathering or processing: long enough to learn something else.
    fn working(&self) -> bool {
        self.busy()
            && !self
                .obs
                .and_then(|o| o.agent.location.as_ref())
                .is_some_and(|l| l.kind == "on_route")
    }
    fn heat_lesson(&self) -> bool {
        self.kind == "first_supply" && self.crew && self.started
    }
    fn ore_here(&self) -> bool {
        self.obs.is_some_and(|o| {
            o.available_actions
                .can_gather
                .iter()
                .any(|g| g.resource_type.as_deref() == Some("GeothermalOre"))
        })
    }
}

/// The lesson on screen and what has happened since it appeared.
#[derive(Clone, Debug, PartialEq)]
pub(super) struct Active {
    pub id: LessonId,
    /// Seconds since this lesson became the current one.
    pub age: f32,
    view: (bool, f32),
    helmet_on: bool,
}

/// Where the prompt sits: beside the thing it acts on.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) enum Anchor {
    /// Above a chip on the action bar.
    Chip(Chip),
    /// Beside the mission progress card.
    Progress,
    /// Top center, under the clock, for lessons about the map or the view.
    Top,
}

/// What the pointer marks.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) enum Target {
    /// A zone on the map, from the moment the lesson shows.
    Zone(u32),
    /// The lesson's chip, once the player has left it alone for `IDLE`.
    Chip(Chip),
}

struct Lesson {
    id: LessonId,
    /// The story mission that teaches it. Completing that mission in an
    /// older build counts as having learned it.
    chapter: Option<&'static str>,
    /// The key shown in the prompt.
    key: Option<&'static str>,
    anchor: Anchor,
    /// The place on the map the lesson sends the player to.
    zone: fn(&Ctx) -> Option<u32>,
    /// The lesson applies now.
    when: fn(&Ctx) -> bool,
    /// The player has done what it teaches, while it was on screen.
    done: fn(&Ctx, &Active) -> bool,
    /// The player is already past it, whether or not it was shown.
    past: fn(&Ctx) -> bool,
    /// Stays on screen while work is in flight; a lesson that asks for an
    /// action hides then, since the action cannot be taken.
    while_busy: bool,
}

fn never(_: &Ctx) -> bool {
    false
}
fn nowhere(_: &Ctx) -> Option<u32> {
    None
}

/// Rime Shelf, where First supply's geothermal ore is.
const RIME: u32 = 107;
const GLASS: u32 = 121;

/// Long enough to read the line at a relaxed pace.
pub(super) fn reading_secs(line: &str) -> f32 {
    (line.split_whitespace().count() as f32 * 0.32 + 2.0).max(4.0)
}

fn read(c: &Ctx, a: &Active) -> bool {
    if a.id == LessonId::Delivered {
        return a.age >= reading_secs(&c.delivery_line());
    }
    a.age >= reading_secs(&text(a.id).line)
}

fn any_low(obs: &SeatObservation) -> bool {
    let tanks = &obs.base.subsystems;
    [&tanks.thermal, &tanks.power, &tanks.biofilter]
        .into_iter()
        .any(|t| t.buffer <= t.buffer_max * f64::from(crate::ui::tokens::LOW_FRACTION))
}

const FIRST: Option<&str> = Some("first_supply");

static LESSONS: &[Lesson] = &[
    Lesson {
        id: LessonId::Go,
        chapter: FIRST,
        key: Some("M"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Move)),
        zone: |_| Some(RIME),
        when: |c| c.heat_lesson() && !c.heat_in() && !c.ore_here(),
        done: |c, _| go_past(c),
        past: go_past,
        while_busy: false,
    },
    Lesson {
        id: LessonId::Look,
        chapter: FIRST,
        key: None,
        anchor: Anchor::Top,
        zone: nowhere,
        when: |c| c.heat_lesson() && c.working(),
        done: |c, a| (c.view.0 && !a.view.0) || (c.view.1 / a.view.1.max(1e-6) - 1.).abs() > 0.1,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Helmet,
        chapter: FIRST,
        key: Some("V"),
        anchor: Anchor::Top,
        zone: nowhere,
        when: |c| c.heat_lesson() && (c.working() || c.ego),
        // Arriving at the ore ends it too, so the gather prompt can show.
        done: |c, a| a.helmet_on && (!c.ego || (c.ore_here() && !c.working())),
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Gather,
        chapter: FIRST,
        key: Some("G"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Gather)),
        zone: nowhere,
        when: |c| c.heat_lesson() && c.ore_here() && !c.has("GeothermalOre"),
        done: |c, _| gather_past(c),
        past: gather_past,
        while_busy: false,
    },
    Lesson {
        id: LessonId::Return,
        chapter: FIRST,
        key: Some("M"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Move)),
        zone: |c| c.home(),
        when: |c| c.heat_lesson() && c.has("GeothermalOre") && c.zone() != c.home(),
        done: |c, _| return_past(c),
        past: return_past,
        while_busy: false,
    },
    Lesson {
        id: LessonId::Process,
        chapter: FIRST,
        key: Some("P"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Process)),
        zone: nowhere,
        when: |c| c.heat_lesson() && c.has("GeothermalOre") && c.zone() == c.home(),
        done: |c, _| process_past(c),
        past: process_past,
        while_busy: false,
    },
    Lesson {
        id: LessonId::Deliver,
        chapter: FIRST,
        key: Some("D"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Deposit)),
        zone: nowhere,
        when: |c| c.heat_lesson() && c.has("HeatCell") && !c.heat_in(),
        done: |c, _| c.heat_in(),
        past: |c| c.heat_in(),
        while_busy: false,
    },
    Lesson {
        id: LessonId::Delivered,
        chapter: FIRST,
        key: None,
        anchor: Anchor::Progress,
        zone: nowhere,
        when: |c| c.heat_lesson() && c.heat_in(),
        done: read,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Crew,
        chapter: FIRST,
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        // The open list says what each order does. Don't cover it.
        when: |c| c.heat_lesson() && c.heat_in() && !c.orders_open,
        done: |c, _| c.filters_sent(),
        past: |c| c.heat_in() && c.filters_sent(),
        while_busy: true,
    },
    Lesson {
        id: LessonId::Time,
        chapter: FIRST,
        key: Some("F"),
        anchor: Anchor::Top,
        zone: nowhere,
        when: |c| c.heat_lesson() && c.heat_in() && c.obs.is_some_and(|o| !o.orders.is_empty()),
        done: |c, _| c.fast,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Save,
        chapter: FIRST,
        key: Some("Esc"),
        anchor: Anchor::Top,
        zone: nowhere,
        when: |c| c.heat_lesson() && c.heat_in() && !c.fast,
        done: |c, a| c.paused || read(c, a),
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Commander,
        chapter: None,
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        when: |c| {
            c.started
                && c.obs.is_some_and(super::can_switch_scientists)
                && !matches!(c.kind, "field_emergency" | "reconnect_expedition")
        },
        done: |c, _| c.orders_open,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Next,
        chapter: Some("night_shift"),
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        // The first trip is out, so there is time to plan the one after it.
        when: |c| {
            c.kind == "night_shift"
                && !c.orders_open
                && c.obs.is_some_and(|o| {
                    let mut orders = o.orders.iter();
                    c.zone() != c.home()
                        && orders.any(|w| {
                            w.scientist == o.agent.id && w.description.starts_with("Supply ")
                        })
                })
        },
        done: |c, _| c.orders_open,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Reserves,
        chapter: Some("night_shift"),
        key: None,
        anchor: Anchor::Progress,
        zone: nowhere,
        // Once a tank is low and help is on the way. At the start it would
        // cover the line that explains the order keys.
        when: |c| {
            c.kind == "night_shift"
                && c.zone() != c.home()
                && c.obs.is_some_and(|o| !o.orders.is_empty() && any_low(o))
        },
        done: read,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Weather,
        chapter: Some("changing_habitat"),
        key: None,
        anchor: Anchor::Progress,
        zone: |_| Some(GLASS),
        when: |c| c.started && c.kind == "changing_habitat",
        done: read,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Colony,
        chapter: Some("living_colony"),
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        when: |c| c.started && c.kind == "living_colony" && !c.orders_open,
        done: |c, _| c.orders_open,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Leviathan,
        chapter: Some("field_emergency"),
        key: Some("R"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Repel)),
        zone: nowhere,
        when: |c| !c.repelled && c.landing.is_none() && c.can_signal(),
        done: |c, _| {
            c.repelled
                || c.obs
                    .is_none_or(|o| input::repel_zone(&o.available_actions).is_none())
        },
        past: |c| c.repelled,
        while_busy: false,
    },
    Lesson {
        id: LessonId::Landing,
        chapter: Some("three_signals"),
        key: Some("C"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Message)),
        zone: nowhere,
        when: |c| c.landing_soon(),
        done: |c, _| !c.landing_soon(),
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Count,
        chapter: Some("three_signals"),
        key: Some("C"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Message)),
        zone: nowhere,
        when: |c| !c.repelled && c.enough(),
        done: |c, _| c.repelled,
        past: |c| c.repelled,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Missed,
        chapter: Some("three_signals"),
        key: None,
        anchor: Anchor::Top,
        zone: nowhere,
        when: |c| c.landing.is_some() && c.missed && !c.repelled,
        done: read,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Funding,
        chapter: Some("research_fieldwork"),
        key: Some("L"),
        anchor: Anchor::Progress,
        zone: nowhere,
        when: |c| {
            c.started
                && c.kind == "research_fieldwork"
                && c.obs.is_some_and(|o| o.research_chosen.is_empty())
        },
        done: |c, _| c.obs.is_some_and(|o| !o.research_chosen.is_empty()),
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Relay,
        chapter: Some("reconnect_expedition"),
        key: Some("C"),
        anchor: Anchor::Chip(Chip::Kind(ActionKind::Message)),
        zone: nowhere,
        // A leviathan has come and a call from here would miss someone.
        when: |c| c.kind == "reconnect_expedition" && c.needs_relay(),
        done: |c, _| !c.needs_relay(),
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::LastTrail,
        chapter: Some("far_shore"),
        key: None,
        anchor: Anchor::Top,
        zone: nowhere,
        when: |c| c.kind == "far_shore" && c.south_open && !c.repelled,
        done: read,
        past: |c| c.repelled,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Evidence,
        chapter: Some("conflicting_reports"),
        key: Some("J"),
        anchor: Anchor::Top,
        zone: nowhere,
        // A crew that listens also reports animals. Those reports only go stale.
        when: |c| {
            matches!(c.kind, "conflicting_reports" | "station_receipts")
                && c.obs.is_some_and(|o| super::guide::warning(o).is_some())
        },
        done: |c, _| c.evidence_open,
        past: never,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Linger,
        chapter: Some("one_more_reading"),
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        when: |c| {
            // The first load is packed, and a strike is still some way off.
            c.kind == "one_more_reading"
                && c.still >= 45
                && c.obs.is_some_and(super::guide::stalked)
        },
        done: |c, _| c.orders_open,
        past: counted,
        while_busy: true,
    },
    Lesson {
        id: LessonId::Treat,
        chapter: Some("basin_breathes"),
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        when: |c| c.kind == "basin_breathes" && c.worn_at_home(),
        done: |c, _| c.treating(),
        past: |c| c.treating(),
        while_busy: true,
    },
    Lesson {
        id: LessonId::Loads,
        chapter: Some("basin_breathes"),
        key: Some("O"),
        anchor: Anchor::Chip(Chip::Orders),
        zone: nowhere,
        // Someone who stayed too long is resting. The next trip is still to plan.
        when: |c| {
            c.kind == "basin_breathes"
                && c.obs.is_some_and(|o| {
                    let mut crew = o.controlled_scientists.iter().map(|s| s.scientist);
                    crew.any(|k| treatment::away(o, k) && treatment::turned(o, k))
                })
        },
        done: |c, _| c.orders_open,
        past: counted,
        while_busy: true,
    },
];

/// A load count is already in the order.
fn counted(c: &Ctx) -> bool {
    c.obs.is_some_and(|o| {
        let me = o.agent.id;
        o.orders
            .iter()
            .any(|order| order.scientist == me && order.description.contains("a trip"))
    })
}

fn go_past(c: &Ctx) -> bool {
    c.heat_in()
        || c.has("GeothermalOre")
        || c.has("HeatCell")
        || c.ore_here()
        || (c.heading() == Some(RIME) && c.kind == "first_supply")
}
fn gather_past(c: &Ctx) -> bool {
    c.heat_in() || c.has("GeothermalOre") || c.has("HeatCell")
}
fn return_past(c: &Ctx) -> bool {
    c.heat_in()
        || c.has("HeatCell")
        || (c.has("GeothermalOre")
            && (c.zone() == c.home() || c.heading().is_some_and(|h| Some(h) == c.home())))
}
fn process_past(c: &Ctx) -> bool {
    c.heat_in() || c.has("HeatCell")
}

fn lesson(id: LessonId) -> &'static Lesson {
    LESSONS
        .iter()
        .find(|l| l.id == id)
        .expect("every lesson has a row")
}

/// The words for a lesson, kept apart from its rules.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Words {
    pub speaker: String,
    pub line: String,
    pub in_helmet: Option<String>,
    #[serde(default)]
    pub prompt: Option<String>,
    /// Said instead of the key prompt when the player last used the mouse.
    #[serde(default)]
    pub mouse: Option<String>,
    /// Said when the desk refuses a command during the lesson.
    #[serde(default)]
    pub fix: Option<String>,
}

pub(super) fn text(id: LessonId) -> &'static Words {
    static WORDS: LazyLock<BTreeMap<LessonId, Words>> = LazyLock::new(|| {
        serde_json::from_str(include_str!("lessons.json")).expect("Invalid lesson lines")
    });
    &WORDS[&id]
}

/// Lessons the player has learned. `None` is a profile from before lessons
/// existed: its completed missions count as learned (see `Campaign::load`).
pub(super) fn learned_from(completed: &[String]) -> BTreeSet<LessonId> {
    LESSONS
        .iter()
        .filter(|l| {
            l.chapter
                .is_some_and(|ch| completed.iter().any(|c| c == ch))
        })
        .map(|l| l.id)
        .collect()
}

/// The teaching state for one shift.
#[derive(Resource, Default, Debug)]
pub(crate) struct Tutor {
    pub(super) active: Option<Active>,
    /// A corrective line and how long it has shown.
    fix: Option<(&'static str, f32)>,
    /// The player last used the mouse rather than the keyboard.
    mouse: bool,
    notice: Option<String>,
    session: Option<String>,
    /// The lesson drawn this frame, so the field guide line can step aside.
    pub(super) shown: Option<LessonId>,
    /// What the pointer marks this frame.
    target: Option<Target>,
}

/// How long a new lesson waits before it shows, so a player who already
/// knows the next step is not interrupted.
const SETTLE: f32 = 1.2;
const FIX_SECS: f32 = 5.;
/// How long a chip lesson waits on the player before the pointer marks it.
const IDLE: f32 = 8.;

impl Tutor {
    fn line(&self, id: LessonId) -> &str {
        let words = text(id);
        if self.active.as_ref().is_some_and(|a| a.helmet_on)
            && let Some(line) = &words.in_helmet
        {
            return line;
        }
        &words.line
    }

    /// Advance by `dt` seconds. Marks lessons learned in `seen` and returns
    /// whether `seen` changed.
    pub(super) fn step(&mut self, c: &Ctx, seen: &mut BTreeSet<LessonId>, dt: f32) -> bool {
        let before = seen.len();
        for l in LESSONS {
            if !seen.contains(&l.id) && (l.past)(c) {
                seen.insert(l.id);
            }
        }
        if let Some(a) = &mut self.active {
            a.age += dt;
            a.helmet_on |= c.ego;
            let l = lesson(a.id);
            if seen.contains(&a.id) || (l.done)(c, a) {
                seen.insert(a.id);
                self.active = None;
                self.fix = None;
            } else if !(l.when)(c) || (!l.while_busy && c.busy()) {
                // The state moved on, or work in flight hides this lesson
                // and frees the card for one that fits a busy moment. It
                // comes back when it applies.
                self.active = None;
            }
        }
        if self.active.is_none()
            && let Some(l) = LESSONS
                .iter()
                .find(|l| !seen.contains(&l.id) && (l.when)(c) && (l.while_busy || !c.busy()))
        {
            self.active = Some(Active {
                id: l.id,
                age: 0.,
                view: c.view,
                helmet_on: c.ego,
            });
        }
        if let Some((_, age)) = &mut self.fix {
            *age += dt;
            if *age > FIX_SECS {
                self.fix = None;
            }
        }
        seen.len() != before
    }

    /// The lesson to draw, if any: settled, and not hidden by work in flight.
    pub(super) fn showing(&self, c: &Ctx) -> Option<LessonId> {
        let a = self.active.as_ref()?;
        let l = lesson(a.id);
        if c.orders_open && matches!(l.anchor, Anchor::Chip(_)) {
            return None;
        }
        (a.age >= SETTLE && (l.while_busy || !c.busy())).then_some(a.id)
    }

    /// The desk refused a command. Say what to do instead, once.
    fn refused(&mut self, notice: Option<&String>) {
        if notice == self.notice.as_ref() {
            return;
        }
        self.notice = notice.cloned();
        if notice.is_some()
            && let Some(a) = &self.active
            && let Some(fix) = &text(a.id).fix
        {
            self.fix = Some((fix.as_str(), 0.));
        }
    }

    /// A lesson card is on screen.
    pub(crate) fn card_up(&self) -> bool {
        self.shown.is_some()
    }

    /// A card is up that asks for something off the action bar (F, V, O,
    /// Esc, or just reading). The bar then suggests nothing, so the screen
    /// names one key at a time.
    pub(crate) fn off_bar(&self) -> bool {
        self.shown
            .is_some_and(|id| !matches!(lesson(id).anchor, Anchor::Chip(_)))
    }

    /// The action bar key the card on screen asks for.
    pub(crate) fn key(&self) -> Option<Chip> {
        match lesson(self.shown?).anchor {
            Anchor::Chip(chip) => Some(chip),
            _ => None,
        }
    }

    /// What the pointer marks for the lesson on screen: its zone at once,
    /// or its chip after the player has left it alone for `IDLE` seconds.
    pub(super) fn target(&self, c: &Ctx) -> Option<Target> {
        let a = self.active.as_ref().filter(|a| self.shown == Some(a.id))?;
        let l = lesson(a.id);
        match ((l.zone)(c), l.anchor) {
            (Some(z), _) => Some(Target::Zone(z)),
            (None, Anchor::Chip(chip)) if a.age >= IDLE => Some(Target::Chip(chip)),
            _ => None,
        }
    }
}

// The card, its parts and the pointer.
#[derive(Component)]
struct Card;
#[derive(Component)]
enum Part {
    Speaker,
    Line,
    KeyCap,
    Prompt,
}
#[derive(Component)]
struct PromptRow;
#[derive(Component)]
struct KeyBox;
#[derive(Component)]
struct Portrait;
/// The ring that marks the lesson's target.
#[derive(Component)]
struct Pointer;

const CARD_WIDTH: f32 = 400.;

fn spawn(mut commands: Commands, kit: UiKit) {
    commands
        .spawn((
            Card,
            kit.card(Node {
                position_type: PositionType::Absolute,
                width: Val::Px(CARD_WIDTH),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::SM),
                padding: UiRect::all(Val::Px(space::MD)),
                display: Display::None,
                ..default()
            }),
            GlobalZIndex(26),
            Visibility::Hidden,
            crate::seat::controls::Blocks,
        ))
        .with_children(|p| {
            p.spawn(Node {
                column_gap: Val::Px(space::MD),
                align_items: AlignItems::FlexStart,
                ..default()
            })
            .with_children(|row| {
                row.spawn((
                    Portrait,
                    ImageNode::new(kit.art.portrait(3)),
                    Node {
                        width: Val::Px(44.),
                        height: Val::Px(44.),
                        flex_shrink: 0.,
                        ..default()
                    },
                ));
                row.spawn(Node {
                    flex_direction: FlexDirection::Column,
                    row_gap: Val::Px(2.),
                    flex_grow: 1.,
                    flex_shrink: 1.,
                    ..default()
                })
                .with_children(|col| {
                    col.spawn((kit.caption(""), Part::Speaker));
                    col.spawn((kit.text("", Face::Body, 17., color::INK), Part::Line));
                });
            });
            p.spawn((
                PromptRow,
                Node {
                    column_gap: Val::Px(space::SM),
                    align_items: AlignItems::Center,
                    ..default()
                },
            ))
            .with_children(|row| {
                row.spawn((
                    KeyBox,
                    Node {
                        min_width: Val::Px(30.),
                        height: Val::Px(28.),
                        padding: UiRect::horizontal(Val::Px(7.)),
                        justify_content: JustifyContent::Center,
                        align_items: AlignItems::Center,
                        border: UiRect::all(Val::Px(1.)),
                        border_radius: BorderRadius::all(Val::Px(4.)),
                        ..default()
                    },
                    BorderColor::all(color::AMBER),
                    BackgroundColor(crate::ui::tokens::glass::KEY_FILL),
                ))
                .with_children(|k| {
                    k.spawn((
                        kit.text("", Face::MonoBold, 15., color::AMBER),
                        Part::KeyCap,
                    ));
                });
                row.spawn((kit.text("", Face::Strong, 16., color::AMBER), Part::Prompt));
            });
        });
    commands.spawn((
        Pointer,
        Node {
            position_type: PositionType::Absolute,
            border: UiRect::all(Val::Px(3.)),
            border_radius: BorderRadius::all(Val::Percent(50.)),
            display: Display::None,
            ..default()
        },
        BorderColor::all(color::AMBER),
        GlobalZIndex(25),
        bevy::ui::FocusPolicy::Pass,
        Pickable::IGNORE,
    ));
}

/// Record whether the player last used the mouse or the keyboard.
fn last_input(
    mut tutor: ResMut<Tutor>,
    keys: Res<ButtonInput<KeyCode>>,
    mouse: Res<ButtonInput<MouseButton>>,
    mut wheel: MessageReader<MouseWheel>,
) {
    let clicked = mouse.get_just_pressed().next().is_some() || wheel.read().next().is_some();
    let typed = keys.get_just_pressed().next().is_some();
    if clicked != typed && tutor.mouse != clicked {
        tutor.mouse = clicked;
    }
}

/// The order list is up. The desk keeps `orders_open` after the list closes.
fn listing(desk: &SeatDesk) -> bool {
    desk.orders_open && matches!(desk.mode, crate::seat::desk::Mode::Pick(None, _))
}

#[allow(clippy::too_many_arguments)]
fn teach(
    time: Res<Time>,
    mut exp: ResMut<Expedition>,
    mut tutor: ResMut<Tutor>,
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    screen: Res<Screen>,
    rig: Option<Res<CameraRig>>,
    drawer: Option<Res<crate::seat::evidence::Drawer>>,
) {
    let session = seat.hello.as_ref().map(|h| h.session_id.clone());
    if tutor.session != session {
        *tutor = Tutor {
            session,
            mouse: tutor.mouse,
            ..default()
        };
    }
    let live = matches!(*screen, Screen::Play | Screen::Paused) && seat.end.is_none();
    if exp.watching || !exp.settings.guided || !live || seat.latest.is_none() || exp.error.is_some()
    {
        if tutor.active.is_some() {
            tutor.active = None;
        }
        return;
    }
    let started = seat.clock.as_ref().is_some_and(|c| c.state != "your_turn");
    let view = rig.as_deref().map_or((false, 1.), |r| {
        (
            matches!(r.mode, crate::camera::CameraMode::Free),
            r.follow_zoom,
        )
    });
    let mut seen = exp.settings.lessons.clone().unwrap_or_default();
    let changed = {
        let c = Ctx {
            kind: exp.settings.kind(),
            crew: exp.settings.crew(),
            obs: seat.latest.as_ref().map(|v| &v.obs),
            ep: seat.hello.as_ref().map(|h| &h.episode),
            started,
            view,
            ego: rig.as_deref().is_some_and(|r| r.mode.is_ego()),
            orders_open: listing(&desk),
            evidence_open: drawer.is_some_and(|d| d.open),
            fast: exp.fast,
            paused: *screen == Screen::Paused,
            repelled: exp.record.repelled,
            south_open: exp.record.crossings[1],
            landing: exp.landing,
            called: exp.record.called.len(),
            gathered: seat
                .latest
                .as_ref()
                .map_or(0, |v| exp.record.gathered(&v.obs)),
            missed: exp.record.missed.is_some(),
            still: seat
                .latest
                .as_ref()
                .map_or(0, |v| exp.record.still(v.obs.agent.id, v.obs.tick)),
        };
        tutor.refused(desk.notice.as_ref());
        tutor.step(&c, &mut seen, time.delta_secs())
    };
    if changed {
        exp.settings.lessons = Some(seen);
        if let Err(e) = exp.settings.save() {
            warn!("Cannot save lesson progress: {e}");
        }
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn draw(
    exp: Res<Expedition>,
    mut tutor: ResMut<Tutor>,
    seat: Res<SeatRes>,
    desk: Res<SeatDesk>,
    screen: Res<Screen>,
    kit: UiKit,
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    mut card: Query<(&mut Node, &mut Visibility, &ComputedNode), With<Card>>,
    mut parts: Query<(&Part, &mut Text)>,
    mut rows: Query<&mut Node, (With<PromptRow>, Without<Card>)>,
    mut keybox: Query<&mut Node, (With<KeyBox>, Without<Card>, Without<PromptRow>)>,
    mut portrait: Query<
        (&mut ImageNode, &mut Node),
        (
            With<Portrait>,
            Without<Card>,
            Without<PromptRow>,
            Without<KeyBox>,
        ),
    >,
    chips: Query<(
        &Chip,
        &ComputedNode,
        &UiGlobalTransform,
        &InheritedVisibility,
    )>,
    (panels, bar): (
        Query<(
            &crate::seat::hud::Slot,
            &ComputedNode,
            &UiGlobalTransform,
            &InheritedVisibility,
        )>,
        Query<(&ComputedNode, &UiGlobalTransform), With<crate::seat::controls::ActionBar>>,
    ),
) {
    let Ok((mut node, mut visible, computed)) = card.single_mut() else {
        return;
    };
    let started = seat.clock.as_ref().is_some_and(|c| c.state != "your_turn");
    let c = Ctx {
        kind: exp.settings.kind(),
        crew: exp.settings.crew(),
        obs: seat.latest.as_ref().map(|v| &v.obs),
        ep: seat.hello.as_ref().map(|h| &h.episode),
        started,
        view: (false, 1.),
        ego: false,
        orders_open: listing(&desk),
        evidence_open: false,
        fast: exp.fast,
        paused: false,
        repelled: exp.record.repelled,
        south_open: exp.record.crossings[1],
        landing: exp.landing,
        called: exp.record.called.len(),
        gathered: seat
            .latest
            .as_ref()
            .map_or(0, |v| exp.record.gathered(&v.obs)),
        missed: exp.record.missed.is_some(),
        still: seat
            .latest
            .as_ref()
            .map_or(0, |v| exp.record.still(v.obs.agent.id, v.obs.tick)),
    };
    let show = (!exp.watching && *screen == Screen::Play && exp.settings.guided)
        .then(|| tutor.showing(&c))
        .flatten()
        // An open picker is the player's own next step; do not cover it.
        .filter(|_| desk.mode == crate::seat::desk::Mode::Idle || listing(&desk));
    if tutor.shown != show {
        tutor.shown = show;
    }
    let target = tutor.target(&c);
    if tutor.target != target {
        tutor.target = target;
    }
    let Some(id) = show else {
        visible.set_if_neq(Visibility::Hidden);
        if node.display != Display::None {
            node.display = Display::None;
        }
        return;
    };
    let words = text(id);
    let l = lesson(id);
    let (line, prompt, key) = match tutor.fix {
        Some((fix, _)) => (fix, None, None),
        None => {
            let line = tutor.line(id);
            let mouse = tutor.mouse.then_some(words.mouse.as_deref()).flatten();
            match mouse {
                Some(m) => (line, Some(m), None),
                None => (line, words.prompt.as_deref(), l.key),
            }
        }
    };
    for (part, mut t) in &mut parts {
        let value = match part {
            Part::Speaker => words.speaker.to_uppercase(),
            Part::Line if id == LessonId::Delivered && tutor.fix.is_none() => c.delivery_line(),
            Part::Line => line.into(),
            Part::KeyCap => key.unwrap_or_default().into(),
            Part::Prompt => prompt.unwrap_or_default().into(),
        };
        if t.0 != value {
            t.0 = value;
        }
    }
    for mut row in &mut rows {
        let d = if prompt.is_some() || key.is_some() {
            Display::Flex
        } else {
            Display::None
        };
        if row.display != d {
            row.display = d;
        }
    }
    for mut b in &mut keybox {
        let d = if key.is_some() {
            Display::Flex
        } else {
            Display::None
        };
        if b.display != d {
            b.display = d;
        }
    }
    let face = kit.art.speaker(&words.speaker);
    for (mut p, mut shown) in &mut portrait {
        let display = if face.is_some() {
            Display::Flex
        } else {
            Display::None
        };
        if shown.display != display {
            shown.display = display;
        }
        if let Some(face) = &face
            && p.image != *face
        {
            p.image = face.clone();
        }
    }
    let width = window.width() / scale.0.max(0.1);
    let height = window.height() / scale.0.max(0.1);
    let card_h = computed.size().y * computed.inverse_scale_factor();
    let (left, top) = place(
        l.anchor,
        Vec2::new(width, height),
        Vec2::new(CARD_WIDTH, card_h.max(90.)),
        |want| {
            chips
                .iter()
                .find(|(chip, _, _, v)| **chip == want && v.get())
                .map(|(_, n, at, _)| rect(n, at))
        },
        // The goal sits beside the reserves and objectives it talks about.
        panels
            .iter()
            .filter(|(slot, _, _, v)| {
                v.get()
                    && matches!(
                        slot,
                        crate::seat::hud::Slot::Reserves | crate::seat::hud::Slot::Scenario
                    )
            })
            .map(|(_, n, at, _)| rect(n, at))
            .reduce(|a, b| a.union(b)),
        bar.iter().map(|(n, at)| rect(n, at)).next(),
        panels
            .iter()
            .find(|(slot, _, _, v)| v.get() && matches!(slot, crate::seat::hud::Slot::Comms))
            .map(|(_, n, at, _)| rect(n, at)),
    );
    node.left = Val::Px(left);
    node.top = Val::Px(top);
    if node.display != Display::Flex {
        node.display = Display::Flex;
    }
    visible.set_if_neq(Visibility::Inherited);
}

/// Size of the ring around a zone, in logical pixels.
const RING: f32 = 76.;

/// Draw the pointer on the lesson's target, pulsing.
#[allow(clippy::type_complexity)]
fn point(
    time: Res<Time>,
    tutor: Res<Tutor>,
    scale: Res<UiScale>,
    mut pointer: Query<(&mut Node, &mut BorderColor), With<Pointer>>,
    chips: Query<(
        &Chip,
        &ComputedNode,
        &UiGlobalTransform,
        &InheritedVisibility,
    )>,
    zones: Query<(&crate::map::ZoneRing, &GlobalTransform)>,
    cameras: Query<(&Camera, &GlobalTransform), With<Camera2d>>,
) {
    let Ok((mut node, mut border)) = pointer.single_mut() else {
        return;
    };
    let k = 1. / scale.0.max(0.1);
    // The marked box in logical pixels, and whether it is round.
    let marked = match tutor.target {
        Some(Target::Zone(z)) => {
            cameras
                .iter()
                .find(|(c, _)| c.is_active)
                .and_then(|(camera, at)| {
                    let (_, t) = zones.iter().find(|(ring, _)| ring.zone() == z)?;
                    let p = camera.world_to_viewport(at, t.translation()).ok()?;
                    let min = camera.logical_viewport_rect().map_or(Vec2::ZERO, |r| r.min);
                    Some((
                        Rect::from_center_size((p + min) * k, Vec2::splat(RING)),
                        true,
                    ))
                })
        }
        Some(Target::Chip(want)) => chips
            .iter()
            .find(|(chip, _, _, v)| **chip == want && v.get())
            .map(|(_, n, at, _)| (rect(n, at).inflate(6.), false)),
        None => None,
    };
    let Some((r, round)) = marked else {
        if node.display != Display::None {
            node.display = Display::None;
        }
        return;
    };
    // The ring breathes outward a few pixels; its alpha follows.
    let beat = crate::ui::widgets::pulse(time.elapsed_secs());
    let r = r.inflate(4. * beat);
    node.left = Val::Px(r.min.x);
    node.top = Val::Px(r.min.y);
    node.width = Val::Px(r.width());
    node.height = Val::Px(r.height());
    if node.display != Display::Flex {
        node.display = Display::Flex;
    }
    border.set_all(color::AMBER.with_alpha(0.55 + 0.45 * beat));
    let want = if round {
        BorderRadius::all(Val::Percent(50.))
    } else {
        BorderRadius::all(Val::Px(8.))
    };
    if node.border_radius != want {
        node.border_radius = want;
    }
}

/// A node's logical rectangle: its top left corner and size.
fn rect(n: &ComputedNode, at: &UiGlobalTransform) -> Rect {
    let k = n.inverse_scale_factor();
    let size = n.size() * k;
    let center = at.translation * k;
    Rect::from_center_size(center, size)
}

/// Where the card goes: above its chip, left of the progress card, or under
/// the clock. Always inside the window. A card above its chip also clears the
/// whole action bar, whose top line says what the keys do, and the crew panel.
pub(super) fn place(
    anchor: Anchor,
    window: Vec2,
    card: Vec2,
    chip: impl Fn(Chip) -> Option<Rect>,
    progress: Option<Rect>,
    bar: Option<Rect>,
    crew: Option<Rect>,
) -> (f32, f32) {
    let gap = space::MD;
    let (left, top) = match anchor {
        Anchor::Chip(want) => match chip(want) {
            Some(r) => {
                let bottom = bar.map_or(r.min.y, |b| b.min.y.min(r.min.y)) - gap;
                let left = r.center().x - card.x / 2.;
                let past = crew.filter(|c| c.min.y < bottom && left < c.max.x + gap);
                (past.map_or(left, |c| c.max.x + gap), bottom - card.y)
            }
            None => ((window.x - card.x) / 2., window.y * 0.55 - card.y),
        },
        Anchor::Progress => match progress {
            Some(r) if r.min.x - gap - card.x >= gap => (r.min.x - gap - card.x, r.min.y),
            Some(r) => (r.min.x.min(window.x - card.x - gap), r.max.y + gap),
            None => ((window.x - card.x) / 2., 120.),
        },
        Anchor::Top => ((window.x - card.x) / 2., 120.),
    };
    (
        left.clamp(gap, (window.x - card.x - gap).max(gap)),
        top.clamp(gap, (window.y - card.y - gap).max(gap)),
    )
}

pub(super) struct Lessons;
impl Plugin for Lessons {
    fn build(&self, app: &mut App) {
        app.init_resource::<Tutor>()
            .add_systems(Startup, spawn)
            .add_systems(Update, (last_input, teach, draw, point).chain());
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn everyone_who_speaks_has_a_face_of_their_own() {
        let mut world = bevy::prelude::World::new();
        world.init_resource::<Assets<Image>>();
        world.init_resource::<Assets<TextureAtlasLayout>>();
        let art = crate::ui::UiArt::from_world(&mut world);
        let missions = super::super::campaign::CHAPTERS;
        let names: std::collections::BTreeSet<&str> = (missions.iter())
            .map(|m| m.dispatch().sender.as_str())
            .chain(LESSONS.iter().map(|l| text(l.id).speaker.as_str()))
            .collect();
        assert!(names.contains("Dewar"));
        let faces: std::collections::HashSet<_> = names
            .iter()
            .map(|name| {
                art.speaker(name)
                    .unwrap_or_else(|| panic!("{name} has no face"))
            })
            .collect();
        assert_eq!(faces.len(), names.len());
        assert!(art.speaker("Turing").is_none());
    }

    use crate::{
        expedition::{Campaign, Host, LinkEvent, LinkQueue},
        seat::state::SeatState,
    };

    /// Two queries that can reach the same component stop the game at
    /// startup, and only building the systems shows it.
    #[test]
    fn the_card_systems_can_run_together() {
        let mut world = bevy::prelude::World::new();
        IntoSystem::into_system(teach).initialize(&mut world);
        IntoSystem::into_system(draw).initialize(&mut world);
        IntoSystem::into_system(point).initialize(&mut world);
    }

    /// The real first view of First supply, from the local station.
    fn first_supply() -> (SeatObservation, SeatEpisode) {
        opening("first_supply")
    }

    fn opening(mission: &str) -> (SeatObservation, SeatEpisode) {
        let mut c = Campaign::default();
        assert!(c.select(mission));
        let mut host = Host::new(c, 1, LinkQueue::default()).unwrap();
        host.hello();
        host.publish();
        let mut seat = SeatState::new(false);
        for part in host.link.drain() {
            if let LinkEvent::Message(m) = part {
                seat.apply(*m);
            }
        }
        (seat.latest.unwrap().obs, seat.hello.unwrap().episode)
    }

    fn give(obs: &mut SeatObservation, item: &str) {
        obs.agent.inventory.push(thaw_protocol::SeatSlot {
            slot: 9,
            item: Some(item.into()),
            quantity: 1.,
            quality: 1.,
        });
    }

    fn walk(obs: &mut SeatObservation, to: Option<u32>) {
        obs.agent.location = Some(thaw_protocol::SeatLocation {
            kind: "on_route".into(),
            zone_id: None,
            route_id: Some(1),
            progress: Some(0.5),
            heading_to_zone: to,
            commanded_target_zone: to,
        });
    }

    fn working(obs: &mut SeatObservation, kind: &str) {
        obs.agent.last_action_outcome = Some(serde_json::json!({
            "result": "started",
            "action_executed": {"action_type": kind},
        }));
    }

    struct World {
        obs: SeatObservation,
        ep: SeatEpisode,
        view: (bool, f32),
        ego: bool,
        orders_open: bool,
        fast: bool,
    }

    impl World {
        fn new() -> Self {
            let (obs, ep) = first_supply();
            World {
                obs,
                ep,
                view: (false, 1.),
                ego: false,
                orders_open: false,
                fast: false,
            }
        }
        fn ctx(&self) -> Ctx<'_> {
            Ctx {
                kind: "first_supply",
                crew: true,
                obs: Some(&self.obs),
                ep: Some(&self.ep),
                started: true,
                view: self.view,
                ego: self.ego,
                orders_open: self.orders_open,
                evidence_open: false,
                fast: self.fast,
                paused: false,
                repelled: false,
                south_open: false,
                landing: None,
                called: 0,
                gathered: 0,
                missed: false,
                still: 0,
            }
        }
    }

    #[test]
    fn once_the_calls_arrive_fourier_can_count_from_the_trail() {
        let mut w = World::new();
        (w.obs, w.ep) = opening("three_signals");
        let due = Landing {
            tick: 1000,
            by: 1120,
            zone: 100,
            signals: 3,
        };
        w.obs.tick = due.tick - 60;
        let ctx = |called| Ctx {
            kind: "three_signals",
            landing: Some(due),
            called,
            ..w.ctx()
        };
        assert!(ctx(1).landing_soon());
        assert!(!ctx(2).landing_soon());
        assert!(!ctx(3).landing_soon());

        // Three companions are ready. Fourier is still on the heat run.
        w.obs.tick = due.tick;
        walk(&mut w.obs, Some(107));
        w.obs.visible_fauna = serde_json::from_value(serde_json::json!([
            {"zone_id": 100, "fauna_type": "leviathan"}
        ]))
        .unwrap();
        let ctx = Ctx {
            kind: "three_signals",
            landing: Some(due),
            called: 3,
            gathered: 3,
            ..w.ctx()
        };
        let count = lesson(LessonId::Count);
        assert!(count.while_busy && (count.when)(&ctx));
        assert!(!(count.when)(&Ctx {
            landing: Some(Landing { signals: 4, ..due }),
            ..ctx
        }));
        w.obs.team[0].in_view = Some(true);
        w.obs.team[0].action = Some("repelling".into());
        assert!(super::super::guide::signaling(&w.obs));
    }

    #[test]
    fn the_signal_card_leaves_room_to_rally_the_crew_first() {
        let mut w = World::new();
        w.obs.available_actions.can_repel = Some(serde_json::json!({
            "in_leviathan_zone": true, "leviathan_zone": 100, "repel_threshold": 3
        }));
        w.obs.radio.clear();
        let prompt = |w: &World, kind| (lesson(LessonId::Leviathan).when)(&Ctx { kind, ..w.ctx() });
        assert!(prompt(&w, "aftershock"));
        assert!(!prompt(&w, "field_emergency"));
        assert!(!prompt(&w, "reconnect_expedition"));
        for mate in w.obs.team.iter_mut().take(2) {
            mate.in_view = Some(true);
            mate.zone = Some(100);
            mate.action = Some("repelling".into());
        }
        assert!(prompt(&w, "field_emergency"));
    }

    #[test]
    fn a_departed_leviathan_is_not_evidence_in_field_emergency() {
        use thaw_protocol::{FaunaKind, MessagePayload, SeatRadioMessage};
        let mut w = World::new();
        let zone_id = w.obs.world[0].zone_id.unwrap();
        w.obs.world[0].has_leviathan = Some(false);
        w.obs.radio.push(SeatRadioMessage {
            sender: 1,
            tick: 0,
            received_tick: 0,
            payload: serde_json::json!(MessagePayload::FaunaAlert {
                zone_id,
                fauna_type: FaunaKind::Leviathan,
            }),
        });
        let prompts = |kind| (lesson(LessonId::Evidence).when)(&Ctx { kind, ..w.ctx() });
        assert!(!prompts("field_emergency"));
        assert!(!prompts("three_signals"));
        assert!(prompts("conflicting_reports"));
        assert!(prompts("station_receipts"));
        // A true call is as good a reason to look at the deliveries.
        w.obs.world[0].has_leviathan = Some(true);
        let prompts = |kind| (lesson(LessonId::Evidence).when)(&Ctx { kind, ..w.ctx() });
        assert!(prompts("station_receipts"));
    }

    fn run(t: &mut Tutor, w: &World, seen: &mut BTreeSet<LessonId>, secs: f32) {
        let mut left = secs;
        while left > 0. {
            t.step(&w.ctx(), seen, 0.1);
            // As `draw` does with nothing covering the card.
            t.shown = t.showing(&w.ctx());
            left -= 0.1;
        }
    }

    fn on(t: &Tutor) -> Option<LessonId> {
        t.active.as_ref().map(|a| a.id)
    }

    #[test]
    fn every_lesson_has_words_and_a_key_prompt_where_it_has_a_key() {
        for l in LESSONS {
            let w = text(l.id);
            assert!(!w.line.is_empty(), "{:?}", l.id);
            if l.key.is_some() {
                assert!(w.prompt.is_some(), "{:?} has a key but no prompt", l.id);
            }
        }
    }

    #[test]
    fn fourier_does_not_need_to_switch_scientists_when_alone() {
        let w = World::new();
        let commander = lesson(LessonId::Commander);
        for (mission, kind, expected) in [
            ("aftershock_919", "aftershock", false),
            ("cold_chain_806", "cold_chain", true),
        ] {
            let (obs, ep) = opening(mission);
            assert_eq!(crate::expedition::can_switch_scientists(&obs), expected);
            assert_eq!(
                (commander.when)(&Ctx {
                    kind,
                    obs: Some(&obs),
                    ep: Some(&ep),
                    crew: false,
                    started: true,
                    ..w.ctx()
                }),
                expected
            );
        }
    }

    #[test]
    fn curie_asks_for_whoever_comes_home_half_exposed() {
        let mut w = World::new();
        (w.obs, w.ep) = opening("basin_breathes");
        let l = lesson(LessonId::Treat);
        let ctx = |w: &World| {
            (l.when)(&Ctx {
                kind: "basin_breathes",
                crew: false,
                ..w.ctx()
            })
        };
        assert!(!ctx(&w));
        w.obs.controlled_scientists[2].exposure = Some(0.5);
        assert!(ctx(&w));
        let tutor = Tutor {
            active: Some(Active {
                id: LessonId::Treat,
                age: SETTLE,
                view: w.view,
                helmet_on: false,
            }),
            ..default()
        };
        assert_eq!(tutor.showing(&w.ctx()), Some(LessonId::Treat));
        w.orders_open = true;
        assert_eq!(tutor.showing(&w.ctx()), None);
        // Out on the ice nobody can treat them.
        w.obs.controlled_scientists[2].zone = Some(135);
        assert!(!ctx(&w));
    }

    #[test]
    fn the_first_card_asks_for_an_action_and_marks_the_site() {
        let w = World::new();
        let (mut t, mut seen) = (Tutor::default(), BTreeSet::new());
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(t.shown, Some(LessonId::Go), "within two seconds");
        assert_eq!(t.target(&w.ctx()), Some(Target::Zone(RIME)));
        assert_eq!(t.key(), Some(Chip::Kind(ActionKind::Move)));
    }

    #[test]
    fn the_view_lessons_wait_for_work_in_flight_and_leave_when_it_ends() {
        let mut w = World::new();
        let mut seen = BTreeSet::from([LessonId::Go]);
        let mut t = Tutor::default();
        w.obs.agent.zone = Some(RIME);
        w.obs
            .available_actions
            .can_gather
            .push(thaw_protocol::SeatGatherOption {
                node_id: Some(1),
                resource_type: Some("GeothermalOre".into()),
                estimated_quantity: None,
                estimated_quality: None,
            });
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(t.shown, Some(LessonId::Gather));
        // A walk is too short to teach on.
        walk(&mut w.obs, Some(100));
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(t.shown, None);
        w.obs.agent.location = None;
        w.obs.agent.zone = Some(RIME);
        // Gathering hides the Gather card and frees it for the view.
        working(&mut w.obs, "gather");
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(t.shown, Some(LessonId::Look));
        // The follow camera moving on its own is not looking around.
        run(&mut t, &w, &mut seen, 3.);
        assert_eq!(on(&t), Some(LessonId::Look));
        w.view.1 = 1.4;
        run(&mut t, &w, &mut seen, 0.2);
        assert!(seen.contains(&LessonId::Look));
        assert_eq!(on(&t), Some(LessonId::Helmet));
        // The work ending puts the helmet off until the next job.
        w.obs.agent.last_action_outcome = None;
        run(&mut t, &w, &mut seen, 0.2);
        assert_ne!(on(&t), Some(LessonId::Helmet));
        assert!(!seen.contains(&LessonId::Helmet));
        working(&mut w.obs, "process");
        run(&mut t, &w, &mut seen, 0.2);
        assert_eq!(on(&t), Some(LessonId::Helmet));
        assert_eq!(t.line(LessonId::Helmet), text(LessonId::Helmet).line);
        w.ego = true;
        run(&mut t, &w, &mut seen, 0.5);
        assert_eq!(on(&t), Some(LessonId::Helmet), "only half done");
        assert_eq!(
            Some(t.line(LessonId::Helmet)),
            text(LessonId::Helmet).in_helmet.as_deref()
        );
        w.ego = false;
        run(&mut t, &w, &mut seen, 0.2);
        assert!(seen.contains(&LessonId::Helmet));
    }

    #[test]
    fn a_chip_lesson_gets_the_pointer_only_after_the_player_waits() {
        let mut w = World::new();
        let mut seen = BTreeSet::from([LessonId::Go, LessonId::Look, LessonId::Helmet]);
        let mut t = Tutor::default();
        w.obs.agent.zone = Some(RIME);
        give(&mut w.obs, "HeatCell");
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(t.shown, Some(LessonId::Deliver));
        assert_eq!(t.target(&w.ctx()), None);
        run(&mut t, &w, &mut seen, IDLE);
        assert_eq!(
            t.target(&w.ctx()),
            Some(Target::Chip(Chip::Kind(ActionKind::Deposit)))
        );
    }

    #[test]
    fn a_player_who_skips_ahead_passes_the_steps_they_did() {
        let mut w = World::new();
        let mut seen = BTreeSet::new();
        let mut t = Tutor::default();
        give(&mut w.obs, "HeatCell");
        run(&mut t, &w, &mut seen, 0.2);
        for id in [
            LessonId::Go,
            LessonId::Gather,
            LessonId::Return,
            LessonId::Process,
        ] {
            assert!(seen.contains(&id), "{id:?}");
        }
        assert_eq!(on(&t), Some(LessonId::Deliver));
    }

    #[test]
    fn the_goal_follows_the_first_delivery() {
        let mut w = World::new();
        let mut seen: BTreeSet<_> = [LessonId::Look, LessonId::Helmet].into();
        let mut t = Tutor::default();
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(on(&t), Some(LessonId::Go), "no goal card first");
        for g in w.obs.scenario_item_progress.iter_mut().flatten() {
            if g.item.observation_id() == "HeatCell" {
                g.delivered = 4;
            }
        }
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(t.shown, Some(LessonId::Delivered));
        assert!(t.off_bar(), "it asks for no key");
        assert!(
            w.ctx()
                .delivery_line()
                .contains("4 heat cells and 8 filters")
        );
        for g in w.obs.scenario_item_progress.iter_mut().flatten() {
            if g.item.observation_id() == "HeatCell" {
                g.delivered = g.required;
            }
        }
        let line = w.ctx().delivery_line();
        assert!(line.contains("8 filters"));
        assert!(!line.contains("heat cells"));
    }

    #[test]
    fn a_refusal_during_a_lesson_gives_its_fix_line() {
        let w = World::new();
        let (mut t, mut seen) = (Tutor::default(), BTreeSet::new());
        run(&mut t, &w, &mut seen, 2.);
        assert_eq!(on(&t), Some(LessonId::Go));
        t.refused(Some(&"Nothing to gather here".to_string()));
        assert!(t.fix.is_some());
        run(&mut t, &w, &mut seen, FIX_SECS + 0.5);
        assert!(t.fix.is_none());
    }

    #[test]
    fn an_old_profile_keeps_what_it_learned() {
        let learned = learned_from(&["first_supply".into()]);
        assert!(learned.contains(&LessonId::Go));
        assert!(learned.contains(&LessonId::Save));
        assert!(!learned.contains(&LessonId::Leviathan));
        assert!(!learned.contains(&LessonId::Commander));
        assert!(learned_from(&[]).is_empty());
    }

    #[test]
    fn a_profile_with_retired_lessons_still_loads() {
        let seen: BTreeSet<LessonId> = serde_json::from_str(r#"["goal","start","go"]"#).unwrap();
        assert_eq!(seen.len(), 3);
    }

    #[test]
    fn cards_stay_inside_the_window_at_both_sizes() {
        let card = Vec2::new(CARD_WIDTH, 150.);
        for window in [Vec2::new(1280., 720.), Vec2::new(1920., 1080.)] {
            let chip = |_| Some(Rect::new(10., window.y - 90., 90., window.y - 10.));
            let far = |_| {
                Some(Rect::new(
                    window.x - 60.,
                    window.y - 90.,
                    window.x,
                    window.y,
                ))
            };
            let card_box = Rect::new(window.x - 300., 80., window.x - 20., 300.);
            for anchor in [
                Anchor::Top,
                Anchor::Progress,
                Anchor::Chip(Chip::Kind(ActionKind::Gather)),
            ] {
                for progress in [None, Some(card_box)] {
                    for (l, t) in [
                        place(anchor, window, card, chip, progress, None, None),
                        place(anchor, window, card, far, progress, None, None),
                        place(anchor, window, card, |_| None, progress, None, None),
                    ] {
                        assert!(l >= 0. && l + card.x <= window.x, "{anchor:?} {window}");
                        assert!(t >= 0. && t + card.y <= window.y, "{anchor:?} {window}");
                    }
                }
            }
            // Above its chip, never over it.
            let bar = Rect::new(8., window.y - 120., 700., window.y);
            let crew = Rect::new(0., window.y - 200., 300., window.y);
            let (l, t) = place(
                Anchor::Chip(Chip::Orders),
                window,
                card,
                chip,
                None,
                Some(bar),
                Some(crew),
            );
            assert!(t + card.y <= bar.min.y && l >= crew.max.x);
        }
    }
}
