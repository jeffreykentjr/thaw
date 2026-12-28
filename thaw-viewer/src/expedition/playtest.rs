//! The playability lab: simulated players on the shipped desk, with no
//! graphics. Every command goes through the same offers, orders, companions
//! and seat limits as a person's.
//!
//! A player decides from what the desk shows: the seat's view, the offered
//! tools, the mission panel's log and the briefing. The simulator's own state
//! is read only to measure a run (`Meter::deliveries`), never to choose.
//!
//! **Worth doing.** A tick counts as having something worth doing when the
//! reference player, sitting down at this desk with the same trips already
//! under way, would give a command (`Mind::plan` with `Style::REFERENCE`).
//! That needs a scientist who is free, and one of: a leviathan to answer, a
//! delivery that lowered a reserve, a repair or a field control
//! on offer, cargo to move along, a mission goal nobody is working on, or a
//! reserve that will fall below the low warning before the shift ends even
//! with the trips under way. Topping up a safe reserve doesn't count. A dead
//! stretch is a run of ticks with nothing worth doing.
//!
//! **Quiet.** A quiet stretch is a run of ticks in which nothing new happens:
//! no reserve reaches a warning for the first time, no trail in view opens
//! or shuts, no deposit in view melts away, no surge starts, no goal is met, no
//! new kind of animal comes into view and nothing in view breaks. The same reserve running
//! low again isn't new, and neither is weather that slows a trail.
//!
//! **Decision.** A moment holds a decision when looking away for a while from
//! then on would cost the player: a win, or some of the lowest reserve and the
//! hull. Both futures are played out by the same good player.
use super::{
    Campaign, Host, LinkEvent, LinkQueue, Server, basin, campaign, campaign::Difficulty, guide,
    record::Record,
};
use crate::seat::{
    input::{self, Gesture, Offer},
    state::SeatState,
};
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use std::io::Write;
use thaw_protocol::{
    SeatEpisode, SeatObservation, SeatScenarioGoal as Goal, SeatTeamEntry, SeatZoneView,
};

/// What one more load adds to a trip, as a share of a single-load trip.
const MORE: f64 = 0.35;
/// The desk turns a reserve amber below this share of its tank.
const LOW: f64 = 0.25;
/// Ticks for a full pack of heat from the outer ridge.
const FAR_TRIP: f64 = 950.;
/// The same from the near sites.
const NEAR_TRIP: f64 = 700.;
/// When a player without a relay stays in reach, as shares of the shift. The
/// briefing says a third of the way in and again at two thirds.
const EXPECTED: [(f64, f64); 2] = [(0.2, 0.36), (0.58, 0.76)];
/// Energy lost at one look that only an attack explains.
const STRUCK: f64 = 15.;

/// A host and the seat it feeds, joined without a renderer.
pub(super) struct Desk {
    pub host: Host,
    pub seat: SeatState,
}

impl Desk {
    pub fn new(mut host: Host) -> Self {
        host.hello();
        Self {
            host,
            seat: SeatState::new(false),
        }
    }

    /// Publish this tick to the seat. `tap` sees each message first. An error
    /// is the desk's refusal of the last command.
    pub fn sync(&mut self, mut tap: impl FnMut(&Server)) -> Result<(), String> {
        self.host.publish();
        let mut refused = Ok(());
        for part in self.host.link.drain() {
            if let LinkEvent::Message(msg) = part {
                tap(&msg);
                if let Server::Error(e) = &*msg {
                    refused = Err(e.text.clone());
                }
                self.seat.apply(*msg);
            }
        }
        refused
    }

    /// Give a command the way the controls do: only if the open turn and the
    /// newest view offer it.
    pub fn issue(&mut self, g: &Gesture) -> Result<(), String> {
        let hello = self.seat.hello.as_ref().ok_or("No desk")?;
        let turn = self.seat.open_turn().ok_or("No open turn")?;
        Offer {
            tools: &turn.tools,
            arm: &hello.arm,
            obs: self.seat.latest.as_ref().map(|v| &v.obs),
        }
        .gesture(g, &hello.episode)
        .map_err(|e| e.words())?;
        let (id, call) = (turn.turn_id, g.call());
        let message = self
            .seat
            .answer(id, &call.tool, call.arguments, g.source(false))
            .map_err(|e| format!("{e:?}"))?;
        self.host.request(message);
        Ok(())
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
enum Lane {
    Heat,
    Power,
    Filter,
}
use Lane::*;

impl Lane {
    const ALL: [Lane; 3] = [Heat, Power, Filter];
    /// The subsystem name used by orders and by the reserves panel.
    fn key(self) -> &'static str {
        ["thermal", "power", "biofilter"][self as usize]
    }
    fn order(self) -> &'static str {
        ["Supply heat", "Supply power", "Supply filtration"][self as usize]
    }
    fn raw(self) -> &'static str {
        ["GeothermalOre", "CryoCrystal", "XenofloraSample"][self as usize]
    }
    fn good(self) -> &'static str {
        ["HeatCell", "FuelRod", "FilterCompound"][self as usize]
    }
}

/// The one thing a mission teaches. The skip-idea player never does it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Idea {
    /// Bring finished goods to the station.
    Deliver,
    /// Feed whichever reserve will run low first.
    Triage,
    /// Leave the ground clean at shift end.
    CleanAir,
    Repair,
    /// Reach the shared grove before the herd strips it.
    ArriveEarly,
    /// Keep moving by another route when the direct one floods.
    Detour,
    Repel,
    /// Choose a branch of research before spending a delivery on it.
    Choose,
    /// Go back and open what the research unlocked.
    Interact,
    Quarantine,
    /// Call for people from where they can hear it.
    InRange,
    /// Fetch what the thaw is about to take, before it goes.
    Melting,
    /// Leave a site before standing there gets someone hurt.
    MoveOn,
    /// Send people out by what the green has already done to them.
    Gauge,
    /// Treat whoever has begun to turn.
    Treat,
    /// Dig less before a surge or stock up before snow shuts a trail.
    Forecast,
    /// Leaves enough of a living patch to reseed its neighbors.
    LeaveSeed,
    /// Divide finished goods between Nansen and the transport.
    SplitCargo,
    /// Split the digging and processing between scientists.
    Handoff,
    /// Call people by how far they have to walk, so they arrive together.
    Together,
}

/// When a player calls people in for a leviathan the briefing gave a time for.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Muster {
    /// Each in time to be home when it lands.
    Early,
    /// Work until each person has just enough time left to walk home.
    Farthest,
    /// Everyone at once when Dewar says it has passed the last marker.
    Warned,
    /// Everyone at once when it lands.
    Landed,
}

/// Ticks to dig one load, as a player gets used to them.
const DIG: u64 = 50;
/// Ground no more active than this exposes nobody.
const CLEAN: f64 = 0.1;
/// The share of the gauge at which a scientist is worth treating.
const WORN: f64 = 0.6;
/// Ticks to walk to the green from Nansen.
const WALK: u64 = 90;

const IDEAS: [(&str, Idea); 20] = [
    ("repair", Idea::Repair),
    ("together", Idea::Together),
    ("choose", Idea::Choose),
    ("forecast", Idea::Forecast),
    ("gauge", Idea::Gauge),
    ("treat", Idea::Treat),
    ("melting", Idea::Melting),
    ("deliver", Idea::Deliver),
    ("triage", Idea::Triage),
    ("clean_air", Idea::CleanAir),
    ("arrive_early", Idea::ArriveEarly),
    ("detour", Idea::Detour),
    ("repel", Idea::Repel),
    ("interact", Idea::Interact),
    ("quarantine", Idea::Quarantine),
    ("in_range", Idea::InRange),
    ("leave_seed", Idea::LeaveSeed),
    ("move_on", Idea::MoveOn),
    ("split_cargo", Idea::SplitCargo),
    ("handoff", Idea::Handoff),
];

fn idea_of(kind: &str) -> Idea {
    match kind {
        "changing_habitat" => Idea::Melting,
        "living_colony" => Idea::LeaveSeed,
        "aftershock" => Idea::Repair,
        "cut_road" | "cold_chain" => Idea::Handoff,
        "seed_reserve" => Idea::CleanAir,
        "field_emergency" | "far_shore" => Idea::Repel,
        "three_signals" => Idea::Together,
        "research_fieldwork" => Idea::Choose,
        "reconnect_expedition" => Idea::InRange,
        "conflicting_reports" | "station_receipts" => Idea::Quarantine,
        "flood_recovery" => Idea::Detour,
        "night_shift" => Idea::Triage,
        "send_home" => Idea::SplitCargo,
        "one_more_reading" => Idea::MoveOn,
        "basin_breathes" => Idea::Gauge,
        _ => Idea::Deliver,
    }
}

fn idea_name(idea: Idea) -> &'static str {
    IDEAS.iter().find(|(_, i)| *i == idea).unwrap().0
}

/// How a player plays. Reaction time is in seconds, so a faster clock leaves
/// the same person fewer decisions per shift.
#[derive(Clone, Copy, Debug)]
struct Style {
    name: &'static str,
    react: (f64, f64),
    /// Chance that a decision is wasted on a wrong move.
    slip: f64,
    /// How many scientists they keep busy at once. The desk tells a novice to
    /// Tab to a free scientist while an order runs, so a novice manages two.
    hands: usize,
    /// Keeps every reserve above this share of its tank to the end of the
    /// shift. `None` waits for the amber warning.
    keep: Option<f64>,
    /// Fills the pack before walking home.
    pack: bool,
    skip: Option<Idea>,
    /// Puts scientists on these supply lines, in order, and then only watches.
    /// Empty for a player who keeps choosing trips.
    posts: &'static [Lane],
    /// Loads each of those trips brings, or a full pack.
    count: Option<usize>,
    /// Builds a relay where one helps. The others stay near home instead.
    relay: bool,
    /// Takes the briefing's warning. The others learn when someone is hurt.
    wary: bool,
    /// Commanding several scientists with only reserves left to feed, sets
    /// repeating orders and moves people between them.
    lines: bool,
    /// Most loads one trip to exposed ground brings back.
    turn: Option<usize>,
    /// Only this many people, always the same ones, go to exposed ground.
    divers: Option<usize>,
    /// Walks past the nearest crystal to the farthest, for full packs.
    far: bool,
    /// Calls the crew to every leviathan, however short its stay.
    always: bool,
    /// Checks who can get there before calling the crew together.
    counts: bool,
    /// The research they always fund. The rest go either way, by the seed.
    funds: Option<&'static str>,
    muster: Muster,
}

impl Style {
    const COMPETENT: Style = Style {
        name: "competent",
        react: (1.5, 3.),
        slip: 0.,
        hands: usize::MAX,
        keep: Some(LOW),
        pack: false,
        skip: None,
        posts: &[],
        count: None,
        relay: true,
        wary: true,
        lines: true,
        turn: None,
        divers: None,
        far: false,
        always: false,
        counts: true,
        funds: None,
        muster: Muster::Early,
    };
    const REFERENCE: Style = Style::COMPETENT;
    const EXPERT: Style = Style {
        name: "expert",
        react: (0.5, 1.),
        keep: Some(0.7),
        pack: true,
        muster: Muster::Farthest,
        ..Style::COMPETENT
    };
    const NOVICE: Style = Style {
        name: "novice",
        react: (5., 12.),
        slip: 0.15,
        hands: 2,
        wary: false,
        lines: false,
        keep: None,
        muster: Muster::Warned,
        counts: false,
        ..Style::COMPETENT
    };
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Player {
    Idle,
    OneOrder,
    /// Standing supply lines, and nothing after.
    Posts,
    /// One full pack of heat, then two loads of power a trip until the end.
    Switch,
    Active,
}

/// What one harvest takes from a site.
const HARVEST: f64 = 5.;
/// How many goods one load makes.
const GOODS: usize = 4;

/// Played by default. The rest answer questions about a mission: whether one
/// repeating order wins it, and whether different plans do.
const PLAYERS: [&str; 6] = [
    "idle",
    "one-order",
    "novice",
    "competent",
    "expert",
    "skip-idea",
];
const PLANS: [&str; 48] = [
    "relay-first",
    "relay-first-quick",
    "cache",
    "cache-quick",
    "camp-quick",
    "big-trip-quick",
    "camp",
    "big-trip",
    "take-loads",
    "first-warning",
    "solo-order",
    "ice-crew",
    "ice-solo",
    "ice-crew-quick",
    "ice-solo-quick",
    "hold-first",
    "tanks-first",
    "dry-spells",
    "dry-spells-quick",
    "field-bench",
    "field-bench-quick",
    "home-early",
    "farthest-first",
    "home-early-quick",
    "all-at-warning",
    "pump-quick",
    "bench-quick",
    "pump-no-forecast",
    "bench-no-forecast",
    "pump",
    "bench",
    "pump-alone",
    "bench-alone",
    "short-turns",
    "three-divers",
    "line-heat",
    "line-power",
    "line-air",
    "twos-heat",
    "twos-power",
    "full-packs",
    "short-trips",
    "long-walk",
    "always-calls",
    "learner",
    "one-switch",
    "stays-near",
    "posts",
];

fn player(name: &str, idea: Idea) -> Option<(Player, Style)> {
    let named = |name| Style {
        name,
        ..Style::COMPETENT
    };
    let branch = |name, node, skip| {
        (
            Player::Active,
            Style {
                name,
                funds: Some(node),
                skip,
                ..Style::EXPERT
            },
        )
    };
    Some(match name {
        "relay-first" => (Player::Active, named("relay-first")),
        "relay-first-quick" => (
            Player::Active,
            Style {
                name: "relay-first-quick",
                ..Style::EXPERT
            },
        ),
        "cache" => (Player::Active, named("cache")),
        "cache-quick" => (
            Player::Active,
            Style {
                name: "cache-quick",
                ..Style::EXPERT
            },
        ),
        "take-loads" => (Player::Active, named("take-loads")),
        "first-warning" => (Player::Active, named("first-warning")),
        "ice-crew" => (Player::Active, named("ice-crew")),
        "ice-solo" => (Player::Active, named("ice-solo")),
        "ice-crew-quick" => (
            Player::Active,
            Style {
                name: "ice-crew-quick",
                ..Style::EXPERT
            },
        ),
        "ice-solo-quick" => (
            Player::Active,
            Style {
                name: "ice-solo-quick",
                ..Style::EXPERT
            },
        ),
        "hold-first" => (Player::Active, named("hold-first")),
        "tanks-first" => (Player::Active, named("tanks-first")),
        "idle" => (Player::Idle, named("idle")),
        "solo-order" => (Player::OneOrder, named("solo-order")),
        "dry-spells" => (Player::Active, named("dry-spells")),
        "dry-spells-quick" => (
            Player::Active,
            Style {
                name: "dry-spells-quick",
                ..Style::EXPERT
            },
        ),
        "field-bench" => (Player::Active, named("field-bench")),
        "field-bench-quick" => (
            Player::Active,
            Style {
                name: "field-bench-quick",
                ..Style::EXPERT
            },
        ),
        "one-order" => (Player::OneOrder, named("one-order")),
        "camp" => (
            Player::Active,
            Style {
                pack: true,
                ..named("camp")
            },
        ),
        "big-trip" => (Player::Active, named("big-trip")),
        "camp-quick" => (
            Player::Active,
            Style {
                name: "camp-quick",
                ..Style::EXPERT
            },
        ),
        "big-trip-quick" => (
            Player::Active,
            Style {
                name: "big-trip-quick",
                pack: false,
                ..Style::EXPERT
            },
        ),
        "line-heat" => (
            Player::Posts,
            Style {
                posts: &[Heat],
                ..named("line-heat")
            },
        ),
        "line-power" => (
            Player::Posts,
            Style {
                posts: &[Power],
                ..named("line-power")
            },
        ),
        "line-air" => (
            Player::Posts,
            Style {
                posts: &[Filter],
                ..named("line-air")
            },
        ),
        // Everyone takes a turn in the green, and nobody stays long.
        "short-turns" => (
            Player::Active,
            Style {
                turn: Some(1),
                ..named("short-turns")
            },
        ),
        // Three dig until they need treatment. The player hauls heat and power.
        "three-divers" => (
            Player::Active,
            Style {
                divers: Some(3),
                ..named("three-divers")
            },
        ),
        "twos-heat" => (
            Player::Posts,
            Style {
                posts: &[Heat],
                count: Some(2),
                ..named("twos-heat")
            },
        ),
        "twos-power" => (
            Player::Posts,
            Style {
                posts: &[Power],
                count: Some(2),
                ..named("twos-power")
            },
        ),
        // Two hold power, and one each takes heat and air.
        "posts" => (
            Player::Posts,
            Style {
                posts: &[Heat, Power, Filter, Power],
                ..named("posts")
            },
        ),
        "full-packs" => (
            Player::Active,
            Style {
                pack: true,
                lines: false,
                ..named("full-packs")
            },
        ),
        // As quick as the expert, one load at a time.
        "short-trips" => (
            Player::Active,
            Style {
                name: "short-trips",
                pack: false,
                lines: false,
                ..Style::EXPERT
            },
        ),
        "long-walk" => (
            Player::Active,
            Style {
                pack: true,
                lines: false,
                far: true,
                ..named("long-walk")
            },
        ),
        "always-calls" => (
            Player::Active,
            Style {
                always: true,
                counts: false,
                ..named("always-calls")
            },
        ),
        // Fund one branch, and cover the reserve it leaves alone.
        "pump" => (
            Player::Active,
            Style {
                funds: Some("pump"),
                ..named("pump")
            },
        ),
        "bench" => (
            Player::Active,
            Style {
                funds: Some("culture_bench"),
                ..named("bench")
            },
        ),
        // The same two, as quick as the expert.
        "pump-quick" => branch("pump-quick", "pump", None),
        "bench-quick" => branch("bench-quick", "culture_bench", None),
        "pump-no-forecast" => branch("pump-no-forecast", "pump", Some(Idea::Forecast)),
        "bench-no-forecast" => branch("bench-no-forecast", "culture_bench", Some(Idea::Forecast)),
        // The same, without ever feeding the other reserve again.
        "pump-alone" => (
            Player::Active,
            Style {
                funds: Some("pump"),
                skip: Some(Idea::Triage),
                ..named("pump-alone")
            },
        ),
        "bench-alone" => (
            Player::Active,
            Style {
                funds: Some("culture_bench"),
                skip: Some(Idea::Triage),
                ..named("bench-alone")
            },
        ),
        "home-early" => (Player::Active, named("home-early")),
        "farthest-first" => (
            Player::Active,
            Style {
                muster: Muster::Farthest,
                ..named("farthest-first")
            },
        ),
        "home-early-quick" => (
            Player::Active,
            Style {
                name: "home-early-quick",
                muster: Muster::Early,
                ..Style::EXPERT
            },
        ),
        "all-at-warning" => (
            Player::Active,
            Style {
                muster: Muster::Warned,
                ..named("all-at-warning")
            },
        ),
        "one-switch" => (Player::Switch, named("one-switch")),
        "stays-near" => (
            Player::Active,
            Style {
                name: "stays-near",
                relay: false,
                ..Style::EXPERT
            },
        ),
        "learner" => (
            Player::Active,
            Style {
                wary: false,
                ..named("learner")
            },
        ),
        "novice" => (Player::Active, Style::NOVICE),
        "competent" => (Player::Active, Style::COMPETENT),
        "expert" => (Player::Active, Style::EXPERT),
        "skip-idea" => (
            Player::Active,
            Style {
                skip: Some(idea),
                muster: Muster::Landed,
                // Stripping a patch means taking all it will give.
                pack: idea == Idea::LeaveSeed,
                ..named("skip-idea")
            },
        ),
        _ => return None,
    })
}

/// SplitMix64. The lab needs repeatable noise, nothing more.
struct Noise(u64);

impl Noise {
    fn unit(&mut self) -> f64 {
        self.0 = self.0.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        ((z ^ (z >> 31)) >> 11) as f64 / (1u64 << 53) as f64
    }
    fn between(&mut self, (low, high): (f64, f64)) -> f64 {
        low + (high - low) * self.unit()
    }
}

/// What the player has on screen this tick.
struct Seen<'a> {
    obs: &'a SeatObservation,
    ep: &'a SeatEpisode,
    record: &'a Record,
    kind: &'a str,
    /// The companions' supply lanes, from the briefing. Empty when the player
    /// commands everyone.
    roles: &'a [(usize, &'static [&'static str])],
    /// Trail closures announced in the briefing.
    closures: &'a [(u32, u64, u64)],
    /// When the briefing says each surge starts, and where.
    surges: &'a [(u64, Vec<u32>)],
    /// The warning on the filter order and the times in the briefing.
    shore_snow: Option<usize>,
    /// What each living patch needs left in it to seed its neighbors.
    seeds: &'a BTreeMap<u32, f64>,
    /// When the briefing says a leviathan lands.
    landing: Option<campaign::Landing>,
    /// Ticks from each scientist's place on the map to Nansen.
    walks: &'a [f64],
    pace: f64,
}

impl Seen<'_> {
    /// Loads still to bring for a shipment of this lane's goods.
    fn shipment(&self, lane: Lane) -> Option<usize> {
        let goals = self.obs.scenario_item_progress.iter().flatten();
        let mut left = goals
            .filter(|g| g.item.observation_id() == lane.good())
            .map(|g| g.required.saturating_sub(g.delivered) as usize);
        left.next().map(|goods| goods.div_ceil(GOODS))
    }

    fn home(&self) -> u32 {
        self.ep.outpost.zone_id
    }
    fn left(&self) -> f64 {
        self.ep
            .max_ticks
            .unwrap_or(self.obs.tick)
            .saturating_sub(self.obs.tick) as f64
    }
    fn tank(&self, lane: Lane) -> (f64, f64) {
        let s = &self.obs.base.subsystems;
        let s = [&s.thermal, &s.power, &s.biofilter][lane as usize];
        (s.buffer, s.buffer_max)
    }
    fn goal(&self, test: impl Fn(&Goal) -> bool) -> bool {
        self.ep
            .scenario_goal_groups
            .iter()
            .flat_map(|g| &g.goals)
            .any(test)
    }
    fn only_survival(&self) -> bool {
        !self.goal(|g| {
            !matches!(
                g,
                Goal::SurviveTicks { .. }
                    | Goal::DeliverItemQuantity { .. }
                    | Goal::CompleteAnyResearch { .. }
            )
        })
    }
    /// A relay is standing.
    fn relay(&self) -> bool {
        (self.obs.visible_structures.iter()).any(|s| s.structure_type == "CommRelay")
    }
    /// The site that has this mission's only heat, past everyone's hearing.
    fn far_heat(&self) -> Option<u32> {
        let nodes = &self.obs.known_nodes;
        nodes
            .iter()
            .find(|n| {
                n.resource_type
                    .as_deref()
                    .is_some_and(|r| r.eq_ignore_ascii_case(Heat.raw()))
            })
            .and_then(|n| n.zone)
    }
    /// Signals still to give before the mission's leviathan goal is met.
    fn awaits_leviathan(&self) -> bool {
        !self.record.repelled && self.goal(|g| matches!(g, Goal::RepelLeviathan { .. }))
    }
    /// Scientists with nothing in hand, the selected one first.
    fn free(&self) -> Vec<u32> {
        let me = self.obs.agent.id;
        let mut ids: Vec<_> = self
            .obs
            .controlled_scientists
            .iter()
            .filter(|c| {
                c.zone.is_some()
                    && c.action == "noop"
                    && self.obs.orders.iter().all(|o| o.scientist != c.scientist)
                    && (c.scientist != me || !input::in_flight(Some(self.obs)))
            })
            .map(|c| c.scientist)
            .collect();
        ids.sort_by_key(|k| (*k != me, *k));
        ids
    }
    fn zone_of(&self, k: u32) -> Option<u32> {
        self.obs
            .controlled_scientists
            .iter()
            .find(|c| c.scientist == k)?
            .zone
    }
    /// Walking distance to every zone, over routes not known to be closed.
    fn distances(&self, from: u32, closed: &BTreeSet<u32>) -> BTreeMap<u32, f64> {
        let mut best = BTreeMap::from([(from, 0.)]);
        // Maps are small. Relax every route until nothing improves.
        loop {
            let mut changed = false;
            for r in &self.ep.routes {
                if closed.contains(&r.route_id) {
                    continue;
                }
                for (a, b) in [(r.zone_a, r.zone_b), (r.zone_b, r.zone_a)] {
                    if let Some(d) = best.get(&a).map(|d| d + r.length)
                        && best.get(&b).is_none_or(|old| d + 1e-6 < *old)
                    {
                        best.insert(b, d);
                        changed = true;
                    }
                }
            }
            if !changed {
                return best;
            }
        }
    }
}

fn has(list: &[String], id: &str) -> bool {
    list.iter().any(|x| x == id)
}

/// No branch has been funded yet.
fn unfunded(obs: &SeatObservation) -> bool {
    let done = obs.research_unlocked.as_deref().unwrap_or_default();
    !["pump", "culture_bench"].iter().any(|id| has(done, id))
}

pub(super) fn slot(obs: &SeatObservation, item: &str) -> Option<u32> {
    obs.agent
        .inventory
        .iter()
        .find(|s| {
            s.quantity > 0.
                && s.item
                    .as_ref()
                    .is_some_and(|i| i.eq_ignore_ascii_case(item))
        })
        .map(|s| s.slot)
}

fn held(obs: &SeatObservation, item: &str) -> usize {
    obs.agent
        .inventory
        .iter()
        .filter(|s| {
            s.quantity > 0.
                && s.item
                    .as_ref()
                    .is_some_and(|i| i.eq_ignore_ascii_case(item))
        })
        .count()
}

pub(super) fn process(obs: &SeatObservation, input: u32) -> Option<Gesture> {
    input::process_options(Some(obs))
        .into_iter()
        .map(|(g, _)| g)
        .find(|g| {
            matches!(g, Gesture::Process { slot, .. } | Gesture::ProcessRecipe { slot, .. }
                if *slot == input)
        })
}

/// Process a held raw sample at home, or fetch one from `site`. `None` while
/// there's nothing to do but wait.
pub(super) fn make(obs: &SeatObservation, home: u32, site: u32, raw: &str) -> Option<Gesture> {
    if let Some(input) = slot(obs, raw) {
        if obs.agent.zone != Some(home) {
            return Some(Gesture::MoveZone(home));
        }
        return process(obs, input);
    }
    if obs.agent.zone != Some(site) {
        return Some(Gesture::MoveZone(site));
    }
    gather(obs, raw)
}

pub(super) fn gather(obs: &SeatObservation, raw: &str) -> Option<Gesture> {
    let node = obs.available_actions.can_gather.iter().find(|g| {
        g.resource_type
            .as_ref()
            .is_some_and(|r| r.eq_ignore_ascii_case(raw))
    })?;
    Some(Gesture::Gather(node.node_id?))
}

pub(super) fn deposit(obs: &SeatObservation, item: &str) -> Option<Gesture> {
    let index = slot(obs, item)?;
    input::deposit_options(Some(obs))
        .into_iter()
        .map(|(g, _)| g)
        .find(|g| matches!(g, Gesture::Deposit { slot, .. } if *slot == index))
}

pub(super) fn select(scientist: u32) -> Gesture {
    Gesture::Controller {
        tool: "select_scientist".into(),
        arguments: json!({ "scientist": scientist }),
    }
}

pub(super) fn supply(lane: &str) -> Gesture {
    Gesture::Controller {
        tool: "standing_order".into(),
        arguments: json!({ "kind": "supply_trip", "lane": lane }),
    }
}

/// A trip for a set number of loads or a full pack, once or until stopped.
fn supply_line(lane: Lane, repeat: bool, loads: Option<usize>) -> Gesture {
    let mut arguments = json!({
        "kind": "supply_trip", "lane": lane.key(), "fill": true, "repeat": repeat,
    });
    if let Some(loads) = loads {
        arguments["loads"] = json!(loads);
    }
    Gesture::Controller {
        tool: "standing_order".into(),
        arguments,
    }
}

/// A commitment the player has made for one scientist.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Job {
    Supply {
        lane: Lane,
        loads: usize,
    },
    Relay,
    /// Wait at home until enough people can hear a call about this zone.
    Gather(u32),
    /// Hold a zone the crew was called to, until this tick.
    Hold(u32, u64),
}

/// A command, and the commitment it leaves behind.
struct Step {
    who: u32,
    gesture: Gesture,
    job: Option<Job>,
}

/// What a player keeps in their head between looks at the desk.
struct Mind {
    jobs: BTreeMap<u32, Job>,
    /// Ticks at which a scientist's job was last found to be waiting.
    waiting: BTreeMap<u32, u64>,
    /// Field controls seen or named in the briefing, and those already used.
    controls: BTreeMap<u32, u32>,
    used: BTreeSet<u32>,
    closed: BTreeSet<u32>,
    flooded: bool,
    /// Scientists whose last order stopped short. They get direct commands.
    stopped: BTreeSet<u32>,
    /// Start ticks of the standing orders under way.
    ordered: BTreeMap<u32, u64>,
    /// Scientists last ordered to bring several loads, and how many.
    filling: BTreeMap<u32, usize>,
    /// The selected scientist's energy at the last look, and whether anyone
    /// has lost a lot of it at once.
    energy: Option<(u32, f64)>,
    hurt: bool,
    /// When someone was last put on a repeating order.
    moved_at: u64,
    /// How long the last single-load trip took, once one has come home.
    trip: Option<f64>,
    events: Vec<String>,
    tank: Option<[f64; 3]>,
    drain: [f64; 3],
    gain: [f64; 3],
    /// The one reserve a player without triage keeps feeding.
    favorite: Option<Lane>,
    /// When the crew was last called together.
    called: Option<u64>,
    /// When the player first wanted to call and too few could hear.
    unheard: Option<u64>,
    /// Each site's thaw level when last read, and its rise per tick.
    thaw: BTreeMap<u32, (u64, f64, f64)>,
    /// Each scientist's exposure when last read.
    gauge: BTreeMap<u32, (u64, f64)>,
    /// How fast exposure climbs on fully active ground, once seen to.
    climb: Option<f64>,
    /// The research this player would fund, on a mission that asks.
    leaning: Option<&'static str>,
    /// The first warning to reach the desk.
    warning: Option<u32>,
    /// Those called in for the landing, and when the count was given.
    summoned: BTreeMap<u32, u64>,
    counted: Option<u64>,
    /// Those the player has picked to signal, the last look at how far from
    /// Nansen everyone was, and who was walking away from it.
    team: Vec<u32>,
    walks: Vec<f64>,
    leaving: BTreeSet<u32>,
}

/// The research that opens with a delivery to each lane.
fn funded_by(lane: Lane) -> Option<&'static str> {
    match lane {
        Heat => Some("pump"),
        Filter => Some("culture_bench"),
        Power => None,
    }
}

impl Mind {
    fn new() -> Self {
        Self {
            jobs: BTreeMap::new(),
            waiting: BTreeMap::new(),
            controls: BTreeMap::new(),
            used: BTreeSet::new(),
            closed: BTreeSet::new(),
            flooded: false,
            stopped: BTreeSet::new(),
            ordered: BTreeMap::new(),
            filling: BTreeMap::new(),
            energy: None,
            hurt: false,
            moved_at: 0,
            trip: None,
            events: Vec::new(),
            tank: None,
            drain: [0.; 3],
            // One gathered load, before the player has seen a delivery land.
            gain: [3.; 3],
            favorite: None,
            called: None,
            unheard: None,
            thaw: BTreeMap::new(),
            gauge: BTreeMap::new(),
            climb: None,
            leaning: None,
            warning: None,
            summoned: BTreeMap::new(),
            counted: None,
            team: Vec::new(),
            walks: Vec::new(),
            leaving: BTreeSet::new(),
        }
    }

    fn learn(&mut self, seen: &Seen) {
        let obs = seen.obs;
        let now = Lane::ALL.map(|l| seen.tank(l).0);
        if matches!(seen.kind, "conflicting_reports" | "station_receipts") {
            self.warning = self.warning.or_else(|| guide::warning(obs));
        }
        if let Some(before) = self.tank {
            for i in 0..3 {
                let change = now[i] - before[i];
                if change < 0. {
                    self.drain[i] = -change;
                } else if change > 0.5 {
                    self.gain[i] = change;
                }
            }
        }
        self.tank = Some(now);
        let home = Some(seen.home());
        let over = |z: &SeatZoneView| z.zone_id == home && z.has_leviathan == Some(true);
        if seen.kind == "field_emergency" && !obs.world.iter().any(over) {
            self.called = None;
        }
        for z in &obs.world {
            let (Some(id), Some(level)) = (z.zone_id, z.thaw_level) else {
                continue;
            };
            let read = self.thaw.entry(id).or_insert((obs.tick, level, 0.));
            if obs.tick >= read.0 + 30 {
                *read = (
                    obs.tick,
                    level,
                    (level - read.1) / (obs.tick - read.0) as f64,
                );
            }
        }
        for c in &obs.controlled_scientists {
            let Some(level) = c.exposure else { continue };
            let was = self.gauge.insert(c.scientist, (obs.tick, level));
            if let (Some((tick, before)), Some(activity)) = (was, seen.activity(c.zone))
                && obs.tick > tick
                && level > before
                && activity > 0.05
            {
                let rate = (level - before) / (obs.tick - tick) as f64 / activity;
                self.climb = Some(self.climb.map_or(rate, |r| r.max(rate)));
            }
        }
        let own = (obs.agent.id, obs.agent.energy);
        self.hurt |= self
            .energy
            .is_some_and(|(id, before)| id == own.0 && before - own.1 > STRUCK);
        self.energy = Some(own);
        for r in &obs.visible_routes {
            if let Some(id) = r.route_id {
                if r.traversable {
                    self.closed.remove(&id);
                } else {
                    self.flooded |= seen
                        .ep
                        .routes
                        .iter()
                        .any(|e| e.route_id == id && e.initial_traversable);
                    self.closed.insert(id);
                }
            }
        }
        for c in &obs.available_actions.can_interact {
            self.controls.insert(c.interaction_id, c.zone_id);
        }
        let orders: BTreeMap<_, _> = obs
            .orders
            .iter()
            .map(|o| (o.scientist, o.started_tick))
            .collect();
        let refused = obs.events != self.events
            && obs
                .events
                .last()
                .is_some_and(|e| e.starts_with("Order stopped"));
        let over = self.ordered.iter().filter(|(k, _)| !orders.contains_key(k));
        for (k, started) in over {
            if refused {
                self.stopped.insert(*k);
            } else {
                self.stopped.remove(k);
                if self.filling.contains_key(k) {
                    continue;
                }
                let took = obs.tick - started;
                self.trip = Some(took as f64);
            }
        }
        self.ordered = orders;
        self.events = obs.events.clone();
        for (k, (now, old)) in seen.walks.iter().zip(&self.walks).enumerate() {
            if now > old {
                self.leaving.insert(k as u32);
            } else if now < old || *now == 0. {
                self.leaving.remove(&(k as u32));
            }
        }
        self.walks.clear();
        self.walks.extend_from_slice(seen.walks);
        if let Some(due) = seen.landing
            && self.team.is_empty()
            && obs.tick + campaign::WARNING >= due.tick
        {
            // Whoever would be back soonest.
            let mut mates: Vec<u32> = (0..seen.walks.len() as u32)
                .filter(|k| *k != obs.agent.id)
                .collect();
            mates.sort_by(|a, b| {
                self.back(seen, *a, true)
                    .total_cmp(&self.back(seen, *b, true))
            });
            mates.truncate(due.signals as usize - 1);
            self.team = mates;
        }
        let me = obs.agent.id;
        self.waiting.remove(&me);
        if let Some(&job) = self.jobs.get(&me)
            && seen.free().contains(&me)
            && self.step(seen, job, &Style::REFERENCE).is_none()
        {
            self.waiting.insert(me, obs.tick);
            let over = match job {
                Job::Gather(zone) | Job::Hold(zone, _) => {
                    let gone = obs
                        .world
                        .iter()
                        .any(|z| z.zone_id == Some(zone) && z.has_leviathan == Some(false));
                    gone || matches!(job, Job::Hold(_, until) if obs.tick >= until)
                }
                _ => false,
            };
            if over {
                self.jobs.remove(&me);
            }
        }
    }

    /// How long until the thaw takes a lane's nearest open source, when that
    /// is before the shift ends. The map shows the same time.
    fn melts_in(&self, seen: &Seen, lane: Lane, style: &Style) -> Option<f64> {
        let site = self.site(seen, lane, style)?;
        let zone = seen.obs.world.iter().find(|z| z.zone_id == Some(site))?;
        let mark = zone
            .resources
            .iter()
            .filter(|n| n.accessible && n.resource_type.as_deref() == Some(lane.raw()))
            .find_map(|n| n.melts_at_thaw)?;
        let rise = self.thaw.get(&site)?.2;
        let left = (mark - zone.thaw_level?) / rise.max(1e-12);
        (left > 0. && left < seen.left()).then_some(left)
    }

    /// Loads still worth fetching from a source that is about to go. `None`
    /// once it is too late to walk there.
    fn hurry(&self, seen: &Seen, lane: Lane, style: &Style) -> Option<usize> {
        if style.skip == Some(Idea::Melting) {
            return None;
        }
        let i = lane as usize;
        let walk = self.trip.unwrap_or(300.) / 2.;
        // The briefing warns when a trail will shut for good. Bank fuel
        // alongside Kepler while there is still time to get a load home.
        let before_snow = seen.kind == "research_fieldwork"
            && lane == Power
            && style.wary
            && style.skip != Some(Idea::Forecast)
            && seen.record.opened
            && seen.closures.iter().any(|&(_, shut, clear)| {
                seen.ep.max_ticks.is_some_and(|end| clear > end)
                    && shut.saturating_sub(seen.obs.tick) as f64 > 2. * walk
            });
        if !before_snow {
            self.melts_in(seen, lane, style).filter(|t| *t > walk)?;
        }
        let owed: f64 = (seen.obs.scenario_item_progress.iter().flatten())
            .filter(|g| g.item.observation_id() == lane.good())
            .map(|g| f64::from(g.required) - f64::from(g.delivered))
            .sum();
        let (level, max) = seen.tank(lane);
        let short = (self.drain[i] * seen.left() + LOW * max - level).min(max - level);
        let want = (owed.max(short) / self.gain[i].max(0.1)).ceil().max(0.) as usize;
        let coming = self.loads(seen)[i];
        (want > coming).then(|| want - coming)
    }

    /// Trips already heading for each reserve.
    fn loads(&self, seen: &Seen) -> [usize; 3] {
        Lane::ALL.map(|lane| {
            let slots = seen.obs.agent.inventory.len();
            let ordered: usize = seen
                .obs
                .orders
                .iter()
                .filter(|o| o.description.starts_with(lane.order()))
                .map(|o| self.filling.get(&o.scientist).map_or(1, |n| slots.min(*n)))
                .sum();
            let carried: usize = self
                .jobs
                .iter()
                .filter(|(k, _)| seen.obs.orders.iter().all(|o| o.scientist != **k))
                .filter_map(|(_, j)| match j {
                    Job::Supply { lane: l, loads } if *l == lane => Some(*loads),
                    _ => None,
                })
                .sum();
            // Companions keep their reserves supplied for the whole shift.
            let crew = seen
                .roles
                .iter()
                .any(|(_, keys)| keys.contains(&lane.key()));
            ordered + carried + usize::from(crew)
        })
    }

    /// Reserves that want another trip, most urgent first.
    fn needs(&self, seen: &Seen, style: &Style) -> Vec<Lane> {
        let loads = self.loads(seen);
        // Once a trip is in, compare its duration with the clock. If a
        // detour would leave too few short runs, finish the heat order.
        if seen.kind == "night_shift"
            && style.wary
            && style.skip != Some(Idea::Triage)
            && loads[Heat as usize] == 0
            && let Some(left) = seen.shipment(Heat).filter(|&n| n > 0)
            && let Some(trip) = self.trip
            && seen.left() < (left + 1) as f64 * trip
        {
            return vec![Heat];
        }
        let signal = seen.awaits_leviathan() && style.skip != Some(Idea::Repel);
        let mut rows = Vec::new();
        for lane in Lane::ALL {
            let i = lane as usize;
            if self.hurry(seen, lane, style).is_some() {
                rows.push((-1., lane));
                continue;
            }
            let (level, max) = seen.tank(lane);
            // The haulers bring full packs from opposite ends of the basin.
            // Let them cover their lanes unless a reserve is actually low.
            if seen.landing.is_some() && lane != Heat && level >= LOW * max {
                continue;
            }
            // A quota must not switch the one-reserve player to another lane.
            if seen.kind == "night_shift"
                && style.skip == Some(Idea::Triage)
                && self.favorite.is_some_and(|first| first != lane)
            {
                continue;
            }
            let goal = guide::missing(seen.obs, lane.good()) && loads[i] == 0;
            // Full tanks are what lets a crew wait for a leviathan to leave.
            let stock = seen.kind == "field_emergency" && style.keep.is_some();
            let keep = style.keep.unwrap_or(LOW);
            let floor = (if stock { keep.max(0.7) } else { keep }) * max;
            // A novice waits for the amber light. Everyone else looks ahead.
            let ahead = if style.keep.is_some() {
                self.drain[i] * seen.left()
            } else {
                0.
            };
            let level = level + loads[i] as f64 * self.gain[i];
            let mut low = level - ahead < floor && max > 0. && seen.left() > 0.;
            // The briefing gives the player heat. The rest have someone on them.
            low &= !stock || lane == Heat || level < LOW * max;
            // Topping up past the brim is wasted.
            low &= level + self.gain[i] <= max;
            // The briefing asks for hands at the station until it's answered.
            low &= !signal || seen.landing.is_some();
            low &= style.skip != Some(Idea::Triage) || self.favorite.is_none_or(|f| f == lane);
            if style.skip == Some(Idea::ArriveEarly)
                && lane == Filter
                && seen.obs.tick < seen.ep.max_ticks.unwrap_or_default() / 3
            {
                continue;
            }
            if seen.kind == "far_shore"
                && ((lane == Power && !seen.record.crossings[0])
                    || (lane == Filter && (!seen.record.crossings[1] || signal)))
            {
                continue;
            }
            if self.leaning.is_some() {
                if self.site(seen, lane, style).is_none() {
                    continue;
                }
                // The delivery that funds the branch comes first.
                // A novice sets out for it and is asked to choose at the door.
                let funds = funded_by(lane).is_some_and(|n| {
                    has(&seen.obs.research_chosen, n) || !style.wary && self.leaning == Some(n)
                });
                if funds && unfunded(seen.obs) && loads[i] == 0 {
                    rows.push((-1., lane));
                    continue;
                }
            }
            if goal || low {
                let runs_low = (level - LOW * max) / self.drain[i].max(1e-9);
                // An unmet shipment ranks with a reserve that has some time.
                let rank = if goal { runs_low.min(600.) } else { runs_low };
                rows.push((rank, lane));
            }
        }
        // Once the trail is open, two carry the fuel home sooner than Kepler.
        if self.leaning.is_some()
            && rows.is_empty()
            && guide::missing(seen.obs, Power.good())
            && loads[Power as usize] < 2
            && self.site(seen, Power, style).is_some()
        {
            rows.push((0., Power));
        }
        rows.sort_by(|a, b| a.0.total_cmp(&b.0));
        rows.into_iter().map(|(_, lane)| lane).collect()
    }

    /// Where to walk for a lane's raw material: the best open source, then a
    /// control that may open one, then ground that may thaw, then the unknown.
    fn site(&self, seen: &Seen, lane: Lane, style: &Style) -> Option<u32> {
        let from = seen.obs.agent.zone?;
        let near = seen.distances(from, &self.closed);
        let back = seen.distances(seen.home(), &self.closed);
        let nodes = |open: bool| {
            seen.obs
                .known_nodes
                .iter()
                .filter(move |n| {
                    n.resource_type
                        .as_deref()
                        .is_some_and(|r| r.eq_ignore_ascii_case(lane.raw()))
                        && n.accessible == open
                        && n.quantity >= 1.
                })
                .filter_map(|n| n.zone)
                .filter(|z| !self.rests(seen, lane, style, *z))
        };
        let best = |zones: &mut dyn Iterator<Item = u32>| {
            zones
                .filter_map(|z| Some((near.get(&z)? + back.get(&z)?, z)))
                .min_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)))
                .map(|(_, z)| z)
        };
        if seen.kind == "far_shore" {
            return Some([basin::RIME, basin::GLASS, basin::MELTWATER][lane as usize]);
        }
        if style.far && lane == Power {
            let far = |z: &u32| back.get(z).copied().unwrap_or(0.);
            return nodes(true).max_by(|a, b| far(a).total_cmp(&far(b)));
        }
        // Every living patch is on the map. If none has any to spare, wait.
        if lane == Filter && !seen.seeds.is_empty() {
            return best(&mut nodes(true));
        }
        // A shut trail opens for a control, never for waiting beside one.
        if self.leaning.is_some() {
            return best(&mut nodes(true));
        }
        best(&mut nodes(true))
            .or_else(|| best(&mut self.unused().map(|(_, z)| z)))
            .or_else(|| best(&mut nodes(false)))
            .or_else(|| best(&mut seen.obs.unseen_zones.iter().copied()))
    }

    /// Ground the mission wants clean. Each harvest there pollutes it, so once
    /// the shipment is in, it's left alone.
    fn resting(&self, seen: &Seen, lane: Lane, style: &Style) -> Option<u32> {
        if style.skip == Some(Idea::CleanAir) || guide::missing(seen.obs, lane.good()) {
            return None;
        }
        seen.ep
            .scenario_goal_groups
            .iter()
            .flat_map(|g| &g.goals)
            .find_map(|g| match g {
                Goal::CleanZonePollution { zone_id, .. } => Some(*zone_id),
                _ => None,
            })
    }

    /// Whether to leave a site alone: it must stay clean, or another harvest
    /// would take what seeds its neighbors.
    fn rests(&self, seen: &Seen, lane: Lane, style: &Style, zone: u32) -> bool {
        self.resting(seen, lane, style) == Some(zone)
            || lane == Filter
                && seen.seeds.contains_key(&zone)
                && self.spare(seen, style, zone) == 0
    }

    /// How many loads a living patch can give and still seed its neighbors.
    /// Nobody needs the seed once this patch can finish the shipment.
    fn spare(&self, seen: &Seen, style: &Style, zone: u32) -> usize {
        let there = seen
            .obs
            .known_nodes
            .iter()
            .find(|n| n.zone == Some(zone) && n.resource_type.as_deref() == Some(Filter.raw()))
            .map_or(0., |n| n.quantity);
        let all = (there / HARVEST + 0.01) as usize;
        let last = seen.shipment(Filter).is_some_and(|left| left <= all);
        if style.skip == Some(Idea::LeaveSeed) || last {
            return all;
        }
        let keep = seen.seeds.get(&zone).copied().unwrap_or_default();
        ((there - keep).max(0.) / HARVEST + 0.01) as usize
    }

    /// The living patch an order goes to: the nearest with anything in it.
    fn ordered_patch(&self, seen: &Seen) -> Option<u32> {
        let from = seen.distances(seen.home(), &self.closed);
        seen.obs
            .known_nodes
            .iter()
            .filter(|n| n.quantity >= 1. && n.resource_type.as_deref() == Some(Filter.raw()))
            .filter_map(|n| Some((from.get(&n.zone?)?, n.zone?)))
            .min_by(|a, b| a.0.total_cmp(b.0))
            .map(|(_, zone)| zone)
    }

    /// Whether an order for this many loads, which takes whatever is there,
    /// would leave its patch the seed.
    fn spares(&self, seen: &Seen, style: &Style, loads: usize) -> bool {
        seen.seeds.is_empty()
            || self
                .ordered_patch(seen)
                .is_some_and(|zone| self.spare(seen, style, zone) >= loads)
    }

    /// How many loads to fetch from a living patch. The far one goes on growing
    /// while someone walks there, so they fill the pack and count on arrival.
    fn thinning(&self, seen: &Seen, style: &Style) -> usize {
        let slots = seen.obs.agent.inventory.len();
        let site = self.site(seen, Filter, style);
        let most = match site {
            Some(zone) if site == self.ordered_patch(seen) => self.spare(seen, style, zone),
            _ => slots,
        };
        let left = seen.shipment(Filter).filter(|n| *n > 0);
        most.min(left.unwrap_or(slots)).clamp(1, slots)
    }

    fn unused(&self) -> impl Iterator<Item = (u32, u32)> {
        self.controls
            .iter()
            .filter(|(id, _)| !self.used.contains(id))
            .map(|(id, z)| (*id, *z))
    }

    /// The selected scientist's next command for a job. `None` means wait.
    fn step(&self, seen: &Seen, job: Job, style: &Style) -> Option<Gesture> {
        let obs = seen.obs;
        let (here, home) = (obs.agent.zone?, seen.home());
        match job {
            Job::Gather(_) => (home != here).then_some(Gesture::MoveZone(home)),
            Job::Hold(zone, _) => (zone != here).then_some(Gesture::MoveZone(zone)),
            Job::Supply { lane, loads } => {
                let raws = held(obs, lane.raw());
                let goods = held(obs, lane.good());
                let free = obs.agent.inventory.iter().any(|s| s.item.is_none());
                if here == home {
                    if goods > 0 {
                        if style.skip == Some(Idea::Deliver) {
                            return None;
                        }
                        return deposit(obs, lane.good());
                    }
                    if style.far && lane == Power && raws > 1 {
                        return Some(supply_line(lane, false, Some(raws)));
                    }
                    if let Some(input) = slot(obs, lane.raw()) {
                        return process(obs, input);
                    }
                }
                let resting = self.resting(seen, lane, style);
                let bad =
                    here != home && self.safe(seen, obs.agent.id, Some(here), style) == Some(0);
                if bad && raws + goods == 0 {
                    return Some(Gesture::MoveZone(home));
                }
                let far = style.far && lane == Power;
                let more = raws + goods < loads
                    && free
                    && !self.rests(seen, lane, style, here)
                    && !bad
                    && (!far || self.site(seen, lane, style) == Some(here));
                if more && let Some(g) = gather(obs, lane.raw()) {
                    if far && let Gesture::Gather(node) = g {
                        return Some(Gesture::Controller {
                            tool: "standing_order".into(),
                            arguments: json!({ "kind": "gather", "node_id": node }),
                        });
                    }
                    return Some(g);
                }
                if raws + goods > 0 {
                    return (here != home).then_some(Gesture::MoveZone(home));
                }
                // An order needs a source in this scientist's own sight.
                let visible = resting.is_none()
                    && (lane != Filter || self.spares(seen, style, loads))
                    && obs.known_nodes.iter().any(|n| {
                        n.known_at_tick == obs.tick
                            && n.accessible
                            && n.quantity >= 1.
                            && n.resource_type.as_deref() == Some(lane.raw())
                    });
                let full = loads >= obs.agent.inventory.len();
                if (loads == 1
                    || full
                    || seen.kind == "one_more_reading"
                    || seen.ep.exposure.is_some()
                    || !seen.seeds.is_empty())
                    && visible
                    && !far
                    && !self.stopped.contains(&obs.agent.id)
                    && style.skip != Some(Idea::Deliver)
                {
                    return Some(if loads > 1 {
                        // Night shift offers a full pack through the repeating order.
                        let repeat = seen.kind == "night_shift" && seen.shipment(Heat).is_some();
                        supply_line(lane, repeat, (!full).then_some(loads))
                    } else {
                        supply(lane.key())
                    });
                }
                let site = self.site(seen, lane, style)?;
                (site != here).then_some(Gesture::MoveZone(site))
            }
            Job::Relay => {
                let site = seen.far_heat()?;
                if slot(obs, "ceramic").is_none() {
                    return make(obs, home, home, "obsidian");
                }
                if here != site {
                    return Some(Gesture::MoveZone(site));
                }
                let build = obs.available_actions.can_build.as_ref()?;
                build
                    .buildable
                    .iter()
                    .any(|b| b.structure_type == "CommRelay" && b.can_afford && b.unlocked)
                    .then(|| Gesture::Build {
                        structure_type: "CommRelay".into(),
                        x: build.position.x,
                        y: build.position.y,
                    })
            }
        }
    }

    /// Check the station log, cover the isolated person's reserve and
    /// otherwise help with the largest shipment. The alternative is to
    /// take every raw load after the first warning, without filing.
    fn reports(&self, seen: &Seen, style: &Style) -> Option<Step> {
        let obs = seen.obs;
        let who = obs.agent.id;
        let step = |gesture| {
            Some(Step {
                who,
                gesture,
                job: None,
            })
        };
        if style.name == "take-loads" {
            return if self.warning.is_some()
                && obs.orders.is_empty()
                && !input::in_flight(Some(obs))
            {
                step(Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: if seen.record.hand_over {
                        json!({"kind":"work_bench"})
                    } else {
                        json!({"kind":"hand_over", "on":true})
                    },
                })
            } else {
                None
            };
        }
        let target = if style.name == "first-warning" {
            self.warning
        } else {
            // Recorded only from the player's public log and gauge readings.
            seen.record
                .doubts
                .iter()
                .find(|d| {
                    d.about != who && matches!(d.what, super::record::Doubted::Delivery { .. })
                })
                .map(|d| d.about)
        };
        if style.skip != Some(Idea::Quarantine)
            && seen.record.filings.is_empty()
            && let Some(id) = target
        {
            let away = obs.agent.zone? != seen.home();
            // Let the order finish the current walk. Cancelling it on
            // the trail would leave us waiting there for an arrival.
            if obs
                .agent
                .location
                .as_ref()
                .is_some_and(|l| l.kind == "on_route")
            {
                return None;
            }
            if !obs.orders.is_empty() && away {
                return step(Gesture::Controller {
                    tool: "cancel_order".into(),
                    arguments: json!({}),
                });
            }
            if input::in_flight(Some(obs)) {
                return None;
            }
            if away {
                return step(Gesture::MoveZone(seen.home()));
            }
            if obs
                .available_actions
                .can_quarantine
                .as_ref()
                .and_then(|q| q["targets"].as_array())
                .is_some_and(|t| t.iter().any(|v| v == id))
            {
                return step(Gesture::Quarantine(id));
            }
        }
        if !seen.free().contains(&who) {
            return None;
        }
        let amount = |l: Lane| seen.tank(l).0;
        let low = Lane::ALL
            .into_iter()
            .min_by(|&a, &b| amount(a).total_cmp(&amount(b)))?;
        let isolated = seen.record.filings.last().map(|&(id, _)| match id {
            1 => Power,
            2 => Filter,
            _ => Heat,
        });
        let top_up = if style.pack {
            55.
        } else if style.wary {
            48.
        } else {
            40.
        };
        let choice = if amount(low) < 18. {
            low
        } else if let Some(lane) = isolated.filter(|&l| amount(l) < top_up) {
            lane
        } else if amount(Heat) < 25. && seen.left() > 450. {
            Heat
        } else if style.wary
            && isolated.is_none()
            && seen.shipment(Power) == Some(1)
            && seen
                .shipment(Filter)
                .is_some_and(|n| n <= obs.agent.inventory.len())
        {
            // Leave the last filter pack to Margulis. Check fuel before
            // returning to work on the emptiest reserve.
            Power
        } else {
            let lane = Lane::ALL.into_iter().max_by_key(|&l| seen.shipment(l))?;
            if seen.shipment(lane) == Some(0) {
                if amount(low) > top_up {
                    return None;
                }
                if style.pack && isolated.is_none() {
                    // Once the shipments are in, an experienced player
                    // compares time to empty, not just the gauge levels.
                    let lasts = |l: Lane| amount(l) / self.drain[l as usize].max(1e-9);
                    Lane::ALL
                        .into_iter()
                        .min_by(|&a, &b| lasts(a).total_cmp(&lasts(b)))?
                } else {
                    low
                }
            } else {
                lane
            }
        };
        let carrying = Lane::ALL
            .into_iter()
            .find(|l| guide::cargo(obs, l.raw()) || guide::cargo(obs, l.good()));
        // Come back a load early around the halfway mark to compare
        // receipts before committing to another full trip.
        let lane = carrying.unwrap_or(choice);
        let check = style.wary
            && lane == Filter
            && isolated.is_none()
            && seen.shipment(Filter).is_some_and(|n| (8..=12).contains(&n));
        step(supply_line(lane, false, check.then_some(3)))
    }

    /// Use the public manifest to send Fourier where a fourth pack helps
    /// most. Everyone else stays on their assigned supply line.
    fn send_home(&self, seen: &Seen, style: &Style) -> Option<Step> {
        let obs = seen.obs;
        let who = obs.agent.id;
        let cargo = crate::seat::hud::hold_counts(obs);
        let owed = |name: &str| {
            cargo
                .iter()
                .find(|(good, ..)| good == name)
                .map_or(0, |(_, loaded, need)| need.saturating_sub(*loaded))
        };
        let solo = style.name.starts_with("ice-solo") || style.name == "expert";
        let active = obs.orders.iter().find(|o| o.scientist == who);
        if seen.treated(who) || active.is_some_and(|o| o.description.starts_with("Treat ")) {
            return None;
        }
        if owed("Frostglass") == 0
            && (seen.turning().is_some() || self.worn(seen, &[who]).is_some())
        {
            return Some(Step {
                who,
                gesture: Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: json!({"kind":"treat", "target":who}),
                },
                job: None,
            });
        }
        let mut arguments = if owed("Frostglass") > 0 {
            if active.is_some() || seen.record.dispatched {
                return None;
            }
            if solo {
                json!({"kind":"supply_trip","lane":"ice","fill":true,"repeat":true})
            } else {
                json!({"kind":"supply_trip","lane":"ice","fill":true,"loads":2,"crew_ice":true})
            }
        } else {
            let need = |lane: Lane| owed(["Heat", "Fuel", "Filters"][lane as usize]);
            let lane = Lane::ALL
                .into_iter()
                .min_by_key(|&lane| {
                    let tank = seen.tank(lane).0;
                    (tank >= 9., need(lane) == 0, (tank * 100.) as i64)
                })
                .unwrap();
            if !seen.free().contains(&who)
                || (Lane::ALL.into_iter().all(|l| need(l) == 0)
                    && seen.tank(lane).0 >= LOW * seen.tank(lane).1)
            {
                return None;
            }
            // Take smaller packs for a partial shipment. Another four-load
            // trip can leave time for only one of the two goods.
            let mut trip = json!({"kind":"supply_trip","lane":lane.key(),"fill":true});
            if cargo
                .iter()
                .any(|(good, _, need)| good == "Fuel" && *need <= 16)
            {
                trip["loads"] = json!(3);
            }
            trip
        };
        if style.name != "tanks-first" {
            let first = style.skip == Some(Idea::SplitCargo) || style.name == "hold-first";
            arguments["hold_above"] = json!(if first { 0 } else { 35 });
        }
        Some(Step {
            who,
            gesture: Gesture::Controller {
                tool: "standing_order".into(),
                arguments,
            },
            job: None,
        })
    }

    /// Work through the dry spells, or take the bench to the samples. The
    /// return trip takes about 180 ticks plus 45 for each load dug.
    fn cut_road(&self, seen: &Seen, style: &Style) -> Step {
        let who = seen.obs.agent.id;
        let tick = seen.obs.tick;
        // Two three-load trips on the short trail can cover twelve filters.
        // On a larger shipment the expert invests in the field station.
        let long_haul = seen
            .obs
            .scenario_item_progress
            .iter()
            .flatten()
            .any(|g| g.item.observation_id() == Filter.good() && g.required > 12);
        let station =
            style.name.starts_with("field-bench") || (style.name == "expert" && long_haul);
        let cells = seen.shipment(Heat).unwrap_or_default();
        let filters = seen.shipment(Filter).unwrap_or_default();
        let supply_once = |lane: Lane, loads: usize| {
            let mut gesture = supply_line(lane, false, Some(loads));
            if style.skip != Some(Idea::Handoff)
                && let Gesture::Controller { arguments, .. } = &mut gesture
            {
                arguments["hand"] = json!([2, 3]);
            }
            gesture
        };
        let wet = seen
            .closures
            .iter()
            .any(|&(_, start, end)| tick < end && start < tick + 330);
        let gesture = if station && self.favorite.is_none() {
            supply("thermal")
        } else if station && !seen.record.station {
            Gesture::Controller {
                tool: "standing_order".into(),
                arguments: json!({"kind": "build_station", "zone": 135}),
            }
        } else if filters == 0 || seen.tank(Heat).0 < 9. || (!station && cells > 0 && wet) {
            supply_once(Heat, if filters == 0 { cells.clamp(1, 4) } else { 2 })
        } else {
            supply_once(Filter, if station { 4 } else { 3 })
        };
        Step {
            who,
            gesture,
            job: None,
        }
    }

    /// The next command, or `None` when there's nothing worth doing.
    /// The shelf is a second trip if the glass is still at Nansen when
    /// the relay goes up. Compare that with packing a repair kit first.
    fn aftershock(&self, seen: &Seen, style: &Style) -> Option<Gesture> {
        let obs = seen.obs;
        let home = seen.ep.outpost.zone_id;
        let relay = obs.scenario_structure_health_progress.as_ref()?.first()?;
        let build = || Gesture::Controller {
            tool: "standing_order".into(),
            arguments: json!({"kind":"build_relay"}),
        };
        if !relay.present && style.name.starts_with("relay-first") {
            return Some(build());
        }
        if guide::missing(obs, "ceramic") {
            return deposit(obs, "ceramic").or_else(|| make(obs, home, home, "obsidian"));
        }
        if (!relay.present || relay.health_fraction < relay.required_fraction)
            && style.skip != Some(Idea::Repair)
        {
            if slot(obs, "glass").is_none() {
                return make(obs, home, 135, "silica");
            }
            if relay.present {
                if obs.agent.zone != Some(relay.zone_id) {
                    return Some(Gesture::MoveZone(relay.zone_id));
                }
                let target = obs.available_actions.can_repair.first()?;
                return Some(Gesture::Repair(target.structure_id));
            }
        }
        if !relay.present {
            return Some(build());
        }
        // Walk back from the repairs before launching round trips. Once the
        // required fuel is in, a cautious player builds a reserve for dawn.
        if obs.agent.zone != Some(home) {
            return Some(Gesture::MoveZone(home));
        }
        let (power, capacity) = seen.tank(Power);
        let extra = style
            .keep
            .is_some_and(|keep| power - seen.left() * self.drain[Power as usize] < keep * capacity)
            && obs
                .known_nodes
                .iter()
                .any(|node| node.zone == Some(121) && node.quantity >= 1.);
        (guide::missing(obs, "FuelRod") || extra).then(|| supply("power"))
    }

    /// Who to isolate on The other channel. A delivery that lowered a reserve
    /// is the evidence, from the player's own log and gauges. The first-warning
    /// player takes the first call as proof.
    fn suspect(&self, seen: &Seen, style: &Style) -> Option<u32> {
        if seen.kind != "station_receipts" {
            return None;
        }
        let filed = |id: &u32| seen.record.filings.iter().any(|(who, _)| who == id);
        if style.name == "first-warning" {
            return self.warning.filter(|id| !filed(id));
        }
        (seen.record.doubts.iter())
            .filter(|d| matches!(d.what, super::record::Doubted::Delivery { .. }))
            .map(|d| d.about)
            .find(|id| !filed(id))
    }

    fn plan(&self, seen: &Seen, style: &Style) -> Option<Step> {
        let obs = seen.obs;
        let me = obs.agent.id;
        let free = seen.free();
        let free: Vec<u32> = free.into_iter().filter(|k| !seen.treated(*k)).collect();
        let act = |who: u32, gesture: Option<Gesture>, job: Option<Job>| {
            Some(Step {
                who,
                gesture: if who == me { gesture? } else { select(who) },
                job,
            })
        };
        if seen.kind == "aftershock" {
            return free
                .contains(&me)
                .then(|| self.aftershock(seen, style))
                .flatten()
                .and_then(|g| act(me, Some(g), None));
        }
        let job_of = |k: u32| self.jobs.get(&k).copied();
        if seen.kind == "far_shore" {
            return self.shore(seen, style, &free);
        }
        if seen.kind == "seed_reserve" {
            return free
                .contains(&me)
                .then(|| self.reserve(seen, style))
                .flatten();
        }
        if seen.kind == "conflicting_reports" {
            return self.reports(seen, style);
        }
        if seen.kind == "send_home" {
            return self.send_home(seen, style);
        }
        if seen.kind == "cold_chain" && style.skip != Some(Idea::Handoff) {
            let cache = matches!(style.name, "cache" | "cache-quick");
            let react = (style.react.1 * seen.pace).ceil() as u64;
            let gesture = super::cold_chain::plan(obs, cache, react)?;
            return act(me, Some(gesture), None);
        }
        if seen.kind == "cut_road" {
            return free.contains(&me).then(|| self.cut_road(seen, style));
        }
        if seen.kind == "reconnect_expedition" {
            return self.reconnect(seen, style);
        }
        if seen.kind == "field_emergency"
            && let Some(step) = self.overhead(seen, style)
        {
            return step;
        }
        if let Some(due) = seen.landing {
            if let Some(step) = self.muster(seen, style, due) {
                return step;
            }
        } else if let Some(step) = self.call(seen, style) {
            return Some(step);
        }

        if style.skip != Some(Idea::Repel) && !seen.record.repelled && seen.landing.is_none() {
            let beast = |zone: u32| {
                obs.world
                    .iter()
                    .any(|z| z.zone_id == Some(zone) && z.has_leviathan == Some(true))
            };
            for &k in &free {
                let Some(zone) = seen.zone_of(k).filter(|z| beast(*z)) else {
                    continue;
                };
                if seen.record.responders.contains(&k)
                    || (k == me && input::repel_zone(&obs.available_actions).is_none())
                {
                    continue;
                }
                return act(k, Some(Gesture::Repel(zone)), job_of(k));
            }
        }
        if style.skip != Some(Idea::Quarantine)
            && !(obs.controlled_scientists.iter()).any(|c| c.action == "quarantine")
            && let Some(suspect) = self.suspect(seen, style)
        {
            let filing = |k: u32| {
                k != suspect
                    && seen.zone_of(k) == Some(seen.home())
                    && (k != me
                        || obs
                            .available_actions
                            .can_quarantine
                            .as_ref()
                            .and_then(|q| q["targets"].as_array())
                            .is_some_and(|t| t.iter().any(|v| v == suspect)))
            };
            // Anyone at the station will do. The order they were on can wait.
            let here = (obs.controlled_scientists.iter().map(|c| c.scientist))
                .filter(|k| filing(*k))
                .min_by_key(|k| (!free.contains(k), *k != me));
            if let Some(k) = here {
                return act(k, Some(Gesture::Quarantine(suspect)), job_of(k));
            }
        }
        // Nobody stays in the green once it has begun to turn them, or stands
        // there with no more to dig.
        if style.skip != Some(Idea::Gauge) {
            let out = obs.controlled_scientists.iter().find(|c| {
                let k = c.scientist;
                let green = c.zone.filter(|z| *z != seen.home());
                let turned = (c.corruption_phase.as_deref())
                    .is_some_and(|p| p != "clean" && p != "assimilated");
                let idle = free.contains(&k) && self.safe(seen, k, green, style) == Some(0);
                seen.activity(green).is_some_and(|a| a > CLEAN) && (turned || idle)
            });
            if let Some(c) = out {
                let home = Gesture::MoveZone(seen.home());
                return act(c.scientist, Some(home), job_of(c.scientist));
            }
        }
        if !matches!(style.skip, Some(Idea::Gauge | Idea::Treat))
            && let Some(patient) = seen.turning().or_else(|| self.worn(seen, &free))
            && let Some(&k) = free
                .iter()
                .filter(|k| seen.zone_of(**k) == Some(seen.home()))
                .max_by_key(|k| (**k != patient, **k == me))
        {
            let gesture = Gesture::Controller {
                tool: "standing_order".into(),
                arguments: json!({ "kind": "treat", "target": patient }),
            };
            return act(k, Some(gesture), None);
        }
        if style.skip == Some(Idea::Detour) && self.flooded {
            return None;
        }
        if let Some(step) = self.research(seen, style, &free) {
            return Some(step);
        }
        if style.skip != Some(Idea::Interact)
            && free.contains(&me)
            && let Some(c) = obs
                .available_actions
                .can_interact
                .iter()
                .find(|c| c.available && !self.used.contains(&c.interaction_id))
        {
            return act(me, Some(Gesture::Interact(c.interaction_id)), job_of(me));
        }
        let supplied = !Lane::ALL.iter().any(|l| guide::missing(obs, l.good()));
        if style.lines
            && obs.controlled_scientists.len() > 1
            && supplied
            && seen.only_survival()
            && seen.ep.exposure.is_none()
        {
            return self.manage(seen, style);
        }
        for &k in &free {
            let Some(job) = job_of(k) else { continue };
            if k == me {
                if let Some(g) = self.step(seen, job, style) {
                    let last = matches!(g, Gesture::Deposit { .. })
                        && matches!(job, Job::Supply { lane, .. }
                            if held(obs, lane.raw()) + held(obs, lane.good()) <= 1);
                    let ordered = matches!(g, Gesture::Controller { .. });
                    return act(k, Some(g), (!last && !ordered).then_some(job));
                }
            } else if self.waiting.get(&k).is_none_or(|t| obs.tick >= t + 30) {
                return act(k, None, Some(job));
            }
        }
        // Everyone below has no commitment yet.
        let open: Vec<u32> = free.into_iter().filter(|k| job_of(*k).is_none()).collect();
        let begin = |k: u32, job: Job| {
            if k != me {
                return act(k, None, Some(job));
            }
            let g = self.step(seen, job, style)?;
            let ordered = matches!(g, Gesture::Controller { .. });
            act(k, Some(g), (!ordered).then_some(job))
        };
        // Cargo already packed comes before a new errand.
        if open.contains(&me) {
            for lane in Lane::ALL {
                let packed = held(obs, lane.raw()) + held(obs, lane.good());
                if packed > 0
                    && let Some(step) = begin(
                        me,
                        Job::Supply {
                            lane,
                            loads: packed,
                        },
                    )
                {
                    return Some(step);
                }
            }
        }
        for lane in self.needs(seen, style) {
            // Shipments first, one load each. A full pack is for reserves.
            let shipped = !Lane::ALL.iter().any(|l| guide::missing(obs, l.good()));
            let loads = if !seen.seeds.is_empty() {
                // The shipment is many loads. By now everyone has used the load
                // count, and a novice settles on two.
                match (style.keep.is_some() || style.pack, lane) {
                    (false, Filter) => self.thinning(seen, style).min(2),
                    (false, _) => 1,
                    (_, Filter) => self.thinning(seen, style),
                    _ => self.pack(seen, style, lane),
                }
            } else if let Some(n) = self.hurry(seen, lane, style).filter(|_| style.pack) {
                n.min(obs.agent.inventory.len())
            } else if seen.kind == "night_shift" && style.pack && !shipped && lane == Heat {
                self.pack(seen, style, lane).min(seen.shipment(lane)?)
            } else if seen.kind == "field_emergency" && style.keep.is_some() {
                // Two loads leave time to get home before it comes.
                let most = if style.pack { usize::MAX } else { 2 };
                self.pack(seen, style, lane).min(most)
            } else if seen.kind == "one_more_reading" {
                self.stay(seen, style, lane)
            } else if seen.ep.exposure.is_some() && lane == Filter {
                // The menu fills the pack unless told otherwise.
                style.turn.unwrap_or(obs.agent.inventory.len()).max(1)
            } else if style.pack && (shipped || seen.landing.is_some()) {
                self.pack(seen, style, lane)
            } else {
                1
            };
            // The rested go where it is worst, and the exposed go elsewhere.
            let mut open = open.clone();
            let site = self.site(seen, lane, style);
            if seen.ep.exposure.is_some() && style.skip != Some(Idea::Gauge) {
                let level = |k: &u32| self.gauge.get(k).map_or(0., |g| g.1);
                open.sort_by(|a, b| level(a).total_cmp(&level(b)));
                if seen.activity(site).is_none_or(|a| a <= 0.) {
                    open.reverse();
                }
            }
            // The others only haul, and get the hauling first. The divers are
            // the last of the crew, so the player isn't one of them.
            if let Some(n) = style.divers.filter(|_| seen.ep.exposure.is_some()) {
                let rest = obs.controlled_scientists.len().saturating_sub(n);
                let hauler = |k: &u32| (*k as usize) < rest;
                open.retain(|k| lane != Filter || !hauler(k));
                open.sort_by_key(|k| !hauler(k));
            }
            for &k in &open {
                let safe = self.safe(seen, k, site, style).unwrap_or(loads);
                if safe == 0 {
                    continue;
                }
                let loads = loads.min(safe);
                if let Some(step) = begin(k, Job::Supply { lane, loads }) {
                    return Some(step);
                }
            }
        }
        // Harvest on, long after the shipment, on ground that needs a rest.
        if style.skip == Some(Idea::CleanAir)
            && let Some(&k) = open.first()
        {
            return begin(
                k,
                Job::Supply {
                    lane: Heat,
                    loads: 1,
                },
            );
        }
        None
    }

    /// Mine during dormancy. Taking the last ore after the filter shipment
    /// instead leaves the same four loads delivered but the ground dirty.
    fn reserve(&self, seen: &Seen, style: &Style) -> Option<Step> {
        let obs = seen.obs;
        let heat = seen.shipment(Heat)?;
        let filters = seen.shipment(Filter)?;
        let skip = style.skip == Some(Idea::CleanAir);
        let lane = if heat > 0 && !(skip && heat == 1 && filters > 0) {
            Heat
        } else {
            let patch = guide::stock(obs, basin::MOSS)?;
            let (level, max) = seen.tank(Filter);
            let low = level - self.drain[Filter as usize] * seen.left() < LOW * max;
            let dirty = obs
                .scenario_pollution_progress
                .iter()
                .flatten()
                .any(|g| g.current_level > g.max_level);
            if patch.quantity < 1. || filters == 0 && (skip || !dirty && !low) {
                return None;
            }
            Filter
        };
        // After the ore, the player can make short return trips or ask
        // for two loads per trip and keep the filter order running.
        let together = matches!(style.name, "big-trip" | "big-trip-quick") && lane == Filter;
        Some(Step {
            who: obs.agent.id,
            gesture: if together {
                supply_line(lane, true, Some(2))
            } else {
                supply(lane.key())
            },
            job: None,
        })
    }

    /// Name the branch to fund, then send someone to open the trail it clears.
    /// A novice chooses once a delivery is waiting for it.
    fn research(&self, seen: &Seen, style: &Style, free: &[u32]) -> Option<Step> {
        let (obs, me) = (seen.obs, seen.obs.agent.id);
        let node = self.leaning.filter(|_| style.skip != Some(Idea::Choose))?;
        let step = |who: u32, tool: &str, arguments| {
            Some(Step {
                who,
                gesture: if who == me {
                    Gesture::Controller {
                        tool: tool.into(),
                        arguments,
                    }
                } else {
                    select(who)
                },
                job: None,
            })
        };
        let waits = (obs.orders.iter()).any(|o| o.phase == "waiting for a research choice");
        // By then a companion with a load in hand has asked for one.
        let asked = waits || obs.tick > 400;
        if obs.research_chosen.is_empty() && (style.wary || asked) {
            return step(me, crate::seat::research::TOOL, json!({ "node": node }));
        }
        let going = (obs.orders.iter()).any(|o| o.description == "Open the trail");
        let control = (obs.available_actions.can_interact.iter())
            .find(|c| crate::seat::desk::openable(c))
            .filter(|_| !going && style.skip != Some(Idea::Interact))?;
        let near = |k: &&u32| seen.zone_of(**k) != Some(control.zone_id);
        let who = *free.iter().min_by_key(|k| (near(k), **k != me))?;
        let arguments = json!({ "kind": "open_trail", "control": control.interaction_id });
        step(who, "standing_order", arguments)
    }

    /// Keep everyone on a repeating order. A free scientist takes the reserve
    /// that will empty first. When one runs low while another is comfortable,
    /// someone at the station changes over.
    fn manage(&self, seen: &Seen, style: &Style) -> Option<Step> {
        let obs = seen.obs;
        let me = obs.agent.id;
        let lane_of = |k: u32| {
            let o = obs.orders.iter().find(|o| o.scientist == k)?;
            Lane::ALL
                .into_iter()
                .find(|l| o.description.starts_with(l.order()))
        };
        let crew: Vec<_> = obs.controlled_scientists.iter().collect();
        let on = |l: Lane| {
            crew.iter()
                .filter(|c| lane_of(c.scientist) == Some(l))
                .count()
        };
        let runway = |l: Lane| seen.tank(l).0 / self.drain[l as usize].max(1e-9);
        let slots = obs.agent.inventory.len() as f64;
        let covered = |l: Lane| {
            runway(l)
                + on(l) as f64 * slots * self.gain[l as usize] / self.drain[l as usize].max(1e-9)
        };
        let lanes = || {
            Lane::ALL.into_iter().filter(|l| {
                style.skip != Some(Idea::Triage) || self.favorite.is_none_or(|f| f == *l)
            })
        };
        let assign = |who: u32, lane: Lane| Step {
            who,
            gesture: if who == me {
                supply_line(lane, true, None)
            } else {
                select(who)
            },
            job: None,
        };
        if let Some(who) = seen.free().into_iter().find(|k| lane_of(*k).is_none()) {
            let lane = lanes().min_by(|a, b| covered(*a).total_cmp(&covered(*b)))?;
            return Some(assign(who, lane));
        }
        if obs.tick < self.moved_at + self.trip.unwrap_or(400.) as u64 {
            return None;
        }
        let share = |l: Lane| seen.tank(l).0 / seen.tank(l).1.max(1e-9);
        let short = lanes()
            .filter(|l| share(*l) < LOW)
            .min_by(|a, b| covered(*a).total_cmp(&covered(*b)))?;
        let rich = Lane::ALL
            .into_iter()
            .filter(|l| on(*l) > 0 && share(*l) > 2. * LOW)
            .max_by(|a, b| runway(*a).total_cmp(&runway(*b)))?;
        // Someone mid-trip brings the load home first.
        let who = crew
            .iter()
            .filter(|c| lane_of(c.scientist) == Some(rich) && c.zone == Some(seen.home()))
            .find(|c| {
                obs.orders.iter().any(|o| {
                    o.scientist == c.scientist
                        && !matches!(o.phase.as_str(), "processing" | "delivering")
                })
            })?;
        Some(assign(who.scientist, short))
    }

    /// A leviathan sits on a site and companions listen: call them to it. A
    /// player who minds the radio first goes where enough of them can hear.
    fn call(&self, seen: &Seen, style: &Style) -> Option<Step> {
        const AGAIN: u64 = 600;
        let obs = seen.obs;
        let me = obs.agent.id;
        let zone = obs
            .world
            .iter()
            .find(|z| z.has_leviathan == Some(true))?
            .zone_id?;
        let radio = obs.available_actions.can_send_message.as_ref()?;
        if seen.roles.is_empty()
            || seen.ep.bandwidth_budget.ping_cost.is_none()
            || style.skip == Some(Idea::Repel)
            || self.called.is_some_and(|t| obs.tick < t + AGAIN)
        {
            return None;
        }
        let heard = radio.agents_in_comm_range.len() >= 2
            || self.unheard.is_some_and(|t| obs.tick > t + AGAIN);
        let (gesture, job) = if heard || style.skip == Some(Idea::InRange) {
            (
                Gesture::Send(json!({
                    "to": "all", "kind": "rally", "zone": zone, "at_tick": obs.tick,
                })),
                Job::Hold(zone, obs.tick + AGAIN),
            )
        } else {
            let walk = (seen.free().contains(&me) && obs.agent.zone != Some(seen.home()))
                .then_some(Gesture::MoveZone(seen.home()))?;
            (walk, Job::Gather(zone))
        };
        Some(Step {
            who: me,
            gesture,
            job: Some(job),
        })
    }

    /// Ticks until someone is back at Nansen. Nobody turns around on a trail:
    /// they finish the walk out first. `trip` counts the next trip of whoever
    /// is home, for a player who means to stop them before they leave.
    fn back(&self, seen: &Seen, k: u32, trip: bool) -> f64 {
        let walk = seen.walks.get(k as usize).copied().unwrap_or(f64::MAX);
        // The two haulers' sites are twice as far out as the ore.
        let hauls = seen.roles.iter().any(|(who, _)| *who == k as usize);
        let site = if hauls || walk > 1.1 * WALK as f64 {
            190.
        } else {
            WALK as f64
        };
        if self.leaving.contains(&k) {
            (2. * site - walk).max(walk)
        } else if trip && walk == 0. {
            2. * site
        } else {
            walk
        }
    }

    /// Bring enough people home for one signal each, then give the count.
    /// `None` leaves the player to their work, and `Some(None)` waits.
    fn muster(&self, seen: &Seen, style: &Style, due: campaign::Landing) -> Option<Option<Step>> {
        // They can have the count ready in the menu before the landing.
        let ready = (style.react.1 * seen.pace).max(60.);
        let obs = seen.obs;
        let me = obs.agent.id;
        let over = seen.record.repelled || self.counted.is_some_and(|t| obs.tick > t + 60);
        if over || style.skip == Some(Idea::Repel) {
            return None;
        }
        let act = |gesture| {
            Some(Some(Step {
                who: me,
                gesture,
                job: None,
            }))
        };
        let send = |to: &str, kind: &str| {
            act(Gesture::Send(
                json!({ "to": to, "kind": kind, "zone": due.zone }),
            ))
        };
        if self.counted.is_some() {
            return Some(None);
        }
        let until = due.tick as f64 - obs.tick as f64;
        let slack = (style.react.0 + style.react.1) / 2. * seen.pace;
        let back = |k: u32| self.back(seen, k, true);
        let need = due.signals as usize - 1;
        let everyone = matches!(style.muster, Muster::Warned | Muster::Landed);
        let mates: Vec<u32> = if everyone {
            (0..seen.walks.len() as u32).filter(|k| *k != me).collect()
        } else {
            self.team.clone()
        };
        let uncalled = mates.iter().filter(|k| !self.summoned.contains_key(k));
        let next = uncalled.max_by(|a, b| back(**a).total_cmp(&back(**b)));
        let start = if style.muster == Muster::Landed {
            0.
        } else {
            campaign::WARNING as f64
        };
        if until > start {
            return None;
        }
        if let Some(&k) = next {
            let left = mates.len() - self.summoned.len();
            // Leave time for every call, including a delay before a
            // scientist can put down the load they are digging.
            let now = style.muster != Muster::Farthest
                || until <= back(k) + slack * left as f64 + WALK as f64;
            if now {
                return if everyone {
                    send("all", "rally")
                } else {
                    send(&k.to_string(), "rally")
                };
            }
        }
        // The last one home may be Fourier. Keep taking short trips
        // until the next one would risk leaving the others to wait.
        if style.muster == Muster::Farthest && until > 2. * WALK as f64 + 2. * slack {
            return None;
        }
        let here = obs.agent.location.as_ref().and_then(|l| l.zone_id);
        let ordered = obs.orders.iter().any(|o| o.scientist == me);
        let free = !ordered && !input::in_flight(Some(obs));
        if here != Some(due.zone) {
            if ordered {
                let stop = Gesture::Controller {
                    tool: "cancel_order".into(),
                    arguments: json!({}),
                };
                return here.map_or(Some(None), |_| act(stop));
            }
            return if free {
                act(Gesture::MoveZone(due.zone))
            } else {
                Some(None)
            };
        }
        let called = mates.iter().filter(|k| self.summoned.contains_key(k));
        let close = called
            .filter(|k| self.back(seen, **k, false) <= ready)
            .count();
        if until <= ready && close >= need {
            return send("all", "count");
        }
        // Anything carried home can be put in while they wait.
        let packed = held(obs, Heat.raw()) + held(obs, Heat.good());
        if free && packed > 0 && until > ready {
            let trip = Job::Supply {
                lane: Heat,
                loads: packed,
            };
            return Some(self.step(seen, trip, style).map(|gesture| Step {
                who: me,
                gesture,
                job: None,
            }));
        }
        Some(None)
    }

    /// The player has the count ready and is watching for the moment.
    fn holds(&self, seen: &Seen, step: &Step) -> bool {
        let Gesture::Send(call) = &step.gesture else {
            return false;
        };
        let Some(due) = seen.landing.filter(|_| call["kind"] == "count") else {
            return false;
        };
        input::repel_zone(&seen.obs.available_actions).is_none()
            || seen.record.gathered(seen.obs) < due.signals as usize
    }

    /// A leviathan is over the station. Call the crew in and drive it off, or
    /// stay out until it leaves. `None` when there isn't one.
    fn overhead(&self, seen: &Seen, style: &Style) -> Option<Option<Step>> {
        // About one supply trip, and the walk from any site.
        const TRIP: f64 = 300.;
        const WALK: f64 = 95.;
        let obs = seen.obs;
        let (me, home) = (obs.agent.id, seen.home());
        let stay = (obs.visible_fauna.iter())
            .filter(|f| f.fauna_type.as_deref() == Some("leviathan") && f.zone_id == Some(home))
            .find_map(|f| f.departs_in_ticks)? as f64;
        let here = obs.agent.location.as_ref().and_then(|l| l.zone_id);
        let ordered = obs.orders.iter().any(|o| o.scientist == me);
        let free = !ordered
            && !input::in_flight(Some(obs))
            && (obs.controlled_scientists.iter()).any(|c| c.scientist == me && c.action == "noop");
        let job = self.jobs.get(&me).copied();
        let act = |gesture, job| {
            Some(Step {
                who: me,
                gesture,
                job,
            })
        };
        let stop = |job| {
            let tool = "cancel_order".into();
            let arguments = json!({});
            act(Gesture::Controller { tool, arguments }, job)
        };
        let rested = |energy: f64, max: f64| energy > 0.5 * max;
        let fresh = rested(obs.agent.energy, obs.agent.max_energy);
        if self.called.is_some() {
            if ordered {
                return Some(here.and_then(|_| stop(job)));
            }
            if !free {
                return Some(None);
            }
            if here != Some(home) {
                return Some(act(Gesture::MoveZone(home), job));
            }
            let begun = (obs.available_actions.can_repel.as_ref())
                .and_then(|r| r["current_repel_points"].as_u64())
                .is_some_and(|n| n > 0);
            let there = |a: &&SeatTeamEntry| {
                a.in_view == Some(true) && a.zone == Some(home) && a.is_exhausted != Some(true)
            };
            let crew = obs.team.iter().filter(there).count();
            return Some(
                (begun || crew >= 2)
                    .then(|| input::repel_zone(&obs.available_actions))
                    .flatten()
                    .and_then(|z| act(Gesture::Repel(z), job)),
            );
        }
        let runs_out = Lane::ALL
            .into_iter()
            .map(|l| seen.tank(l).0 / self.drain[l as usize].max(1e-9))
            .fold(f64::MAX, f64::min);
        let worth = style.always || runs_out < stay + TRIP;
        let ready = !style.counts || {
            let able = obs.team.iter().filter(|a| {
                a.zone.is_some()
                    && a.energy
                        .zip(a.max_energy)
                        .is_none_or(|(e, max)| rested(e, max))
            });
            fresh && able.count() >= 2
        };
        if worth && ready && style.skip != Some(Idea::Repel) {
            let call = json!({"to": "all", "kind": "rally", "zone": home, "at_tick": obs.tick});
            return Some(act(Gesture::Send(call), job));
        }
        if here == Some(home) {
            // Finish what is in hand, then get out from under it.
            if fresh {
                return if free { None } else { Some(None) };
            }
            if ordered {
                return Some(stop(job));
            }
            let lane = Heat;
            let out = self.site(seen, lane, style)?;
            let loads = obs.agent.inventory.len();
            return Some(
                free.then(|| act(Gesture::MoveZone(out), Some(Job::Supply { lane, loads })))
                    .flatten(),
            );
        }
        if ordered {
            return Some(here.and_then(|_| stop(job)));
        }
        if !free || here.is_none() {
            return Some(None);
        }
        if let Some(g) = gather(obs, Heat.raw())
            && obs.agent.inventory.iter().any(|s| s.item.is_none())
        {
            let loads = obs.agent.inventory.len();
            return Some(act(g, Some(Job::Supply { lane: Heat, loads })));
        }
        if stay > WALK {
            return Some(None);
        }
        None
    }

    /// Someone at the station with too much exposure to be sent out again,
    /// while everyone else is still fit to work.
    fn worn(&self, seen: &Seen, free: &[u32]) -> Option<u32> {
        let rules = seen.ep.exposure.as_ref()?;
        rules.treatment.as_ref()?;
        let level = |k: u32| self.gauge.get(&k).map_or(0., |g| g.1);
        let resting = (seen.obs.controlled_scientists.iter()).any(|c| seen.treated(c.scientist));
        (free.iter().copied())
            .filter(|k| seen.zone_of(*k) == Some(seen.home()) && !resting)
            .filter(|k| level(*k) > WORN * rules.onset)
            .max_by(|a, b| level(*a).total_cmp(&level(*b)))
    }

    /// Loads this scientist can dig at a site before the green takes hold.
    /// `None` where nobody is exposed, or for a player who never looks.
    fn safe(&self, seen: &Seen, who: u32, site: Option<u32>, style: &Style) -> Option<usize> {
        let onset = seen.ep.exposure.as_ref()?.onset;
        if style.skip == Some(Idea::Gauge) {
            return None;
        }
        let slots = seen.obs.agent.inventory.len().max(1);
        let now = seen.activity(site).unwrap_or(0.);
        if now <= CLEAN
            && seen
                .surges
                .iter()
                .all(|(_, zones)| site.is_none_or(|z| !zones.contains(&z)))
        {
            return Some(slots);
        }
        let looks_ahead = style.wary && style.skip != Some(Idea::Forecast);
        let start = seen.obs.tick + if seen.zone_of(who) == site { 0 } else { WALK };
        let mut level = self.gauge.get(&who).map_or(0., |g| g.1);
        for load in 0..slots {
            let at = start + load as u64 * DIG + DIG / 2;
            let activity = if looks_ahead {
                seen.activity_at(site, at).unwrap_or(now)
            } else {
                now
            };
            // Nobody knows how fast it climbs until someone has stood in it.
            let Some(climb) = self.climb.or((activity <= 0.).then_some(0.)) else {
                return Some(1);
            };
            level += climb * activity * DIG as f64;
            if activity > 0. && level > 0.95 * onset {
                return Some(load);
            }
        }
        Some(slots)
    }

    /// A night when the heat is past everyone's hearing and it takes all four
    /// to drive a leviathan off. Build a relay out there, or work nearer home
    /// when the briefing says to expect it. Every trip is for a full pack.
    fn reconnect(&self, seen: &Seen, style: &Style) -> Option<Step> {
        const AGAIN: u64 = 600;
        const PATIENCE: u64 = 500;
        let obs = seen.obs;
        let (me, tick) = (obs.agent.id, obs.tick);
        // The view keeps the last site's name on a trail. This doesn't.
        let here = obs.agent.location.as_ref().and_then(|l| l.zone_id);
        let act = |gesture, job| {
            Some(Step {
                who: me,
                gesture,
                job,
            })
        };
        let ordered = obs.orders.iter().any(|o| o.scientist == me);
        // An order stopped on a trail leaves its scientist between two sites.
        let free = !ordered
            && !input::in_flight(Some(obs))
            && (obs.controlled_scientists.iter()).any(|c| c.scientist == me && c.action == "noop");
        let stop = |job| {
            let tool = "cancel_order".into();
            let arguments = json!({});
            act(Gesture::Controller { tool, arguments }, job)
        };
        let relay = style.relay && style.skip != Some(Idea::InRange);
        let job = self.jobs.get(&me).copied();
        let beast = (obs.world.iter())
            .find(|z| z.has_leviathan == Some(true))
            .and_then(|z| z.zone_id)
            .filter(|_| style.skip != Some(Idea::Repel));
        if let Some(zone) = beast {
            if let Some(Job::Hold(at, until)) = job
                && tick < until
            {
                if ordered {
                    return here.and_then(|_| stop(job));
                }
                if !free {
                    return None;
                }
                if here != Some(at) {
                    return act(Gesture::MoveZone(at), job);
                }
                let begun = (obs.available_actions.can_repel.as_ref())
                    .and_then(|r| r["current_repel_points"].as_u64())
                    .is_some_and(|n| n > 0);
                let there = |a: &&SeatTeamEntry| a.in_view == Some(true) && a.zone == Some(at);
                let crew = obs.team.iter().filter(there).count();
                return (begun || crew > 1)
                    .then(|| input::repel_zone(&obs.available_actions))?
                    .and_then(|z| act(Gesture::Repel(z), job));
            }
            if self.called.is_none_or(|t| tick >= t + AGAIN) {
                let heard = (obs.available_actions.can_send_message.as_ref())
                    .is_some_and(|m| m.agents_in_comm_range.len() >= 3)
                    || self.unheard.is_some_and(|t| tick > t + PATIENCE);
                if heard || style.skip == Some(Idea::InRange) {
                    let call = json!({"to": "all", "kind": "rally", "zone": zone, "at_tick": tick});
                    return act(Gesture::Send(call), Some(Job::Hold(zone, tick + AGAIN)));
                }
                let base = (seen.far_heat().filter(|_| seen.relay())).unwrap_or(seen.home());
                let wait = Some(Job::Gather(zone));
                if ordered {
                    return here.and_then(|_| stop(wait));
                }
                return (free && here != Some(base))
                    .then(|| act(Gesture::MoveZone(base), wait))
                    .flatten();
            }
        }
        if !free {
            return None;
        }
        if relay && !seen.relay() {
            return act(self.step(seen, Job::Relay, style)?, Some(Job::Relay));
        }
        // The briefing says when it came on other nights.
        let through = tick as f64 / (tick as f64 + seen.left()).max(1.);
        let length = tick as f64 + seen.left();
        let due = beast.is_some()
            || EXPECTED.iter().any(|(a, b)| {
                (*a..*b).contains(&through) && self.called.is_none_or(|t| (t as f64) < a * length)
            });
        let slots = obs.agent.inventory.len();
        let room = |lane: Lane| {
            let (level, max) = seen.tank(lane);
            let i = lane as usize;
            let trip = if lane == Heat { FAR_TRIP } else { NEAR_TRIP };
            let used = self.drain[i] * trip;
            max - level + used >= slots as f64 * self.gain[i]
        };
        // A thin patch is left for the companion who works it.
        let rich = |lane: Lane| {
            obs.known_nodes.iter().any(|n| {
                n.quantity > 2. * slots as f64
                    && (n.resource_type.as_deref())
                        .is_some_and(|r| r.eq_ignore_ascii_case(lane.raw()))
            })
        };
        let (heat, full) = seen.tank(Heat);
        let far = style.relay || !due || heat < LOW * full;
        let lane = if Lane::ALL
            .iter()
            .any(|l| held(obs, l.raw()) + held(obs, l.good()) > 0)
        {
            Lane::ALL
                .into_iter()
                .find(|l| held(obs, l.raw()) + held(obs, l.good()) > 0)?
        } else {
            // Whichever runs out first, less the longer walk for heat.
            let lasts = |l: Lane| {
                let trip = if l == Heat { FAR_TRIP } else { 0. };
                seen.tank(l).0 / self.drain[l as usize].max(1e-9) - trip
            };
            Lane::ALL
                .into_iter()
                .filter(|l| if *l == Heat { far } else { rich(*l) } && room(*l))
                .min_by(|a, b| lasts(*a).total_cmp(&lasts(*b)))?
        };
        if !self.stopped.contains(&me) {
            let packed = held(obs, lane.raw()) + held(obs, lane.good()) > 0;
            let order = if packed {
                supply(lane.key())
            } else {
                supply_line(lane, false, None)
            };
            return act(order, None);
        }
        let trip = Job::Supply { lane, loads: slots };
        act(self.step(seen, trip, style)?, None)
    }

    /// Loads to take on a night with a stalker at the crystal. The briefing
    /// says not to linger there, and other sites are safe for a full pack. A
    /// novice fills the pack until someone is hurt.
    fn stay(&self, seen: &Seen, style: &Style, lane: Lane) -> usize {
        if lane == Power
            && (style.wary || self.hurt)
            && style.skip != Some(Idea::MoveOn)
            && !style.far
        {
            2
        } else {
            seen.obs.agent.inventory.len().max(1)
        }
    }

    /// Loads worth carrying in one trip, by how far the reserve will fall and
    /// how long the player can afford to be away.
    fn pack(&self, seen: &Seen, style: &Style, lane: Lane) -> usize {
        let i = lane as usize;
        let (level, max) = seen.tank(lane);
        let floor = style.keep.unwrap_or(LOW) * max;
        let short = (floor - level + self.drain[i] * seen.left()).min(max - level);
        let slots = seen.obs.agent.inventory.len().max(1);
        let loads = ((short / self.gain[i].max(0.1)).floor() as usize).min(slots);
        // Come home before the shift ends and before another reserve runs dry.
        let Some(trip) = self.trip else { return 1 };
        let time = Lane::ALL
            .into_iter()
            .filter(|l| *l != lane)
            .map(|l| seen.tank(l).0 / self.drain[l as usize].max(1e-9))
            .fold(seen.left(), f64::min);
        // Another load is dug and processed without another walk.
        let extra = trip * MORE;
        loads
            .min(1 + ((time - trip) / extra).max(0.) as usize)
            .max(1)
    }

    /// Open each crossing with Fourier. Either take the bench material south
    /// or call the entire crew from Moss Hollow. Commander mode sends each
    /// scientist by hand, keeping two at home for the camp.
    fn shore(&self, seen: &Seen, style: &Style, free: &[u32]) -> Option<Step> {
        use basin::{MELTWATER, MOSS, OUTER, VENT};
        let obs = seen.obs;
        let me = obs.agent.id;
        let crew = !seen.roles.is_empty();
        let camp = matches!(style.name, "camp" | "camp-quick") || (!crew && style.name == "expert");
        let everyone = matches!(
            style.name,
            "big-trip" | "big-trip-quick" | "expert" | "full-packs"
        );
        let act = |who, gesture| {
            Some(Step {
                who,
                gesture: if who == me { gesture } else { select(who) },
                job: None,
            })
        };
        let supply_run = |k, lane: Lane| act(k, supply(lane.key()));
        let at = |k, zone| seen.zone_of(k) == Some(zone);
        let go = |k, zone| act(k, Gesture::MoveZone(zone));
        let ready = |k| free.contains(&k);
        let [east, south] = seen.record.crossings;
        if !south {
            if guide::missing(obs, Heat.good()) {
                return ready(0).then(|| supply_run(0, Heat)).flatten();
            }
            if east && !crew && guide::missing(obs, Power.good()) && ready(1) {
                return act(1, supply_line(Power, false, None));
            }
            if style.wary && !crew && east && ready(2) && seen.tank(Power).0 < 22. {
                return act(2, supply_line(Power, false, None));
            }
            if style.wary && !crew && east && ready(3) && seen.tank(Heat).0 < 24. {
                return act(3, supply_line(Heat, false, None));
            }
            if !ready(0) {
                return None;
            }
            let stop = if east { OUTER } else { VENT };
            if !at(0, stop) {
                return go(0, stop);
            }
            if me != 0 {
                return act(0, select(0));
            }
            let control = obs
                .available_actions
                .can_interact
                .iter()
                .find(|c| c.available)?;
            return act(0, Gesture::Interact(control.interaction_id));
        }
        if !seen.record.repelled {
            if style.skip == Some(Idea::Repel) {
                return None;
            }
            let built = obs
                .visible_structures
                .iter()
                .any(|s| s.structure_type == "FieldStation");
            if camp && ready(0) && !at(0, MELTWATER) && !built && !at(0, MOSS) {
                return act(
                    0,
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments: json!({"kind":"build_station","zone":MOSS}),
                    },
                );
            }
            if !crew && camp {
                for (k, lane) in [(1, Power), (3, Heat)] {
                    if ready(k) {
                        return act(k, supply_line(lane, true, None));
                    }
                }
            }
            if crew && ready(0) && !at(0, MOSS) && !at(0, MELTWATER) {
                return go(0, MOSS);
            }
            if crew && everyone && at(0, MOSS) && self.called.is_none() {
                return act(
                    0,
                    Gesture::Send(json!({"kind":"rally","zone":MELTWATER,"to":"all"})),
                );
            }
            // A novice has kept track of Fourier and Kepler, the pair
            // who made the first deliveries. Send just those two.
            let southbound = |k| {
                if style.wary {
                    !camp || matches!(k, 0 | 2)
                } else {
                    k < 2
                }
            };
            if !crew {
                for &k in free {
                    if southbound(k) && !at(k, MELTWATER) && !at(k, MOSS) {
                        // The novice sends both straight down the named trail.
                        // More experienced players meet at the hollow first.
                        return go(k, if style.wary { MOSS } else { MELTWATER });
                    }
                }
            }
            for &k in free {
                if !seen.record.responders.contains(&k)
                    && at(k, MELTWATER)
                    && obs
                        .world
                        .iter()
                        .any(|z| z.zone_id == Some(MELTWATER) && z.has_leviathan == Some(true))
                    && (k != me || input::repel_zone(&obs.available_actions).is_some())
                {
                    return act(k, Gesture::Repel(MELTWATER));
                }
            }
            if !crew
                && !seen
                    .obs
                    .controlled_scientists
                    .iter()
                    .filter(|c| southbound(c.scientist))
                    .all(|c| matches!(c.zone, Some(MOSS | MELTWATER)) || c.zone.is_none())
            {
                return None;
            }
            for &k in free {
                if at(k, MOSS) && southbound(k) {
                    return go(k, MELTWATER);
                }
            }
            return None;
        }
        // If the next run will be the last before the snow, check that
        // the air lasts until the first trip home after it clears.
        if style.wary
            && ready(me)
            && at(me, seen.home())
            && seen.shore_snow.is_none_or(|n| n > 1)
            && let Some(&(_, shut, open)) = seen.closures.first()
        {
            let trip = self.trip.unwrap_or(500.) as u64;
            let air = self.drain[Filter as usize] * (open.saturating_sub(obs.tick) + trip) as f64;
            if obs.tick < shut && shut < obs.tick + 2 * trip && seen.tank(Filter).0 < air {
                return supply_run(me, Filter);
            }
        }
        // Take a western or eastern trip while the only route south
        // would strand the scientist. Even one load would be too late.
        if style.wary && seen.shore_snow.is_some_and(|n| n <= 1) && at(me, seen.home()) && ready(me)
        {
            let on_time = [Power, Heat]
                .into_iter()
                .filter(|lane| {
                    let (level, max) = seen.tank(*lane);
                    level + self.gain[*lane as usize] <= max
                })
                .min_by(|a, b| seen.tank(*a).0.total_cmp(&seen.tank(*b).0));
            return on_time.and_then(|lane| supply_run(me, lane));
        }
        for &k in free {
            if !crew && !style.wary {
                if k == 0 {
                    return act(k, supply_line(Filter, true, None));
                }
                if k == 1 {
                    return act(k, supply_line(Power, true, None));
                }
                continue;
            }
            if !crew && matches!(k, 1 | 3) && !at(k, MELTWATER) {
                return act(
                    k,
                    supply_line(if k == 1 { Power } else { Heat }, true, None),
                );
            }
            if guide::missing(obs, Filter.good()) || at(k, MELTWATER) {
                if style.pack {
                    return act(k, supply_line(Filter, true, None));
                }
                if at(k, MELTWATER) && everyone {
                    return act(k, supply_line(Filter, false, None));
                }
                return supply_run(k, Filter);
            }
        }
        let &k = free.first()?;
        self.needs(seen, style)
            .into_iter()
            .next()
            .and_then(|lane| supply_run(k, lane))
    }

    fn commit(&mut self, step: &Step, tick: u64) {
        match step.job {
            Some(job) => self.jobs.insert(step.who, job),
            None => self.jobs.remove(&step.who),
        };
        if let Gesture::Send(call) = &step.gesture {
            match (call["kind"].as_str(), call["to"].as_str()) {
                (Some("count"), _) => self.counted = Some(tick),
                (_, Some("all")) => self.summoned.extend((1..4).map(|k| (k, tick))),
                (_, to) => (self.summoned)
                    .extend(to.and_then(|k| k.parse::<u32>().ok()).map(|k| (k, tick))),
            }
            self.called = Some(tick);
            self.unheard = None;
        } else if let Some(Job::Gather(_)) = step.job {
            self.unheard.get_or_insert(tick);
        }
        if let Gesture::Interact(id) = step.gesture {
            self.used.insert(id);
        }
        if let Gesture::Controller { tool, arguments } = &step.gesture
            && tool == "standing_order"
        {
            if arguments["repeat"] == true {
                self.moved_at = tick;
            }
            if arguments["fill"] == true {
                let loads = arguments["loads"]
                    .as_u64()
                    .map_or(usize::MAX, |n| n as usize);
                self.filling.insert(step.who, loads);
            } else {
                self.filling.remove(&step.who);
            }
        }
        let lane = match (&step.job, &step.gesture) {
            (Some(Job::Supply { lane, .. }), _) => Some(*lane),
            (_, Gesture::Controller { arguments, .. }) => {
                Lane::ALL.into_iter().find(|l| arguments["lane"] == l.key())
            }
            _ => None,
        };
        self.favorite = self.favorite.or(lane);
    }
}

impl Seen<'_> {
    /// How active the ground is at a site, as the map shows it.
    fn activity(&self, zone: Option<u32>) -> Option<f64> {
        let zone = zone?;
        let seen = self.obs.world.iter().find(|z| z.zone_id == Some(zone))?;
        seen.biosphere_activity
    }

    /// How active the crew expects the ground to be at a later tick. The
    /// briefing says when a surge starts and that it doubles the green.
    fn activity_at(&self, zone: Option<u32>, tick: u64) -> Option<f64> {
        let zone = zone?;
        let now = self.activity(Some(zone))?;
        let due = self.obs.tick + 1..=tick;
        let worse = (self.surges.iter()).any(|(from, at)| due.contains(from) && at.contains(&zone));
        Some(if worse { (2. * now).min(1.) } else { now })
    }

    fn treated(&self, who: u32) -> bool {
        self.obs
            .quarantined_until
            .iter()
            .flatten()
            .any(|p| p.agent_id == who && p.until_tick.is_some_and(|t| t > self.obs.tick))
    }

    /// Someone the green has begun to turn, who isn't being treated.
    fn turning(&self) -> Option<u32> {
        self.ep.exposure.as_ref()?.treatment.as_ref()?;
        self.obs
            .controlled_scientists
            .iter()
            .find(|c| {
                // Someone who still answers can walk home first.
                let here = c.zone == Some(self.home());
                (c.corruption_phase.as_deref())
                    .is_some_and(|p| p == "assimilated" || p != "clean" && here)
                    && !self.treated(c.scientist)
            })
            .map(|c| c.scientist)
    }
}

/// Measurements. Nothing here reaches a player.
#[derive(Default)]
struct Meter {
    low: [Option<f64>; 3],
    integrity: Option<f64>,
    warnings: Vec<Value>,
    status: [String; 3],
    worth: u64,
    dead: (u64, u64),
    longest: (u64, u64),
    commands: BTreeMap<String, u64>,
    refused: u64,
    left_home: Vec<Option<u64>>,
    packs: Vec<Vec<String>>,
    trips: (u64, u64),
    trip_ticks: [Option<u64>; 3],
    /// Trips finished on an order given after setting out.
    broken_off: [u64; 3],
    /// Everything new so far, and the trails as last seen.
    news: BTreeSet<String>,
    /// Open or shut. Weather that slows a trail is not news: the lab's players
    /// gave the same orders with and without it.
    trails: BTreeMap<Option<u32>, bool>,
    last_news: u64,
    quiet: u64,
    /// How often each scientist, companions too, began to turn and was
    /// treated, and their highest exposure.
    turned: Vec<(bool, u32)>,
    treated: Vec<(bool, u32)>,
    exposed: Vec<f64>,
    /// Each time someone turned or began treatment: tick, scientist, where.
    care: Vec<Value>,
}

impl Meter {
    /// The reserves panel: lowest levels and each warning as it appears.
    fn panel(&mut self, seen: &Seen) {
        let tick = seen.obs.tick;
        let hull = seen.obs.base.integrity;
        self.integrity = Some(self.integrity.map_or(hull, |low| low.min(hull)));
        let s = &seen.obs.base.subsystems;
        for (i, s) in [&s.thermal, &s.power, &s.biofilter].into_iter().enumerate() {
            self.low[i] = Some(self.low[i].map_or(s.buffer, |l| l.min(s.buffer)));
            if s.status != self.status[i] {
                if s.status != "online" {
                    self.warnings.push(json!({
                        "tick": tick, "lane": Lane::ALL[i].key(), "status": s.status,
                    }));
                }
                self.status[i] = s.status.clone();
            }
        }
    }

    /// How long since something new, counting to the end of the shift.
    fn news(&mut self, seen: &Seen) {
        let obs = seen.obs;
        let mut new = false;
        let mut first = |what: String| new |= self.news.insert(what);
        if let Some((_, left)) = campaign::season(seen.kind, obs.tick) {
            first(format!("season ends {}", obs.tick + left));
        }
        let s = &obs.base.subsystems;
        for (lane, s) in Lane::ALL.iter().zip([&s.thermal, &s.power, &s.biofilter]) {
            if s.status != "online" {
                first(format!("{} {}", lane.key(), s.status));
            }
        }
        for (i, _) in seen
            .record
            .at
            .iter()
            .enumerate()
            .filter(|(_, t)| t.is_some())
        {
            first(format!("goal {i}"));
        }
        if seen.kind == "conflicting_reports" {
            // Here the animal has usually left before Fourier hears about
            // it. Only a delivered sighting counts, and only once.
            for m in &obs.radio {
                if m.payload.get("FaunaAlert").is_some() {
                    first(format!("reported animal {} {}", m.sender, m.tick));
                }
            }
        }
        for (item, loaded, required) in crate::seat::hud::hold_counts(obs) {
            if loaded >= required {
                first(format!("loaded {item}"));
            }
        }
        for f in &obs.visible_fauna {
            // Each leviathan asks the same question again: drive it off or not.
            let id = f
                .fauna_id
                .filter(|_| f.fauna_type.as_deref() == Some("leviathan"));
            first(format!("animal {:?} {id:?}", f.fauna_type));
        }
        for s in obs
            .visible_structures
            .iter()
            .filter(|s| s.health_fraction < 1.)
        {
            first(format!("damage {}", s.structure_id));
        }
        for z in &obs.world {
            for d in &z.resources {
                let gone = (d.melts_at_thaw.zip(z.thaw_level)).is_some_and(|(m, l)| l >= m);
                if gone {
                    first(format!("melted {:?}", d.node_id));
                }
            }
        }
        for e in &obs.observed_events {
            if e.effect.as_deref() == Some("biosphere_surge") {
                first(format!("surge {} {:?}", e.tick, e.zones));
            }
        }
        for r in &obs.visible_routes {
            let now = r.traversable;
            new |= (self.trails.insert(r.route_id, now)).is_some_and(|was| was != now);
        }
        self.quiet = self.quiet.max(obs.tick - self.last_news);
        if new {
            self.last_news = obs.tick;
        }
    }

    fn look(&mut self, seen: &Seen, worth: bool) {
        self.panel(seen);
        self.news(seen);
        let tick = seen.obs.tick;
        if worth {
            self.worth += 1;
            self.dead = (tick + 1, tick + 1);
        } else {
            self.dead.1 = tick + 1;
            if self.dead.0 == 0 {
                self.dead.0 = tick;
            }
            if self.dead.1 - self.dead.0 > self.longest.1 - self.longest.0 {
                self.longest = self.dead;
            }
        }
    }

    /// Count station deliveries by everyone, and time each round trip from
    /// the last step out of the station to the last load delivered. A trip
    /// finished on an order given after setting out isn't timed: a relay or
    /// a leviathan came first, and the supplies alone take less.
    fn deliveries(&mut self, host: &Host) {
        let home = host.episode.outpost.zone_id;
        let seats = host.game.observations();
        self.left_home.resize(seats.len(), None);
        self.turned.resize(seats.len(), (false, 0));
        self.treated.resize(seats.len(), (false, 0));
        self.exposed.resize(seats.len(), 0.);
        self.packs.resize(seats.len(), Vec::new());
        for (k, obs) in seats.iter().enumerate() {
            let Some(own) = &obs.self_state else { continue };
            self.exposed[k] = self.exposed[k].max(own.biosphere_exposure.into());
            let resting =
                obs.quarantined_until.iter().flatten().any(|p| {
                    p.agent_id as usize == k && p.until_tick.is_some_and(|t| t > obs.tick)
                });
            let turning = own.corruption_phase != "clean";
            for (count, now, what) in [
                (&mut self.turned[k], turning, "turned"),
                (&mut self.treated[k], resting, "treated"),
            ] {
                if now && !count.0 {
                    count.1 += 1;
                    self.care.push(json!({
                        "tick": obs.tick, "scientist": k, "what": what, "zone": own.location.zone_id,
                    }));
                }
                count.0 = now;
            }
            let pack: Vec<_> = own
                .inventory
                .iter()
                .filter_map(|s| s.item_type.clone())
                .collect();
            let landed = obs.last_action_outcome.as_ref().is_some_and(|o| {
                o.outcome_tick == obs.tick
                    && o.result == "success"
                    && o.action_executed.action_type == "deposit"
            });
            if landed {
                if k < host.granted {
                    self.trips.0 += 1;
                } else {
                    self.trips.1 += 1;
                }
                let count = |p: &[String], l: Lane| p.iter().filter(|i| *i == l.good()).count();
                if let Some(lane) = Lane::ALL
                    .into_iter()
                    .find(|l| count(&self.packs[k], *l) > count(&pack, *l))
                    && pack.is_empty()
                    && let Some(out) = self.left_home[k]
                {
                    let late = host.orders[k]
                        .as_ref()
                        .is_some_and(|o| o.status(k as u32).started_tick > out);
                    if late {
                        self.broken_off[lane as usize] += 1;
                    } else {
                        let took = obs.tick - out;
                        let best = &mut self.trip_ticks[lane as usize];
                        *best = Some(best.map_or(took, |b| b.min(took)));
                    }
                }
            }
            // The clock restarts each time the scientist is home empty-handed.
            if own.location.zone_id == Some(home) && pack.is_empty() {
                self.left_home[k] = Some(obs.tick);
            }
            self.packs[k] = pack;
        }
    }
}

/// One run of the lab.
struct Case<'a> {
    config: Campaign,
    /// A config read from disk, played under the selected mission's rules.
    text: Option<&'a str>,
    source: &'a str,
    player: &'a str,
    idea: Idea,
    seed: u64,
    /// Orders someone gave in a real shift, played in place of the player's.
    script: Option<&'a [(u64, u8)]>,
    /// Save what the seat was sent here, for `--seat-capture`.
    record: Option<std::path::PathBuf>,
}

/// A run that leaves its course: no commands from `from`, then perhaps one
/// order at `act`, then a player who suits the difficulty takes over.
#[derive(Clone, Copy)]
struct Turn {
    from: u64,
    act: u64,
    order: Option<u8>,
}

/// An order by its key on the orders list: 1 to 3 bring one load of heat,
/// power or filters, and 4 to 6 keep supplying them.
fn keyed(key: u8) -> Option<Gesture> {
    let lane = *Lane::ALL.get(usize::from((key.checked_sub(1)?) % 3))?;
    match key {
        1..=3 => Some(supply(lane.key())),
        4..=6 => Some(supply_line(lane, true, None)),
        _ => None,
    }
}

/// The points out of 100 that looking away has to cost for a moment to count
/// as a decision.
const MATTERS: f64 = 10.;
/// How far apart the moments checked are, in ticks.
const CHECKED: u64 = 50;

/// What the player still had to decide. At each step, compare the best result
/// from acting now with the best from looking away for `away` ticks first. The
/// result is a win or a loss, then the lowest reserve and the hull. A step
/// where waiting costs nothing had no decision in it, however much happened.
fn choices(case: &Case, away: u64) -> Result<Value, String> {
    let end = play(case, None)?["end_tick"].as_u64().unwrap_or_default();
    let best = |from: u64, act: u64| -> Result<f64, String> {
        let mut best = f64::MIN;
        for order in [None, Some(1), Some(2), Some(3)] {
            let turn = Turn { from, act, order };
            let rest = &play(case, Some(turn))?["rest"];
            best = best.max(if rest["won"] == true {
                rest["low"].as_f64().unwrap_or_default() * 100.
                    + rest["integrity"].as_f64().unwrap_or_default()
            } else {
                -100.
            });
        }
        Ok(best)
    };
    let steps: Vec<u64> = (0..end).step_by(CHECKED as usize).collect();
    let workers = std::thread::available_parallelism().map_or(1, usize::from);
    let share = steps.len().div_ceil(workers).max(1);
    let costs = std::thread::scope(|scope| {
        let threads: Vec<_> = steps
            .chunks(share)
            .map(|chunk| {
                let best = &best;
                scope.spawn(move || {
                    let cost = |&t: &u64| Ok((t, best(t, t)? - best(t, t + away)?));
                    chunk.iter().map(cost).collect::<Result<Vec<_>, String>>()
                })
            })
            .collect();
        let mut costs = Vec::new();
        for thread in threads {
            costs.extend(thread.join().map_err(|_| "A run stopped")??);
        }
        Ok::<_, String>(costs)
    })?;
    let decisions: Vec<u64> = costs
        .iter()
        .filter(|(_, cost)| *cost >= MATTERS)
        .map(|(t, _)| *t)
        .collect();
    let (from, to) = idle(&decisions, end);
    Ok(json!({
        "decisions": decisions,
        "longest_undecided": { "ticks": to - from, "from": from, "to": to },
    }))
}

/// The longest stretch of a shift without a decision, its start and end
/// included.
fn idle(decisions: &[u64], end: u64) -> (u64, u64) {
    let starts = std::iter::once(0).chain(decisions.iter().copied());
    let ends = decisions.iter().copied().chain([end]);
    starts
        .zip(ends)
        .max_by_key(|(a, b)| b - a)
        .unwrap_or((0, end))
}

fn run(case: &Case) -> Result<Value, String> {
    play(case, None)
}

/// Play a case, with `turn` in place of the player's own choice at one moment.
fn play(case: &Case, turn: Option<Turn>) -> Result<Value, String> {
    let (mode, mut style) = player(case.player, case.idea).ok_or("Unknown player")?;
    let config = case.config.clone();
    let (kind, pace, crew) = (config.kind(), config.pace(), config.crew());
    let roles = if crew { config.supply_roles() } else { &[] };
    let text = match case.text {
        Some(text) => text.to_string(),
        None => config.mission().source(config.level())?,
    };
    // Seeds take a mission's nights in turn.
    let text = (config.mission()).with_night(text, config.level(), case.seed as usize)?;
    let report_shift = (kind == "conflicting_reports").then_some(case.seed);
    let text = if let Some(number) = report_shift {
        super::reports::resolve(&text, number)?
    } else {
        text
    };
    let surges = campaign::surges_in(&text);
    let seeds = campaign::seeds_in(&text);
    let mut host = Host::with_mission(config.clone(), &text, 1, LinkQueue::default())?;
    host.report_shift = report_shift;
    host.start_shift()?;
    let mut desk = Desk::new(host);
    let mut noise = Noise(report_shift.map_or(case.seed, |n| n / 3));
    let mut meter = Meter::default();
    let mut mind = Mind::new();
    if kind == "research_fieldwork" {
        let toss = if noise.unit() < 0.5 {
            "pump"
        } else {
            "culture_bench"
        };
        mind.leaning = style.funds.or(Some(toss));
    }
    let mut ready: Option<u64> = None;
    let mut done = false;
    let mut given = Vec::new();
    // What was done, with the three reserves at the time.
    let mut played = Vec::new();
    let mut script = case.script.unwrap_or_default().iter().peekable();
    // The lowest any reserve gets once the run leaves its course.
    let mut rest = f64::MAX;
    let mut tape = match case.record.as_ref().filter(|_| turn.is_none()) {
        Some(path) => Some(std::io::BufWriter::new(
            std::fs::File::create(path).map_err(|e| format!("{}: {e}", path.display()))?,
        )),
        None => None,
    };
    let mut torn = None;
    let end = loop {
        let sent = desk.sync(|msg| {
            if let Some(tape) = tape.as_mut()
                && let Err(e) = serde_json::to_writer(&mut *tape, msg)
                    .map_err(std::io::Error::from)
                    .and_then(|()| writeln!(tape))
            {
                torn = Some(e);
            }
        });
        if let Some(e) = torn.take() {
            return Err(format!("The recording stopped: {e}"));
        }
        if sent.is_err() {
            meter.refused += 1;
            // The commitment stands. Fall back to direct commands.
            let me = desk.host.selected;
            mind.stopped.insert(me);
        }
        let Desk { host, seat } = &desk;
        let seen = Seen {
            obs: &seat.latest.as_ref().ok_or("No view")?.obs,
            ep: &seat.hello.as_ref().ok_or("No desk")?.episode,
            record: &host.record,
            kind,
            roles,
            closures: &host.closures,
            surges: &surges,
            shore_snow: if kind == "far_shore" {
                basin::cut_off(
                    &host.game.observations()[host.selected as usize],
                    host.game.metadata(),
                    &host.closures,
                )
            } else {
                None
            },
            seeds: &seeds,
            landing: host.landing,
            walks: &host.record.walks,
            pace,
        };
        meter.deliveries(host);
        mind.learn(&seen);
        let tick = seen.obs.tick;
        if let Some(end) = seat.end.clone() {
            meter.panel(&seen);
            meter.quiet = meter.quiet.max(tick - meter.last_news);
            break end;
        }
        meter.look(&seen, mind.plan(&seen, &Style::REFERENCE).is_some());
        if turn.is_some_and(|t| tick >= t.from) {
            for lane in Lane::ALL {
                let (level, max) = seen.tank(lane);
                rest = rest.min(level / max.max(1e-9));
            }
        }
        let taken = turn.is_some_and(|t| tick >= t.act);
        if taken && turn.is_some_and(|t| tick == t.act) {
            style = match config.level() {
                Difficulty::Hard => Style::EXPERT,
                _ => Style::COMPETENT,
            };
            let mid = (style.react.0 + style.react.1) / 2.;
            style.react = (mid, mid);
            ready = None;
            if let Some(gesture) = turn.and_then(|t| t.order).and_then(keyed) {
                let step = Step {
                    who: seen.obs.agent.id,
                    gesture,
                    job: None,
                };
                if desk.issue(&step.gesture).is_ok() {
                    mind.commit(&step, tick);
                }
                desk.host.advance()?;
                continue;
            }
        }
        let step = match mode {
            _ if taken => mind.plan(&seen, &style),
            _ if turn.is_some_and(|t| tick >= t.from) => None,
            _ if case.script.is_some() => {
                let key = script.next_if(|(at, _)| *at <= tick).map(|(_, key)| *key);
                if let Some(gesture) = key.and_then(keyed) {
                    let step = Step {
                        who: seen.obs.agent.id,
                        gesture,
                        job: None,
                    };
                    if desk.issue(&step.gesture).is_ok() {
                        mind.commit(&step, tick);
                        given.push(tick);
                    }
                }
                desk.host.advance()?;
                continue;
            }
            Player::Idle => None,
            Player::OneOrder if style.name == "solo-order" && !done => {
                mind.send_home(&seen, &Style::EXPERT)
            }
            Player::OneOrder => one_order(&mind, &seen, done),
            Player::Switch => {
                let me = seen.obs.agent.id;
                seen.free().contains(&me).then(|| Step {
                    who: me,
                    gesture: if done {
                        supply_line(Power, true, Some(2))
                    } else {
                        supply_line(Heat, false, None)
                    },
                    job: None,
                })
            }
            Player::Posts => posts(&mind, &seen, style.posts, style.count),
            Player::Active => {
                let busy = seen.obs.controlled_scientists.len() - seen.free().len();
                let signal = seen.record.signal_offer.is_some() && !seen.record.repelled;
                (busy < style.hands || signal)
                    .then(|| mind.plan(&seen, &style))
                    .flatten()
            }
        };
        let mut command = None;
        match step {
            None => ready = None,
            Some(step) => {
                // The clock runs while the player notices and reaches for a key.
                let due = *ready.get_or_insert_with(|| {
                    tick + (noise.between(style.react) * pace).round().max(1.) as u64
                });
                if tick >= due && !mind.holds(&seen, &step) {
                    ready = None;
                    command = Some(if noise.unit() < style.slip {
                        slip(&seen, &mut noise)
                    } else {
                        Some(step)
                    });
                }
            }
        }
        if let Some(Some(step)) = command {
            let call = step.gesture.call();
            let tanks = Lane::ALL.map(|l| seen.tank(l).0.round());
            let patches: Vec<_> = seen
                .obs
                .known_nodes
                .iter()
                .filter(|n| n.zone.is_some_and(|z| seen.seeds.contains_key(&z)))
                .map(|n| n.quantity)
                .collect();
            let said = json!([tick, call.tool, call.arguments, tanks, patches]);
            let tool = call.tool;
            match desk.issue(&step.gesture) {
                Ok(()) => {
                    played.push(said);
                    *meter.commands.entry(tool).or_default() += 1;
                    mind.commit(&step, tick);
                    given.push(tick);
                    done = true;
                }
                Err(_) => meter.refused += 1,
            }
        }
        desk.host.advance()?;
    };
    if let Some(mut tape) = tape {
        tape.flush().map_err(|e| e.to_string())?;
    }
    let seat = desk.seat;
    let obs = &seat.latest.as_ref().ok_or("No view")?.obs;
    let s = &obs.base.subsystems;
    let lanes = |f: &dyn Fn(usize) -> Value| -> Value {
        Lane::ALL
            .iter()
            .map(|l| (l.key().to_string(), f(*l as usize)))
            .collect::<serde_json::Map<_, _>>()
            .into()
    };
    let last = [&s.thermal, &s.power, &s.biofilter].map(|s| s.buffer);
    let full = [&s.thermal, &s.power, &s.biofilter].map(|s| s.buffer_max);
    let switches = meter.commands.remove("select_scientist").unwrap_or(0);
    let mut row = json!({
        "mission": config.mission().id,
        "config": case.source,
        "player": style.name,
        "idea": idea_name(case.idea),
        "mode": if crew { "crew" } else { "commander" },
        "difficulty": config.level(),
        "pace_tps": pace,
        "seed": case.seed,
        "outcome": end.outcome,
        "end_tick": obs.tick,
        "max_ticks": desk.host.episode.max_ticks,
        "objectives_met": end.score["objectives_met"],
        "objectives": end.score["objectives"],
        "reserve_max": lanes(&|i| json!(full[i])),
        "reserve_low": lanes(&|i| json!(meter.low[i])),
        "reserve_end": lanes(&|i| json!(last[i])),
        "integrity_low": meter.integrity,
        "integrity_end": obs.base.integrity,
        // Ticks at which each objective was first met, null while unmet.
        "objective_ticks": desk.host.record.at,
        "warnings": meter.warnings,
        "deliveries": {"player": meter.trips.0, "companions": meter.trips.1},
        "trip_ticks": lanes(&|i| json!(meter.trip_ticks[i])),
        "trips_broken_off": lanes(&|i| json!(meter.broken_off[i])),
        "commands": meter.commands.values().sum::<u64>(),
        "commands_by_tool": meter.commands,
        "switches": switches,
        "refused": meter.refused,
        "worth_doing_ticks": meter.worth,
        "command_ticks": given,
        "played": played,
        "longest_quiet_ticks": meter.quiet,
        "turned": meter.turned.iter().map(|c| c.1).collect::<Vec<_>>(),
        "treated": meter.treated.iter().map(|c| c.1).collect::<Vec<_>>(),
        "highest_exposure": meter.exposed,
        "care": meter.care,
        "longest_dead_stretch": {
            "ticks": meter.longest.1 - meter.longest.0,
            "from": meter.longest.0,
            "to": meter.longest.1,
        },
        "rest": {
            "won": end.outcome == "win",
            "low": rest,
            "integrity": obs.base.integrity,
            "end": obs.tick,
        },
    });
    row["repelled"] = json!(desk.host.record.repelled);
    row["last_signal"] = json!(desk.host.record.last_signal);
    row["missed"] = json!(desk.host.record.missed);
    row["funded"] = json!(obs.research_unlocked);
    if obs.extraction.is_some() {
        row["hold"] = json!(crate::seat::hud::hold_counts(obs));
    }
    row["process_ticks"] = json!(desk.host.game.metadata().params.process_duration);
    Ok(row)
}

/// The first order anyone would think of, repeated only if it stops short.
fn one_order(mind: &Mind, seen: &Seen, done: bool) -> Option<Step> {
    let me = seen.obs.agent.id;
    if !seen.free().contains(&me) || (done && !mind.stopped.contains(&me)) {
        return None;
    }
    if seen.kind == "send_home" {
        return mind.send_home(seen, &Style::COMPETENT);
    }
    let relay = seen.goal(|g| matches!(g, Goal::BuildStructure { .. }));
    let lane = mind
        .needs(seen, &Style::REFERENCE)
        .into_iter()
        .find(|l| guide::missing(seen.obs, l.good()))
        .unwrap_or(Heat);
    Some(Step {
        who: me,
        gesture: if relay {
            Gesture::Controller {
                tool: "standing_order".into(),
                arguments: json!({ "kind": "build_relay" }),
            }
        } else {
            supply(lane.key())
        },
        job: None,
    })
}

/// Everyone named gets one repeating order.
fn posts(mind: &Mind, seen: &Seen, lanes: &[Lane], loads: Option<usize>) -> Option<Step> {
    let me = seen.obs.agent.id;
    let crew = &seen.obs.controlled_scientists;
    let (who, lane) = crew
        .iter()
        .map(|c| c.scientist)
        .zip(lanes)
        .find(|(k, _)| seen.obs.orders.iter().all(|o| o.scientist != *k))?;
    (who != me || seen.free().contains(&me)).then(|| Step {
        who,
        gesture: if who == me {
            supply_line(*lane, true, loads)
        } else {
            select(who)
        },
        job: mind.jobs.get(&who).copied(),
    })
}

/// A wasted decision: a walk to the wrong place, or no command at all.
fn slip(seen: &Seen, noise: &mut Noise) -> Option<Step> {
    let here = seen.obs.agent.zone?;
    if !seen.obs.available_actions.can_move || input::in_flight(Some(seen.obs)) {
        return None;
    }
    let near: Vec<_> = seen
        .ep
        .routes
        .iter()
        .filter_map(|r| {
            (r.zone_a == here)
                .then_some(r.zone_b)
                .or((r.zone_b == here).then_some(r.zone_a))
        })
        .collect();
    let pick = (noise.unit() * (near.len() + 1) as f64) as usize;
    let zone = *near.get(pick)?;
    Some(Step {
        who: seen.obs.agent.id,
        gesture: Gesture::MoveZone(zone),
        job: None,
    })
}

const USAGE: &str = "\
Play missions with simulated players and write one JSON row per run.

thaw-viewer --playtest-expedition [options]
  --mission ID      mission to play, or all (default all). Repeatable.
  --config PATH     play this config under the one --mission's rules: its
                    crew roles, briefing and named idea
  --players LIST    idle,one-order,novice,competent,expert,skip-idea (default)
                    line-heat, line-power, line-air: one repeating order
                    twos-heat, twos-power: the same, two loads a trip
                    full-packs, posts: other plans that might win
                    camp, big-trip: put up a field station or call everyone south
                    camp-quick, big-trip-quick: the same plans at the expert pace
                    cache, cache-quick: pass raw loads through the station cache
                    take-loads: ask for raw loads and work the bench in person
                    first-warning: isolate the first scientist to report
                    pump-quick, bench-quick: expert on either research branch
                    pump-no-forecast, bench-no-forecast: same, ignoring snow
                    learner: competent, and ignores a warning until hurt
                    home-early, home-early-quick, farthest-first, all-at-warning:
                    when to call people home for the forecast landing
                    one-switch: one full heat trip, then a repeating order for
                    two loads of power
  --crew MODE       crew, commander or both (default both where companions exist)
  --difficulty LIST calm,standard,hard (default standard). A --config file
                    is played as written, at that difficulty's pace.
  --seeds LIST      player noise seeds, such as 1,2,3 (default 1)
  --idea NAME       what skip-idea leaves out: deliver, triage, clean_air,
                    arrive_early, detour, repel, interact, repair, quarantine,
                    in_range, melting, move_on, handoff, together, split_cargo, forecast
  --script LIST     give these orders in place of the player's, such as
                    50:5,1180:4: the tick, then the key on the orders list
  --choices TICKS   find when the player had something to decide: when looking
                    away for this long would have cost them. Slow.
  --record DIR      save each run as a seat recording in DIR, to watch or film
                    with --seat-capture
  --out PATH        write the JSON here. Required: the simulator narrates to
                    standard output";

/// The `--playtest-expedition` entry point.
pub fn main(args: impl Iterator<Item = String>) -> Result<(), String> {
    let mut args = args;
    let mut missions: Vec<String> = Vec::new();
    let mut players: Vec<String> = PLAYERS.map(String::from).to_vec();
    let (mut crews, mut levels) = (vec![true, false], vec![Difficulty::Standard]);
    let (mut path, mut seeds, mut idea, mut out) = (None, vec![1], None, None);
    let (mut script, mut away) = (None::<Vec<(u64, u8)>>, None);
    let mut tapes = None::<std::path::PathBuf>;
    while let Some(flag) = args.next() {
        if matches!(flag.as_str(), "-h" | "--help") {
            println!("{USAGE}");
            return Ok(());
        }
        let value = args.next().ok_or(format!("{flag} needs a value"))?;
        let bad = || format!("{flag} doesn't take {value}");
        match flag.as_str() {
            "--mission" => missions.push(value.clone()),
            "--config" => path = Some(value.clone()),
            "--players" => {
                players = value.split(',').map(String::from).collect();
                let known = |p: &str| PLAYERS.contains(&p) || PLANS.contains(&p);
                if !players.iter().all(|p| known(p)) {
                    return Err(bad());
                }
            }
            "--crew" => {
                crews = match value.as_str() {
                    "crew" => vec![true],
                    "commander" => vec![false],
                    "both" => vec![true, false],
                    _ => return Err(bad()),
                }
            }
            "--difficulty" => {
                levels = value
                    .split(',')
                    .map(|v| {
                        Difficulty::ALL
                            .into_iter()
                            .find(|d| d.name().eq_ignore_ascii_case(v))
                            .ok_or_else(bad)
                    })
                    .collect::<Result<_, _>>()?
            }
            "--seeds" => {
                seeds = value
                    .split(',')
                    .map(|s| s.parse().map_err(|_| bad()))
                    .collect::<Result<_, _>>()?
            }
            "--idea" => idea = Some(IDEAS.iter().find(|(n, _)| *n == value).ok_or_else(bad)?.1),
            "--script" => {
                let order = |v: &str| {
                    let (at, key) = v.split_once(':')?;
                    Some((at.parse().ok()?, key.parse().ok().filter(|k| *k < 7)?))
                };
                script = Some(
                    (value.split(',').map(order))
                        .collect::<Option<_>>()
                        .ok_or_else(bad)?,
                );
            }
            "--choices" => away = Some(value.parse::<u64>().map_err(|_| bad())?),
            "--record" => tapes = Some(value.clone().into()),
            "--out" => out = Some(value.clone()),
            _ => return Err(format!("Unknown option {flag}\n\n{USAGE}")),
        }
    }
    let out = out.ok_or("Name a file for the rows with --out")?;
    if path.is_some() && (missions.len() != 1 || missions[0] == "all") {
        return Err("--config needs one --mission whose rules it follows".into());
    }
    if missions.is_empty() || missions.iter().any(|m| m == "all") {
        missions = campaign::CHAPTERS
            .iter()
            .chain(campaign::CHALLENGES.iter().copied().flatten())
            .map(|c| c.id.to_string())
            .collect();
    }
    if let Some(dir) = &tapes {
        std::fs::create_dir_all(dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    }
    let text = path
        .as_ref()
        .map(|p| std::fs::read_to_string(p).map_err(|e| format!("{p}: {e}")))
        .transpose()?;
    let mut rows = Vec::new();
    for id in &missions {
        let mut base = Campaign::default();
        if !base.select(id) {
            return Err(format!("Unknown mission {id}"));
        }
        for &companions in &crews {
            if companions && !base.supports_crew() {
                if crews.len() == 1 {
                    return Err(format!("{id} has no companions. Use --crew commander."));
                }
                continue;
            }
            if !companions && !base.supports_commander() {
                if crews.len() == 1 {
                    return Err(format!("{id} has no commander. Use --crew crew."));
                }
                continue;
            }
            let offered = |d: &Difficulty| base.mission().offers(*d);
            for (&difficulty, player) in levels
                .iter()
                .filter(|d| path.is_some() || offered(d))
                .flat_map(|p| players.iter().map(move |n| (p, n)))
            {
                for &seed in &seeds {
                    let case = Case {
                        config: Campaign {
                            companions,
                            difficulty,
                            ..base.clone()
                        },
                        text: text.as_deref(),
                        source: path.as_deref().unwrap_or(id),
                        player,
                        idea: idea.unwrap_or_else(|| idea_of(base.kind())),
                        seed,
                        script: script.as_deref(),
                        record: tapes.as_ref().map(|dir| {
                            let mode = if companions { "crew" } else { "commander" };
                            let level = difficulty.name().to_lowercase();
                            dir.join(format!("{id}-{mode}-{level}-{player}-{seed}.jsonl"))
                        }),
                    };
                    let named = |e| format!("{id}, {player}: {e}");
                    let mut row = run(&case).map_err(named)?;
                    if let Some(away) = away {
                        row["choices"] = choices(&case, away).map_err(named)?;
                    }
                    rows.push(row);
                }
            }
        }
    }
    let report = serde_json::to_string_pretty(&rows).map_err(|e| e.to_string())?;
    std::fs::write(&out, report + "\n").map_err(|e| format!("{out}: {e}"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn case<'a>(id: &str, player: &'a str, text: Option<&'a str>) -> Case<'a> {
        let mut config = Campaign {
            difficulty: Difficulty::Standard,
            ..Campaign::default()
        };
        assert!(config.select(id));
        Case {
            idea: idea_of(config.kind()),
            config,
            text,
            source: "test",
            player,
            seed: 7,
            script: None,
            record: None,
        }
    }

    /// First supply, cut to a short shift so the test stays quick.
    fn short() -> String {
        let text = campaign::CHAPTERS[0].config;
        let cut = text.replace("max_ticks = 3600", "max_ticks = 500");
        assert_ne!(text, cut);
        cut
    }

    #[test]
    fn an_idle_player_gives_no_commands_and_leaves_work_undone() {
        let text = short();
        let r = run(&case("first_supply", "idle", Some(&text))).unwrap();
        assert_eq!(r["commands"], 0);
        assert_eq!(r["end_tick"], 500);
        assert_ne!(r["outcome"], "win");
        // Heat is Fourier's lane and nobody ever starts it.
        assert!(r["worth_doing_ticks"].as_u64().unwrap() > 490, "{r}");
    }

    #[test]
    fn a_recorded_run_plays_the_same_and_reads_back_to_its_end() {
        let text = short();
        let mut c = case("first_supply", "expert", Some(&text));
        let plain = run(&c).unwrap();
        let path = std::env::temp_dir().join(format!("thaw-tape-{}.jsonl", std::process::id()));
        c.record = Some(path.clone());
        assert_eq!(run(&c).unwrap(), plain);
        let tape = std::fs::read_to_string(&path).unwrap();
        let _ = std::fs::remove_file(&path);
        let mut seat = SeatState::new(true);
        for line in tape.lines() {
            seat.apply(serde_json::from_str(line).unwrap());
        }
        assert!(seat.hello.is_some());
        assert_eq!(seat.latest.unwrap().obs.tick, 500);
        assert_eq!(json!(seat.end.unwrap().outcome), plain["outcome"]);
    }

    #[test]
    fn a_seeded_novice_repeats_and_another_seed_differs() {
        let text = short();
        let mut c = case("first_supply", "novice", Some(&text));
        let first = run(&c).unwrap();
        assert_eq!(first, run(&c).unwrap());
        c.seed = 8;
        let mut other = run(&c).unwrap();
        other["seed"] = json!(7);
        assert_ne!(first, other);
    }

    #[test]
    fn a_config_from_disk_changes_the_mission_and_keeps_its_rules() {
        let text = short().replace("initial_buffer = 24.0", "initial_buffer = 15.5");
        let r = run(&case("first_supply", "idle", Some(&text))).unwrap();
        assert_eq!(r["mode"], "crew");
        let lanes: BTreeSet<_> = r["warnings"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|w| w["status"] == "low")
            .map(|w| w["lane"].as_str().unwrap())
            .collect();
        assert!(lanes.contains("thermal"), "{r}");
    }

    /// First supply with four loads of fuel to bring, from ice that melts a
    /// third of the way through.
    #[test]
    fn a_competent_player_fetches_the_ice_before_it_melts() {
        let mut text = campaign::CHAPTERS[0].config.to_string();
        for (from, to) in [
            (
                r#"item = "FuelRod", quantity = 6"#,
                r#"item = "FuelRod", quantity = 20"#,
            ),
            (
                r#"resource_type = "cryo_crystal","#,
                r#"resource_type = "cryo_crystal", degrade_at_thaw_level = 0.5,"#,
            ),
            ("thaw_rate = 0.0\n", "thaw_rate = 0.0004\n"),
            (
                "thaw_centers = [{ intensity = 1.0, position = { x = 0.0, y = 0.0 } }]",
                "thaw_centers = [{ intensity = 1.0, position = { x = 360.0, y = -100.0 } }]",
            ),
        ] {
            assert_eq!(text.matches(from).count(), 1, "{from}");
            text = text.replace(from, to);
        }
        let fuel = |player| {
            let mut c = case("first_supply", player, Some(&text));
            c.idea = Idea::Melting;
            run(&c).unwrap()["objective_ticks"][1].clone()
        };
        assert!(fuel("competent").as_u64().is_some_and(|t| t < 1800));
        assert_eq!(fuel("skip-idea"), json!(null));
    }

    #[test]
    fn a_shift_counts_the_stretch_before_the_first_decision_and_after_the_last() {
        assert_eq!(idle(&[], 900), (0, 900));
        assert_eq!(idle(&[400, 450], 900), (450, 900));
        assert_eq!(idle(&[500, 600], 900), (0, 500));
    }

    /// The fifth cold player's first win on Standard. They had nothing to
    /// decide once the snow had caught nobody.
    #[test]
    fn a_real_shift_replays_from_its_orders() {
        let orders = [(60, 4), (750, 5), (1080, 2), (1530, 5)];
        let mut c = case("night_shift", "competent", None);
        c.script = Some(&orders);
        let row = run(&c).unwrap();
        assert_eq!(row["command_ticks"], json!([60, 750, 1080, 1530]));
    }

    #[test]
    fn every_player_has_a_style_of_its_own() {
        for name in PLAYERS.into_iter().chain(PLANS) {
            assert_eq!(player(name, Idea::Repel).unwrap().1.name, name);
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn aftershock_needs_glass_whichever_job_goes_first() {
        for player in ["competent", "relay-first", "skip-idea"] {
            let c = case("aftershock_919", player, None);
            let row = run(&c).unwrap();
            assert_eq!(row["outcome"] == "win", player != "skip-idea", "{row}");
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn both_routes_to_the_far_shore_keep_nansen_running() {
        for level in Difficulty::ALL {
            let plans = if level == Difficulty::Hard {
                ["camp-quick", "big-trip-quick", "skip-idea"]
            } else {
                ["camp", "big-trip", "skip-idea"]
            };
            for plan in plans {
                let mut c = case("far_shore", plan, None);
                c.config.difficulty = level;
                c.config.companions = true;
                c.seed = 101;
                let row = run(&c).unwrap();
                assert_eq!(
                    row["outcome"] == "win",
                    plan != "skip-idea",
                    "{level:?} {plan}: {row}"
                );
                if plan != "skip-idea" {
                    assert_eq!(row["end_tick"], 5400);
                    assert_eq!(row["refused"], 0);
                    let commands = row["played"].as_array().unwrap();
                    let command = |kind| commands.iter().any(|a| a[2]["kind"] == kind);
                    assert_eq!(command("build_station"), plan.starts_with("camp"));
                    assert_eq!(command("rally"), plan.starts_with("big-trip"));
                }
            }
        }
    }

    /// Both ways of calling people by name can drive the animal off
    /// and finish the shipments. Waiting for it to land is too late.
    #[test]
    #[ignore = "full mission playthroughs"]
    fn named_calls_win_the_whole_shift_in_three_signals() {
        for level in [Difficulty::Calm, Difficulty::Standard, Difficulty::Hard] {
            let hard = level == Difficulty::Hard;
            let (early, late) = if hard {
                ("home-early-quick", "expert")
            } else {
                ("home-early", "farthest-first")
            };
            for player in [early, late] {
                let mut c = case("three_signals", player, None);
                c.config.difficulty = level;
                let row = run(&c).unwrap();
                assert_eq!(row["outcome"], "win", "{level:?} {player}: {row}");
                assert_eq!(row["objective_ticks"][3], row["end_tick"]);
                let orders = row["played"].as_array().unwrap();
                let called: BTreeSet<_> = orders
                    .iter()
                    .filter(|o| o[2]["kind"] == "rally")
                    .filter_map(|o| o[2]["to"].as_str())
                    .collect();
                assert!(!called.contains("all"));
                assert_eq!(called.len(), if hard { 3 } else { 2 });
                assert!(orders.iter().any(|o| o[2]["kind"] == "count"));
            }
            for idea in [Idea::Together, Idea::Repel] {
                let mut c = case("three_signals", "skip-idea", None);
                (c.config.difficulty, c.idea) = (level, idea);
                let row = run(&c).unwrap();
                assert_ne!(row["outcome"], "win", "{level:?} {idea:?}");
                assert!(row["objective_ticks"][0].is_null());
            }
        }
    }

    /// Late in the campaign Hard still takes an expert. A competent player
    /// loses some of these shifts, and the same player is safe on Standard.
    #[test]
    #[ignore = "full mission playthroughs"]
    fn hard_stays_hard_late_in_the_campaign() {
        const SHIFTS: u64 = 10;
        for id in ["cut_road", "three_signals", "send_home"] {
            let wins = |player: &str, level: Difficulty| {
                let seeds = 1..=SHIFTS;
                seeds
                    .filter(|&seed| {
                        let mut c = case(id, player, None);
                        (c.config.difficulty, c.seed) = (level, seed);
                        run(&c).unwrap()["outcome"] == "win"
                    })
                    .count() as u64
            };
            assert_eq!(wins("expert", Difficulty::Hard), SHIFTS, "{id}");
            assert_eq!(wins("competent", Difficulty::Standard), SHIFTS, "{id}");
            let hard = wins("competent", Difficulty::Hard);
            assert!((1..SHIFTS).contains(&hard), "{id}: {hard} of {SHIFTS}");
        }
    }

    /// Hauling ore all season leaves Kepler short of power, so choosing what to
    /// stock keeps Nansen going much longer.
    #[test]
    #[ignore = "full mission playthroughs"]
    fn one_repeating_order_does_not_hold_the_long_watch() {
        let watch = |player: &str, level: Difficulty| {
            let mut total = 0;
            for seed in 1..=4 {
                let mut c = case("long_watch_412", player, None);
                (c.config.difficulty, c.seed) = (level, seed);
                total += run(&c).unwrap()["end_tick"].as_u64().unwrap();
            }
            total
        };
        for level in Difficulty::ALL {
            let line = watch("line-heat", level);
            let expert = watch("expert", level);
            assert!(expert * 10 > line * 13, "{level:?}: {expert} and {line}");
            let competent = watch("competent", level);
            assert!(competent > line && competent < expert, "{level:?}");
        }
    }

    /// Quick digging and slow bench work: a first-time player usually gets the
    /// Calm order in, and nobody does who carries and processes alone.
    #[test]
    #[ignore = "full mission playthroughs"]
    fn calm_on_the_cut_road_forgives_slow_hands_but_not_working_alone() {
        let wins = |player: &str| {
            let seeds = 70_001..=70_030;
            seeds
                .filter(|&seed| {
                    let mut c = case("cut_road", player, None);
                    (c.config.difficulty, c.seed) = (Difficulty::Calm, seed);
                    run(&c).unwrap()["outcome"] == "win"
                })
                .count()
        };
        assert!(wins("novice") > 15);
        assert_eq!(wins("skip-idea"), 0);
    }

    /// Each branch wins on its own terms. Never choosing loses, and so does a
    /// trail nobody opens.
    #[test]
    #[ignore = "full mission playthroughs"]
    fn either_branch_wins_open_the_living_basin() {
        for level in [Difficulty::Calm, Difficulty::Standard, Difficulty::Hard] {
            for (player, wins) in [
                ("pump-quick", true),
                ("bench-quick", true),
                ("skip-idea", false),
            ] {
                let mut c = case("research_fieldwork", player, None);
                c.config.difficulty = level;
                let row = run(&c).unwrap();
                assert_eq!(row["outcome"] == "win", wins, "{level:?} {player}: {row}");
            }
            if level == Difficulty::Hard {
                for player in ["pump-no-forecast", "bench-no-forecast"] {
                    let mut c = case("research_fieldwork", player, None);
                    c.config.difficulty = level;
                    let row = run(&c).unwrap();
                    assert_ne!(row["outcome"], "win", "{player} ignored the snow: {row}");
                }
            }
            let mut c = case("research_fieldwork", "skip-idea", None);
            c.config.difficulty = level;
            c.idea = Idea::Interact;
            assert_ne!(run(&c).unwrap()["outcome"], "win", "{level:?}, trail shut");
        }
    }

    /// A full pack from the far crystal is as good a plan as short stays at the
    /// near one.
    #[test]
    #[ignore = "full mission playthroughs"]
    fn each_visit_is_its_own_decision_in_field_emergency() {
        let wins = |level: Difficulty, player: &str| {
            let won = |seed| {
                let mut c = case("field_emergency", player, None);
                (c.config.difficulty, c.seed) = (level, seed);
                run(&c).unwrap()["outcome"] == "win"
            };
            (0..8).filter(|seed| won(*seed)).count()
        };
        for level in Difficulty::ALL {
            assert!(wins(level, "expert") >= 7, "{level:?}");
            // Waiting out every visit starves the station.
            for player in ["idle", "one-order", "skip-idea"] {
                assert_eq!(wins(level, player), 0, "{level:?} {player}");
            }
        }
        let judged = wins(Difficulty::Standard, "competent");
        assert!(judged >= 6 && judged >= wins(Difficulty::Standard, "always-calls"));
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn the_long_walk_wins_one_more_reading() {
        for level in [Difficulty::Calm, Difficulty::Standard, Difficulty::Hard] {
            for (player, wins) in [("long-walk", true), ("skip-idea", false)] {
                let mut c = case("one_more_reading", player, None);
                c.config.difficulty = level;
                let r = run(&c).unwrap();
                assert_eq!(r["outcome"] == "win", wins, "{level:?} {player}");
            }
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn exposure_decides_the_basin_breathes() {
        let won = |level: Difficulty, player: &str, idea: Idea| {
            let mut c = case("basin_breathes", player, None);
            (c.config.difficulty, c.idea) = (level, idea);
            run(&c).unwrap()["outcome"] == "win"
        };
        for (level, winners) in [
            (Difficulty::Calm, &["novice", "competent", "expert"][..]),
            // Everyone takes turns, or three go and the fourth hauls.
            (
                Difficulty::Standard,
                &["competent", "expert", "three-divers"],
            ),
            (Difficulty::Hard, &["expert"]),
        ] {
            for player in winners {
                assert!(won(level, player, Idea::Gauge), "{level:?} {player}");
            }
            for player in ["idle", "one-order", "line-air", "posts", "skip-idea"] {
                assert!(!won(level, player, Idea::Gauge), "{level:?} {player}");
            }
            // Nobody has to be treated on Calm.
            let untreated = won(level, "skip-idea", Idea::Treat);
            assert_eq!(untreated, level == Difficulty::Calm, "{level:?}");
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn the_good_crystal_decides_changing_habitat() {
        let play_on = |level: Difficulty, player: &str, seed: u64| {
            let mut c = case("changing_habitat", player, None);
            c.config.difficulty = level;
            c.seed = seed;
            let r = run(&c).unwrap();
            let end = r["outcome"].as_str().unwrap().to_string();
            (
                end,
                r["end_tick"].as_u64().unwrap(),
                r["max_ticks"].as_u64().unwrap(),
            )
        };
        let play = |level, player| play_on(level, player, 1);
        // A novice makes mistakes, and still usually wins on Calm.
        let won = |&seed: &u64| play_on(Difficulty::Calm, "novice", seed).0 == "win";
        let wins = (1..=9).filter(won).count();
        assert!(wins >= 5, "a novice won {wins} of 9");
        for (level, winners) in [
            (Difficulty::Calm, &["competent", "expert"][..]),
            (Difficulty::Standard, &["competent", "expert"]),
            (Difficulty::Hard, &["expert"]),
        ] {
            for player in winners {
                assert_eq!(play(level, player).0, "win", "{level:?} {player}");
            }
            // Whoever leaves Kepler to it runs out of good crystal.
            for player in ["skip-idea", "one-order", "line-power", "posts"] {
                assert_ne!(play(level, player).0, "win", "{level:?} {player}");
            }
            // Left alone, the station falls before the shift is over.
            let (outcome, end, last) = play(level, "idle");
            assert!(outcome != "win" && end < last, "{level:?} {outcome} {end}");
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn mining_last_costs_the_seed_reserve() {
        for level in Difficulty::ALL {
            for player in ["expert", "skip-idea", "one-order", "idle"] {
                let mut shift = case("seed_reserve_913", player, None);
                shift.config.difficulty = level;
                let result = run(&shift).unwrap();
                assert_eq!(
                    result["outcome"] == "win",
                    player == "expert",
                    "{level:?} {player}: {result}"
                );
            }
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn leaving_half_a_patch_decides_the_living_colony() {
        let play = |level: Difficulty, player: &str, seed: u64| {
            let mut c = case("living_colony", player, None);
            c.config.difficulty = level;
            c.seed = seed;
            run(&c).unwrap()["outcome"].as_str().unwrap().to_string()
        };
        let wins = (1..=9)
            .filter(|&seed| play(Difficulty::Calm, "novice", seed) == "win")
            .count();
        assert!(wins >= 5, "a novice won {wins} of 9");
        for level in Difficulty::ALL {
            assert_eq!(play(level, "expert", 1), "win", "{level:?}");
            // Whoever strips the patch has nothing left to finish with.
            for player in ["skip-idea", "one-order", "idle"] {
                assert_ne!(play(level, player, 1), "win", "{level:?} {player}");
            }
        }
        for level in [Difficulty::Calm, Difficulty::Standard] {
            assert_eq!(play(level, "competent", 1), "win", "{level:?}");
        }
    }

    #[test]
    #[ignore = "full mission playthroughs"]
    fn a_competent_player_wins_every_mission_the_lab_ships_with() {
        for id in campaign::CHAPTERS
            .iter()
            .chain(campaign::CHALLENGES.iter().copied().flatten())
            .map(|c| c.id)
        {
            for companions in [true, false] {
                let mut c = case(id, "competent", None);
                c.config.companions = companions;
                if companions != c.config.crew() || c.config.endurance() {
                    continue;
                }
                if id == "conflicting_reports" {
                    // Each map seed has two affected nights and a clean one.
                    // Check the Standard win rate for each schedule separately.
                    for schedule in 0..3 {
                        let mut wins = 0;
                        for seed in 1..=10 {
                            c.seed = 3 * seed + schedule;
                            if run(&c).unwrap()["outcome"] == "win" {
                                wins += 1;
                            }
                        }
                        assert!(wins > 5, "{id} schedule {schedule}: {wins}/10");
                    }
                } else {
                    let r = run(&c).unwrap();
                    assert_eq!(r["outcome"], "win", "{r}");
                }
            }
        }
    }
}

#[cfg(test)]
mod through;
