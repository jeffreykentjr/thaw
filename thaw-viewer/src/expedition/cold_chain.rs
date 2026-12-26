//! The field and bench suits have different jobs. A handoff is always
//! available at Nansen when the other scientist has a free slot.
use super::{basin, guide, playtest};
use crate::seat::input::{self, Gesture};
use crate::ui::words::{mission_clock, scientist_name};
use std::sync::LazyLock;
use thaw_protocol::SeatObservation;

const HOME: u32 = 100;

struct Run {
    collector: u32,
    processor: u32,
    site: u32,
    place: &'static str,
    raw: &'static str,
    good: &'static str,
}

const ORE: Run = Run {
    collector: 0,
    processor: 1,
    site: basin::RIME,
    place: "Rime Shelf",
    raw: "GeothermalOre",
    good: "HeatCell",
};

const SAMPLES: Run = Run {
    collector: 2,
    processor: 3,
    site: basin::MOSS,
    place: "Moss Hollow",
    raw: "XenofloraSample",
    good: "FilterCompound",
};

// Cache losses happen together on the station clock, even for a load
// stored one tick ago. The interval is the same on all three settings.
fn until_loss(tick: u64) -> u64 {
    static INTERVAL: LazyLock<u64> = LazyLock::new(|| {
        let text = include_str!("../../challenges/cold_chain_806.toml");
        let table: toml::Table = text.parse().expect("Cold chain");
        table["outpost"]["raw_cache_spoilage_ticks"]
            .as_integer()
            .unwrap()
            .try_into()
            .unwrap()
    });
    *INTERVAL - tick % *INTERVAL
}

fn stored(obs: &SeatObservation, run: &Run) -> Option<u32> {
    let cache = obs.raw_cache.as_ref()?;
    cache
        .slots
        .iter()
        .find(|s| s.item_type.as_deref() == Some(run.raw) && s.quantity > 0)
        .map(|s| s.slot_index)
}

fn handed(obs: &SeatObservation) -> Option<u32> {
    let outcome = obs.agent.last_action_outcome.as_ref()?;
    let action = &outcome["action_executed"];
    if outcome["result"] == "success" && action["action_type"] == "give_raw" {
        action["target"].as_u64()?.try_into().ok()
    } else {
        None
    }
}

/// Work on carried cargo first, otherwise on the oldest outstanding order.
fn run(obs: &SeatObservation) -> &'static Run {
    for job in [&ORE, &SAMPLES] {
        if guide::cargo(obs, job.raw) || guide::cargo(obs, job.good) {
            return job;
        }
    }
    if guide::missing(obs, ORE.good) {
        &ORE
    } else {
        &SAMPLES
    }
}

pub(super) fn guide(obs: &SeatObservation, pace: f32, guided: bool) -> String {
    let job = run(obs);
    let field = matches!(obs.agent.id, 0 | 2);
    let clock = mission_clock(until_loss(obs.tick) as f64, pace);
    let cache_loaded = obs
        .raw_cache
        .as_ref()
        .is_some_and(|cache| cache.slots.iter().any(|s| s.quantity > 0));
    if !guided {
        return if cache_loaded {
            format!("Cache loses one unit per stack in {clock}.")
        } else {
            String::new()
        };
    }
    let worker = scientist_name(job.processor as usize);
    let active = obs.orders.iter().any(|o| o.scientist == obs.agent.id);
    let home = obs.agent.zone == Some(HOME);
    if active {
        return "A supply order does both jobs with one suit. Press I to stop. Use M and G to collect, then hand over at Nansen.".into();
    }
    if input::in_flight(Some(obs)) {
        let work = obs
            .controlled_scientists
            .iter()
            .find(|c| c.scientist == obs.agent.id)
            .map(|c| c.action.as_str());
        let tip = match work {
            Some("gather") => "Gathering. Wait for the load to appear in your pack before moving.",
            Some("process") => "Processing. Wait for the finished load before pressing D.",
            _ => "Loads stay safe in a suit. Tab switches scientists.",
        };
        return if cache_loaded {
            format!("{tip} Cache loses one unit per stack in {clock}.")
        } else {
            tip.into()
        };
    }
    if guide::cargo(obs, job.good) {
        return "Back at Nansen, press D to deliver the finished load.".into();
    }
    if guide::cargo(obs, job.raw) {
        if !home {
            return "Press M and return to Nansen (100) with the load.".into();
        }
        if !field {
            return "Press P to process the load at Nansen, then D to deliver it.".into();
        }
        let actions = &obs.available_actions;
        let available = [job.processor, ORE.processor, SAMPLES.processor]
            .into_iter()
            .find(|&id| {
                actions
                    .can_give_raw
                    .iter()
                    .any(|target| target.agent_id == id)
            });
        let store = !actions.can_store_raw.is_empty();
        return match (available, store) {
            (Some(id), true) => format!(
                "U to give the load to {}. Or S to store it. Cache loses one unit in {clock}.",
                scientist_name(id as usize)
            ),
            (Some(id), false) => format!(
                "U to give the load to {}. The cache is full.",
                scientist_name(id as usize)
            ),
            (None, true) => format!(
                "S to store the load. The cache loses one unit in {clock}. Or keep it until a bench worker is free."
            ),
            (None, false) => "Switch to a bench worker with Tab and free a slot at Nansen.".into(),
        };
    }
    // A receipt remains in the field suit's log even after the bench
    // worker delivers. Show the prompt only for the first few seconds.
    if let Some(target) = handed(obs)
        && let Some(tick) = obs
            .agent
            .last_action_outcome
            .as_ref()
            .and_then(|a| a["outcome_tick"].as_u64())
        && obs.tick.saturating_sub(tick) < (6. * pace) as u64
    {
        return format!(
            "Tab to {}. P to process, then D to deliver.",
            scientist_name(target as usize)
        );
    }
    if stored(obs, job).is_some() {
        return if field {
            format!("Tab to {worker}, then K to take the load. Cache loses one unit in {clock}.")
        } else if !home {
            format!("Return to Nansen with M. The cache loses one unit in {clock}.")
        } else {
            format!("K takes the load from the cache. It loses one unit in {clock}.")
        };
    }
    if !field {
        return format!(
            "Tab to {} for the next run to {}.",
            scientist_name(job.collector as usize),
            job.place
        );
    }
    if obs.agent.zone == Some(job.site) {
        return "G collects one load. Bring it back to Nansen with M.".into();
    }
    format!(
        "Field suit. Press M for {} ({}), then G to gather one load.",
        job.place, job.site
    )
}

/// Use only the selected seat and public task list. The collector gives
/// directly or stores one stack for the processor to take.
pub(super) fn plan(obs: &SeatObservation, cache: bool, reaction: u64) -> Option<Gesture> {
    if input::in_flight(Some(obs)) || !obs.orders.is_empty() {
        return None;
    }
    let job = run(obs);
    let me = obs.agent.id;
    let here = obs.agent.zone?;
    if me != job.collector && me != job.processor {
        return Some(playtest::select(job.collector));
    }
    if me == job.processor {
        if here != HOME {
            return Some(Gesture::MoveZone(HOME));
        }
        if let Some(g) = playtest::deposit(obs, job.good) {
            return Some(g);
        }
        if let Some(slot) = playtest::slot(obs, job.raw) {
            return playtest::process(obs, slot);
        }
        if let Some(slot) = stored(obs, job) {
            return Some(Gesture::TakeRaw(slot));
        }
        return Some(playtest::select(job.collector));
    }
    if let Some(slot) = playtest::slot(obs, job.raw) {
        if here != HOME {
            return Some(Gesture::MoveZone(HOME));
        }
        if cache {
            // A four-unit order needs the entire harvest. Don't put it
            // down if switching scientists and taking it could cost a unit.
            let whole = obs
                .scenario_item_progress
                .iter()
                .flatten()
                .any(|g| g.item.observation_id() == job.good && g.required == 4);
            if whole && until_loss(obs.tick) <= 2 * reaction {
                return None;
            }
            return Some(Gesture::StoreRaw(slot));
        }
        return Some(Gesture::GiveRaw {
            target: job.processor,
            slot,
        });
    }
    if stored(obs, job).is_some() || handed(obs) == Some(job.processor) {
        return Some(playtest::select(job.processor));
    }
    if here == job.site {
        playtest::gather(obs, job.raw)
    } else {
        Some(Gesture::MoveZone(if here == HOME {
            job.site
        } else {
            HOME
        }))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::expedition::{Campaign, Host, LinkQueue, campaign::Difficulty, playtest::Desk};

    fn station() -> Desk {
        let mut config = Campaign {
            difficulty: Difficulty::Standard,
            ..Campaign::default()
        };
        assert!(config.select("cold_chain_806"));
        assert!(!config.crew());
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        let mut desk = Desk::new(host);
        desk.sync(|_| {}).unwrap();
        desk
    }

    fn view(desk: &Desk) -> &SeatObservation {
        &desk.seat.latest.as_ref().unwrap().obs
    }

    fn step(desk: &mut Desk) {
        desk.host.advance().unwrap();
        desk.sync(|_| {}).unwrap();
    }

    fn finish_action(desk: &mut Desk) {
        for _ in 0..until_loss(0) {
            if !input::in_flight(Some(view(desk))) {
                return;
            }
            step(desk);
        }
        panic!("The action lasted longer than a thaw cycle");
    }

    // Walk out with Fourier, dig one load, then walk home. Both choices
    // must be available at the same point on the real desk.
    fn first_load() -> Desk {
        let mut desk = station();
        while view(&desk).tick < until_loss(0) {
            if let Some(next) = plan(view(&desk), false, 90) {
                if matches!(next, Gesture::GiveRaw { target: 1, .. }) {
                    return desk;
                }
                desk.issue(&next).unwrap();
            }
            step(&mut desk);
        }
        panic!("No ore at Nansen before the first thaw");
    }

    #[test]
    fn the_gather_prompt_waits_for_the_load_before_suggesting_the_trip_home() {
        let mut desk = station();
        desk.issue(&Gesture::MoveZone(ORE.site)).unwrap();
        step(&mut desk);
        finish_action(&mut desk);
        let gather = playtest::gather(view(&desk), ORE.raw).unwrap();
        desk.issue(&gather).unwrap();
        step(&mut desk);
        let tip = guide(view(&desk), 30., true);
        assert!(tip.contains("before moving"));
        assert!(!tip.contains("Cache"));
        assert!(guide(view(&desk), 30., false).is_empty());
        finish_action(&mut desk);
        assert!(guide(view(&desk), 30., true).contains("return to Nansen"));
    }

    #[test]
    fn a_direct_handoff_reaches_keplers_bench() {
        let mut desk = first_load();
        assert!(guide(view(&desk), 30., true).contains("Kepler"));
        assert!(guide(view(&desk), 30., false).is_empty());
        let give = plan(view(&desk), false, 90).unwrap();
        desk.issue(&give).unwrap();
        step(&mut desk);
        assert_eq!(handed(view(&desk)), Some(1));
        assert!(guide(view(&desk), 30., true).contains("Tab to Kepler"));
        let change = plan(view(&desk), false, 90).unwrap();
        desk.issue(&change).unwrap();
        step(&mut desk);
        assert_eq!(view(&desk).agent.id, 1);
        let process = plan(view(&desk), false, 90).unwrap();
        assert!(matches!(
            process,
            Gesture::Process { .. } | Gesture::ProcessRecipe { .. }
        ));
        desk.issue(&process).unwrap();
        step(&mut desk);
        assert!(guide(view(&desk), 30., true).contains("before pressing D"));
        finish_action(&mut desk);
        assert!(guide(view(&desk), 30., true).contains("press D to deliver"));
    }

    #[test]
    fn the_cache_clock_matches_the_first_loss_and_kepler_can_take_the_remainder() {
        let mut desk = first_load();
        let store = plan(view(&desk), true, 90).unwrap();
        assert!(matches!(store, Gesture::StoreRaw(_)));
        desk.issue(&store).unwrap();
        step(&mut desk);
        assert!(guide(view(&desk), 30., false).contains("Cache loses"));
        desk.issue(&Gesture::MoveZone(SAMPLES.site)).unwrap();
        step(&mut desk);
        let warning = guide(view(&desk), 30., false);
        assert!(warning.contains("Cache loses"));
        let tip = guide(view(&desk), 30., true);
        assert!(tip.contains("suit") && tip.contains(&warning));
        let load = |d: &Desk| {
            view(d)
                .raw_cache
                .as_ref()
                .unwrap()
                .slots
                .iter()
                .map(|s| s.quantity)
                .sum::<u32>()
        };
        let loss = view(&desk).tick + until_loss(view(&desk).tick);
        while view(&desk).tick < loss {
            assert_eq!(load(&desk), 5);
            step(&mut desk);
        }
        assert_eq!(load(&desk), 4);
        desk.issue(&playtest::select(1)).unwrap();
        step(&mut desk);
        let take = plan(view(&desk), true, 90).unwrap();
        assert!(matches!(take, Gesture::TakeRaw(_)));
        desk.issue(&take).unwrap();
        step(&mut desk);
        assert_eq!(load(&desk), 0);
        assert!(guide(view(&desk), 30., false).is_empty());
        assert!(guide::cargo(view(&desk), ORE.raw));
    }
}
