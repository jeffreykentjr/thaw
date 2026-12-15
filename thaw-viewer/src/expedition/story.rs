//! Nansen's field book. Keep one detail from the last successful shift
//! per chapter, so replaying a scene can refer to the player's own work.
//! No simulator state or private observations cross between missions.

use super::{
    campaign::{CHALLENGES, CHAPTERS, Campaign, Chapter},
    record::Record,
};
use serde::{Deserialize, Serialize};
use thaw_protocol::{ItemType, SeatEpisode, SeatScenarioGoal as Goal};

pub(super) struct Scene {
    pub title: &'static str,
    pub lines: [(&'static str, String); 2],
    pub finding: String,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize, Deserialize)]
pub(super) enum Chart {
    Route,
    Survey,
}

impl Chart {
    pub(super) fn label(self) -> &'static str {
        match self {
            Self::Route => "Mark the crossing",
            Self::Survey => "Keep both readings",
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize, Deserialize)]
enum Cargo {
    Heat,
    Power,
    Filters,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize)]
enum Filing {
    NoOne,
    Isolated(u32),
}

// Names, prose and chapter positions may all change independently of a save.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub(super) struct Journal {
    first_delivery: Option<Cargo>,
    air_after_heat: Option<bool>,
    filters_before_heat: Option<bool>,
    signal_before_heat: Option<bool>,
    last_delivery: Option<Cargo>,
    relay_recovered: Option<bool>,
    first_filing: Option<Filing>,
    signals: Option<[u32; 2]>,
    chart: Option<Chart>,
}

impl Campaign {
    pub(super) fn record_win(&mut self, episode: &SeatEpisode, record: &Record) {
        // The seat's record and goal list are parallel. Shuffling the episode's
        // criteria must not make a heat delivery look like a filter delivery.
        let mut heat = None;
        let mut power = None;
        let mut filters = None;
        let mut clean = None;
        let mut signal = None;
        let mut built = None;
        let mut healthy = None;
        for (group, &at) in episode.scenario_goal_groups.iter().zip(&record.at) {
            let [goal] = group.goals.as_slice() else {
                continue;
            };
            match goal {
                Goal::DeliverItemQuantity {
                    item: ItemType::HeatCell,
                } => heat = at,
                Goal::DeliverItemQuantity {
                    item: ItemType::FuelRod,
                } => power = at,
                Goal::DeliverItemQuantity {
                    item: ItemType::FilterCompound,
                } => filters = at,
                Goal::CleanZonePollution { .. } => clean = at,
                Goal::RepelLeviathan { .. } => signal = at,
                Goal::BuildStructure { .. } => built = at,
                Goal::MaintainStructureHealth { .. } => healthy = at,
                _ => {}
            }
        }
        let deliveries = || {
            let mut deliveries = [
                (heat?, Cargo::Heat),
                (power?, Cargo::Power),
                (filters?, Cargo::Filters),
            ];
            deliveries.sort_by_key(|(tick, _)| *tick);
            Some(deliveries)
        };
        match self.kind() {
            "first_supply" => {
                self.journal.first_delivery =
                    deliveries().and_then(|[a, b, _]| (a.0 < b.0).then_some(a.1))
            }
            "changing_habitat" => self.journal.air_after_heat = clean.zip(heat).map(|(a, b)| a > b),
            "living_colony" => {
                self.journal.filters_before_heat = filters.zip(heat).map(|(a, b)| a < b)
            }
            "field_emergency" => {
                self.journal.signal_before_heat = signal.zip(heat).map(|(a, b)| a < b)
            }
            "research_fieldwork" => {
                self.journal.last_delivery =
                    deliveries().and_then(|[_, a, b]| (a.0 < b.0).then_some(b.1))
            }
            "reconnect_expedition" => {
                self.journal.relay_recovered = healthy.zip(built).map(|(a, b)| a > b)
            }
            "conflicting_reports" => {
                self.journal.first_filing = Some(match record.filings.first() {
                    Some(&(id, _)) => Filing::Isolated(id),
                    None => Filing::NoOne,
                })
            }
            "far_shore" => {
                // Crew mode may have heard a successful response without
                // having the other scientist's personal action receipt.
                self.journal.signals = match record.responders.as_slice() {
                    &[first, second] if record.repelled && first != second => Some([first, second]),
                    _ => None,
                };
            }
            _ => {}
        }
    }

    fn finished(&self, id: &str) -> bool {
        self.completed.iter().any(|s| s == id)
    }

    pub(super) fn chart(&self) -> Option<Chart> {
        self.journal.chart.filter(|_| self.finished("far_shore"))
    }

    pub(super) fn choose_chart(&mut self, choice: Chart) -> bool {
        if !self.finished("far_shore") {
            return false;
        }
        self.journal.chart = Some(choice);
        true
    }

    pub(super) fn followup(&self) -> Option<&'static Chapter> {
        if self.kind() != "far_shore" {
            return None;
        }
        let kind = match self.chart()? {
            Chart::Route => "flood_recovery",
            Chart::Survey => "station_receipts",
        };
        let cases = CHALLENGES.iter().find(|row| row[0].id.starts_with(kind))?;
        Some(
            cases
                .iter()
                .find(|ch| !self.finished(ch.id))
                .unwrap_or(&cases[0]),
        )
    }

    pub(super) fn open_followup(&mut self) -> bool {
        self.followup().is_some_and(|ch| self.select(ch.id))
    }

    pub(super) fn opening(&self) -> &'static str {
        match self.kind() {
            "changing_habitat" if self.finished("first_supply") => {
                "Fourier’s old probe site is wet. I’ll look for a matching band in the valley ice."
            }
            "living_colony" if self.finished("changing_habitat") => {
                "I found the green seam in Kepler’s drawing. The grazers got here before me."
            }
            "field_emergency" if self.finished("living_colony") => {
                "The grazers went quiet again. This time I can feel it through the roof."
            }
            "research_fieldwork" if self.finished("field_emergency") => {
                "I followed the shadow to Gate camp. Send heat. The release is frozen solid."
            }
            "reconnect_expedition" if self.finished("research_fieldwork") => {
                "I got two words from Kepler. ‘Open water.’ I need that relay to hear the rest."
            }
            "conflicting_reports" if self.finished("reconnect_expedition") => {
                "Both reports came through the new relay. Help me put them in order."
            }
            "far_shore" if self.finished("conflicting_reports") => {
                "Wegener left a gap in the chart. I’ll take a sight from the bank. You take another."
            }
            "flood_recovery" if self.chart() == Some(Chart::Route) => {
                "I dated our crossing in ink. The lower trail’s underwater already. Find us a detour."
            }
            "station_receipts" if self.chart() == Some(Chart::Survey) => {
                "We sent both readings home. Now there’s an alert from the basin. Can you check the time?"
            }
            _ => &self.mission().dispatch().opening,
        }
    }

    pub(super) fn scene(&self, index: usize) -> Option<Scene> {
        self.read_scene(index, self.chart())
    }

    // When reopening the book, ask the question before showing the reply.
    // The last decision remains in force if the player closes the page.
    pub(super) fn scene_before_chart(&self, index: usize) -> Option<Scene> {
        self.read_scene(index, None)
    }

    fn read_scene(&self, index: usize, chart: Option<Chart>) -> Option<Scene> {
        let id = CHAPTERS.get(index)?.id;
        if !self.finished(id) {
            return None;
        }
        self.journal.scene(id, chart)
    }
}

impl Journal {
    fn scene(&self, id: &str, chart: Option<Chart>) -> Option<Scene> {
        use crate::ui::words::scientist_name;
        let (title, a, b, finding) = match id {
            "first_supply" => (
                "Under the floor",
                ("Kepler", match self.first_delivery {
                    Some(Cargo::Power) => "Power came in first. I got the work lights on. What’s that glint under the grating?",
                    Some(Cargo::Heat) => "Heat came in first. The pipes are warm. Is one of them leaking?",
                    Some(Cargo::Filters) => "Filters came in first. I went down to fit them and got my knees wet.",
                    None => "The pipes have stopped knocking. Hear that drip?",
                }),
                ("Fourier", "Meltwater. Right under the floor where the old probe used to sit."),
                "Fourier moved the probe before the survey marked this part of Nansen stable.".into(),
            ),
            "changing_habitat" => (
                "A green thread",
                ("Kepler", "I sketched the crystal before I crushed it. Recognize that green seam?"),
                ("Margulis", "Bring the drawing. I’ll show you a whole bank of it growing in the grove."),
                match self.air_after_heat {
                    Some(true) => "The heat cell was already at Nansen when the valley air cleared.",
                    Some(false) => "The valley air was within limits by the time the heat cell arrived.",
                    None => "Kepler saved the shape of the vein before the crystal went into the crusher.",
                }.into(),
            ),
            "living_colony" => (
                "The herd goes quiet",
                ("Margulis", "Those grazers eat the same folds we put through our filters."),
                ("Fourier", "They all stopped chewing at once. Can you feel that through your boots?"),
                match self.filters_before_heat {
                    Some(true) => "Both filter compounds reached Nansen ahead of the heat cell.",
                    Some(false) => "The heating loop was supplied by the time the second filter came in.",
                    None => "The crew brought back two filter compounds from the feeding grounds.",
                }.into(),
            ),
            "field_emergency" => (
                "East of the dome",
                ("Fourier", "It banked east when I signaled. I lost it beyond the gate."),
                ("Wegener", "I’ll mark the turn. There’s a cut through the ridge just there."),
                match self.signal_before_heat {
                    Some(true) => "Fourier drove the animal off before she delivered the heat cell.",
                    Some(false) => "Fourier had supplied heat by the time she turned the animal away.",
                    None => "One signal from Nansen turned the leviathan east.",
                }.into(),
            ),
            "research_fieldwork" => (
                "The broken call",
                ("Kepler", "Desk, the crossing held. I can see open water. My position is…"),
                ("Wegener", "Kepler? I got ‘open water.’ Say your position again."),
                match self.last_delivery {
                    Some(Cargo::Filters) => "The last shipment through was filter compound. Kepler’s coordinates never arrived.",
                    Some(Cargo::Power) => "The fuel rod arrived last. Kepler’s coordinates never arrived.",
                    Some(Cargo::Heat) => "The heat cell arrived last. Kepler’s coordinates never arrived.",
                    None => "The crossing is open. Kepler’s transmission broke up before the coordinates.",
                }.into(),
            ),
            "reconnect_expedition" => (
                "Two shorelines",
                ("Wegener", "I’ve got Kepler’s position. I’ve also got a second shoreline half a valley away."),
                ("Fourier", "When did he send the first one? Ice can move a long way in a shift."),
                match self.relay_recovered {
                    Some(true) => "The ridge relay came back online. Wegener plotted both positions.",
                    _ => "The ridge relay carried two different positions for the water’s edge.",
                }.into(),
            ),
            "conflicting_reports" => (
                "In pencil",
                ("Wegener", match self.first_filing {
                    Some(Filing::Isolated(_)) => "I’ve put the isolation order beside the warning. I’m leaving the shoreline blank.",
                    Some(Filing::NoOne) => "We kept everyone on shift. I’m still leaving the shoreline blank.",
                    None => "Both reports are in the book. Which line do I draw on the chart?",
                }),
                ("Margulis", "Give me two sighting rods. Fourier and I can settle it from the bank."),
                match self.first_filing {
                    Some(Filing::Isolated(id)) => format!("{} was the first person isolated. Nansen held through the shift.", scientist_name(id as usize)),
                    Some(Filing::NoOne) => "Nansen held through the shift without a quarantine.".into(),
                    None => "Wegener asked for two witnesses at the water’s edge.".into(),
                },
            ),
            "far_shore" => match chart {
                None => (
                    "The last line",
                    ("Fourier", "The survey said solid ice. I could see my reflection in the water."),
                    ("Wegener", "What do we send the next crew? Our route, or both readings for a fresh survey?"),
                    match self.signals {
                        Some([a,b]) => format!("{} and {} turned the leviathan. Three filter compounds reached Nansen.", scientist_name(a as usize), scientist_name(b as usize)),
                        None => "Two signals turned the leviathan. Three filter compounds reached Nansen.".into(),
                    },
                ),
                Some(Chart::Route) => (
                    "The crossing",
                    ("Wegener", "I’ve drawn our way home. Put today’s date on it, will you?"),
                    ("Fourier", "And the hour. I let the last map call this ice stable."),
                    "The next crew has a dated route. A flood is cutting across the lower trail.".into(),
                ),
                Some(Chart::Survey) => (
                    "The field books",
                    ("Margulis", "I’ve packed both field books. There’s still a tide mark on the page."),
                    ("Wegener", "Leave it there. That’s the one mark on the page I’d swear to."),
                    "Both readings went to the next shift. A fresh warning has arrived from the basin.".into(),
                ),
            },
            _ => return None,
        };
        Some(Scene {
            title,
            lines: [a, b].map(|(name, text)| (name, text.into())),
            finding,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::expedition::{Host, LinkQueue};

    fn at(id: &str) -> Campaign {
        let mut c = Campaign::default();
        assert!(c.select(id));
        c
    }

    fn reload(c: &Campaign) -> Campaign {
        serde_json::from_slice(&serde_json::to_vec(c).unwrap()).unwrap()
    }

    #[test]
    fn older_profiles_see_only_the_scenes_they_earned() {
        let mut c: Campaign = serde_json::from_str(r#"{"completed":["first_supply"]}"#).unwrap();
        assert!(c.scene(0).is_some());
        assert!(c.scene(1).is_none());
        assert!(c.scene(CHAPTERS.len()).is_none());
        assert!(!c.choose_chart(Chart::Route));
        assert!(c.chart().is_none());
        c.browse(true);
        assert_ne!(c.opening(), c.mission().dispatch().opening);
        for (index, ch) in CHAPTERS.iter().enumerate() {
            assert!(c.select(ch.id));
            c.complete();
            let scene = c.scene(index).unwrap();
            assert_ne!(scene.lines[0].0, scene.lines[1].0);
        }
    }

    #[test]
    fn the_first_delivery_is_the_one_the_player_made_first() {
        let mut c = at("first_supply");
        let mut episode = Host::new(c.clone(), 1, LinkQueue::default())
            .unwrap()
            .episode;
        episode.scenario_goal_groups.reverse();
        let mut record = Record::default();
        for group in &episode.scenario_goal_groups {
            record.at.push(match group.goals.as_slice() {
                [
                    Goal::DeliverItemQuantity {
                        item: ItemType::HeatCell,
                    },
                ] => Some(300),
                [
                    Goal::DeliverItemQuantity {
                        item: ItemType::FuelRod,
                    },
                ] => Some(150),
                [
                    Goal::DeliverItemQuantity {
                        item: ItemType::FilterCompound,
                    },
                ] => Some(200),
                _ => None,
            });
        }
        c.complete();
        c.record_win(&episode, &record);
        assert_eq!(reload(&c).journal.first_delivery, Some(Cargo::Power));
        let first = c.scene(0).unwrap().lines;
        for tick in record.at.iter_mut().flatten() {
            *tick = 400 - *tick;
        }
        c.complete();
        c.record_win(&episode, &record);
        assert_eq!(c.completed.len(), 1);
        assert_eq!(reload(&c).journal.first_delivery, Some(Cargo::Heat));
        assert_ne!(first, c.scene(0).unwrap().lines);
        record.at.fill(Some(100));
        c.record_win(&episode, &record);
        assert_eq!(c.journal.first_delivery, None, "simultaneous arrivals");
    }

    #[test]
    fn the_crew_remembers_a_quarantine_without_claiming_the_target_was_guilty() {
        let mut c = at("conflicting_reports");
        let episode = Host::new(c.clone(), 1, LinkQueue::default())
            .unwrap()
            .episode;
        c.complete();
        let mut record = Record::default();
        c.record_win(&episode, &record);
        let stayed = c.scene(c.chapter).unwrap();
        record.filings.push((1, 815));
        c.record_win(&episode, &record);
        let filed = reload(&c).scene(c.chapter).unwrap();
        assert_ne!(stayed.lines, filed.lines);
        assert!(filed.finding.contains("Kepler"));
        assert!(!filed.finding.contains("corrupt"));
    }

    #[test]
    fn the_field_book_never_fills_in_a_missing_personal_signal_receipt() {
        let mut c = at("far_shore");
        let episode = Host::new(c.clone(), 1, LinkQueue::default())
            .unwrap()
            .episode;
        let mut record = Record {
            responders: vec![0, 2],
            repelled: true,
            ..Record::default()
        };
        c.complete();
        c.record_win(&episode, &record);
        assert!(c.scene(c.chapter).unwrap().finding.contains("Margulis"));
        record.responders.pop();
        c.record_win(&episode, &record);
        assert!(!c.scene(c.chapter).unwrap().finding.contains("Margulis"));
    }

    #[test]
    fn the_final_chart_selects_the_next_assignment_and_keeps_both_boards_open() {
        let mut c = at("far_shore");
        assert!(!c.open_followup());
        c.complete();
        assert!(!c.open_followup());
        let finale = c.chapter;
        let question = c.scene(finale).unwrap().lines;
        for (chart, mission) in [
            (Chart::Route, "flood_recovery"),
            (Chart::Survey, "station_receipts"),
        ] {
            assert!(c.choose_chart(chart));
            let mut resumed = reload(&c);
            assert_eq!(resumed.chart(), Some(chart));
            assert_eq!(resumed.scene_before_chart(finale).unwrap().lines, question);
            assert_ne!(resumed.scene(finale).unwrap().lines, question);
            assert_eq!(
                resumed.scene(finale).unwrap().lines,
                c.scene(finale).unwrap().lines
            );
            let first = c.followup().unwrap().id;
            assert!(resumed.open_followup());
            assert_eq!(resumed.kind(), mission);
            assert_eq!(resumed.mission().id, first);
            assert_ne!(resumed.opening(), resumed.mission().dispatch().opening);
            assert!(!resumed.open_followup());
            resumed.complete();
            assert!(resumed.select("far_shore"));
            assert_ne!(resumed.followup().unwrap().id, first);
            assert!(resumed.select("first_supply"));
        }
    }
}
