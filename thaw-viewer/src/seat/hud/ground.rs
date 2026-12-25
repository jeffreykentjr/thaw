//! What the thaw does to the deposits, what their ore is worth and how loud
//! the harvest is.
//!
//! A deposit's thaw limits arrive once someone has seen it. The time left
//! comes from the thaw centers every agent gets at registration and the rise
//! measured at sites in view.

use super::*;
use std::collections::{BTreeMap, HashMap, VecDeque};
use thaw_protocol::seat::{SeatEpisode, SeatZoneView};

/// The thaw rate is the middle one of the latest rises, so a pump or a surge
/// that warms one site at a stroke cannot pass for the thaw itself.
const RISES: usize = 61;
const FEWEST_RISES: usize = 15;
/// Quality is read with an error that shrinks with distance. The average of
/// at least this many readings is shown.
const READINGS: u32 = 10;
/// Averages above this can be perfect ore read from afar.
const FLAWLESS: f64 = 0.95;
/// Two sites whose qualities differ by more than this are worth telling apart.
const UNEVEN: f64 = 0.2;

#[derive(Clone, Debug, Default)]
struct Ore {
    kind: String,
    opens: Option<f64>,
    melts: Option<f64>,
    total: f64,
    readings: u32,
}

impl Ore {
    fn quality(&self) -> Option<f64> {
        (self.readings >= READINGS).then(|| self.total / f64::from(self.readings))
    }
}

#[derive(Clone, Debug, Default)]
struct Site {
    tick: u64,
    level: f64,
    noise: f64,
    louder: bool,
    ores: BTreeMap<u64, Ore>,
}

#[derive(Resource, Default)]
pub(super) struct Ground {
    session: String,
    tick: u64,
    sites: BTreeMap<u32, Site>,
    /// Rises per tick seen at any site, before its distance to the centers.
    rises: VecDeque<f64>,
}

/// Lines for a site's map label.
#[derive(Debug, Default, PartialEq)]
pub(super) struct Label {
    pub(super) text: String,
    /// Something here is about to be lost.
    pub(super) losing: bool,
}

/// How strongly the thaw centers warm a place.
fn influence(ep: &SeatEpisode, id: u32) -> f64 {
    let Some(at) = ep
        .zones
        .iter()
        .find(|z| z.zone_id == id)
        .map(|z| &z.position)
    else {
        return 0.0;
    };
    ep.thaw_centers
        .iter()
        .map(|c| {
            let away = (at.x - c.position.x).hypot(at.y - c.position.y);
            f64::from(c.intensity) / (1.0 + away.max(1.0) * 0.01)
        })
        .sum()
}

impl Ground {
    pub(super) fn stale(&self, session: &str, tick: u64) -> bool {
        self.session != session || self.tick != tick
    }

    pub(super) fn read(&mut self, session: &str, ep: &SeatEpisode, obs: &SeatObservation) {
        if self.session != session || obs.tick < self.tick {
            *self = Self {
                session: session.into(),
                ..default()
            };
        }
        let before = std::mem::replace(&mut self.tick, obs.tick);
        for zone in &obs.world {
            let Some(id) = zone.zone_id else { continue };
            let site = self.sites.entry(id).or_default();
            if site.tick == before
                && let Some(rise) = site.rise(zone, obs.tick, influence(ep, id))
            {
                self.rises.push_back(rise);
            }
            site.note(zone, obs.tick);
        }
        let old = self.rises.len().saturating_sub(RISES);
        self.rises.drain(..old);
    }

    /// The common thaw rate, once enough has been seen to tell.
    fn rate(&self) -> Option<f64> {
        let mut rises: Vec<_> = self.rises.iter().copied().collect();
        rises.sort_by(f64::total_cmp);
        (rises.len() >= FEWEST_RISES).then(|| rises[rises.len() / 2])
    }

    /// How far each site's thaw has come toward melting its crystal, by the
    /// same estimate its label uses.
    pub(super) fn melting(&self, ep: &SeatEpisode, now: u64) -> HashMap<u32, f32> {
        let rate = self.rate().unwrap_or(0.0);
        self.sites
            .iter()
            .filter_map(|(id, site)| {
                let mark = site
                    .ores
                    .values()
                    .filter(|ore| short(&ore.kind) == "Crystal")
                    .filter_map(|ore| ore.melts)
                    .reduce(f64::min)?;
                Some((
                    *id,
                    (site.level_at(rate * influence(ep, *id), now) / mark) as f32,
                ))
            })
            .collect()
    }

    /// The sites with this kind of deposit are not all worth the same.
    fn uneven(&self, kind: &str) -> bool {
        let grades = || {
            self.sites
                .values()
                .flat_map(|s| s.ores.values())
                .filter(|o| o.kind == kind)
                .filter_map(Ore::quality)
        };
        grades().fold(0.0, f64::max) - grades().fold(1.0, f64::min) > UNEVEN
    }

    /// What the thaw does to the deposits at a site, and what they are worth
    /// where one site's are better than another's or while the player chooses
    /// where to go.
    pub(super) fn label(
        &self,
        ep: &SeatEpisode,
        id: u32,
        now: u64,
        pace: f32,
        choosing: bool,
    ) -> Label {
        let mut label = Label::default();
        let Some(site) = self.sites.get(&id) else {
            return label;
        };
        let rate = self.rate().unwrap_or(0.0) * influence(ep, id);
        let level = site.level_at(rate, now);
        // The wait until a thaw level, if it comes before the shift ends.
        let wait = |mark: f64| {
            let ticks = (rate > 0.0).then(|| ((mark - level) / rate).ceil() as u64)?;
            ep.max_ticks
                .is_none_or(|end| now + ticks < end)
                .then(|| words::span_about(ticks, pace))
        };
        let graded = self
            .sites
            .values()
            .flat_map(|s| s.ores.values())
            .filter_map(Ore::quality)
            .any(|q| q < FLAWLESS);
        let mut lines = Vec::new();
        for ore in site.ores.values() {
            let kind = short(&ore.kind);
            if ore.melts.is_some_and(|m| level >= m) {
                lines.push(format!("{kind} melted away"));
                continue;
            }
            if let Some(opens) = ore.opens.filter(|o| level < *o) {
                lines.push(match wait(opens) {
                    Some(time) => format!("{kind} opens in {time}"),
                    None => format!("{kind} frozen in"),
                });
            } else if let Some(time) = ore.melts.and_then(wait) {
                label.losing = true;
                lines.push(format!("{kind} melts in {time}"));
            }
            let told = (choosing && graded) || self.uneven(&ore.kind);
            if let Some(q) = ore.quality().filter(|_| told) {
                let q = (q * 20.0).round() * 5.0;
                lines.push(format!("{kind} quality about {q:.0}%"));
            }
        }
        lines.dedup();
        label.text = lines.join("\n");
        label
    }

    /// How loud the harvest is where the selected scientist stands.
    pub(super) fn noise(&self, obs: &SeatObservation) -> Option<String> {
        // On a trail the zone still names the site just left.
        let place = obs.agent.location.as_ref();
        if place.is_some_and(|l| l.route_id.is_some()) {
            return None;
        }
        let site = self.sites.get(&obs.agent.zone?)?;
        (site.tick == obs.tick && site.noise >= 0.05).then(|| {
            let trend = if site.louder { "rising" } else { "fading" };
            format!("Harvest noise {:.1}, {trend}", site.noise)
        })
    }
}

impl Site {
    /// Its thaw at `now`, risen at `rate` since it was last seen.
    fn level_at(&self, rate: f64, now: u64) -> f64 {
        self.level + rate * now.saturating_sub(self.tick) as f64
    }

    /// How fast this site rose since it was last read. Weather can warm a
    /// site too, so one in weather tells nothing.
    fn rise(&self, zone: &SeatZoneView, tick: u64, influence: f64) -> Option<f64> {
        let level = zone.thaw_level.filter(|l| *l < 1.0)?;
        if zone.weather_active == Some(true) || influence <= 0.0 || tick <= self.tick {
            return None;
        }
        Some((level - self.level) / (tick - self.tick) as f64 / influence)
    }

    fn note(&mut self, zone: &SeatZoneView, tick: u64) {
        self.tick = tick;
        self.level = zone.thaw_level.unwrap_or(self.level);
        let noise = zone.noise_level.unwrap_or(0.0);
        if noise != self.noise {
            self.louder = noise > self.noise;
        }
        self.noise = noise;
        for node in &zone.resources {
            let (Some(id), Some(kind)) = (node.node_id, &node.resource_type) else {
                continue;
            };
            let ore = self.ores.entry(id).or_default();
            ore.kind.clone_from(kind);
            (ore.opens, ore.melts) = (node.opens_at_thaw, node.melts_at_thaw);
            if let Some(q) = node.quality {
                ore.total += q;
                ore.readings += 1;
            }
        }
    }
}

/// A material's one-word name, to fit a map label.
fn short(kind: &str) -> String {
    match crate::adapter::snake_case(kind).as_str() {
        "cryo_crystal" => "Crystal".into(),
        "geothermal_ore" => "Ore".into(),
        "xenoflora_sample" => "Xenoflora".into(),
        other => capital(&words::resource(other)),
    }
}

fn capital(text: &str) -> String {
    let mut chars = text.chars();
    chars
        .next()
        .map(|c| c.to_uppercase().chain(chars).collect())
        .unwrap_or_default()
}

/// Why a load cannot be processed yet.
pub(super) fn processing(obs: &SeatObservation) -> Option<String> {
    let line = obs.base.processing.as_ref()?;
    (line.busy >= line.slots).then(|| match line.slots {
        1 => "Processing is busy".into(),
        n => format!("All {n} processing lines busy"),
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use serde_json::json;
    use thaw_protocol::seat::{SeatProcessing, SeatServerMessage as Server, SeatThawCenter};

    const PACE: f32 = 30.0;

    /// A thaw center on site 1, and site 2 a hundred meters away, where the
    /// ground warms half as fast.
    fn scene() -> (SeatEpisode, SeatObservation) {
        let read = |name: &str| {
            let text = fixtures::SERVER.iter().find(|(n, _)| *n == name).unwrap().1;
            serde_json::from_str::<Server>(text).unwrap()
        };
        let (Server::Hello(hello), Server::View(view)) =
            (read("server_hello"), read("server_view"))
        else {
            panic!("the fixtures changed type");
        };
        let mut ep = hello.episode;
        ep.max_ticks = Some(7200);
        let at = |x: f64| thaw_protocol::seat::SeatPoint { x, y: 0.0 };
        let mut zone = ep.zones[0].clone();
        ep.zones.clear();
        for (id, x) in [(1, 0.0), (2, 100.0)] {
            zone.zone_id = id;
            zone.position = at(x);
            ep.zones.push(zone.clone());
        }
        ep.thaw_centers = vec![SeatThawCenter {
            position: at(0.0),
            intensity: 1.0,
        }];
        let mut obs = view.obs;
        obs.tick = 0;
        obs.agent.zone = Some(1);
        obs.agent.location = None;
        (ep, obs)
    }

    fn see(obs: &mut SeatObservation, tick: u64, zones: serde_json::Value) {
        obs.tick = tick;
        obs.world = serde_json::from_value(zones).unwrap();
    }

    fn zone(id: u32, level: f64) -> serde_json::Value {
        json!({"zone_id": id, "thaw_level": level, "noise_level": 0.0, "resources": []})
    }

    fn crystal(id: u32, level: f64, opens: Option<f64>, melts: Option<f64>) -> serde_json::Value {
        let mut z = zone(id, level);
        z["resources"] = json!([{
            "node_id": id, "type": "CryoCrystal", "quality": 0.6, "accessible": true,
            "opens_at_thaw": opens, "melts_at_thaw": melts,
        }]);
        z
    }

    #[test]
    fn a_rise_seen_at_one_site_times_the_deposits_at_every_site() {
        let (ep, mut obs) = scene();
        let mut ground = Ground::default();
        let both = |level: f64| {
            json!([
                crystal(1, level, None, Some(0.3)),
                crystal(2, 0.1, Some(0.2), None)
            ])
        };
        see(&mut obs, 10, both(0.1));
        ground.read("a", &ep, &obs);
        let say = |g: &Ground, id: u32, now: u64| g.label(&ep, id, now, PACE, false).text;
        assert_eq!(say(&ground, 1, 10), "", "one reading is no rate");
        assert_eq!(say(&ground, 2, 10), "Crystal frozen in");
        // Site 1 rises by 0.0002 a tick; nobody watches site 2 any more.
        for tick in 11..=110 {
            let level = 0.1 + 0.0002 * (tick - 10) as f64;
            see(&mut obs, tick, json!([crystal(1, level, None, Some(0.3))]));
            ground.read("a", &ep, &obs);
        }
        let melting = ground.label(&ep, 1, 110, PACE, false);
        assert_eq!(
            (melting.text.as_str(), melting.losing),
            ("Crystal melts in 30 s", true)
        );
        // Site 2 warms about half as fast: 0.1 to go takes 990 ticks from tick 10, rounded down.
        assert!((influence(&ep, 2) / influence(&ep, 1) - 0.505).abs() < 0.001);
        let opening = ground.label(&ep, 2, 110, PACE, false);
        assert_eq!(
            (opening.text.as_str(), opening.losing),
            ("Crystal opens in 29 s", false)
        );
        assert_eq!(say(&ground, 2, 1500), "");
        assert_eq!(say(&ground, 1, 1100), "Crystal melted away");
        // Too late to matter this shift.
        let brief = SeatEpisode {
            max_ticks: Some(500),
            ..ep.clone()
        };
        assert_eq!(ground.label(&brief, 1, 110, PACE, false).text, "");
        assert_eq!(
            ground.label(&brief, 2, 110, PACE, false).text,
            "Crystal frozen in"
        );
    }

    #[test]
    fn crystal_melts_in_the_world_when_its_label_says_so() {
        let (ep, mut obs) = scene();
        let mut ground = Ground::default();
        for tick in 1..=40 {
            let site = crystal(1, 0.01 * tick as f64, None, Some(0.8));
            see(
                &mut obs,
                tick,
                json!([site, crystal(2, 0.1, Some(0.5), None)]),
            );
            ground.read("a", &ep, &obs);
        }
        assert!((ground.melting(&ep, 40)[&1] - 0.5).abs() < 1e-3);
        // A site out of view melts on at the pace it was last seen warming,
        // and one that never melts is not in the list.
        for now in [60, 79, 81, 90] {
            let gone = ground.melting(&ep, now)[&1] >= 1.0;
            let told = ground.label(&ep, 1, now, PACE, false).text;
            assert_eq!(told.contains("melted away"), gone, "tick {now}: {told}");
        }
        assert!(!ground.melting(&ep, 40).contains_key(&2));
    }

    #[test]
    fn a_blocked_site_or_ungated_deposit_says_nothing_about_thaw() {
        let (ep, mut obs) = scene();
        let mut ground = Ground::default();
        for tick in 10..=40 {
            let mut z = crystal(1, 0.1 + 0.0002 * tick as f64, None, None);
            // A leviathan on the site closes the deposit too.
            z["resources"][0]["accessible"] = json!(false);
            see(&mut obs, tick, json!([z]));
            ground.read("a", &ep, &obs);
        }
        assert!(ground.rate().unwrap() > 0.0);
        assert_eq!(ground.label(&ep, 1, 40, PACE, false), Label::default());
    }

    #[test]
    fn weather_gives_no_rate() {
        let (ep, mut obs) = scene();
        let mut ground = Ground::default();
        for tick in 1..=40 {
            let mut warm = zone(1, 0.01 * tick as f64);
            warm["weather_active"] = json!(true);
            see(&mut obs, tick, json!([warm]));
            ground.read("a", &ep, &obs);
        }
        assert_eq!(ground.rate(), None);
    }

    #[test]
    fn a_pump_that_warms_one_site_forecasts_nothing_elsewhere() {
        let (ep, mut obs) = scene();
        let mut ground = Ground::default();
        for tick in 1..=60 {
            // The ground here never warms by itself. The pump runs at 30.
            let level = if tick < 30 { 0.0 } else { 0.6 };
            see(
                &mut obs,
                tick,
                json!([
                    crystal(1, level, Some(0.5), None),
                    crystal(2, 0.0, Some(0.5), None)
                ]),
            );
            ground.read("a", &ep, &obs);
            let told = |id: u32| ground.label(&ep, id, tick, PACE, false).text;
            assert_eq!(told(2), "Crystal frozen in", "tick {tick}");
            assert_eq!(told(1).is_empty(), tick >= 30, "tick {tick}");
        }
    }

    #[test]
    fn quality_is_an_average_and_only_shown_when_ore_differs() {
        let (ep, mut obs) = scene();
        let read = |obs: &mut SeatObservation, readings: [f64; 2]| {
            let mut ground = Ground::default();
            for tick in 1..=10 {
                let mut z = crystal(1, 0.1, None, None);
                z["resources"][0]["quality"] = json!(readings[tick % 2]);
                see(obs, tick as u64, json!([z]));
                ground.read("a", &ep, obs);
            }
            ground
        };
        let mixed = read(&mut obs, [0.55, 0.69]);
        assert_eq!(
            mixed.label(&ep, 1, 10, PACE, true).text,
            "Crystal quality about 60%"
        );
        assert_eq!(mixed.label(&ep, 1, 10, PACE, false).text, "");
        // A poorer deposit of the same kind elsewhere is always worth knowing.
        let mut two = Ground::default();
        for tick in 1..=10 {
            let mut far = crystal(2, 0.1, None, None);
            far["resources"][0]["quality"] = json!(0.4);
            let mut near = crystal(1, 0.1, None, None);
            near["resources"][0]["quality"] = json!(1.0);
            see(&mut obs, tick, json!([near, far]));
            two.read("a", &ep, &obs);
        }
        let told = |id: u32| two.label(&ep, id, 10, PACE, false).text;
        assert_eq!(told(1), "Crystal quality about 100%");
        assert_eq!(told(2), "Crystal quality about 40%");
        // Perfect ore read from afar: errors only ever lower it.
        let perfect = read(&mut obs, [1.0, 0.92]);
        assert_eq!(perfect.label(&ep, 1, 10, PACE, true).text, "");
    }

    #[test]
    fn noise_and_a_full_station_speak_only_when_there_is_something_to_say() {
        let (ep, mut obs) = scene();
        let mut ground = Ground::default();
        let loud = |level: f64| {
            let mut z = zone(1, 0.5);
            z["noise_level"] = json!(level);
            json!([z])
        };
        see(&mut obs, 10, loud(0.0));
        ground.read("a", &ep, &obs);
        assert_eq!(ground.noise(&obs), None);
        see(&mut obs, 11, loud(4.0));
        ground.read("a", &ep, &obs);
        assert_eq!(ground.noise(&obs).unwrap(), "Harvest noise 4.0, rising");
        see(&mut obs, 20, loud(3.8));
        ground.read("a", &ep, &obs);
        assert_eq!(ground.noise(&obs).unwrap(), "Harvest noise 3.8, fading");
        obs.agent.location =
            serde_json::from_value(json!({"kind": "on_route", "route_id": 7})).unwrap();
        assert_eq!(ground.noise(&obs), None, "already on the way out");

        obs.base.processing = None;
        assert_eq!(processing(&obs), None);
        obs.base.processing = Some(SeatProcessing { slots: 2, busy: 1 });
        assert_eq!(processing(&obs), None);
        obs.base.processing = Some(SeatProcessing { slots: 2, busy: 2 });
        assert_eq!(processing(&obs).unwrap(), "All 2 processing lines busy");
        obs.base.processing = Some(SeatProcessing { slots: 1, busy: 1 });
        assert_eq!(processing(&obs).unwrap(), "Processing is busy");
    }
}
