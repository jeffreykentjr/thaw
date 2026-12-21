//! The expedition log contains the crew's concerns. Objectives come from the simulator.
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, path::PathBuf, sync::LazyLock};

// Keep editorial changes independent of the mission rules and saved commands.
#[derive(Deserialize)]
pub struct Dispatch {
    pub sender: String,
    pub opening: String,
    pub reply: String,
}

impl Chapter {
    pub fn dispatch(&self) -> &'static Dispatch {
        static LETTERS: LazyLock<BTreeMap<String, Dispatch>> = LazyLock::new(|| {
            serde_json::from_str(include_str!("dispatches.json")).expect("Invalid station letters")
        });
        &LETTERS[self.id]
    }
}

pub struct Chapter {
    pub id: &'static str,
    pub title: &'static str,
    pub task: &'static str,
    pub config: &'static str,
}
macro_rules! chapter {
    ($id:literal,$title:literal,$task:literal) => {
        chapter!("../../../episodes/play/", $id, $title, $task)
    };
    ($dir:literal,$id:literal,$title:literal,$task:literal) => {
        Chapter {
            id: $id,
            title: $title,
            task: $task,
            config: include_str!(concat!($dir, $id, ".toml")),
        }
    };
}
pub const CHAPTERS: &[Chapter] = &[
    chapter!(
        "first_supply",
        "First supply",
        "Press O for orders and Tab to switch scientists. Deliver heat, power and filters. Keep Nansen running to 0:00. Hold F to speed up."
    ),
    chapter!(
        "changing_habitat",
        "Changing habitat",
        "Thaw the ore at Valley Site 1. Deliver a heat cell and a fuel rod. Leave time for the weather to clear the pollution."
    ),
    chapter!(
        "living_colony",
        "Share the living colony",
        "Gather before the colony eats through the grove. Deliver one heat cell and two filter compounds."
    ),
    chapter!(
        "field_emergency",
        "Field emergency",
        "Deliver heat from Basin Site 2, then stay at Nansen. Press R when the leviathan arrives to drive it off."
    ),
    chapter!(
        "research_fieldwork",
        "Open the living basin",
        "Bring ore from Gate camp. Deliver heat to fund research. Return to release the crossing, then supply power and filtration."
    ),
    chapter!(
        "reconnect_expedition",
        "Reconnect the expedition",
        "Make ceramic and glass at Nansen. Build the relay at Ridge Site 1. Repair it with the glass after the quake."
    ),
    chapter!(
        "conflicting_reports",
        "Conflicting reports",
        "Deliver a fuel rod and keep Nansen running. Corruption can distort reports. Check the evidence with J before using quarantine."
    ),
    chapter!(
        "../../challenges/",
        "far_shore",
        "The far shore",
        "Deliver heat and fuel. Send two scientists to Moss Hollow, then signal with both at Meltwater Basin. Deliver three filter compounds."
    ),
];

// Cases are authored maps. A case ID, including its seed, is the durable
// identity for a completion or a saved shift, independent of display order.
pub const CHALLENGES: &[[Chapter; 2]] = &[
    [
        chapter!(
            "../../challenges/",
            "flood_recovery_714",
            "The broken causeway",
            "Bring heat and power back to Nansen. The flood cuts both direct routes. Return by Ice bridge and South spur."
        ),
        chapter!(
            "../../challenges/",
            "flood_recovery_733",
            "The broken causeway",
            "Bring heat and power back to Nansen. The flood cuts both direct routes. Return by Ice bridge and North spur."
        ),
    ],
    [
        chapter!(
            "../../challenges/",
            "three_signals_229",
            "Three signals",
            "Deliver heat and power. At Nansen, three different scientists must repel the same leviathan in quick succession."
        ),
        chapter!(
            "../../challenges/",
            "three_signals_251",
            "Three signals",
            "Deliver heat and power. The leviathan arrives earlier. Keep three scientists at Nansen to repel it together."
        ),
    ],
    [
        chapter!(
            "../../challenges/",
            "station_receipts_654",
            "The other channel",
            "Deliver power and survive. Compare alerts with sightings. Quarantine can stop an affected scientist draining every reserve."
        ),
        chapter!(
            "../../challenges/",
            "station_receipts_693",
            "The other channel",
            "Deliver power and survive. Check each warning against the map before you quarantine anyone. A wrong call costs a worker."
        ),
    ],
];

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Campaign {
    pub chapter: usize,
    pub challenge: Option<usize>,
    pub case: usize,
    pub guided: bool,
    pub companions: bool,
    pub slow: bool,
    pub completed: Vec<String>,
    pub(super) journal: super::story::Journal,
}
impl Default for Campaign {
    fn default() -> Self {
        Self {
            chapter: 0,
            challenge: None,
            case: 0,
            guided: true,
            companions: true,
            slow: true,
            completed: vec![],
            journal: super::story::Journal::default(),
        }
    }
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
    pub fn load() -> Self {
        profile()
            .and_then(|p| std::fs::read(p).ok())
            .and_then(|b| serde_json::from_slice::<Self>(&b).ok())
            .filter(|c| {
                c.chapter < CHAPTERS.len()
                    && c.challenge.is_none_or(|i| i < CHALLENGES.len())
                    && c.case < 2
            })
            .unwrap_or_default()
    }
    pub fn save(&self) -> std::io::Result<()> {
        let path = profile().ok_or_else(|| std::io::Error::other("No home directory"))?;
        std::fs::create_dir_all(path.parent().unwrap())?;
        let tmp = path.with_extension(format!("{}.tmp", std::process::id()));
        std::fs::write(&tmp, serde_json::to_vec_pretty(self)?)?;
        std::fs::rename(tmp, path)
    }
    pub fn supply_roles(&self) -> &'static [(usize, &'static str)] {
        match self.kind() {
            "first_supply" => &[(1, "power"), (2, "biofilter")],
            "changing_habitat" | "flood_recovery" | "far_shore" => &[(1, "power")],
            "living_colony" => &[(2, "biofilter")],
            _ => &[],
        }
    }
    pub fn supports_crew(&self) -> bool {
        !self.supply_roles().is_empty()
    }
    pub fn crew(&self) -> bool {
        self.companions && self.supports_crew()
    }
    pub fn pace_name(&self) -> &'static str {
        if self.slow { "Learning" } else { "Standard" }
    }
    pub fn pace(&self) -> f64 {
        if self.slow { 10. } else { 30. }
    }
    pub fn mission(&self) -> &'static Chapter {
        match self.challenge {
            Some(i) => &CHALLENGES[i][self.case],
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
    pub fn seed(&self) -> Option<&'static str> {
        self.challenge
            .map(|_| self.mission().id.rsplit_once('_').unwrap().1)
    }
    pub fn position(&self) -> (usize, usize) {
        match self.challenge {
            Some(i) => (i, CHALLENGES.len()),
            None => (self.chapter, CHAPTERS.len()),
        }
    }
    pub fn select(&mut self, id: &str) -> bool {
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
        if let Some(challenge) = &mut self.challenge {
            *challenge = next;
        } else {
            self.chapter = next;
        }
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
    use super::{Host, profile_in};
    use std::path::PathBuf;

    fn p(s: &str) -> Option<PathBuf> {
        Some(PathBuf::from(s))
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
    fn xdg_data_home_wins_and_a_missing_folder_means_no_save() {
        assert_eq!(
            profile_in(p("/x"), p("/appdata"), p("/home/a"), Host::Windows),
            p("/x/thaw/expedition.json")
        );
        assert_eq!(profile_in(None, None, p("/home/a"), Host::Windows), None);
        assert_eq!(profile_in(None, p("/appdata"), None, Host::Other), None);
    }
}
