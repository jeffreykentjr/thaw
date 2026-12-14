//! Local standing orders use only the assigned scientist's view and public map.
//! A pending action must settle before the order can issue another one.

use serde_json::Value;
use std::{
    cmp::Reverse,
    collections::{BTreeSet, BinaryHeap, VecDeque},
};
use thaw_protocol::{
    Action, EpisodeInfo, Observation, ProcessTarget, SeatOrder, SelfState, StructureType,
};

#[derive(Clone, Copy, Debug)]
enum Task {
    Supply {
        lane: &'static str,
        raw: &'static str,
        good: &'static str,
        field: Option<u32>,
    },
    Gather(u64),
    Process(u64),
    Deposit(u64),
    Relay,
    Scout(u32),
    Maintain(Option<&'static str>),
}

#[derive(Clone, Debug)]
pub struct Order {
    task: Task,
    started: u64,
    phase: &'static str,
    pending: Option<(&'static str, u64)>,
    site: Option<u32>,
    finished: bool,
    classic: bool,
}

impl Order {
    pub fn new(args: &Value, tick: u64) -> Option<Self> {
        let task = match args["kind"].as_str()? {
            "supply_trip" => {
                let (lane, raw, good) = match args["lane"].as_str()? {
                    "thermal" => ("heat", "GeothermalOre", "HeatCell"),
                    "power" => ("power", "CryoCrystal", "FuelRod"),
                    "biofilter" => ("filtration", "XenofloraSample", "FilterCompound"),
                    _ => return None,
                };
                Task::Supply {
                    lane,
                    raw,
                    good,
                    field: None,
                }
            }
            "gather" => Task::Gather(args["node_id"].as_u64()?),
            "process" => Task::Process(args["station_id"].as_u64()?),
            "deposit" => Task::Deposit(args["target_id"].as_u64()?),
            "build_relay" => Task::Relay,
            "maintain" => Task::Maintain(match args.get("subsystem") {
                None => None,
                Some(value) => Some(match value.as_str()? {
                    "Thermal" => "Thermal",
                    "Power" => "Power",
                    "Biofilter" => "Biofilter",
                    _ => return None,
                }),
            }),
            _ => return None,
        };
        Some(Self {
            task,
            started: tick,
            phase: "assigned",
            pending: None,
            site: None,
            finished: false,
            classic: false,
        })
    }

    pub fn classic(&mut self) {
        self.classic = true;
    }

    /// The expedition briefing names the distant harvests. Only an actual
    /// gather offer at the destination authorizes taking a sample there.
    pub fn basin_supply(&mut self) {
        if let Task::Supply {
            ref mut field, raw, ..
        } = self.task
        {
            *field = Some(match raw {
                "GeothermalOre" => super::basin::RIME,
                "CryoCrystal" => super::basin::GLASS,
                _ => super::basin::MELTWATER,
            });
        }
    }

    pub fn scout(zone: u32, tick: u64) -> Self {
        Self {
            task: Task::Scout(zone),
            started: tick,
            phase: "assigned",
            pending: None,
            site: None,
            finished: false,
            classic: false,
        }
    }

    pub fn finished(&self) -> bool {
        self.finished
    }

    pub fn status(&self, scientist: u32) -> SeatOrder {
        let description = match self.task {
            Task::Supply { lane, .. } => format!("Supply {lane}"),
            Task::Gather(_) => "Gather samples".into(),
            Task::Process(_) => "Process cargo".into(),
            Task::Deposit(_) => "Deliver cargo".into(),
            Task::Relay => "Build relay".into(),
            Task::Scout(_) => "Patrol".into(),
            Task::Maintain(Some(system)) => format!("Maintain {system}"),
            Task::Maintain(None) => "Watch the station".into(),
        };
        SeatOrder {
            scientist,
            description,
            phase: self.phase.into(),
            started_tick: self.started,
        }
    }

    pub fn step(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
    ) -> Result<Option<Action>, String> {
        if self.finished {
            return Ok(None);
        }
        let own = obs.self_state.as_ref().ok_or("Scientist unavailable")?;
        if let Some((name, issued)) = self.pending {
            let Some(outcome) = obs
                .last_action_outcome
                .as_ref()
                .filter(|o| o.outcome_tick > issued)
            else {
                return Ok(None);
            };
            if outcome.action_submitted.action_type != name {
                return Err("Order interrupted by a new action".into());
            }
            match outcome.result.as_str() {
                "started" | "pending" => return Ok(None),
                "success" => self.pending = None,
                _ => {
                    return Err(outcome
                        .detail
                        .clone()
                        .unwrap_or_else(|| format!("Could not {name}")));
                }
            }
            if name == "build" || (name == "deposit" && matches!(self.task, Task::Supply { .. })) {
                return self.finish();
            }
        }
        if own.location.zone_id.is_none() || own.is_exhausted {
            self.phase = if own.is_exhausted {
                "recovering"
            } else {
                "traveling"
            };
            return Ok(None);
        }
        let offers = &obs.available_actions;
        let action = match self.task {
            Task::Gather(id) => {
                offers
                    .can_gather
                    .iter()
                    .find(|g| g.node_id == id)
                    .map(|g| Action::Gather {
                        resource_node: g.node_id,
                    })
            }
            Task::Process(id) => offers
                .can_process
                .iter()
                .find(|p| p.station_id == id && p.open_slots > 0)
                .and_then(|p| process(p, *p.processable_inventory_slots.first()?, false)),
            Task::Deposit(id) => offers
                .can_deposit
                .iter()
                .find(|d| d.target_id == id)
                .and_then(|d| {
                    Some(Action::Deposit {
                        target: id,
                        slot: *d.depositable_inventory_slots.first()? as usize,
                    })
                }),
            Task::Supply {
                raw, good, field, ..
            } => {
                if let Some(site) = field {
                    let loaded = cargo(own, raw).is_some() || cargo(own, good).is_some();
                    let destination = if loaded { info.outpost.zone_id } else { site };
                    if own.current_zone != destination {
                        // A named destination works like M. The simulator follows
                        // the connected trails or reports a closed crossing.
                        let target = info
                            .zones
                            .iter()
                            .find(|z| z.zone_id == destination)
                            .ok_or("The field site isn't on this map")?
                            .position;
                        if !offers.can_move {
                            return Err("Cannot travel now".into());
                        }
                        return self.issue(Action::Move { target }, obs.tick);
                    }
                }
                if let Some(slot) = cargo(own, good) {
                    if own.current_zone != info.outpost.zone_id {
                        Some(self.travel(obs, info, own.current_zone, info.outpost.zone_id)?)
                    } else {
                        let destination = offers
                            .can_deposit
                            .iter()
                            .find(|d| {
                                d.target_type == "outpost"
                                    && d.depositable_inventory_slots.contains(&slot)
                            })
                            .ok_or("Nansen cannot accept this cargo")?;
                        Some(Action::Deposit {
                            target: destination.target_id,
                            slot: slot as usize,
                        })
                    }
                } else {
                    return self.make_item(obs, info, own, Some(raw), false);
                }
            }
            Task::Scout(target) => {
                if own.current_zone == target {
                    self.site = Some(target);
                }
                let destination = if self.site.is_some() {
                    info.outpost.zone_id
                } else {
                    target
                };
                if destination == own.current_zone {
                    return self.finish();
                }
                Some(self.travel(obs, info, own.current_zone, destination)?)
            }
            Task::Relay => {
                let site = *self.site.get_or_insert_with(|| {
                    obs.scenario_structure_progress
                        .iter()
                        .flatten()
                        .find(|goal| goal.structure == StructureType::CommRelay && !goal.built)
                        .map_or(own.current_zone, |goal| goal.zone_id)
                });
                let relay = offers
                    .can_build
                    .as_ref()
                    .and_then(|b| {
                        b.buildable
                            .iter()
                            .find(|r| r.structure_type == "CommRelay" && r.unlocked)
                    })
                    .ok_or("Relay construction is unavailable")?;
                if !relay.can_afford {
                    return match relay.material_item.as_str() {
                        "building_material" => self.make_item(obs, info, own, None, true),
                        "ceramic" => self.make_item(obs, info, own, Some("obsidian"), false),
                        _ => Err("Collect the relay material first".into()),
                    };
                }
                if own.current_zone != site {
                    Some(self.travel(obs, info, own.current_zone, site)?)
                } else {
                    Some(Action::Build {
                        structure_type: StructureType::CommRelay,
                        position: own.position,
                    })
                }
            }
            Task::Maintain(requested) => {
                let base = &obs.base_status;
                let damaged = [
                    ("Thermal", base.thermal.health),
                    ("Power", base.power.health),
                    ("Biofilter", base.biofilter.health),
                ]
                .into_iter()
                .filter(|(name, health)| requested.is_none_or(|r| r == *name) && *health < 100.)
                .min_by(|a, b| a.1.total_cmp(&b.1));
                let Some((system, _)) =
                    damaged.filter(|_| info.outpost.maintenance_enabled == Some(true))
                else {
                    if requested.is_some() {
                        return self.finish();
                    }
                    self.phase = "watching";
                    return Ok(None);
                };
                if cargo(own, "BuildingMaterial").is_none() {
                    return self.make_item(obs, info, own, None, true);
                }
                if own.current_zone != info.outpost.zone_id {
                    Some(self.travel(obs, info, own.current_zone, info.outpost.zone_id)?)
                } else if offers.can_maintain.iter().any(|s| s == system) {
                    Some(Action::Maintenance {
                        subsystem: system.into(),
                    })
                } else {
                    return Err("Maintenance is unavailable".into());
                }
            }
        };
        match action {
            Some(action) => self.issue(action, obs.tick),
            None if self.phase == "assigned" => Err("This order is no longer available".into()),
            None => self.finish(),
        }
    }

    fn finish(&mut self) -> Result<Option<Action>, String> {
        self.finished = true;
        self.phase = "complete";
        Ok(None)
    }

    fn issue(&mut self, action: Action, tick: u64) -> Result<Option<Action>, String> {
        self.phase = match &action {
            Action::Move { .. } => "traveling",
            Action::Gather { .. } => "gathering",
            Action::Process { .. } => "processing",
            Action::Deposit { .. } => "delivering",
            Action::Build { .. } => "building",
            Action::Maintenance { .. } => "maintaining",
            _ => unreachable!("unsupported standing order action"),
        };
        self.pending = Some((action.action_type_str(), tick));
        Ok(Some(action))
    }

    fn travel(
        &self,
        obs: &Observation,
        info: &EpisodeInfo,
        start: u32,
        destination: u32,
    ) -> Result<Action, String> {
        if self.classic {
            return classic_travel(obs, info, start, destination);
        }
        let (_, hop) = path(obs, info, start, destination).ok_or("No open route in sight")?;
        if !obs.available_actions.can_move || start == destination {
            return Err("Cannot travel now".into());
        }
        let zone = info
            .zones
            .iter()
            .find(|z| z.zone_id == hop)
            .ok_or("Unknown route endpoint")?;
        Ok(Action::Move {
            target: zone.position,
        })
    }

    fn make_item(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
        own: &SelfState,
        raw: Option<&str>,
        material: bool,
    ) -> Result<Option<Action>, String> {
        let accepts = |name: &str| match raw {
            Some(raw) => name == raw,
            None => matches!(name, "GeothermalOre" | "CryoCrystal" | "XenofloraSample"),
        };
        let offers = &obs.available_actions;
        if let Some(slot) = own
            .inventory
            .iter()
            .find(|s| s.item_type.as_deref().is_some_and(accepts))
        {
            if own.current_zone != info.outpost.zone_id {
                return self.issue(
                    self.travel(obs, info, own.current_zone, info.outpost.zone_id)?,
                    obs.tick,
                );
            }
            if let Some(action) = offers
                .can_process
                .iter()
                .find_map(|p| process(p, slot.slot_index, material))
            {
                return self.issue(action, obs.tick);
            }
            let station = &obs.base_status.processing_station;
            if station.operational && station.occupied_slots >= station.total_slots {
                self.phase = "waiting for a station";
                return Ok(None);
            }
            return Err("No available recipe for this cargo".into());
        }
        if !own.inventory.iter().any(|s| s.item_type.is_none()) {
            return Err("Free a cargo slot first".into());
        }
        if let Some(node) = offers.can_gather.iter().find(|g| accepts(&g.resource_type)) {
            return self.issue(
                Action::Gather {
                    resource_node: node.node_id,
                },
                obs.tick,
            );
        }
        let destination = obs
            .visible_resources
            .iter()
            .filter(|n| n.accessible && n.estimated_quantity >= 1. && accepts(&n.resource_type))
            .filter_map(|n| {
                let target = n.zone_id?;
                let action = self.travel(obs, info, own.current_zone, target).ok()?;
                let cost = if self.classic {
                    (n.position.x - own.position.x).hypot(n.position.y - own.position.y)
                } else {
                    // Include the return leg, and a full gather if the source is in use.
                    let outbound = path(obs, info, own.current_zone, target)?.0;
                    let inbound = path(obs, info, target, info.outpost.zone_id)?.0;
                    let wait = u64::from(n.being_gathered_by.is_some())
                        * u64::from(info.params.gather_duration);
                    (outbound + inbound + wait) as f32
                };
                Some((cost, n.node_id, action))
            })
            .min_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)))
            .ok_or("No reachable source in sight. Explore a nearby zone first.")?;
        self.issue(destination.2, obs.tick)
    }
}

fn cargo(own: &SelfState, name: &str) -> Option<u32> {
    own.inventory
        .iter()
        .find(|s| s.item_type.as_deref() == Some(name))
        .map(|s| s.slot_index)
}

fn process(station: &ProcessTarget, slot: u32, material: bool) -> Option<Action> {
    if station.open_slots == 0 || !station.processable_inventory_slots.contains(&slot) {
        return None;
    }
    // Custom goods require an explicit recipe. Ordinary goods use their
    // default conversion, even if alternative recipes have been unlocked.
    let recipe_id = station
        .recipes
        .iter()
        .find(|r| {
            r.input_slot == slot
                && matches!(
                    r.recipe_id.as_str(),
                    "obsidian_to_ceramic" | "silica_to_glass"
                )
        })
        .map(|r| r.recipe_id.clone());
    Some(Action::Process {
        input_slot: slot as usize,
        station: station.station_id,
        building_material: material,
        recipe_id,
    })
}

/// Travel time in ticks and the next stop. Replan at each arrival. Public
/// lengths alone never grant access to a route outside the scientist's view.
pub(super) fn path(
    obs: &Observation,
    info: &EpisodeInfo,
    start: u32,
    destination: u32,
) -> Option<(u64, u32)> {
    let speed = obs.own_movement_speed.unwrap_or(info.params.movement_speed);
    let mut open = BinaryHeap::from([Reverse((0, start, start))]);
    let mut seen = BTreeSet::new();
    while let Some(Reverse((ticks, first, zone))) = open.pop() {
        if zone == destination {
            return Some((ticks, first));
        }
        if !seen.insert(zone) {
            continue;
        }
        for r in obs.visible_routes.iter().filter(|r| r.traversable) {
            let next = if r.zone_a == zone {
                r.zone_b
            } else if r.zone_b == zone {
                r.zone_a
            } else {
                continue;
            };
            if seen.contains(&next) {
                continue;
            }
            let Some(route) = info.routes.iter().find(|a| a.route_id == r.route_id) else {
                continue;
            };
            let rate = speed * r.movement_speed_multiplier.unwrap_or(1.);
            if rate <= 0. {
                continue;
            }
            let duration = (route.length / rate).ceil().max(1.) as u64;
            let hop = if zone == start { next } else { first };
            open.push(Reverse((ticks.saturating_add(duration), hop, next)));
        }
    }
    None
}

/// Preserve the original fewest-hop policy for existing save files.
fn classic_travel(
    obs: &Observation,
    info: &EpisodeInfo,
    start: u32,
    destination: u32,
) -> Result<Action, String> {
    if start == destination || !obs.available_actions.can_move {
        return Err("Cannot travel now".into());
    }
    let mut frontier = VecDeque::from([(start, None)]);
    let mut seen = vec![start];
    while let Some((zone, first)) = frontier.pop_front() {
        for route in obs.visible_routes.iter().filter(|r| r.traversable) {
            let next = if route.zone_a == zone {
                route.zone_b
            } else if route.zone_b == zone {
                route.zone_a
            } else {
                continue;
            };
            if seen.contains(&next) {
                continue;
            }
            let hop = first.unwrap_or(next);
            if next == destination {
                let zone = info
                    .zones
                    .iter()
                    .find(|z| z.zone_id == hop)
                    .ok_or("Unknown route endpoint")?;
                return Ok(Action::Move {
                    target: zone.position,
                });
            }
            seen.push(next);
            frontier.push_back((next, Some(hop)));
        }
    }
    Err("No open route in sight".into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    use thaw_sim::local::LocalGame;

    const FIRST: &str = include_str!("../../../episodes/play/first_supply.toml");

    fn supply(lane: &str) -> Order {
        Order::new(&json!({"kind":"supply_trip","lane":lane}), 1).unwrap()
    }

    #[test]
    fn the_order_uses_only_visible_open_routes_and_waits_for_motion() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[0].clone();
        let mut order = supply("thermal");
        let action = order.step(&obs, game.metadata()).unwrap();
        assert!(matches!(action, Some(Action::Move { .. })));
        assert!(order.step(&obs, game.metadata()).unwrap().is_none());
        assert_eq!(order.status(0).phase, "traveling");
        assert!(!order.finished());
        for route in &mut obs.visible_routes {
            route.traversable = false
        }
        assert!(supply("thermal").step(&obs, game.metadata()).is_err());
        assert!(Order::new(&json!({"kind":"gather","node_id":-1}), 1).is_none());
        let mut repeat = Order::new(&json!({"kind":"gather","node_id":1}), 1).unwrap();
        assert!(repeat.step(&obs, game.metadata()).is_err());
    }

    #[test]
    fn a_storm_can_make_a_longer_route_faster_and_floods_remove_options() {
        let game = LocalGame::new(
            include_str!("../../challenges/flood_recovery_714.toml"),
            None,
        )
        .unwrap();
        let mut obs = game.observations()[0].clone();
        let next = |o: &Observation| path(o, game.metadata(), 100, 102).map(|(_, hop)| hop);
        assert_eq!(next(&obs), Some(102));
        for r in &mut obs.visible_routes {
            if r.route_id == 1 {
                r.movement_speed_multiplier = Some(0.1);
            }
        }
        assert_eq!(next(&obs), Some(101));
        for r in &mut obs.visible_routes {
            if r.route_id < 2 {
                r.traversable = false;
            }
        }
        assert_eq!(next(&obs), Some(103));
        obs.visible_routes.retain(|r| r.route_id != 3);
        assert_eq!(next(&obs), None);
    }

    #[test]
    fn station_watcher_waits_and_relay_uses_the_observed_material() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut watcher = Order::new(&json!({"kind":"maintain"}), game.tick()).unwrap();
        assert!(
            watcher
                .step(&game.observations()[3], game.metadata())
                .unwrap()
                .is_none()
        );
        assert_eq!(watcher.status(3).phase, "watching");
        assert!(!watcher.finished());

        let custom = LocalGame::new(
            include_str!("../../../episodes/play/reconnect_expedition.toml"),
            Some(include_str!(
                "../../../thaw-sim/content/registry_custom_materials.toml"
            )),
        )
        .unwrap();
        let obs = &custom.observations()[0];
        let mut relay = Order::new(&json!({"kind":"build_relay"}), custom.tick()).unwrap();
        let action = relay.step(obs, custom.metadata()).unwrap().unwrap();
        let obsidian = obs
            .available_actions
            .can_gather
            .iter()
            .find(|node| node.resource_type == "obsidian")
            .unwrap();
        assert!(matches!(action,Action::Gather{resource_node} if resource_node==obsidian.node_id));
    }

    #[test]
    #[ignore = "local validation of the full mission"]
    fn commander_three_orders_win_first_supply() {
        let mut game = LocalGame::new(FIRST, None).unwrap();
        let mut orders = [supply("thermal"), supply("power"), supply("biofilter")];
        let mut dispatched = [Vec::new(), Vec::new(), Vec::new()];
        while game.outcome().is_none() {
            let mut actions = Vec::new();
            for (seat, order) in orders.iter_mut().enumerate() {
                let action = order
                    .step(&game.observations()[seat], game.metadata())
                    .unwrap_or_else(|error| {
                        panic!("scientist {seat}, tick {}: {error}", game.tick())
                    });
                if let Some(action) = action {
                    dispatched[seat].push(action.action_type_str());
                    actions.push((seat as u32, action));
                }
            }
            game.step(actions).unwrap();
        }
        assert_eq!(game.outcome().unwrap().outcome, "win");
        for actions in dispatched {
            assert_eq!(actions, ["move", "gather", "move", "process", "deposit"]);
        }
    }
}
