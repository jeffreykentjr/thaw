//! A scientist plans from their own observation, the briefing and the public
//! geometry. Never consult the other controllers or their outstanding orders.
use super::{
    Campaign, Order,
    orders::{needed, path, reserve},
};
use serde_json::json;
use thaw_protocol::{EpisodeInfo, Observation};

/// The crew policy of older saves: each companion stops at the goal count.
pub(super) const COUNTED: u32 = 2;
/// Companions act on their own radio, on missions that offer pings.
pub(super) const LISTENING: u32 = 4;
/// Anyone snow or a cancelled order stops partway along a trail walks on.
pub(super) const WALKING_ON: u32 = 5;
/// The end of the last action doesn't cancel a new order.
pub(super) const HANDOVER: u32 = 6;
/// A new supply order first delivers what is already in the pack.
pub(super) const TIDY: u32 = 7;
/// A repeating order waits out snow that would catch it on the way out, as it
/// did under rules 6.
pub(super) const SHELTER: u32 = 8;
/// An order for another reserve, given while a supply trip is out, starts when
/// that trip is in.
pub(super) const IN_TURN: u32 = 9;
/// A walk that snow would catch takes another way when there is a quicker one.
pub(super) const WAY_ROUND: u32 = 10;
/// Supply orders use a field station where there is one.
pub(super) const FIELD_BENCH: u32 = 11;
/// Companions stay out from under a leviathan at the station unless called.
pub(super) const OUTSIDE: u32 = 12;
/// Supply and construction take turns, even when both need the furnace.
pub(super) const FINISH_TRIP: u32 = 13;
/// An order given while an isolation is being filed starts once it is filed.
pub(super) const FILE_FIRST: u32 = 14;
/// On The other channel the crew take turns reporting the leviathans they see.
/// Everywhere, a supply order waits for a busy bench instead of giving up.
pub(super) const TAKE_TURNS: u32 = 15;
/// A repeating order given to follow another waits when its site is picked
/// over, as a running one does, instead of ending as it starts.
pub(super) const WAIT_NEXT: u32 = 16;
pub(super) const RULES: u32 = WAIT_NEXT;
/// Below this share of its tank a reserve is low, as on the station panel.
const LOW: f32 = 0.25;

#[derive(Clone, Default)]
pub(super) struct Duty {
    retry_at: u64,
    failures: u8,
    patrolled: bool,
    relief_at: Option<u64>,
    relief_sent: bool,
    lane: Option<&'static str>,
}

fn good(lane: &str) -> &'static str {
    match lane {
        "thermal" => "HeatCell",
        "power" => "FuelRod",
        _ => "FilterCompound",
    }
}

fn low(obs: &Observation, lane: &str) -> bool {
    let (level, max) = reserve(obs, lane);
    level < LOW * max
}

/// The first lane is this scientist's own job. A goal there comes first,
/// then the emptiest reserve. Changing lanes takes a clear difference, so
/// two scientists reading the same gauges don't both chase one reserve.
fn lowest(obs: &Observation, lanes: &[&'static str]) -> Option<&'static str> {
    let own = *lanes.first()?;
    if shortfall(obs, own) {
        return Some(own);
    }
    let level = |lane: &str| reserve(obs, lane).0;
    let other = lanes
        .iter()
        .copied()
        .filter(|l| needed(obs, l, good(l)))
        .min_by(|a, b| level(a).total_cmp(&level(b)))?;
    let stay = needed(obs, own, good(own)) && level(own) < level(other) + super::orders::LOAD;
    Some(if stay { own } else { other })
}

/// Bring a full pack when there is time for it. A goal or a low reserve
/// gets the first load as soon as it can be made.
pub(super) fn supply_run(obs: &Observation, lane: &str) -> Option<Order> {
    let fill = !shortfall(obs, lane) && !low(obs, lane);
    Order::new(
        &json!({"kind":"supply_trip","lane":lane,"fill":fill}),
        obs.tick,
    )
}

/// On Three signals the round trip to either far site takes longer than
/// filling a pack. A single load per trip cannot cover the shipment.
pub(super) fn opening_run(config: &Campaign, lane: &str, tick: u64) -> Option<Order> {
    let fill = config.kind() == "three_signals";
    Order::new(&json!({"kind":"supply_trip","lane":lane,"fill":fill}), tick)
}

fn shortfall(obs: &Observation, lane: &str) -> bool {
    let item = match lane {
        "power" => "FuelRod",
        "biofilter" => "FilterCompound",
        _ => return false,
    };
    obs.scenario_item_progress
        .iter()
        .flatten()
        .any(|g| g.item.observation_id() == item && g.delivered < g.required)
}

/// Whether a trail stays shut until someone opens it, and it leads to all of
/// this lane's sites.
fn gated(obs: &Observation, info: &EpisodeInfo, lane: &str) -> bool {
    let raw = match lane {
        "thermal" => "GeothermalOre",
        "power" => "CryoCrystal",
        _ => "XenofloraSample",
    };
    info.routes.iter().any(|r| r.interaction_gate)
        && !obs
            .visible_resources
            .iter()
            .filter(|n| n.resource_type == raw)
            .filter_map(|n| n.zone_id)
            .any(|zone| path(obs, info, info.outpost.zone_id, zone).is_some())
}

fn supply(lane: &str, tick: u64) -> Option<Order> {
    Order::new(&json!({"kind":"supply_trip","lane":lane}), tick)
}

fn patrol(obs: &Observation, info: &EpisodeInfo) -> Option<Order> {
    let home = info.outpost.zone_id;
    // Check on the nearest exposed harvest. A lookout never takes a sample.
    let (_, zone) = obs
        .visible_resources
        .iter()
        .filter_map(|r| {
            let site = r.zone_id.filter(|id| *id != home)?;
            let (cost, _) = path(obs, info, home, site)?;
            Some((cost, site))
        })
        .min()?;
    Some(Order::scout(zone, obs.tick))
}

fn relief_deadline(obs: &Observation, info: &EpisodeInfo, lane: &str) -> u64 {
    let home = info.outpost.zone_id;
    let raw = if lane == "power" {
        "CryoCrystal"
    } else {
        "XenofloraSample"
    };
    let outbound = obs
        .visible_resources
        .iter()
        .filter(|r| r.resource_type == raw)
        .filter_map(|r| path(obs, info, home, r.zone_id?).map(|p| p.0))
        .min()
        .unwrap_or(90);
    // Allow for one occupied processing slot and a delayed return.
    outbound * 2
        + u64::from(info.params.gather_duration)
        + u64::from(info.params.process_duration) * 2
        + 120
}

impl Duty {
    pub(super) fn failed(&mut self, tick: u64) -> bool {
        self.failures = self.failures.saturating_add(1);
        self.retry_at = tick + 15 * u64::from(self.failures.min(6));
        self.failures == 3
    }

    /// A finished run clears the count of failed ones.
    pub(super) fn finished(&mut self) {
        self.failures = 0;
    }

    /// The recorded call for help names the scientist's own job.
    pub(super) fn on_own_lane(&self, id: usize, config: &Campaign) -> bool {
        self.lane.is_none_or(|lane| {
            config
                .supply_roles()
                .iter()
                .any(|(k, lanes)| *k == id && lanes.first() == Some(&lane))
        })
    }

    pub(super) fn plan(
        &mut self,
        rules: u32,
        id: usize,
        config: &Campaign,
        obs: &Observation,
        info: &EpisodeInfo,
        order: &mut Option<Order>,
    ) {
        if obs.tick < self.retry_at {
            return;
        }
        if config.bench().iter().any(|(k, _)| *k as usize == id) {
            // The shift starts with Wegener on watch.
            if order.as_ref().is_none_or(Order::watching) {
                *order = Order::new(&json!({"kind":"work_bench"}), obs.tick);
            }
            return;
        }
        if id == 3 {
            // The watch covers overdue support work, never Fourier's heat run.
            // Use the public shipment totals as a receipt, not a teammate's
            // location or private inventory.
            let home = obs
                .self_state
                .as_ref()
                .is_some_and(|s| s.location.zone_id == Some(info.outpost.zone_id));
            let support = || config.supply_roles().iter().map(|(_, lanes)| lanes[0]);
            if !self.relief_sent
                && let Some(lane) = support()
                    .filter(|l| shortfall(obs, l) && !gated(obs, info, l))
                    .min_by_key(|l| relief_deadline(obs, info, l))
            {
                let due = self
                    .relief_at
                    .get_or_insert_with(|| obs.tick + relief_deadline(obs, info, lane));
                if obs.tick >= *due && !info.outpost.maintenance_enabled.unwrap_or(false) && home {
                    *order = supply(lane, obs.tick);
                    self.relief_sent = true;
                }
            }
            // A low gauge calls the watch out again, as often as it takes.
            if rules > COUNTED
                && home
                && !info.outpost.maintenance_enabled.unwrap_or(false)
                && order.as_ref().is_none_or(Order::watching)
                && let Some(lane) = support()
                    .filter(|l| low(obs, l) && !gated(obs, info, l))
                    .min_by(|a, b| reserve(obs, a).0.total_cmp(&reserve(obs, b).0))
            {
                *order = supply_run(obs, lane);
            }
            if order.is_none() {
                *order = Order::new(&json!({"kind":"maintain"}), obs.tick);
            }
            return;
        }
        if order.is_some() {
            return;
        }
        if let Some((_, lanes)) = config.supply_roles().iter().find(|(k, _)| *k == id) {
            if rules > COUNTED {
                self.lane = lowest(obs, lanes).filter(|lane| !gated(obs, info, lane));
                *order = self.lane.and_then(|lane| {
                    if config.kind() == "three_signals" && !low(obs, lane) {
                        opening_run(config, lane, obs.tick)
                    } else {
                        supply_run(obs, lane)
                    }
                });
            } else if shortfall(obs, lanes[0]) {
                *order = supply(lanes[0], obs.tick);
            }
        // Margulis stays in on First supply to fit the filters, and by the living
        // patches so she isn’t taken for a hauler.
        } else if !self.patrolled
            && (rules < WALKING_ON || config.kind() != "first_supply")
            && config.kind() != "living_colony"
        {
            *order = patrol(obs, info);
            self.patrolled = order.is_some();
            self.retry_at = obs.tick + 30;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use thaw_sim::local::LocalGame;

    #[test]
    fn a_failed_power_run_retries_and_the_watch_covers_only_missing_support_cargo() {
        let campaign = Campaign::default();
        let game =
            LocalGame::new(&campaign.mission().text(campaign.level()).unwrap(), None).unwrap();
        let mut obs = game.observations()[1].clone();
        let mut duty = Duty::default();
        let mut next = None;
        assert!(!duty.failed(obs.tick));
        duty.plan(RULES, 1, &campaign, &obs, game.metadata(), &mut next);
        assert!(next.is_none());
        obs.tick += 15;
        duty.plan(RULES, 1, &campaign, &obs, game.metadata(), &mut next);
        assert_eq!(next.unwrap().status(1).description, "Supply power");

        let mut watch = Duty::default();
        let mut watch_order = None;
        watch.plan(RULES, 3, &campaign, &obs, game.metadata(), &mut watch_order);
        assert_eq!(
            watch_order.as_ref().unwrap().status(3).description,
            "Watch the station"
        );
        obs.tick += 600;
        let mut complete = obs.clone();
        for goal in complete.scenario_item_progress.iter_mut().flatten() {
            if goal.item.observation_id() != "HeatCell" {
                goal.delivered = goal.required;
            }
        }
        watch.plan(
            RULES,
            3,
            &campaign,
            &complete,
            game.metadata(),
            &mut watch_order,
        );
        assert_eq!(
            watch_order.as_ref().unwrap().status(3).description,
            "Watch the station"
        );
        watch.plan(RULES, 3, &campaign, &obs, game.metadata(), &mut watch_order);
        assert!(
            watch_order
                .unwrap()
                .status(3)
                .description
                .starts_with("Supply ")
        );
    }

    #[test]
    fn companions_follow_their_own_gauges_when_no_goal_asks() {
        let mut campaign = Campaign::default();
        assert!(campaign.select("night_shift"));
        let game =
            LocalGame::new(&campaign.mission().text(campaign.level()).unwrap(), None).unwrap();
        let mut obs = game.observations()[1].clone();
        let plan = |obs: &Observation, rules, id| {
            let mut order = None;
            Duty::default().plan(rules, id, &campaign, obs, game.metadata(), &mut order);
            order.map(|o| o.status(id as u32).description)
        };
        assert_eq!(plan(&obs, COUNTED, 1), None);
        assert_eq!(plan(&obs, RULES, 1).as_deref(), Some("Supply power"));
        assert_eq!(plan(&obs, RULES, 2).as_deref(), Some("Supply filtration"));
        // Kepler has one reserve, however low the other gets. Someone who
        // looks after both changes over when the difference is clear.
        let both = ["power", "biofilter"];
        obs.base_status.biofilter.buffer = obs.base_status.power.buffer - 1.;
        assert_eq!(lowest(&obs, &both), Some("power"));
        obs.base_status.biofilter.buffer = 5.;
        assert_eq!(lowest(&obs, &both), Some("biofilter"));
        assert_eq!(plan(&obs, RULES, 1).as_deref(), Some("Supply power"));
        assert_eq!(plan(&obs, RULES, 3).as_deref(), Some("Supply filtration"));
        assert_eq!(plan(&obs, COUNTED, 3).as_deref(), Some("Watch the station"));
        // Heat is the player's job however low it gets.
        obs.base_status.biofilter.buffer = obs.base_status.biofilter.buffer_max;
        obs.base_status.power.buffer = obs.base_status.power.buffer_max;
        obs.base_status.thermal.buffer = 0.;
        for id in 1..=2 {
            assert_eq!(plan(&obs, RULES, id), None);
        }
        assert_eq!(plan(&obs, RULES, 3).as_deref(), Some("Watch the station"));
    }
}
