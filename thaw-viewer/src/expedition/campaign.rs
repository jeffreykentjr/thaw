//! The expedition log contains the crew's concerns. Objectives come from the simulator.
use serde::{Deserialize, Serialize};
use std::{
    collections::{BTreeMap, BTreeSet},
    path::PathBuf,
    sync::LazyLock,
};

// Keep editorial changes independent of the mission rules and saved commands.
#[derive(Deserialize)]
pub struct Dispatch {
    pub sender: String,
    pub opening: String,
    pub reply: String,
}

/// Both missions publish the calendar. Their difficulties share the same
/// phases, even when the last shift ends before the cycle is over.
fn cycle(config: &str) -> Vec<(String, u64)> {
    let calendar: toml::Table = config.parse().expect("mission calendar");
    calendar["world_seasons"]["phases"]
        .as_array()
        .unwrap()
        .iter()
        .map(|phase| {
            let name = phase["name"].as_str().unwrap().to_owned();
            let ticks = phase["duration_ticks"].as_integer().unwrap();
            (name, ticks.try_into().unwrap())
        })
        .collect()
}

/// The phase of the next tick and how much of it remains.
pub(super) fn season(kind: &str, tick: u64) -> Option<(&'static str, u64)> {
    static WATCH: LazyLock<Vec<(String, u64)>> =
        LazyLock::new(|| cycle(include_str!("../../challenges/long_watch_412.toml")));
    static RESERVE: LazyLock<Vec<(String, u64)>> =
        LazyLock::new(|| cycle(include_str!("../../challenges/seed_reserve_913.toml")));
    let phases = match kind {
        "long_watch" => &*WATCH,
        "seed_reserve" => &*RESERVE,
        _ => return None,
    };
    let mut elapsed = tick % phases.iter().map(|(_, duration)| duration).sum::<u64>();
    for (name, duration) in phases {
        if elapsed < *duration {
            return Some((name, duration - elapsed));
        }
        elapsed -= duration;
    }
    unreachable!("at least one season has a positive length")
}

impl Chapter {
    /// The hour the mission is lit for (`hours` in assets/look.ron).
    pub fn hour(&self) -> Option<&'static str> {
        (self.id == "night_shift").then_some("night")
    }

    fn changes(&self, difficulty: Difficulty) -> Option<&'static str> {
        match difficulty {
            Difficulty::Calm => self.calm,
            Difficulty::Standard => None,
            Difficulty::Hard => self.hard,
        }
    }

    pub fn offers(&self, difficulty: Difficulty) -> bool {
        difficulty != Difficulty::Hard || self.hard.is_some()
    }

    /// The config to play.
    pub fn text(&self, difficulty: Difficulty) -> Result<String, String> {
        let text = self.source(difficulty)?;
        if self.id == "conflicting_reports" {
            return super::reports::resolve(&text, 3);
        }
        Ok(text)
    }

    /// The base episode on this difficulty, before a new shift is drawn.
    pub(super) fn source(&self, difficulty: Difficulty) -> Result<String, String> {
        let Some(changes) = self.changes(difficulty) else {
            return Ok(self.config.into());
        };
        let read = |text: &str| -> Result<toml::Table, String> {
            text.parse()
                .map_err(|e| format!("{} on {}: {e}", self.title, difficulty.name()))
        };
        let mut config = read(self.config)?;
        overlay(&mut config, read(changes)?);
        toml::to_string(&config).map_err(|e| e.to_string())
    }

    /// The config to play on one attempt. Missions with authored nights differ
    /// in when and where a leviathan comes.
    pub(super) fn text_on(&self, difficulty: Difficulty, night: usize) -> Result<String, String> {
        self.with_night(self.text(difficulty)?, difficulty, night)
    }

    /// Put one of the mission's nights in `text`, unless it has its own visits.
    pub(super) fn with_night(
        &self,
        text: String,
        difficulty: Difficulty,
        night: usize,
    ) -> Result<String, String> {
        let nights = self.nights(difficulty)?;
        let Some(visits) = nights.get(night % nights.len().max(1)) else {
            return Ok(text);
        };
        let mut config: toml::Table = text.parse().map_err(|e| format!("{}: {e}", self.title))?;
        let fauna = config.get_mut("fauna").and_then(toml::Value::as_table_mut);
        let fauna = fauna.ok_or_else(|| format!("{} has no animals", self.title))?;
        if fauna.contains_key("schedule") {
            return Ok(text);
        }
        let row = |&[tick, zone, stay]: &[i64; 3]| {
            toml::Value::Table(toml::Table::from_iter([
                ("kind".into(), "leviathan".into()),
                ("at_tick".into(), tick.into()),
                ("zone".into(), zone.into()),
                ("departure_ticks".into(), stay.into()),
            ]))
        };
        let visits = visits.iter().map(row).collect();
        fauna.insert("schedule".into(), toml::Value::Array(visits));
        toml::to_string(&config).map_err(|e| e.to_string())
    }

    /// The tick, site and stay of each visit, on each night.
    fn nights(&self, difficulty: Difficulty) -> Result<Vec<Vec<[i64; 3]>>, String> {
        let Some(nights) = self.nights else {
            return Ok(Vec::new());
        };
        let mut nights: BTreeMap<Difficulty, Vec<Vec<[i64; 3]>>> =
            toml::from_str(nights).map_err(|e| format!("{} nights: {e}", self.title))?;
        Ok(nights.remove(&difficulty).unwrap_or_default())
    }

    pub fn dispatch(&self) -> &'static Dispatch {
        static LETTERS: LazyLock<BTreeMap<String, Dispatch>> = LazyLock::new(|| {
            serde_json::from_str(include_str!("dispatches.json")).expect("Invalid station letters")
        });
        &LETTERS[self.id]
    }

    /// Identifies the mission's exact text, so a saved shift can tell that the
    /// mission has changed. FNV-1a, blind to line endings: a Windows checkout
    /// builds the same missions.
    pub fn fingerprint(&self, difficulty: Difficulty) -> String {
        let changes = self.changes(difficulty).unwrap_or_default();
        let shifts = if self.id == "conflicting_reports" {
            super::reports::SHIFTS
        } else {
            ""
        };
        let hash = self
            .config
            .bytes()
            .chain(changes.bytes())
            .chain(shifts.bytes())
            .chain(self.nights.unwrap_or_default().bytes())
            .filter(|b| *b != b'\r')
            .fold(0xcbf2_9ce4_8422_2325_u64, |h, b| {
                (h ^ u64::from(b)).wrapping_mul(0x0100_0000_01b3)
            });
        format!("{hash:016x}")
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Chapter {
    pub id: &'static str,
    pub title: &'static str,
    pub task: &'static str,
    pub config: &'static str,
    /// Plays with the ceramic and glass recipes of the custom registry.
    pub custom_materials: bool,
    /// The settings that Calm and Hard change in `config`, which is Standard.
    /// A mission without them plays Standard at each pace, and has no Hard.
    pub calm: Option<&'static str>,
    pub hard: Option<&'static str>,
    /// When and where a leviathan comes, for missions that vary it.
    pub nights: Option<&'static str>,
}

/// Pace and pressure together. Saved in profiles and shifts, so a variant is
/// never renamed.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Difficulty {
    #[default]
    Calm,
    Standard,
    Hard,
}

impl Difficulty {
    pub const ALL: [Self; 3] = [Self::Calm, Self::Standard, Self::Hard];

    pub fn name(self) -> &'static str {
        match self {
            Self::Calm => "Calm",
            Self::Standard => "Standard",
            Self::Hard => "Hard",
        }
    }

    /// The pace switch from before difficulty: Learning or Standard.
    pub(super) fn from_slow(slow: bool) -> Self {
        if slow { Self::Calm } else { Self::Standard }
    }
}

/// Each bank sows the other on fixed ticks while it has enough plants.
#[derive(Clone, Copy, Debug)]
pub(super) struct Patch {
    pub keep: f64,
    pub interval: u64,
    pub amount: f64,
}

impl Patch {
    /// First tick when this bank will have added the requested amount.
    pub(super) fn after(&self, tick: u64, quantity: f64) -> u64 {
        let pulses = (quantity / self.amount).ceil() as u64;
        (tick / self.interval + pulses) * self.interval
    }
}

pub(super) fn seeds_in(config: &str) -> std::collections::BTreeMap<u32, f64> {
    patches_in(config)
        .into_iter()
        .map(|(id, p)| (id, p.keep))
        .collect()
}

/// Whether a corrupted scientist invents sightings under this config.
pub(super) fn false_calls_in(config: &str) -> bool {
    let config: toml::Table = config.parse().unwrap_or_default();
    (config.get("corruption"))
        .and_then(|c| {
            c.get("program")?
                .get("false_message_every_ticks")?
                .as_integer()
        })
        .is_some_and(|every| every > 0)
}

fn patches_in(config: &str) -> std::collections::BTreeMap<u32, Patch> {
    let config: toml::Table = config.parse().unwrap_or_default();
    let sites = config.get("resources").and_then(toml::Value::as_array);
    let number = |v: &toml::Value| v.as_float().or(v.as_integer().map(|n| n as f64));
    sites
        .into_iter()
        .flatten()
        .filter_map(|site| {
            let zone = site.get("zone_id")?.as_integer()?;
            let spread = site.get("spread")?;
            let keep = number(spread.get("source_threshold")?)?;
            let interval = u64::try_from(spread.get("interval_ticks")?.as_integer()?).ok()?;
            let amount = number(spread.get("amount")?)?;
            if interval == 0 || amount <= 0. {
                return None;
            }
            Some((
                zone.try_into().ok()?,
                Patch {
                    keep,
                    interval,
                    amount,
                },
            ))
        })
        .collect()
}

/// Lay `over` on `base`. Tables merge and everything else is replaced.
fn overlay(base: &mut toml::Table, over: toml::Table) {
    for (key, value) in over {
        match (base.get_mut(&key), value) {
            (Some(toml::Value::Table(old)), toml::Value::Table(new)) => overlay(old, new),
            (_, value) => {
                base.insert(key, value);
            }
        }
    }
}

macro_rules! chapter {
    ($id:literal,$title:literal,$task:literal) => {
        chapter!("../../missions/", $id, $title, $task)
    };
    ($dir:literal,$id:literal,$title:literal,$task:literal) => {
        Chapter {
            id: $id,
            title: $title,
            task: $task,
            config: include_str!(concat!($dir, $id, ".toml")),
            custom_materials: false,
            calm: None,
            hard: None,
            nights: None,
        }
    };
}
/// A mission with all three difficulties.
macro_rules! tuned {
    ($id:literal,$title:literal,$task:literal) => {
        tuned!("../../missions/", $id, $title, $task)
    };
    ($dir:literal,$id:literal,$title:literal,$task:literal) => {
        Chapter {
            calm: Some(include_str!(concat!($dir, $id, ".calm.toml"))),
            hard: Some(include_str!(concat!($dir, $id, ".hard.toml"))),
            ..chapter!($dir, $id, $title, $task)
        }
    };
}
pub const CHAPTERS: &[Chapter] = &[
    tuned!(
        "first_supply",
        "First supply",
        "Deliver 8 heat cells, 6 fuel rods and 8 filters to Nansen. Press O to send a scientist on a supply run. Press Tab to switch scientists while the first one works."
    ),
    tuned!(
        "night_shift",
        "Night shift",
        "Nansen has to last until morning. The only trail to power is the longest, and snow will shut it twice. An empty reserve breaks the hull, and there aren't enough hands to keep all three full."
    ),
    tuned!(
        "changing_habitat",
        "Changing habitat",
        "By our survey the good crystal at Glass Basin melts partway through the shift, with two icefalls to follow. What’s left is poorer and farther out. Nansen needs heat, power and filters."
    ),
    tuned!(
        "living_colony",
        "Share the living colony",
        "A bank of xenoflora seeds its neighbor while at least half of it is left. Moss Hollow is full. Meltwater Basin, beyond it, is bare. Nansen has asked for more filters than either one holds."
    ),
    Chapter {
        nights: Some(include_str!("../../missions/field_emergency.nights.toml")),
        ..tuned!(
            "field_emergency",
            "Field emergency",
            "Keep Nansen running until morning. Heat is yours. A leviathan will settle over the station, and nobody can stay under it for long. Three of you signaling together drive it off. While it is overhead, a rally brings the crew back early. Otherwise, they wait at the sites until it leaves."
        )
    },
    tuned!(
        "one_more_reading",
        "One more reading",
        "Keep Nansen running until morning. A stalker hunts at Glass Basin. It goes for anyone who stands still too long."
    ),
    tuned!(
        "research_fieldwork",
        "Open the living basin",
        "There’s no crystal in the west, and Nansen is living on the power it has. The Desk will fund a pump or a culture bench this season. Either one clears a trail to more crystal, and the other has to wait."
    ),
    tuned!(
        "basin_breathes",
        "The basin breathes",
        "Nansen is short of air, and filters come only from Moss Hollow. The green there gets into anyone who stands in it. Each load dug fills part of the exposure gauge. By our survey it surges twice this shift. While it does, it gets into you twice as fast, and Nansen’s own ground stirs with it. Nobody has measured how long a surge lasts."
    ),
    Chapter {
        custom_materials: true,
        ..tuned!(
            "reconnect_expedition",
            "Reconnect the expedition",
            "Keep Nansen running until morning. The heat is at Outer Ridge, out of radio range. When a leviathan settles on Glass Basin, the crew must hear you call."
        )
    },
    tuned!(
        "cut_road",
        "The cut road",
        "Nansen is short of filters, and the samples for them spoil in the pack. The southern trail is going under. Wegener expects water across it twice this shift, and nobody can cross while it’s up."
    ),
    tuned!(
        "three_signals",
        "Three signals",
        "Deliver fuel rods and filters. A leviathan will settle on Nansen. Move it at once. It takes three signals close together, and nobody has the strength to give two. The roof won’t last long underneath it. Kepler hauls power from Outer Ridge and Margulis hauls filters from Meltwater Basin, a long way out at either end. Heat is yours."
    ),
    tuned!(
        "conflicting_reports",
        "Conflicting reports",
        "Someone may be affected, or nobody may be. Isolation lasts all shift. Help Margulis with filters. Kepler leaves the last three fuel rods to you unless you’re covering for someone in isolation. Or take all raw loads at Nansen."
    ),
    tuned!(
        "far_shore",
        "The far shore",
        "There’s a far shore past Meltwater Basin. Heat and fuel power the controls on Vent Ridge and Outer Ridge. Signal with two scientists on the water. Bring filters home and keep Nansen running. A field station at Moss Hollow can process the samples."
    ),
    Chapter {
        custom_materials: true,
        ..tuned!(
            "send_home",
            "What we send home",
            "The transport leaves at the end of the shift. It wants heat, fuel and frostglass from the old ice at Outer Ridge. Everything that goes in the hold is something Nansen doesn’t get."
        )
    },
];

// Cases are authored maps. A case ID, including its seed, is the durable
// identity for a completion or a saved shift, independent of display order.
pub const CHALLENGES: &[&[Chapter]] = &[
    &[
        tuned!(
            "../../challenges/",
            "flood_recovery_714",
            "The broken causeway",
            "Bring heat, power and filters back to Nansen. Rising water will cut both direct trails. Return by Ice bridge and South spur."
        ),
        tuned!(
            "../../challenges/",
            "flood_recovery_733",
            "The broken causeway",
            "Bring heat, power and filters back to Nansen. Rising water will cut both direct trails. Return by Ice bridge and North spur."
        ),
    ],
    &[
        tuned!(
            "../../challenges/",
            "station_receipts_654",
            "The other channel",
            "Deliver heat and power and keep Nansen running. Calls about animals arrive late, whoever sends them. Check deliveries against the gauges before you isolate anyone. A wrong call costs a worker."
        ),
        tuned!(
            "../../challenges/",
            "station_receipts_693",
            "The other channel",
            "Deliver heat and power and keep Nansen running. Calls about animals arrive late, whoever sends them. Check deliveries against the gauges before you isolate anyone. A wrong call costs a worker."
        ),
        tuned!(
            "../../challenges/",
            "station_receipts_681",
            "The other channel",
            "Deliver heat and power and keep Nansen running. Calls about animals arrive late, whoever sends them. Check deliveries against the gauges before you isolate anyone. A wrong call costs a worker."
        ),
    ],
    &[tuned!(
        "../../challenges/",
        "long_watch_412",
        "The long watch",
        "Keep Nansen running as long as you can. Ore is yours. Kepler hauls crystal and Margulis hauls filters. Stock crystal before peak growth and filters before dormancy. Carriers plant seeds at Meltwater Basin. The map counts down to growth surges."
    )],
    &[tuned!(
        "../../challenges/",
        "blight_527",
        "Blight",
        "Kepler is bringing the first crystal home from Glass Basin. Blight will take everything left there. Keep deliveries coming after it hits. Move to Outer Ridge for crystal or collect samples in the basin. Watch for grazers."
    )],
    &[Chapter {
        custom_materials: true,
        ..tuned!(
            "../../challenges/",
            "aftershock_919",
            "Aftershock",
            "Fourier is alone. Two loads of obsidian remain at Nansen. Deliver one as ceramic to heat the station and unlock glassmaking. Use the other to build a relay at Rime Shelf. The first transmission will crack the relay and open Glass Basin. Repair it with glass from Moss Hollow silica. Bring fuel home and keep the relay sound until morning."
        )
    }],
    &[tuned!(
        "../../challenges/",
        "cold_chain_806",
        "Cold chain",
        "Fourier and Margulis wear field suits. Use M and G for ore at Rime Shelf and samples at Moss Hollow. At Nansen press U to hand a load to Kepler or Wegener in a bench suit. Or store with S and take with K. Each thaw costs one unit per stored load."
    )],
    &[tuned!(
        "../../challenges/",
        "seed_reserve_913",
        "The seed reserve",
        "Mine two loads of ore at Moss Hollow. Each one pollutes the patch and slows its growth. Collect samples there to clean it and supply filters. Growth stops at frost, when the grazers come. Leave the air clean at shift end. Kepler handles power."
    )],
];

/// A time against the mission's recorded par.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub(super) enum Medal {
    Bronze,
    Silver,
    Gold,
}

impl Medal {
    /// Gold meets par, silver takes up to half as long again, and any other
    /// win is bronze. A mission without a par gives none.
    pub fn earned(ticks: u64, par: Option<u64>) -> Option<Self> {
        let par = par?;
        Some(if ticks <= par {
            Self::Gold
        } else if ticks <= par + par / 2 {
            Self::Silver
        } else {
            Self::Bronze
        })
    }

    pub fn name(self) -> &'static str {
        match self {
            Self::Bronze => "Bronze",
            Self::Silver => "Silver",
            Self::Gold => "Gold",
        }
    }
}

/// The player's best win on one mission.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub(super) struct Best {
    /// The tick the last goal was met.
    pub ticks: u64,
    #[serde(default)]
    pub medal: Option<Medal>,
    /// The mission text it was won on. A changed mission starts over.
    pub fingerprint: String,
    /// Ticks a second when it was won. A mission with a new clock starts over.
    /// Missing in older profiles, when Calm was 10 and the others 30.
    #[serde(default)]
    pub pace: Option<f64>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Campaign {
    /// Only the running host carries a previous mission. The profile, a
    /// restart and the next launch always use the current edition.
    #[serde(skip)]
    pub(super) restored: Option<&'static Chapter>,
    pub chapter: usize,
    pub challenge: Option<usize>,
    pub case: usize,
    pub guided: bool,
    pub companions: bool,
    /// What the player chose. `level` is what this mission can offer.
    pub difficulty: Difficulty,
    /// Which of a mission's nights the next shift plays.
    #[serde(default)]
    pub(super) night: usize,
    pub completed: Vec<String>,
    /// Lessons learned. Missing in profiles from before lessons existed.
    #[serde(default)]
    pub(super) lessons: Option<BTreeSet<super::lessons::LessonId>>,
    pub(super) journal: super::story::Journal,
    /// Best wins by mission and team. Older profiles have none.
    pub(super) best: BTreeMap<String, Best>,
}
impl Default for Campaign {
    fn default() -> Self {
        Self {
            restored: None,
            chapter: 0,
            challenge: None,
            case: 0,
            guided: true,
            companions: true,
            difficulty: Difficulty::Calm,
            night: 0,
            completed: vec![],
            lessons: Some(BTreeSet::new()),
            journal: super::story::Journal::default(),
            best: BTreeMap::new(),
        }
    }
}

/// When the mission file has snow shut a trail and dig it out again.
/// The route, and when it shuts and opens again.
fn snow_in(config: &str) -> Vec<(u32, u64, u64)> {
    let config: toml::Table = config.parse().unwrap_or_default();
    let events = config.get("disasters").and_then(toml::Value::as_array);
    let number = |event: &toml::Value, key: &str| {
        event["trigger"]
            .get(key)?
            .as_integer()
            .and_then(|n| u64::try_from(n).ok())
    };
    let route = |event: &toml::Value, open: bool| {
        event["effect"].get("open").and_then(toml::Value::as_bool) == Some(open)
    };
    let events: Vec<_> = events.into_iter().flatten().collect();
    events
        .iter()
        .filter(|e| route(e, false))
        .filter_map(|shut| {
            let at = number(shut, "tick")?;
            let id = shut["id"].as_integer();
            let clear = events.iter().find(|e| {
                route(e, true)
                    && e["trigger"]
                        .get("disaster_id")
                        .and_then(toml::Value::as_integer)
                        == id
            })?;
            let route = shut["effect"].get("route_id")?.as_integer()?;
            Some((route.try_into().ok()?, at, at + number(clear, "delay")?))
        })
        .collect()
}

/// When the mission file puts a trail under water: the route, when, and until
/// when. A flood that never drains lasts to the end of the shift.
fn floods_in(config: &str) -> Vec<(u32, u64, u64)> {
    let config: toml::Table = config.parse().unwrap_or_default();
    let whole = |v: Option<&toml::Value>| u64::try_from(v?.as_integer()?).ok();
    let end = whole(config.get("max_ticks")).unwrap_or(u32::MAX.into());
    let events = config.get("disasters").and_then(toml::Value::as_array);
    let mut out = Vec::new();
    for event in events.into_iter().flatten() {
        let effect = &event["effect"];
        if effect.get("type").and_then(toml::Value::as_str) != Some("flood") {
            continue;
        }
        let Some(at) = whole(event["trigger"].get("tick")) else {
            continue;
        };
        let until = whole(effect.get("duration_ticks")).map_or(end, |long| at + long);
        // Water that outlasts the shift never drains.
        let until = if until >= end { end + 1 } else { until };
        let routes = effect.get("routes").and_then(toml::Value::as_array);
        for route in routes.into_iter().flatten() {
            if let Some(route) = route.as_integer().and_then(|r| r.try_into().ok()) {
                out.push((route, at, until));
            }
        }
    }
    out
}

/// When each surge starts, and where. The briefing says both, and that ground is
/// twice as active in one. When it ends, the crew has to see.
pub(super) fn surges_in(config: &str) -> Vec<(u64, Vec<u32>)> {
    let config: toml::Table = config.parse().unwrap_or_default();
    let events = config.get("disasters").and_then(toml::Value::as_array);
    let whole = |v: &toml::Value| v.as_integer().and_then(|n| u64::try_from(n).ok());
    events
        .into_iter()
        .flatten()
        .filter_map(|e| {
            let effect = e.get("effect")?;
            if effect.get("type")?.as_str()? != "biosphere_surge" {
                return None;
            }
            let zones = effect.get("zones")?.as_array()?.iter();
            Some((
                whole(e.get("trigger")?.get("tick")?)?,
                zones.filter_map(|z| whole(z)?.try_into().ok()).collect(),
            ))
        })
        .collect()
}

/// Marks a time set on an earlier release's version of the mission. The name
/// is saved in profiles, so it stays from the first one.
const PRIOR: &str = "/0.2.0";

/// How long before a leviathan lands the crew is warned, in ticks. The longest
/// walk home takes about 190.
pub(super) const WARNING: u64 = 450;

/// A leviathan's landing, on a mission whose briefing says when it comes.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Landing {
    /// The last tick a response still meets the goal.
    pub by: u64,
    pub tick: u64,
    pub zone: u32,
    /// How many people have to signal close together.
    pub signals: u32,
}

/// The first leviathan in the mission file.
pub(super) fn landing_in(config: &str) -> Option<Landing> {
    let config: toml::Table = config.parse().ok()?;
    let fauna = config.get("fauna")?;
    let whole = |v: Option<&toml::Value>| u32::try_from(v?.as_integer()?).ok();
    let due = fauna.get("schedule")?.as_array()?;
    let lands = due
        .iter()
        .find(|a| a.get("kind").and_then(toml::Value::as_str) == Some("leviathan"))?;
    let goals = config
        .get("scenario")?
        .get("success_criteria")?
        .as_array()?;
    let goal = goals
        .iter()
        .find(|g| g.get("type").and_then(toml::Value::as_str) == Some("repel_leviathan"))?;
    let tick = u64::from(whole(lands.get("at_tick"))?);
    Some(Landing {
        tick,
        by: tick + u64::from(whole(goal.get("max_ticks"))?),
        zone: whole(lands.get("zone"))?,
        signals: whole(fauna.get("repel_threshold"))?,
    })
}

/// What digging costs where the ground gets into people, which the briefing
/// says: the site, a load's exposure on ground as active as it gets, and the
/// share of a gauge a load fills before any surge.
pub(super) fn dig_cost(config: &str) -> Option<(u32, f32, f32)> {
    let config: toml::Table = config.parse().ok()?;
    let number = |v: Option<&toml::Value>| {
        let v = v?;
        v.as_float().or(v.as_integer().map(|n| n as f64))
    };
    let exposure = config.get("corruption")?;
    let rate = number(exposure.get("base_rate")).filter(|r| *r > 0.)?;
    let onset = number(exposure.get("onset_threshold"))?;
    let least = number(exposure.get("exposure_threshold")).unwrap_or(0.);
    let load = rate * number(config.get("params")?.get("gather_duration"))?;
    let nodes = config.get("resources")?.as_array()?;
    let zones = config.get("map")?.get("zones")?.as_array()?;
    zones.iter().find_map(|z| {
        let id = z.get("zone_id")?;
        let thaw = number(z.get("initial_thaw_level"))?;
        let ground = f64::from(crate::worldstate::thaw_activity(thaw as f32));
        let dug = nodes.iter().any(|n| n.get("zone_id") == Some(id));
        let zone = id.as_integer()?.try_into().ok()?;
        (dug && ground > least).then_some((zone, load as f32, (load * ground / onset) as f32))
    })
}

pub(super) fn profile() -> Option<PathBuf> {
    let var = |name: &str| std::env::var_os(name).map(PathBuf::from);
    profile_in(
        var("XDG_DATA_HOME"),
        var("APPDATA"),
        var("HOME"),
        Host::current(),
    )
}

/// The operating system families whose save folders differ.
#[derive(Clone, Copy)]
enum Host {
    Windows,
    Macos,
    Other,
}

impl Host {
    fn current() -> Self {
        if cfg!(windows) {
            Host::Windows
        } else if cfg!(target_os = "macos") {
            Host::Macos
        } else {
            Host::Other
        }
    }
}

/// The save file under XDG_DATA_HOME when it is set. Otherwise Windows uses
/// roaming app data, since it sets no HOME by default; macOS uses Application
/// Support and the rest use ~/.local/share.
fn profile_in(
    xdg: Option<PathBuf>,
    appdata: Option<PathBuf>,
    home: Option<PathBuf>,
    host: Host,
) -> Option<PathBuf> {
    let root = xdg.or_else(|| match host {
        Host::Windows => appdata,
        Host::Macos => home.map(|h| h.join("Library/Application Support")),
        Host::Other => home.map(|h| h.join(".local/share")),
    })?;
    Some(root.join("thaw/expedition.json"))
}

impl Campaign {
    /// The saved shift keeps its own night. Picking up an older shift must
    /// not wind back the night the profile will play next.
    pub(super) fn started(&mut self, shift: &Campaign) {
        if shift.mission().nights.is_some() {
            self.night = self.night.max(shift.night.saturating_add(1));
        }
    }

    pub fn load() -> Self {
        profile()
            .and_then(|p| std::fs::read(p).ok())
            .and_then(|b| Self::from_profile(&b))
            .map(|mut c| {
                // A profile from before lessons keeps what it already finished.
                c.lessons
                    .get_or_insert_with(|| super::lessons::learned_from(&c.completed));
                c
            })
            .unwrap_or_default()
    }
    /// Read a profile from this build or an older one. The selection is kept
    /// by mission ID: missions come, go and move between builds. One that no
    /// longer exists returns to the first mission, and the wins stay.
    fn from_profile(bytes: &[u8]) -> Option<Self> {
        // The board when profiles stored positions.
        const OLD: [&str; 8] = [
            "first_supply",
            "changing_habitat",
            "living_colony",
            "field_emergency",
            "research_fieldwork",
            "reconnect_expedition",
            "conflicting_reports",
            "far_shore",
        ];
        const OLD_CASES: [[&str; 2]; 3] = [
            ["flood_recovery_714", "flood_recovery_733"],
            ["three_signals_229", "three_signals_251"],
            ["station_receipts_654", "station_receipts_693"],
        ];
        let data: serde_json::Value = serde_json::from_slice(bytes).ok()?;
        let mut c: Self = serde_json::from_value(data.clone()).ok()?;
        if data["difficulty"].is_null() {
            c.difficulty = Difficulty::from_slow(data["slow"].as_bool().unwrap_or(true));
        }
        let id = match (data["mission"].as_str(), c.challenge) {
            (Some(id), _) => Some(id),
            (None, Some(i)) => OLD_CASES.get(i).and_then(|row| row.get(c.case)).copied(),
            (None, None) => OLD.get(c.chapter).copied(),
        };
        (c.chapter, c.challenge, c.case) = (0, None, 0);
        if let Some(id) = id {
            // Two challenge cases became a mission.
            let moved = id.starts_with("three_signals_");
            c.select(if moved { "three_signals" } else { id });
        }
        if c.challenge.is_some() {
            // X returns to the chapter we left, even after a restart.
            c.chapter = data["story"]
                .as_str()
                .and_then(|id| CHAPTERS.iter().position(|ch| ch.id == id))
                .unwrap_or_default();
        }
        Some(c)
    }

    fn profile_text(&self) -> std::io::Result<Vec<u8>> {
        let mut data = serde_json::to_value(self)?;
        data["mission"] = self.mission().id.into();
        if self.challenge.is_some() {
            data["story"] = CHAPTERS[self.chapter].id.into();
        }
        Ok(serde_json::to_vec_pretty(&data)?)
    }

    pub fn save(&self) -> std::io::Result<()> {
        let path = profile().ok_or_else(|| std::io::Error::other("No home directory"))?;
        std::fs::create_dir_all(path.parent().unwrap())?;
        let tmp = path.with_extension(format!("{}.tmp", std::process::id()));
        std::fs::write(&tmp, self.profile_text()?)?;
        std::fs::rename(tmp, path)
    }
    /// Each supplying companion and the reserves they look after. The first
    /// lane is their opening job.
    pub fn supply_roles(&self) -> &'static [(usize, &'static [&'static str])] {
        match self.kind() {
            // The three supply lines set out after Fourier chooses an ice run.
            "send_home" => &[(1, &["power"]), (2, &["biofilter"]), (3, &["thermal"])],
            // Margulis is fitting the filters, so samples are the player's job.
            "first_supply" => &[(1, &["power"])],
            // Each keeps to one reserve. Companions who balance all three leave
            // the player nothing to decide.
            "night_shift" | "long_watch" => &[(1, &["power"]), (2, &["biofilter"])],
            "conflicting_reports" => &[(1, &["power"]), (2, &["biofilter"]), (3, &["thermal"])],
            // Kepler studies the crystal that comes in, so it and the ore are both
            // the player's.
            "one_more_reading" => &[(2, &["biofilter"])],
            "changing_habitat" | "flood_recovery" | "far_shore" => &[(1, &["power"])],
            // Margulis watches the patches, so they and the ore are the player's.
            "living_colony" | "blight" | "cut_road" | "seed_reserve" => &[(1, &["power"])],
            // The heat is past everyone's hearing, and it's the player's.
            "field_emergency" | "reconnect_expedition" | "three_signals" => {
                &[(1, &["power"]), (2, &["biofilter"])]
            }
            // Kepler waits for a trail to the crystal. The heat is the player's.
            "research_fieldwork" => &[(1, &["power"]), (2, &["biofilter"])],
            _ => &[],
        }
    }
    /// The reserves this scientist looks after, their own job first.
    pub fn lanes(&self, id: usize) -> &'static [&'static str] {
        match self.supply_roles().iter().find(|(k, _)| *k == id) {
            Some((_, lanes)) => lanes,
            // The watch covers for the others.
            None if id == 3 => &["power", "biofilter"],
            None => &[],
        }
    }
    pub fn supports_crew(&self) -> bool {
        !self.supply_roles().is_empty()
    }
    /// Four repeating orders win these and leave nothing to decide.
    pub fn supports_commander(&self) -> bool {
        !matches!(
            self.kind(),
            "night_shift"
                | "send_home"
                | "long_watch"
                | "blight"
                | "seed_reserve"
                | "changing_habitat"
                | "living_colony"
                | "cut_road"
                | "one_more_reading"
                | "research_fieldwork"
                | "reconnect_expedition"
                | "three_signals"
                | "field_emergency"
                | "conflicting_reports"
        )
    }
    /// What each living patch must keep to seed its neighbors, by zone.
    pub(super) fn patches(&self) -> std::collections::BTreeMap<u32, Patch> {
        patches_in(&self.mission().text(self.level()).unwrap_or_default())
    }
    /// When snow shuts a trail in this mission, and when it opens again.
    pub(super) fn snow(&self) -> Vec<(u64, u64)> {
        let shut = self.closures();
        shut.into_iter().map(|(_, at, open)| (at, open)).collect()
    }

    /// The site at the far end of the trail that snow shuts.
    pub(super) fn snow_site(&self) -> Option<String> {
        let shut = self.closures().first()?.0;
        let config: toml::Table = self.mission().text(self.level()).ok()?.parse().ok()?;
        let map = config.get("map")?;
        let home = config.get("outpost")?.get("zone_id")?;
        let trail = (map.get("routes")?.as_array()?.iter())
            .find(|r| r.get("route_id").and_then(toml::Value::as_integer) == Some(shut.into()))?;
        let far = ["zone_a", "zone_b"]
            .into_iter()
            .filter_map(|end| trail.get(end))
            .find(|zone| *zone != home)?;
        let zones = map.get("zones")?.as_array()?;
        let site = zones.iter().find(|z| z.get("zone_id") == Some(far))?;
        Some(site.get("name")?.as_str()?.into())
    }

    /// The ticks a shift may last.
    pub(super) fn length(&self) -> Option<u64> {
        let config: toml::Table = self.mission().text(self.level()).ok()?.parse().ok()?;
        config.get("max_ticks")?.as_integer()?.try_into().ok()
    }

    /// The announced thaw at Outer Ridge, in simulation ticks.
    pub(super) fn ice_melt(&self) -> Option<u64> {
        let config: toml::Table = self.mission().text(self.level()).ok()?.parse().ok()?;
        let event = config.get("disasters")?.as_array()?.iter().find(|event| {
            event
                .get("effect")
                .and_then(|e| e.get("type"))
                .and_then(toml::Value::as_str)
                == Some("thaw_surge")
        })?;
        event
            .get("trigger")?
            .get("tick")?
            .as_integer()?
            .try_into()
            .ok()
    }

    /// The surges in this mission, for the briefing and the countdown.
    pub(super) fn surges(&self) -> Vec<(u64, Vec<u32>)> {
        surges_in(&self.mission().text(self.level()).unwrap_or_default())
    }

    /// When and where a leviathan lands, if the briefing says. On other missions
    /// it comes unannounced, so nothing may count down to it.
    pub(super) fn landing(&self) -> Option<Landing> {
        (self.kind() == "three_signals")
            .then(|| landing_in(&self.mission().text(self.level()).unwrap_or_default()))
            .flatten()
    }

    /// The hull's percentage at the start, where the station begins damaged.
    pub(super) fn weak_hull(&self) -> Option<f64> {
        let config: toml::Table = self.mission().text(self.level()).ok()?.parse().ok()?;
        let hull = config.get("outpost")?.get("initial_integrity")?;
        hull.as_float().filter(|h| *h < 100.)
    }

    pub(super) fn dig_cost(&self) -> Option<(u32, f32, f32)> {
        dig_cost(&self.mission().text(self.level()).unwrap_or_default())
    }

    pub(super) fn closures(&self) -> Vec<(u32, u64, u64)> {
        let config = self.mission().text(self.level()).unwrap_or_default();
        self.closures_in(&config)
    }

    pub(super) fn closures_in(&self, config: &str) -> Vec<(u32, u64, u64)> {
        let mut shut = snow_in(config);
        shut.extend(floods_in(config));
        shut
    }

    /// Whether water shuts the trail here, where other missions have snow.
    pub(super) fn water(&self) -> bool {
        matches!(self.kind(), "cut_road" | "flood_recovery")
    }

    /// Where the briefing suggests a field station.
    pub(super) fn field_site(&self) -> Option<u32> {
        matches!(self.kind(), "cut_road" | "far_shore").then_some(super::basin::MOSS)
    }

    /// Who works a bench in this mission, and whether they go out to a field
    /// station once there is one.
    pub(super) fn bench(&self) -> &'static [(u32, bool)] {
        match self.kind() {
            "cut_road" => &[(2, true), (3, false)],
            _ => &[],
        }
    }

    pub fn crew(&self) -> bool {
        self.supports_crew() && (self.companions || !self.supports_commander())
    }
    /// The difficulty in play. A mission without a Hard version plays its
    /// Standard one.
    pub fn level(&self) -> Difficulty {
        if self.mission().offers(self.difficulty) {
            self.difficulty
        } else {
            Difficulty::Standard
        }
    }
    pub fn next_difficulty(&mut self) {
        let next = match self.level() {
            Difficulty::Calm => Difficulty::Standard,
            Difficulty::Standard => Difficulty::Hard,
            Difficulty::Hard => Difficulty::Calm,
        };
        self.difficulty = if self.mission().offers(next) {
            next
        } else {
            Difficulty::Calm
        };
    }
    /// Ticks a second. First supply teaches the game, so its Calm leaves more
    /// time to read.
    pub fn pace(&self) -> f64 {
        match self.level() {
            Difficulty::Calm if self.mission().id == "first_supply" => 10.,
            Difficulty::Calm => 15.,
            Difficulty::Standard | Difficulty::Hard => 30.,
        }
    }
    pub fn mission(&self) -> &'static Chapter {
        if let Some(prior) = self.restored {
            return prior;
        }
        match self.challenge {
            // The case chosen in one challenge is kept while browsing the others.
            Some(i) => &CHALLENGES[i][self.case % CHALLENGES[i].len()],
            None => &CHAPTERS[self.chapter],
        }
    }
    pub fn kind(&self) -> &'static str {
        let id = self.mission().id;
        if self.challenge.is_some() {
            id.rsplit_once('_').unwrap().0
        } else {
            id
        }
    }

    pub(super) fn second_reading(&self) -> bool {
        self.kind() == "conflicting_reports" && self.restored.is_none()
    }
    pub fn seed(&self) -> Option<&'static str> {
        self.challenge
            .map(|_| self.mission().id.rsplit_once('_').unwrap().1)
    }
    pub fn case_count(&self) -> usize {
        self.challenge.map_or(1, |i| CHALLENGES[i].len())
    }
    pub fn board(&mut self, challenge: Option<usize>) {
        self.challenge = challenge;
    }
    pub fn position(&self) -> (usize, usize) {
        match self.challenge {
            Some(i) => (i, CHALLENGES.len()),
            None => (self.chapter, CHAPTERS.len()),
        }
    }
    pub fn select(&mut self, id: &str) -> bool {
        self.restored = None;
        if let Some(i) = CHAPTERS.iter().position(|c| c.id == id) {
            self.chapter = i;
            self.challenge = None;
            return true;
        }
        for (i, row) in CHALLENGES.iter().enumerate() {
            if let Some(k) = row.iter().position(|c| c.id == id) {
                self.challenge = Some(i);
                self.case = k;
                return true;
            }
        }
        false
    }
    pub fn browse(&mut self, forward: bool) {
        let (i, count) = self.position();
        let next = if forward {
            (i + 1) % count
        } else {
            (i + count - 1) % count
        };
        if self.challenge.is_some() {
            self.board(Some(next));
        } else {
            self.chapter = next;
        }
    }
    /// The lab's expert time for this mission, team and difficulty, in ticks.
    pub(super) fn par(&self) -> Option<u64> {
        if self.restored.is_some() {
            return None;
        }
        static PARS: LazyLock<BTreeMap<String, u64>> = LazyLock::new(|| {
            serde_json::from_str(include_str!("pars.json")).expect("Invalid par times")
        });
        PARS.get(&self.best_key()).copied()
    }

    /// Working with companions and commanding everyone are different jobs,
    /// and so are the difficulties, so each keeps its own best.
    fn best_key(&self) -> String {
        let team = if self.crew() { "crew" } else { "commander" };
        let level = self.level().name().to_lowercase();
        let mut key = format!("{}/{team}/{level}", self.mission().id);
        if self.restored.is_some() {
            key.push_str(PRIOR);
        }
        key
    }

    pub(super) fn best(&self) -> Option<&Best> {
        let before = match self.level() {
            Difficulty::Calm => 10.,
            Difficulty::Standard | Difficulty::Hard => 30.,
        };
        self.best.get(&self.best_key()).filter(|b| {
            b.fingerprint == self.mission().fingerprint(self.level())
                && b.pace.unwrap_or(before) == self.pace()
        })
    }

    /// A matching time from a release before this mission had a par
    /// earns the same medal as that time would earn today.
    pub(super) fn best_medal(&self, best: &Best) -> Option<Medal> {
        best.medal.max(Medal::earned(best.ticks, self.par()))
    }

    /// This mission has a kept win at another difficulty or with another crew,
    /// so its bare mark of completion isn't about the settings on show. A win
    /// here on an earlier version of the mission still counts as completed.
    pub(super) fn won_elsewhere(&self) -> bool {
        let mission = format!("{}/", self.mission().id);
        let here = self.best_key();
        let here = here.trim_end_matches(PRIOR);
        self.best().is_none()
            && self
                .best
                .keys()
                .any(|k| k.starts_with(&mission) && k.trim_end_matches(PRIOR) != here)
    }

    pub(super) fn endurance(&self) -> bool {
        self.kind() == "long_watch"
    }

    /// Keep the longest watch or the fastest delivery.
    pub(super) fn keep_best(&mut self, ticks: u64) {
        let old = self.best().cloned();
        let medal = old
            .as_ref()
            .and_then(|b| self.best_medal(b))
            .max(Medal::earned(ticks, self.par()));
        let best = Best {
            ticks: match &old {
                None => ticks,
                Some(b) if self.endurance() => b.ticks.max(ticks),
                Some(b) => b.ticks.min(ticks),
            },
            medal,
            fingerprint: self.mission().fingerprint(self.level()),
            pace: Some(self.pace()),
        };
        self.best.insert(self.best_key(), best);
    }

    /// Keep a finished shift's time. One resumed from an earlier release
    /// played that release's settings, so its time stays apart from today's.
    pub(super) fn keep_time(&mut self, shift: &Campaign, ticks: u64) {
        let mut played = self.clone();
        played.restored = shift.restored;
        played.keep_best(ticks);
        self.best = played.best;
    }

    pub fn complete(&mut self) {
        let id = self.mission().id.to_string();
        if !self.completed.contains(&id) {
            self.completed.push(id);
        }
    }
}

#[cfg(test)]
mod profile_tests {
    use super::{CHALLENGES, CHAPTERS, Campaign, Difficulty, Host, profile_in};
    use std::path::PathBuf;

    fn p(s: &str) -> Option<PathBuf> {
        Some(PathBuf::from(s))
    }

    #[test]
    fn the_longest_watch_survives_a_shorter_try_and_a_restart() {
        let mut c = Campaign::default();
        assert!(c.select("long_watch_412"));
        for ticks in [2000, 3600, 1200] {
            c.keep_best(ticks);
        }
        let c = Campaign::from_profile(&c.profile_text().unwrap()).unwrap();
        assert_eq!(c.best().unwrap().ticks, 3600);
        assert!(c.completed.is_empty());
    }

    #[test]
    fn each_host_saves_in_its_usual_folder() {
        let save = |host| profile_in(None, p("C:/Users/a/AppData/Roaming"), p("/home/a"), host);
        assert_eq!(
            save(Host::Windows),
            p("C:/Users/a/AppData/Roaming/thaw/expedition.json")
        );
        assert_eq!(
            save(Host::Macos),
            p("/home/a/Library/Application Support/thaw/expedition.json")
        );
        assert_eq!(
            save(Host::Other),
            p("/home/a/.local/share/thaw/expedition.json")
        );
    }

    #[test]
    fn only_a_new_field_emergency_advances_the_night() {
        let mut c = Campaign::default();
        assert!(c.select("field_emergency"));
        let first = c.clone();
        c.started(&first);
        assert_eq!(c.night, 1);
        assert!(c.select("night_shift"));
        c.started(&c.clone());
        let mut c = Campaign::from_profile(&c.profile_text().unwrap()).unwrap();
        assert!(c.select("field_emergency"));
        assert_eq!(c.night, 1);
        c.started(&c.clone());
        c.started(&first);
        assert_eq!(c.night, 2);
    }

    #[test]
    fn each_attempt_at_field_emergency_plays_the_next_night() {
        let mut c = Campaign::default();
        assert!(c.select("field_emergency"));
        for level in Difficulty::ALL {
            let nights = c.mission().nights(level).unwrap();
            assert!(nights.len() >= 3, "{level:?}");
            let text = |n| c.mission().text_on(level, n).unwrap();
            for (n, visits) in nights.iter().enumerate() {
                let game = thaw_sim::local::LocalGame::new(&text(n), None).unwrap();
                let end = game.metadata().max_ticks.unwrap();
                // One visit is over before the next begins, and the longest is
                // over Nansen, where it matters.
                assert!(visits.windows(2).all(|v| v[0][0] + v[0][2] < v[1][0]));
                assert!(visits.iter().all(|v| (v[0] as u64) < end));
                assert_eq!(visits.iter().max_by_key(|v| v[2]).unwrap()[1], 100);
                assert_ne!(text(n), text(n + 1), "{level:?} {n}");
            }
            assert_eq!(text(0), text(nights.len()));
        }
        // Other missions play as written.
        assert!(c.select("night_shift"));
        let plain = c.mission().text(Difficulty::Standard).unwrap();
        assert_eq!(c.mission().text_on(Difficulty::Standard, 3).unwrap(), plain);
    }

    #[test]
    fn xdg_data_home_wins_and_a_missing_folder_means_no_save() {
        assert_eq!(
            profile_in(p("/x"), p("/appdata"), p("/home/a"), Host::Windows),
            p("/x/thaw/expedition.json")
        );
        assert_eq!(profile_in(None, None, p("/home/a"), Host::Windows), None);
        assert_eq!(profile_in(None, p("/appdata"), None, Host::Other), None);
    }

    #[test]
    fn a_selection_missing_from_this_build_keeps_the_wins() {
        for lost in [
            r#"{"chapter":99,"completed":["first_supply"]}"#,
            r#"{"challenge":99,"case":2,"completed":["first_supply"]}"#,
            r#"{"mission":"cancelled","chapter":3,"completed":["first_supply"]}"#,
        ] {
            let c = Campaign::from_profile(lost.as_bytes()).unwrap();
            assert_eq!(c.mission().id, "first_supply");
            assert_eq!(c.completed, ["first_supply"]);
        }
    }

    #[test]
    fn every_hour_a_mission_asks_for_is_in_the_look() {
        let file: crate::look::LookFile = ron::from_str(crate::look::EMBEDDED).unwrap();
        let mut asked = 0;
        for mission in CHAPTERS.iter().chain(CHALLENGES.iter().copied().flatten()) {
            if let Some(hour) = mission.hour() {
                assert!(file.hours.contains_key(hour), "{}: {hour}", mission.id);
                asked += 1;
            }
        }
        assert_eq!(asked, 1);
    }

    #[test]
    fn leaving_a_challenge_after_restart_returns_to_the_same_story_chapter() {
        let mut c = Campaign::default();
        assert!(c.select("send_home"));
        assert!(c.select("station_receipts_681"));
        let mut data: serde_json::Value =
            serde_json::from_slice(&c.profile_text().unwrap()).unwrap();
        data["chapter"] = 99.into();
        for (story, expected) in [
            (data["story"].clone(), "send_home"),
            ("retired".into(), "first_supply"),
            (serde_json::Value::Null, "first_supply"),
        ] {
            data["story"] = story;
            let mut resumed = Campaign::from_profile(&serde_json::to_vec(&data).unwrap()).unwrap();
            assert_eq!(resumed.mission().id, "station_receipts_681");
            resumed.board(None);
            assert_eq!(resumed.mission().id, expected);
        }
    }

    #[test]
    fn older_profiles_keep_their_mission_and_pace() {
        let read = |text: &str| Campaign::from_profile(text.as_bytes()).unwrap();
        let c = read(r#"{"chapter":1,"slow":false}"#);
        assert_eq!(c.mission().id, "changing_habitat");
        assert_eq!(c.difficulty, Difficulty::Standard);
        let c = read(r#"{"chapter":7,"slow":true}"#);
        assert_eq!(c.mission().id, "far_shore");
        assert_eq!(c.difficulty, Difficulty::Calm);
        let c = read(r#"{"chapter":0,"challenge":1,"case":1}"#);
        assert_eq!(c.mission().id, "three_signals");
        let again = Campaign::from_profile(&c.profile_text().unwrap()).unwrap();
        assert_eq!(again.mission().id, "three_signals");
        let c = read(r#"{"mission":"three_signals_229","challenge":1,"case":0}"#);
        assert_eq!((c.mission().id, c.challenge), ("three_signals", None));
    }

    #[test]
    fn every_difficulty_loads_and_hard_waits_for_its_config() {
        for chapter in CHAPTERS.iter().chain(CHALLENGES.iter().copied().flatten()) {
            for level in Difficulty::ALL {
                let mut c = Campaign {
                    difficulty: level,
                    ..Campaign::default()
                };
                assert!(c.select(chapter.id));
                assert_eq!(c.level() == level, chapter.offers(level));
                let text = chapter.text(c.level()).unwrap();
                thaw_sim::local::LocalGame::new(
                    &text,
                    chapter.custom_materials.then_some(include_str!(
                        "../../../thaw-sim/content/registry_custom_materials.toml"
                    )),
                )
                .unwrap_or_else(|e| panic!("{} on {level:?}: {e}", chapter.id));
            }
        }
    }

    #[test]
    fn the_forecast_reads_the_mission_in_play() {
        let mut c = super::Campaign::default();
        assert!(c.snow().is_empty());
        assert!(c.select("night_shift"));
        for (difficulty, snow) in [
            (Difficulty::Calm, [(975, 1225), (1650, 1850)]),
            (Difficulty::Standard, [(800, 1050), (1600, 1900)]),
            (Difficulty::Hard, [(800, 1050), (1600, 1900)]),
        ] {
            c.difficulty = difficulty;
            assert_eq!(c.snow(), snow);
            assert_eq!(c.snow_site().as_deref(), Some("Glass Basin"));
        }
        assert!(c.select("changing_habitat"));
        assert_eq!(c.snow_site().as_deref(), Some("Rime Shelf"));
    }

    #[test]
    fn a_best_from_the_old_calm_clock_starts_over() {
        let mut c = super::Campaign::default();
        for (mission, level, kept) in [
            ("first_supply", Difficulty::Calm, true),
            ("night_shift", Difficulty::Calm, false),
            ("night_shift", Difficulty::Standard, true),
        ] {
            assert!(c.select(mission));
            c.difficulty = level;
            c.keep_best(900);
            assert!(c.best().is_some());
            // As an older version wrote it, before it kept the pace.
            for best in c.best.values_mut() {
                best.pace = None;
            }
            assert_eq!(c.best().is_some(), kept, "{mission} {level:?}");
        }
    }

    #[test]
    fn old_wins_earn_medals_even_before_a_slower_replay() {
        let mut c = Campaign::default();
        assert!(c.select("research_fieldwork"));
        let par = c.par().unwrap();
        c.keep_best(par);
        c.best.values_mut().next().unwrap().medal = None;
        assert_eq!(c.best_medal(c.best().unwrap()), Some(super::Medal::Gold));
        c.keep_best(par * 2);
        assert_eq!(c.best().unwrap().medal, Some(super::Medal::Gold));
        for id in ["field_emergency", "long_watch_412", "send_home"] {
            assert!(c.select(id));
            assert!(c.par().is_none());
        }
    }

    #[test]
    fn an_older_profile_loads_and_keeps_its_fastest_win() {
        let old = serde_json::json!({"chapter": 0, "completed": ["first_supply"]});
        let mut c: super::Campaign = serde_json::from_value(old).unwrap();
        assert!(c.best().is_none());
        for (ticks, best) in [(900, 900), (700, 700), (800, 700)] {
            c.keep_best(ticks);
            assert_eq!(c.best().unwrap().ticks, best);
        }
        // Commanding everyone is a different job with its own best.
        c.companions = false;
        assert!(c.best().is_none());
        let kept: super::Campaign =
            serde_json::from_str(&serde_json::to_string(&c).unwrap()).unwrap();
        assert_eq!(kept.best, c.best);
        // So is a harder shift.
        c.companions = true;
        c.difficulty = Difficulty::Hard;
        assert!(c.best().is_none());
        c.difficulty = Difficulty::Calm;
        assert!(c.best().is_some());
        // A time set on an earlier version of the mission doesn't count.
        c.companions = true;
        for best in c.best.values_mut() {
            best.fingerprint = "0000000000000000".into();
        }
        assert!(c.best().is_none());
        c.keep_best(950);
        assert_eq!(c.best().unwrap().ticks, 950);
    }

    #[test]
    fn a_win_on_an_earlier_version_of_a_mission_still_shows_as_completed() {
        let mut c = super::Campaign::default();
        assert!(c.select("night_shift"));
        c.keep_best(900);
        assert!(!c.won_elsewhere());
        for best in c.best.values_mut() {
            best.fingerprint = "0000000000000000".into();
        }
        assert!(c.best().is_none());
        assert!(!c.won_elsewhere());
        // So does a resumed 0.2.0 shift, which keeps its own time.
        let kept = std::mem::take(&mut c.best);
        for (key, best) in kept {
            c.best.insert(format!("{key}{}", super::PRIOR), best);
        }
        assert!(!c.won_elsewhere());
        // A win at another difficulty is not a win at this one.
        c.difficulty = Difficulty::Hard;
        assert!(c.won_elsewhere());
    }
}
