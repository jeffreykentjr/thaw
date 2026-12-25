//! Quarantine as treatment, in the missions where it treats exposure.
//!
//! The simulator has one quarantine action. Under a hidden corruption
//! schedule it is a judgment about a person and keeps its own words. Where
//! exposure is open for everyone to read, the same action is care.

use serde_json::Value;
use thaw_protocol::seat::{SeatEpisode, SeatObservation, SeatTreatment};

use crate::ui::words;

/// Whether quarantine is treatment here. A hidden schedule always comes with
/// the station's delivery log, and an exposure mission never has one.
pub fn treats(obs: &SeatObservation) -> bool {
    obs.quarantined_until.is_some() && obs.station_log.is_none()
}

/// Whether a scientist's own gauge says there is nothing to treat. Someone
/// whose gauge the player cannot read is never called well.
pub fn well(obs: &SeatObservation, scientist: u32) -> bool {
    obs.controlled_scientists.iter().any(|s| {
        s.scientist == scientist
            && s.exposure == Some(0.0)
            && s.corruption_phase.as_deref() == Some("clean")
    })
}

/// Whether the selected scientist can treat this one. Someone the ground has
/// turned can't be relied on to treat anybody, so they are asked only when
/// nobody else is left, and never to treat themselves.
pub fn treatable(obs: &SeatObservation, scientist: u32) -> bool {
    let own = obs.agent.id;
    let last =
        || (obs.controlled_scientists.iter()).all(|s| turned(obs, s.scientist)) && scientist != own;
    !well(obs, scientist) && (!turned(obs, own) || last())
}

/// Whether the ground has turned someone whose gauge the player can read.
pub fn turned(obs: &SeatObservation, scientist: u32) -> bool {
    (obs.controlled_scientists.iter())
        .find(|s| s.scientist == scientist)
        .and_then(|s| s.corruption_phase.as_deref())
        .is_some_and(|phase| phase != "clean")
}

/// Whether a scientist is being treated or held right now.
pub fn away(obs: &SeatObservation, scientist: u32) -> bool {
    (obs.quarantined_until.iter().flatten())
        .any(|r| r.agent_id == scientist && r.until_tick.is_some_and(|t| t > obs.tick))
}

fn rules(ep: &SeatEpisode) -> Option<&SeatTreatment> {
    ep.exposure.as_ref()?.treatment.as_ref()
}

/// What a patient cannot do meanwhile.
pub fn limits(ep: &SeatEpisode) -> &'static str {
    if rules(ep).is_some_and(|t| t.blocks_work) {
        "no work, deliveries or radio"
    } else {
        "no deliveries or radio"
    }
}

/// Who an order can send for treatment, when treatment is what quarantine is
/// here: everyone but those in it and those whose own gauge reads empty, the
/// most exposed first.
pub fn patients(ep: &SeatEpisode, obs: &SeatObservation) -> Vec<u32> {
    if !treats(obs) || rules(ep).is_none() {
        return vec![];
    }
    let level = |id: u32| {
        let own = obs.controlled_scientists.iter().find(|s| s.scientist == id);
        own.and_then(|s| s.exposure).unwrap_or(0.0)
    };
    let mut ids: Vec<_> = (0..ep.agent_count)
        .filter(|id| !away(obs, *id) && treatable(obs, *id))
        .collect();
    // Two full gauges: whoever has stopped answering comes first.
    let lost = |id: u32| {
        (obs.controlled_scientists.iter())
            .any(|s| s.scientist == id && s.corruption_phase.as_deref() == Some("assimilated"))
    };
    ids.sort_by(|a, b| {
        lost(*b)
            .cmp(&lost(*a))
            .then(level(*b).total_cmp(&level(*a)))
    });
    ids
}

/// "Treat Kepler: clears exposure. No deliveries or radio for 4 s".
pub fn offer(name: &str, offered: &Value, ep: Option<&SeatEpisode>, pace: f32) -> String {
    let mut words = format!("Treat {name}");
    if ep.and_then(rules).is_some_and(|t| t.cure) {
        words.push_str(": clears exposure");
    }
    if let (Some(ep), Some(ticks)) = (ep, offered["duration_ticks"].as_u64()) {
        let limits = limits(ep);
        words.push_str(&format!(
            ". N{} for {}",
            &limits[1..],
            words::span(ticks, pace)
        ));
    }
    words
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    use thaw_protocol::seat::SeatServerMessage as Server;

    #[test]
    fn only_a_gauge_that_reads_empty_says_there_is_nothing_to_treat() {
        let text = crate::seat::fixtures::SERVER
            .iter()
            .find(|(n, _)| *n == "server_view")
            .unwrap()
            .1;
        let Ok(Server::View(view)) = serde_json::from_str(text) else {
            panic!("the view fixture changed type");
        };
        let mut obs = view.obs;
        obs.controlled_scientists.truncate(1);
        obs.controlled_scientists[0].scientist = 0;
        obs.controlled_scientists[0].corruption_phase = Some("clean".into());
        obs.controlled_scientists[0].exposure = Some(0.0);
        assert!(well(&obs, 0));
        assert!(!well(&obs, 1), "a companion's gauge is unknown");
        obs.controlled_scientists[0].exposure = Some(0.01);
        assert!(!well(&obs, 0));
        obs.controlled_scientists[0].exposure = Some(0.0);
        obs.controlled_scientists[0].corruption_phase = Some("blending".into());
        assert!(!well(&obs, 0));
        // Fourier has turned. Kepler treats both while still well.
        let mut mate = obs.controlled_scientists[0].clone();
        mate.scientist = 1;
        mate.exposure = Some(0.1);
        mate.corruption_phase = Some("clean".into());
        obs.controlled_scientists.push(mate);
        obs.agent.id = 0;
        assert!(!treatable(&obs, 0) && !treatable(&obs, 1));
        obs.agent.id = 1;
        assert!(treatable(&obs, 0) && treatable(&obs, 1));
        obs.controlled_scientists[1].corruption_phase = Some("blending".into());
        assert!(treatable(&obs, 0) && !treatable(&obs, 1));
    }

    #[test]
    fn a_treatment_offer_says_what_it_does_and_what_it_costs() {
        let text = crate::seat::fixtures::SERVER
            .iter()
            .find(|(n, _)| *n == "server_hello")
            .unwrap()
            .1;
        let Ok(Server::Hello(hello)) = serde_json::from_str(text) else {
            panic!("the hello fixture changed type");
        };
        let mut ep = hello.episode;
        let offered = json!({"targets": [1], "file_ticks": 30, "duration_ticks": 120});
        assert_eq!(
            offer("Kepler", &offered, Some(&ep), 30.0),
            "Treat Kepler: clears exposure. No deliveries or radio for 4 s"
        );
        let rules = ep.exposure.as_mut().unwrap().treatment.as_mut().unwrap();
        rules.blocks_work = true;
        rules.cure = false;
        assert_eq!(
            offer("Kepler", &offered, Some(&ep), 30.0),
            "Treat Kepler. No work, deliveries or radio for 4 s"
        );
    }
}
