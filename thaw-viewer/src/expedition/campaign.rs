//! The expedition log contains the crew's concerns. Objectives come from the simulator.
use serde::{Deserialize, Serialize};
use std::path::PathBuf;

pub struct Chapter {
    pub id: &'static str,
    pub title: &'static str,
    pub letter: &'static str,
    pub task: &'static str,
    pub config: &'static str,
}
macro_rules! chapter {
    ($id:literal,$title:literal,$letter:literal,$task:literal) => {
        Chapter {
            id: $id,
            title: $title,
            letter: $letter,
            task: $task,
            config: include_str!(concat!("../../../episodes/play/", $id, ".toml")),
        }
    };
}
pub const CHAPTERS: &[Chapter] = &[
    chapter!(
        "first_supply",
        "First supply",
        "Fourier   /   The pipes knock twice before the heat falls. You can feel it through a glove. Let's get the first shift home before we hear it again.",
        "Supply heat, power and filtration. Start with a thermal supply trip. Assign the other two trips to different scientists."
    ),
    chapter!(
        "changing_habitat",
        "Changing habitat",
        "Kepler   /   I can see yesterday's ice line in the crystal. Take a reading before you cut into it. We won't get another.",
        "Explore the frozen valley. Bring heat and power home and allow the weather to clear the pollution."
    ),
    chapter!(
        "living_colony",
        "Share the living colony",
        "Margulis   /   We put flags around the grove last night. This morning three of them were lying flat. Something else needs the same harvest.",
        "Gather before the colony eats through the grove. Deliver one heat cell and two filter compounds."
    ),
    chapter!(
        "field_emergency",
        "Field emergency",
        "Fourier   /   Desk, I'm still at the station. That vibration is coming through the floor now. Keep the channel clear.",
        "Bring ore from Basin Site 2 and deliver heat. Stay at Nansen. When the leviathan arrives, open Actions and repel it."
    ),
    chapter!(
        "research_fieldwork",
        "Open the living basin",
        "Kepler   /   A dark seam runs under the crossing. The ice on the other side has started to lift. I'll need the heat readings before we open it.",
        "Bring ore from Gate camp. Deliver heat to fund research. Return to release the crossing, then supply power and filtration."
    ),
    chapter!(
        "reconnect_expedition",
        "Reconnect the expedition",
        "Wegener   /   Take a spare pane up with the relay. If the ridge shifts, the long way back is the only way back.",
        "Make ceramic from obsidian and build the relay. Bring glass made from silica and wait at the relay. Repair it after the quake."
    ),
    chapter!(
        "conflicting_reports",
        "Conflicting reports",
        "Wegener   /   Desk, read that back. I've got two reports for the same stretch of valley. I want to know when each one was sent.",
        "Deliver power and keep Nansen alive. Compare radio reports with direct observations and station receipts before acting."
    ),
];

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Campaign {
    pub chapter: usize,
    pub companions: bool,
    pub slow: bool,
    pub completed: Vec<String>,
}
impl Default for Campaign {
    fn default() -> Self {
        Self {
            chapter: 0,
            companions: true,
            slow: true,
            completed: vec![],
        }
    }
}

pub(super) fn profile() -> Option<PathBuf> {
    let root = std::env::var_os("XDG_DATA_HOME")
        .map(PathBuf::from)
        .or_else(|| {
            let home = PathBuf::from(std::env::var_os("HOME")?);
            Some(home.join(if cfg!(target_os = "macos") {
                "Library/Application Support"
            } else {
                ".local/share"
            }))
        })?;
    Some(root.join("thaw/expedition.json"))
}

impl Campaign {
    pub fn load() -> Self {
        profile()
            .and_then(|p| std::fs::read(p).ok())
            .and_then(|b| serde_json::from_slice::<Self>(&b).ok())
            .filter(|c| c.chapter < CHAPTERS.len())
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
        match self.mission().id {
            "first_supply" => &[(1, "power"), (2, "biofilter")],
            "changing_habitat" => &[(1, "power")],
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
    pub fn pace(&self) -> f64 {
        if self.slow { 10. } else { 30. }
    }
    pub fn mission(&self) -> &'static Chapter {
        &CHAPTERS[self.chapter]
    }
    pub fn complete(&mut self) {
        let id = self.mission().id.to_string();
        if !self.completed.contains(&id) {
            self.completed.push(id);
        }
    }
}
