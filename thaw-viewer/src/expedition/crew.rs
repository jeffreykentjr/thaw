//! A scientist plans from their own observation, the briefing and the public
//! geometry. Never consult the other controllers or their outstanding orders.
use super::{Campaign, Order, orders::path};
use serde_json::json;
use thaw_protocol::{EpisodeInfo, Observation};

#[derive(Clone, Default)]
pub(super) struct Duty {
    retry_at: u64,
    failures: u8,
    patrolled: bool,
    relief_at: Option<u64>,
    relief_sent: bool,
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

    pub(super) fn plan(
        &mut self,
        id: usize,
        config: &Campaign,
        obs: &Observation,
        info: &EpisodeInfo,
        order: &mut Option<Order>,
    ) {
        if obs.tick < self.retry_at {
            return;
        }
        if id == 3 {
            // The watch covers overdue support work, never Fourier's heat run.
            // Use the public shipment totals as a receipt, not a teammate's
            // location or private inventory.
            if !self.relief_sent
                && let Some((_, lane)) = config
                    .supply_roles()
                    .iter()
                    .filter(|(_, l)| shortfall(obs, l))
                    .min_by_key(|(_, l)| relief_deadline(obs, info, l))
            {
                let due = self
                    .relief_at
                    .get_or_insert_with(|| obs.tick + relief_deadline(obs, info, lane));
                if obs.tick >= *due
                    && !info.outpost.maintenance_enabled.unwrap_or(false)
                    && obs
                        .self_state
                        .as_ref()
                        .is_some_and(|s| s.location.zone_id == Some(info.outpost.zone_id))
                {
                    *order = supply(lane, obs.tick);
                    self.relief_sent = true;
                }
            }
            if order.is_none() {
                *order = Order::new(&json!({"kind":"maintain"}), obs.tick);
            }
            return;
        }
        if order.is_some() {
            return;
        }
        if let Some((_, lane)) = config.supply_roles().iter().find(|(k, _)| *k == id) {
            if shortfall(obs, lane) {
                *order = supply(lane, obs.tick);
            }
        } else if !self.patrolled {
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
        let game = LocalGame::new(campaign.mission().config, None).unwrap();
        let mut obs = game.observations()[1].clone();
        let mut duty = Duty::default();
        let mut next = None;
        assert!(!duty.failed(obs.tick));
        duty.plan(1, &campaign, &obs, game.metadata(), &mut next);
        assert!(next.is_none());
        obs.tick += 15;
        duty.plan(1, &campaign, &obs, game.metadata(), &mut next);
        assert_eq!(next.unwrap().status(1).description, "Supply power");

        let mut watch = Duty::default();
        let mut watch_order = None;
        watch.plan(3, &campaign, &obs, game.metadata(), &mut watch_order);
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
        watch.plan(3, &campaign, &complete, game.metadata(), &mut watch_order);
        assert_eq!(
            watch_order.as_ref().unwrap().status(3).description,
            "Watch the station"
        );
        watch.plan(3, &campaign, &obs, game.metadata(), &mut watch_order);
        assert!(
            watch_order
                .unwrap()
                .status(3)
                .description
                .starts_with("Supply ")
        );
    }
}
