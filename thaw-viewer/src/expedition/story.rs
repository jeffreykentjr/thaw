//! Nansen's field book. Keep one detail from the last successful shift
//! per chapter, so replaying a scene can refer to the player's own work.
//! No simulator state or private observations cross between missions.

use super::{
    campaign::{CHALLENGES, Campaign, Chapter},
    record::Record,
};
use serde::{Deserialize, Serialize};

/// The mission whose scene ends with the player's choice of chart.
pub(super) const CROSSING: &str = "far_shore";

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
    Cleared(u32),
}

// Names, prose and chapter positions may all change independently of a save.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub(super) struct Journal {
    first_delivery: Option<Cargo>,
    filters_before_heat: Option<bool>,
    /// Whether the pump was funded, and not the culture bench.
    pump: Option<bool>,
    #[serde(alias = "relay_recovered")]
    relay_built: Option<bool>,
    /// Whether the bench went out to Moss Hollow.
    station_built: Option<bool>,
    first_filing: Option<Filing>,
    signals: Option<[u32; 2]>,
    /// Whose signal, the last of several, moved the leviathan off Nansen.
    last_voice: Option<u32>,
    /// Who Curie treated first.
    patient: Option<u32>,
    chart: Option<Chart>,
}

impl Campaign {
    /// The results are public once the shift is over. Keep only the detail
    /// the field book needs to let an innocent scientist answer.
    pub(super) fn clear_filing(&mut self, id: u32) {
        self.journal.first_filing = Some(Filing::Cleared(id));
    }

    pub(super) fn record_win(&mut self, record: &Record) {
        // A gauge rises with the first load, even if the order takes several
        // trips or the shift has no order for that reserve.
        let [heat, power, filters] = record.first_refill;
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
            "living_colony" => {
                self.journal.filters_before_heat = filters
                    .zip(heat)
                    .and_then(|(a, b)| (a != b).then_some(a < b))
            }
            "research_fieldwork" => {
                self.journal.pump = record.funded.as_deref().map(|id| id == "pump")
            }
            "reconnect_expedition" => self.journal.relay_built = Some(record.relay),
            "cut_road" => self.journal.station_built = Some(record.station),
            "conflicting_reports" => {
                self.journal.first_filing = Some(match record.filings.first() {
                    Some(&(id, _)) => Filing::Isolated(id),
                    None => Filing::NoOne,
                })
            }
            "basin_breathes" => {
                let treated = |id: &u32| record.filings.iter().any(|(k, _)| k == id);
                self.journal.patient = record.turned.map(|(id, _)| id).filter(treated);
            }
            "three_signals" => self.journal.last_voice = record.last_signal,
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
        self.journal.chart.filter(|_| self.finished(CROSSING))
    }

    pub(super) fn choose_chart(&mut self, choice: Chart) -> bool {
        if !self.finished(CROSSING) {
            return false;
        }
        self.journal.chart = Some(choice);
        true
    }

    pub(super) fn followup(&self) -> Option<&'static Chapter> {
        if self.kind() != "send_home" || !self.finished("send_home") {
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
            "night_shift" if self.level() == super::campaign::Difficulty::Hard => {
                "The filters are falling fastest. I’ve sent Margulis. How many heat cells can you get here by morning?"
            }
            "changing_habitat" if self.finished("first_supply") => {
                "Fourier’s old probe site is wet. I’ll look for a matching band in the crystal."
            }
            "living_colony" if self.finished("changing_habitat") => {
                "I found the green seam in Kepler’s drawing. There are two banks of it, and the grazers have eaten one bare."
            }
            "field_emergency" if self.finished("living_colony") => {
                "The grazers went quiet again. This time I can feel it through the roof."
            }
            "research_fieldwork" if self.finished("field_emergency") => {
                "Whatever crossed the ridge went out over the ice, and both trails after it are shut. Fourier and Margulis each say they can open one."
            }
            "reconnect_expedition" if self.finished("research_fieldwork") => {
                "I got two words from Kepler. ‘Open water.’ I need to hear the rest."
            }
            "conflicting_reports" if self.finished("reconnect_expedition") => {
                "Both of Kepler’s reports got through. Help me put them in order."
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

    pub(super) fn scene(&self, id: &str) -> Option<Scene> {
        self.read_scene(id, self.chart())
    }

    // When reopening the book, ask the question before showing the reply.
    // The last decision remains in force if the player closes the page.
    pub(super) fn scene_before_chart(&self, id: &str) -> Option<Scene> {
        self.read_scene(id, None)
    }

    fn read_scene(&self, id: &str, chart: Option<Chart>) -> Option<Scene> {
        if !self.finished(id) {
            return None;
        }
        self.journal.scene(id, chart)
    }
}

/// The crew member in the receipt, or Kepler in a scene with no patient.
fn crew_name(id: Option<u32>) -> &'static str {
    match id {
        Some(0) => "Fourier",
        Some(2) => "Margulis",
        Some(3) => "Wegener",
        _ => "Kepler",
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
            "night_shift" => (
                "The strip of tape",
                ("Fourier", "You’ve written down when each of us sat down."),
                ("Dewar", "That’s a reserve as well."),
                "Dewar keeps the station’s figures on a strip of tape beside the radio.".into(),
            ),
            "changing_habitat" => (
                "A green thread",
                ("Kepler", "I sketched the crystal before I crushed it. Recognize that green seam?"),
                ("Margulis", "Bring the drawing. I’ll show you a whole bank of it growing in the grove."),
                "Kepler saved the shape of the vein before the crystal went into the crusher.".into(),
            ),
            "living_colony" => (
                "The herd goes quiet",
                ("Margulis", "Those grazers eat the same folds we put through our filters."),
                ("Fourier", "They all stopped chewing at once. Can you feel that through your boots?"),
                match self.filters_before_heat {
                    Some(true) => "The first filters came in before anyone stoked the furnace.",
                    Some(false) => "The pipes were already warm when the first filters came in.",
                    None => "Nansen has its filters. The herd has gone quiet.",
                }.into(),
            ),
            "field_emergency" => (
                "East of the dome",
                ("Fourier", "It banked east again. I lost it beyond the gate."),
                ("Wegener", "I’ll mark the turn. There’s a cut through the ridge just there."),
                "Nansen held until morning.".into(),
            ),
            "one_more_reading" => (
                "What it was lying in",
                ("Wegener", "You drew it."),
                ("Kepler", "I thought it was part of the bank."),
                "Kepler’s sketch of the ice has a low shape in the corner.".into(),
            ),
            "research_fieldwork" => (
                "The broken call",
                ("Kepler", "Desk, the trail held. I can see open water. My position is…"),
                ("Wegener", "Kepler? I got ‘open water.’ Say your position again."),
                match self.pump {
                    Some(true) => "Kepler’s coordinates never arrived. Margulis has kept her samples. They’ll keep till next year.",
                    Some(false) => "Kepler’s coordinates never arrived. Fourier has left the pump drawings on Dewar’s desk.",
                    None => "Kepler’s transmission broke up before the coordinates.",
                }.into(),
            ),
            "basin_breathes" => {
                let (asked, answer) = match self.patient {
                    Some(_) => (
                        "What did I say while I was under?",
                        "You asked who was still outside. I told you, and you asked again.",
                    ),
                    None => (
                        "You keep looking at the door.",
                        "I’m counting. Four of you. I’ll count again in an hour.",
                    ),
                };
                (
                    "Four names",
                    (crew_name(self.patient), asked),
                    ("Curie", answer),
                    "Curie wants all four of you back tomorrow, one at a time.".into(),
                )
            }
            "reconnect_expedition" => (
                "Two shorelines",
                ("Wegener", "I’ve got Kepler’s position. I’ve also got a second shoreline half a valley away."),
                ("Fourier", "When did he send the first one? Ice can move a long way in a shift."),
                match self.relay_built {
                    Some(true) => "The ridge relay carried two different positions for the water’s edge.",
                    _ => "Kepler called twice from inside Nansen’s range. The two positions for the water’s edge don’t match.",
                }.into(),
            ),
            "cut_road" => (
                "The processor on its stand",
                ("Wegener", match self.station_built {
                    Some(true) => "I can still see the station. I can’t see how we got to it.",
                    _ => "I can still see the hollow. I can’t see how we got to it.",
                }),
                ("Fourier", "Then one of those shorelines was right when it was drawn."),
                "Wegener pinned both drawings above the bench.".into(),
            ),
            "three_signals" => {
                let (ask, answer) = match self.last_voice {
                    Some(id @ 0..=3) => {
                        let speaker = if id == 0 { "Kepler" } else { "Fourier" };
                        ((speaker, "I heard the last call from the other side of the dome. Who was that?"),
                         (crew_name(Some(id)), "Me. I ran."))
                    }
                    _ => (("Fourier", "Did you hear the last call through the roof?"),
                          ("Kepler", "I heard the echo after it went quiet.")),
                };
                (
                    "The last voice",
                    ask,
                    answer,
                    "Two of the roof’s five ribs are bent. Dewar has written down which.".into(),
                )
            }
            "conflicting_reports" => (
                "In pencil",
                (if matches!(self.first_filing, Some(Filing::Cleared(3))) { "Fourier" } else { "Wegener" }, match self.first_filing {
                    Some(Filing::Isolated(_) | Filing::Cleared(_)) => "I’m leaving the shoreline blank until two people have stood there.",
                    Some(Filing::NoOne) => "We kept everyone on shift. I’m still leaving the shoreline blank.",
                    None => "Both reports are in the book. Which line do I draw on the chart?",
                }),
                match self.first_filing {
                    Some(Filing::Cleared(id)) => (crew_name(Some(id)), "I'd have done the same. Ask me first next time."),
                    _ => ("Margulis", "Give me two sighting rods. Fourier and I can settle it from the bank."),
                },
                match self.first_filing {
                    Some(Filing::Cleared(id)) => format!("{} was well when the door shut.", scientist_name(id as usize)),
                    Some(Filing::Isolated(id)) => format!("{} was the first person isolated. Nansen held through the shift.", scientist_name(id as usize)),
                    Some(Filing::NoOne) => "Nansen held through the shift without a quarantine.".into(),
                    None => "Wegener asked for two witnesses at the water’s edge.".into(),
                },
            ),
            "send_home" => (
                "What we kept",
                ("Kepler", "They’ll cut it to see the layers."),
                ("Fourier", "Did you draw it first?"),
                "Kepler: “Twice. One’s in the box with it.”".into(),
            ),
            "far_shore" => match chart {
                None => (
                    "The last line",
                    ("Fourier", "The survey said solid ice. I could see my reflection in the water."),
                    ("Wegener", "What do we send the next crew? Our route, or both readings for a fresh survey?"),
                    match self.signals {
                        Some([a,b]) => format!("{} and {} turned the leviathan. Nansen received the full filter shipment.", scientist_name(a as usize), scientist_name(b as usize)),
                        None => "Two signals turned the leviathan. Nansen received the full filter shipment.".into(),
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
    use crate::expedition::{Host, LinkQueue, campaign::CHAPTERS, cinema};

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
        assert!(c.scene("first_supply").is_some());
        assert!(c.scene("changing_habitat").is_none());
        assert!(c.scene("flood_recovery_714").is_none());
        assert!(!c.choose_chart(Chart::Route));
        assert!(c.chart().is_none());
        assert!(c.select("changing_habitat"));
        assert_ne!(c.opening(), c.mission().dispatch().opening);
        for ch in CHAPTERS {
            assert!(c.select(ch.id));
            c.complete();
            // A new mission can ship before its scene. A film needs one.
            let Some(scene) = c.scene(ch.id) else {
                assert!(!cinema::has_film(ch.id), "{}", ch.id);
                continue;
            };
            assert_ne!(scene.lines[0].0, scene.lines[1].0);
        }
    }

    #[test]
    fn the_field_book_uses_first_loads_even_before_the_order_is_complete() {
        for id in ["first_supply", "living_colony"] {
            let mut c = at(id);
            let host = Host::new(c.clone(), 1, LinkQueue::default()).unwrap();
            let mut obs = host.game.observations()[0].clone();
            let mut record = Record::default();
            let observe = |record: &mut Record, obs: &thaw_protocol::Observation| {
                record.watch(&host.episode, std::slice::from_ref(obs), None);
            };
            observe(&mut record, &obs);
            obs.tick += 1;
            obs.base_status.biofilter.buffer += 4.;
            observe(&mut record, &obs);
            obs.tick += 1;
            obs.base_status.thermal.buffer += 4.;
            obs.base_status.power.buffer += 3.;
            observe(&mut record, &obs);
            assert!(record.at.iter().all(Option::is_none));
            c.complete();
            c.record_win(&record);
            if id == "first_supply" {
                assert_eq!(reload(&c).journal.first_delivery, Some(Cargo::Filters));
            } else {
                assert_eq!(reload(&c).journal.filters_before_heat, Some(true));
            }
            let first = c.scene(id).unwrap().lines;
            record.first_refill = [Some(1), Some(2), Some(3)];
            c.complete();
            c.record_win(&record);
            assert_eq!(c.completed.len(), 1);
            if id == "first_supply" {
                assert_eq!(reload(&c).journal.first_delivery, Some(Cargo::Heat));
                assert_ne!(first, c.scene(id).unwrap().lines);
            } else {
                assert_eq!(reload(&c).journal.filters_before_heat, Some(false));
            }
            record.first_refill.fill(Some(1));
            c.record_win(&record);
            assert_eq!(c.journal.first_delivery, None);
            assert_eq!(c.journal.filters_before_heat, None);
        }
    }

    #[test]
    fn the_crew_remembers_a_quarantine_without_claiming_the_target_was_guilty() {
        let mut c = at("conflicting_reports");
        c.complete();
        let mut record = Record::default();
        c.record_win(&record);
        let stayed = c.scene(c.mission().id).unwrap();
        record.filings.push((1, 815));
        c.record_win(&record);
        let filed = reload(&c).scene(c.mission().id).unwrap();
        assert_ne!(stayed.lines, filed.lines);
        assert!(filed.finding.contains("Kepler"));
        assert!(!filed.finding.contains("corrupt"));
        c.clear_filing(1);
        let cleared = reload(&c).scene(c.mission().id).unwrap();
        assert_eq!(cleared.lines[1].0, "Kepler");
        assert!(cleared.lines[1].1.contains("Ask me first"));
        c.clear_filing(3);
        let cleared = reload(&c).scene(c.mission().id).unwrap();
        assert_eq!(cleared.lines[1].0, "Wegener");
        assert_ne!(cleared.lines[0].0, cleared.lines[1].0);
    }

    #[test]
    fn the_field_book_never_fills_in_a_missing_personal_signal_receipt() {
        let mut c = at("three_signals");
        c.complete();
        c.record_win(&Record::default());
        let scene = reload(&c).scene("three_signals").unwrap();
        assert!(scene.lines.iter().all(|(_, line)| !line.contains("I ran")));
        for id in 0..=3 {
            c.record_win(&Record {
                last_signal: Some(id),
                ..Default::default()
            });
            let scene = reload(&c).scene("three_signals").unwrap();
            assert_ne!(scene.lines[0].0, scene.lines[1].0);
            assert_eq!(
                scene.lines[1].0,
                crate::ui::words::scientist_name(id as usize)
            );
        }

        let mut c = at("far_shore");
        let mut record = Record {
            responders: vec![0, 2],
            repelled: true,
            ..Record::default()
        };
        c.complete();
        c.record_win(&record);
        assert!(
            c.scene(c.mission().id)
                .unwrap()
                .finding
                .contains("Margulis")
        );
        record.responders.pop();
        c.record_win(&record);
        assert!(
            !c.scene(c.mission().id)
                .unwrap()
                .finding
                .contains("Margulis")
        );
    }

    #[test]
    fn the_final_chart_selects_the_next_assignment_and_keeps_both_boards_open() {
        let mut c = at("far_shore");
        assert!(!c.open_followup());
        c.complete();
        assert!(!c.open_followup());
        let finale = CROSSING;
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
            assert!(!resumed.open_followup());
            resumed.browse(true);
            assert_eq!(resumed.kind(), "send_home");
            assert!(!resumed.open_followup());
            resumed.complete();
            let first = resumed.followup().unwrap().id;
            assert!(resumed.open_followup());
            assert_eq!(resumed.kind(), mission);
            assert_eq!(resumed.mission().id, first);
            assert_ne!(resumed.opening(), resumed.mission().dispatch().opening);
            assert!(!resumed.open_followup());
            resumed.complete();
            assert!(resumed.select("send_home"));
            assert_ne!(resumed.followup().unwrap().id, first);
            assert!(resumed.select("first_supply"));
        }
    }
}
