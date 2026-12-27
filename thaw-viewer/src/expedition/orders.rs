//! Local standing orders use only the assigned scientist's view and public map.
//! A pending action must settle before the order can issue another one.

use crate::seat::state::SnowRoute;
use crate::ui::words;
use serde_json::Value;
use std::{
    cmp::Reverse,
    collections::{BTreeSet, BinaryHeap, VecDeque},
};
use thaw_protocol::{
    Action, EpisodeInfo, Observation, ProcessTarget, SeatOrder, SelfState, StructureType,
};

/// One completed gather. A reserve with less room than this would waste it.
pub(super) const LOAD: f32 = 5.;
const NO_ROUTE: &str = "No open route in sight";
const NO_SOURCE: &str = "No reachable source in sight. Explore a nearby zone first.";
/// A repeating order gives a refused action this long before it tries again,
/// and stops after this many refusals in a row.
const RETRY_TICKS: u64 = 30;
/// How the simulator refuses a load when every processing line is in use.
const BUSY: &str = "all processing slots occupied";
/// Ready to set out along a trail that has shut.
pub(super) const WAITING: &str = "waiting for an open route";
/// Stopped partway along a trail that has shut.
pub(super) const SHUT: &str = "waiting on a closed trail";
/// Given partway along a trail, so it starts at the trail's end.
pub(super) const NEXT: &str = "starting after this walk";
pub(super) const FULL: &str = "waiting while the reserve is full";
/// Walking home short because the site ran out.
pub(super) const PART: &str = "returning with part of a pack";
/// Staying in, because the trail would shut before the walk out ends.
pub(super) const SNOW: &str = "waiting out the snow";
pub(super) const WATER: &str = "waiting for the water to drop";
/// Ready for whatever is handed over.
pub(super) const AT_BENCH: &str = "at the bench";
const MAX_REFUSALS: u8 = 3;
/// With nothing handed over for this long, whoever works a field station takes
/// the goods they have to Nansen.
const BENCH_IDLE: u64 = 150;
/// A structure this near a site's center stands on it.
const SITE_RADIUS: f32 = 20.;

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
    /// Go to Nansen and start this scientist's treatment.
    Treat(u32),
    /// Make the material and put up a field station at this site.
    Station(u32),
    /// Stand at this site, or at Nansen, process what is handed over, and take
    /// the goods in.
    Bench(Option<u32>),
    /// Walk to a trail's control and open it.
    Open(u32),
}

/// Old ice for the transport. No reserve takes what is made from it.
const ICE: &str = "moon ice";

#[derive(Clone, Debug)]
pub struct Order {
    task: Task,
    started: u64,
    phase: &'static str,
    pending: Option<(&'static str, u64)>,
    site: Option<u32>,
    finished: bool,
    classic: bool,
    /// Older saves: someone exhausted in the field stays where they are.
    stranded: bool,
    /// Older saves: someone stopped partway along a trail stays there.
    stuck: bool,
    /// Older saves: the end of the last action cancels a new order.
    brittle: bool,
    /// Older saves: a new order leaves with the last one's cargo.
    hasty: bool,
    /// Before crew rules 15 an order gave up on a busy bench.
    impatient: bool,
    /// It followed another order, so it has set out already as far as the
    /// player can tell.
    followed: bool,
    /// Older saves: never look for a way around the snow.
    direct: bool,
    /// It's water that shuts the trail, not snow.
    water: bool,
    /// Older saves: raw goods always go to Nansen.
    homebound: bool,
    /// Trails the forecast says will shut: the route, when, and until when.
    /// None on saves whose repeating orders walk into snow.
    forecast: Option<Vec<(u32, u64, u64)>>,
    /// Snow has shut a trail that the forecast says will open again.
    snowed: bool,
    /// Delivering another order's cargo, which is not a trip of this one.
    tidying: bool,
    /// How many loads to bring once this trip is in, if that has changed.
    later: Option<Option<usize>>,
    /// Another order waits for this trip to come in.
    last: bool,
    /// Start another trip after each delivery, until replaced or cancelled.
    repeat: bool,
    /// Bring home every cargo slot the site can fill.
    fill: bool,
    /// Fill no more slots than this before heading home.
    most: Option<usize>,
    /// Load the transport while the reserve is at least this full. None feeds
    /// the reserves alone.
    hold: Option<f32>,
    snow_route: SnowRoute,
    /// The site refused another load. Take home what is already packed.
    packed: bool,
    /// The site ran out before the pack was full.
    part: bool,
    trips: u32,
    refusals: u8,
    retry_at: u64,
    /// The supply line this treatment interrupted.
    next: Option<Box<Order>>,
    /// Hand raw loads to one of these scientists at a bench.
    hands: Vec<u32>,
    /// Loads handed over on this trip.
    given: usize,
    /// Whoever had no room, and when to ask them again.
    turned_down: Vec<(u32, u64)>,
    /// The order is part of a shift where Fourier takes every raw load.
    take_all: bool,
    /// When there was last something to do at the bench.
    busy_at: u64,
}

impl Order {
    fn start(task: Task, tick: u64) -> Self {
        Self {
            task,
            started: tick,
            phase: "assigned",
            pending: None,
            site: None,
            finished: false,
            classic: false,
            stranded: false,
            stuck: false,
            brittle: false,
            direct: false,
            homebound: false,
            water: false,
            hasty: false,
            impatient: false,
            followed: false,
            forecast: None,
            snowed: false,
            tidying: false,
            later: None,
            last: false,
            repeat: false,
            fill: false,
            most: None,
            hold: None,
            snow_route: SnowRoute::Auto,
            packed: false,
            part: false,
            trips: 0,
            refusals: 0,
            retry_at: 0,
            next: None,
            hands: Vec::new(),
            take_all: false,
            given: 0,
            turned_down: Vec::new(),
            busy_at: tick,
        }
    }

    pub fn treats_another(&self, scientist: u32) -> bool {
        matches!(self.task, Task::Treat(target) if target != scientist)
    }

    /// Whoever treats someone else goes back to their supply line afterward.
    pub fn interrupts(&mut self, old: Option<Order>, scientist: u32) {
        if !self.treats_another(scientist) {
            return;
        }
        self.next = old.and_then(|mut old| {
            if matches!(old.task, Task::Treat(_)) {
                return old.next;
            }
            old.pending = None;
            old.repeat.then(|| Box::new(old))
        });
    }

    /// Start after the treatment `old` is filing, not in place of it. The
    /// supply line it broke into goes on after another treatment only.
    pub fn follows(&mut self, old: &mut Order) {
        let line = old.next.take();
        if matches!(self.task, Task::Treat(_)) {
            self.next = line;
        }
    }

    /// Loads a trip and the way through snow, as the player set them. None
    /// where the order carries no such choice.
    pub fn choices(&self) -> Option<(Option<usize>, SnowRoute)> {
        match (&self.task, &self.next) {
            (Task::Supply { .. }, _) if self.fill => {
                Some((self.later.unwrap_or(self.most), self.snow_route))
            }
            (Task::Treat(_), Some(line)) => line.choices(),
            _ => None,
        }
    }

    /// What to go back to once this order has ended.
    pub fn next(&mut self) -> Option<Order> {
        self.next.take().map(|o| *o)
    }

    pub fn new(args: &Value, tick: u64) -> Option<Self> {
        let flag = |name: &str| match args.get(name) {
            None => Some(false),
            Some(value) => value.as_bool(),
        };
        let (repeat, fill) = (flag("repeat")?, flag("fill")?);
        let most = match args.get("loads") {
            None => None,
            Some(n) => Some(usize::try_from(n.as_u64().filter(|n| *n > 0)?).ok()?),
        };
        let hold = match args.get("hold_above") {
            None => None,
            Some(n) => Some(n.as_u64().filter(|n| *n <= 100)? as f32 / 100.),
        };
        let task = match args["kind"].as_str()? {
            "supply_trip" => {
                let (lane, raw, good) = match args["lane"].as_str()? {
                    "thermal" => ("heat", "GeothermalOre", "HeatCell"),
                    "power" => ("power", "CryoCrystal", "FuelRod"),
                    "biofilter" => ("filtration", "XenofloraSample", "FilterCompound"),
                    "ice" => (ICE, "moon_ice", "frostglass"),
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
            "work_bench" => Task::Bench(match args.get("site") {
                None => None,
                Some(site) => Some(u32::try_from(site.as_u64()?).ok()?),
            }),
            "build_station" => Task::Station(u32::try_from(args["zone"].as_u64()?).ok()?),
            "treat" => Task::Treat(u32::try_from(args["target"].as_u64()?).ok()?),
            "open_trail" => Task::Open(u32::try_from(args["control"].as_u64()?).ok()?),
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
        let hands = match args.get("hand") {
            None => Vec::new(),
            Some(to) => (to.as_array()?.iter())
                .map(|id| u32::try_from(id.as_u64()?).ok())
                .collect::<Option<_>>()?,
        };
        // A bench worker delivers to Nansen. They cannot take a transport
        // order or turn moon ice into frostglass for the hold.
        if !hands.is_empty()
            && (hold.is_some() || !matches!(task, Task::Supply { lane, .. } if lane != ICE))
        {
            return None;
        }
        if most.is_some() && !fill {
            return None;
        }
        let snow_route = match args.get("snow_route") {
            None => SnowRoute::Auto,
            Some(route) => serde_json::from_value(route.clone()).ok()?,
        };
        if (repeat || fill || hold.is_some() || snow_route != SnowRoute::Auto)
            && !matches!(task, Task::Supply { .. })
        {
            return None;
        }
        Some(Self {
            repeat,
            fill,
            most,
            hands,
            hold,
            snow_route,
            ..Self::start(task, tick)
        })
    }

    pub fn classic(&mut self) {
        self.classic = true;
    }

    pub fn stranded(&mut self) {
        self.stranded = true;
    }

    pub fn stuck(&mut self) {
        self.stuck = true;
    }

    pub fn brittle(&mut self) {
        self.brittle = true;
    }

    pub fn foresee(&mut self, forecast: &[(u32, u64, u64)]) {
        if self.forecast.is_none() {
            self.forecast = Some(forecast.to_vec());
        }
    }

    /// Whether snow would shut the next trail before a walk to `to` clears it.
    fn caught(&self, obs: &Observation, info: &EpisodeInfo, from: u32, to: u32) -> bool {
        let Some((_, hop)) = path(obs, info, from, to) else {
            return false;
        };
        let walk = path(obs, info, from, hop).map_or(0, |p| p.0);
        let trail = |id: u32| {
            info.routes.iter().any(|r| {
                r.route_id == id && [(from, hop), (hop, from)].contains(&(r.zone_a, r.zone_b))
            })
        };
        self.forecast
            .iter()
            .flatten()
            .any(|&(id, shut, _)| obs.tick < shut && shut < obs.tick + walk && trail(id))
    }

    pub fn snowed(&mut self, now: bool) {
        self.snowed = now;
    }

    /// Water shuts the trails in this mission, and it drains.
    pub fn water(&mut self) {
        self.water = true;
    }

    pub fn homebound(&mut self) {
        self.homebound = true;
    }

    pub fn direct(&mut self) {
        self.direct = true;
    }

    pub fn hasty(&mut self) {
        self.hasty = true;
    }
    pub fn impatient(&mut self) {
        self.impatient = true;
    }

    /// It starts now that the order before it is done.
    pub fn following(mut self) -> Self {
        self.followed = true;
        self
    }

    /// The expedition briefing names the distant harvests. Only an actual
    /// gather offer at the destination authorizes taking a sample there.
    pub fn basin_supply(&mut self) {
        if matches!(self.task, Task::Station(_)) {
            self.site = Some(super::basin::RIME);
        }
        if let Task::Supply {
            ref mut field, raw, ..
        } = self.task
        {
            *field = Some(basin_site(raw, super::basin::MELTWATER));
        }
    }

    pub fn working_bench(&self) -> bool {
        matches!(self.task, Task::Bench(_))
    }

    /// The samples here are at Moss Hollow, one stop closer than in The far shore.
    pub fn reports_supply(&mut self, handing: bool) {
        self.take_all = handing || self.working_bench();
        if let Task::Supply {
            ref mut field, raw, ..
        } = self.task
        {
            *field = Some(basin_site(raw, super::basin::MOSS));
            self.hands.clear();
            if handing {
                self.hands.push(0);
            }
        }
    }

    pub fn scout(zone: u32, tick: u64) -> Self {
        Self::start(Task::Scout(zone), tick)
    }

    /// Move the bench this order works, if it is one.
    pub fn move_bench(&mut self, site: Option<u32>) {
        if let Task::Bench(at) = &mut self.task {
            *at = site;
        }
    }

    /// Where this order puts up a field station, once the material for it is
    /// made. Building uses the material up.
    pub fn camp(&self, obs: &Observation) -> Option<u32> {
        let Task::Station(site) = self.task else {
            return None;
        };
        let plans = obs.available_actions.can_build.as_ref();
        let ready = plans.is_some_and(|b| {
            (b.buildable.iter()).any(|b| b.structure_type == "FieldStation" && b.can_afford)
        });
        (ready || self.phase == "building").then_some(site)
    }

    pub fn watching(&self) -> bool {
        matches!(self.task, Task::Maintain(None))
    }

    /// The raw material of a supply run that has not set out yet.
    pub fn fresh_supply(&self) -> Option<&'static str> {
        match self.task {
            Task::Supply { raw, .. } if self.phase == "assigned" => Some(raw),
            _ => None,
        }
    }

    /// Whether a supply trip has left Nansen and is not delivered yet.
    pub fn trip_out(&self, obs: &Observation, info: &EpisodeInfo) -> bool {
        let Task::Supply { raw, good, .. } = self.task else {
            return false;
        };
        obs.self_state.as_ref().is_some_and(|own| {
            own.location.zone_id != Some(info.outpost.zone_id)
                || cargo(own, raw).is_some()
                || cargo(own, good).is_some()
        })
    }

    pub fn construction(&self) -> bool {
        matches!(
            self.task,
            Task::Station(_) | Task::Relay | Task::Maintain(Some(_))
        )
    }

    /// A relay ordered here belongs here, even if the trip takes us home
    /// before we can start. A mission can name a particular site instead.
    pub fn mark_relay(&mut self, obs: &Observation) {
        if matches!(self.task, Task::Relay) && self.site.is_none() {
            self.site = obs
                .scenario_structure_progress
                .iter()
                .flatten()
                .find(|goal| goal.structure == StructureType::CommRelay && !goal.built)
                .map(|goal| goal.zone_id)
                .or_else(|| obs.self_state.as_ref().map(|own| own.current_zone));
        }
    }

    /// The reserve a supply order feeds.
    pub fn lane(&self) -> Option<&'static str> {
        match self.task {
            Task::Supply { lane, .. } => Some(lane),
            _ => None,
        }
    }

    /// The transport setting is shared. Each supply line keeps its own load count.
    pub fn share_destination(&mut self, other: &Self) {
        self.hold = other.hold;
    }

    /// Finish the trip under way and stop there.
    pub fn last_trip(&mut self) {
        self.last = true;
    }

    /// Bring as many loads a trip as `other` does, and deliver them where it
    /// would. A trip that is out keeps its own count.
    pub fn set_loads(&mut self, other: &Self, out: bool) {
        // The line a treatment broke into hears it too.
        if let Some(next) = &mut self.next {
            next.set_loads(other, out);
        }
        self.hold = other.hold;
        self.snow_route = other.snow_route;
        if !(self.repeat && self.fill) {
            return;
        }
        if out {
            self.later = Some(other.most);
        } else {
            self.later = None;
            self.most = other.most;
        }
    }

    pub fn finished(&self) -> bool {
        self.finished
    }

    pub fn status(&self, scientist: u32) -> SeatOrder {
        let destination = if self.hands.is_empty() {
            ""
        } else {
            " via bench"
        };
        let description = match self.task {
            Task::Supply { lane, .. } if self.repeat && self.most.is_some() => {
                match self.most.unwrap_or(1) {
                    1 => format!("Supply {lane}{destination}, 1 load a trip"),
                    n => format!("Supply {lane}{destination}, {n} loads a trip"),
                }
            }
            Task::Supply { lane, .. } if self.repeat => {
                format!("Supply {lane}{destination} until stopped")
            }
            Task::Supply { lane, .. } => format!("Supply {lane}{destination}"),
            Task::Gather(_) => "Gather samples".into(),
            Task::Process(_) => "Process cargo".into(),
            Task::Deposit(_) => "Deliver cargo".into(),
            Task::Relay => "Build relay".into(),
            Task::Station(_) => "Build field station".into(),
            Task::Bench(_) => "Work the bench".into(),
            Task::Scout(_) => "Patrol".into(),
            Task::Maintain(Some(system)) => format!("Maintain {system}"),
            Task::Maintain(None) => "Watch the station".into(),
            Task::Open(_) => "Open the trail".into(),
            Task::Treat(target) => format!("Treat {}", words::scientist_name(target as usize)),
        };
        SeatOrder {
            scientist,
            description,
            phase: if self.part && self.phase == "traveling" {
                PART
            } else {
                self.phase
            }
            .into(),
            started_tick: self.started,
        }
    }

    pub fn step(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
    ) -> Result<Option<Action>, String> {
        if self.finished || obs.tick < self.retry_at {
            return Ok(None);
        }
        let result = self.act(obs, info);
        if result.as_ref().is_err_and(|reason| reason == SNOW) {
            self.phase = SNOW;
            return Ok(None);
        }
        // Snow clears by itself. A new order waits for it at Nansen instead of
        // ending there and then with the last one already gone.
        if self.snowed
            && matches!(self.task, Task::Supply { .. })
            && result.as_ref().is_err_and(|reason| reason == NO_ROUTE)
            && let Some(own) = &obs.self_state
        {
            let home = info.outpost.zone_id;
            if own.current_zone != home
                && let Ok(walk) = self.travel(obs, info, own.current_zone, home)
            {
                return self.issue(walk, obs.tick);
            }
            self.phase = WAITING;
            return Ok(None);
        }
        // A supply line outlasts a flooded trail or a picked-over site. An
        // order that never got going still says so at once.
        if self.repeat
            && (self.phase != "assigned" || self.followed)
            && let Err(reason) = &result
        {
            self.phase = match reason.as_str() {
                NO_ROUTE => WAITING,
                NO_SOURCE => "waiting for supplies",
                _ => return result,
            };
            return Ok(None);
        }
        result
    }

    /// A refused action ends a single trip. A full pack goes home instead,
    /// and a supply line tries again a little later.
    fn refused(
        &mut self,
        name: &str,
        tick: u64,
        own: &SelfState,
        reason: String,
    ) -> Option<String> {
        let Task::Supply { raw, good, .. } = self.task else {
            return Some(reason);
        };
        let loaded = cargo(own, raw).is_some() || cargo(own, good).is_some();
        if self.fill && name == "gather" && loaded {
            self.packed = true;
            return None;
        }
        // Someone else took the slot first. It comes free again.
        let taken = !self.impatient && reason == BUSY;
        if name == "process" && (taken || !self.hands.is_empty()) {
            self.phase = "waiting for a station";
            self.retry_at = tick + RETRY_TICKS;
            return None;
        }
        self.refusals += 1;
        if !self.repeat || self.refusals >= MAX_REFUSALS {
            return Some(reason);
        }
        self.phase = "waiting to try again";
        self.retry_at = tick + RETRY_TICKS;
        None
    }

    fn act(&mut self, obs: &Observation, info: &EpisodeInfo) -> Result<Option<Action>, String> {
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
                // The action this order replaced has ended. Ours comes next.
                "interrupted" if !self.brittle && outcome.action_executed.action_type != name => {
                    self.pending = Some((name, outcome.outcome_tick));
                    return Ok(None);
                }
                "success" => {
                    self.pending = None;
                    if name == "give_raw" {
                        self.turned_down.clear();
                        self.given += 1;
                        if self.handed_in(own, info) {
                            return self.trip_in();
                        }
                    }
                }
                // Their pack is full, or they have just left. Someone else may
                // have room.
                _ if name == "give_raw" => {
                    self.pending = None;
                    if let Some(last) = self.turned_down.last_mut() {
                        last.1 = obs.tick + RETRY_TICKS;
                    }
                }
                // Snow stopped the walk. It resumes below, once it can.
                _ if name == "move"
                    && !self.stuck
                    && own.location.zone_id.is_none()
                    && (self.water || !flooded(obs)) =>
                {
                    self.pending = None;
                }
                _ => {
                    self.pending = None;
                    let reason = outcome
                        .detail
                        .clone()
                        .unwrap_or_else(|| format!("Could not {name}"));
                    if let Some(reason) = self.refused(name, obs.tick, own, reason) {
                        return Err(reason);
                    }
                    if obs.tick < self.retry_at {
                        return Ok(None);
                    }
                }
            }
            if name == "build"
                || (matches!(name, "quarantine" | "interact") && outcome.result == "success")
            {
                return self.finish();
            }
            if name == "deposit"
                && let Task::Supply { raw, good, .. } = self.task
                && outcome.result == "success"
                && !std::mem::take(&mut self.tidying)
            {
                self.refusals = 0;
                let more = cargo(own, raw).is_some() || cargo(own, good).is_some();
                if !(self.fill && more) {
                    self.trip_in()?;
                    if self.finished {
                        return Ok(None);
                    }
                }
            }
        }
        if own.is_exhausted
            && !self.stranded
            && let Some(action) = limp_home(obs, info)
        {
            return self.issue(action, obs.tick);
        }
        if !self.stuck && own.location.zone_id.is_none() {
            return match walk_on(obs, info) {
                Some(action) => {
                    let new = self.phase == "assigned";
                    let walk = self.issue(action, obs.tick);
                    if new {
                        self.phase = NEXT;
                    }
                    walk
                }
                None if flooded(obs) && !self.water => Err("The trail is flooded".into()),
                None => {
                    self.phase = SHUT;
                    Ok(None)
                }
            };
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
            Task::Treat(target) => {
                let name = words::scientist_name(target as usize);
                let patients = obs
                    .quarantined_until
                    .as_ref()
                    .ok_or("Nansen cannot treat anyone here")?;
                if patients
                    .iter()
                    .any(|p| p.agent_id == target && p.until_tick.is_some_and(|t| t > obs.tick))
                {
                    return Err(format!("{name} is already being treated"));
                }
                if own.current_zone != info.outpost.zone_id {
                    match self.travel(obs, info, own.current_zone, info.outpost.zone_id) {
                        Err(reason) if reason == NO_ROUTE => {
                            self.phase = WAITING;
                            return Ok(None);
                        }
                        step => Some(step?),
                    }
                } else if offers
                    .can_quarantine
                    .as_ref()
                    .is_some_and(|q| q.targets.contains(&target))
                {
                    Some(Action::Quarantine { target })
                } else {
                    return Err(format!("{name} cannot be treated now"));
                }
            }
            Task::Open(id) => {
                let control = offers
                    .can_interact
                    .iter()
                    .find(|c| c.interaction_id == id)
                    .ok_or("Nobody can see that control")?;
                if own.current_zone != control.zone_id {
                    Some(self.travel(obs, info, own.current_zone, control.zone_id)?)
                } else if control.available {
                    Some(Action::Interact { interaction_id: id })
                } else {
                    let why = control.unavailable_reason.clone();
                    return Err(why.unwrap_or_else(|| "The control can't be used now".into()));
                }
            }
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
                lane,
                raw,
                good,
                field,
            } => {
                let empty = own.inventory.iter().any(|s| s.item_type.is_none());
                let loaded = cargo(own, raw).is_some() || cargo(own, good).is_some();
                let home = own.current_zone == info.outpost.zone_id;
                if home
                    && !self.hasty
                    && let Some(action) = tidy(obs, own, raw, good, self.hold)
                {
                    self.tidying = matches!(action, Action::Deposit { .. });
                    return self.issue(action, obs.tick);
                }
                self.tidying = false;
                // On Conflicting reports only Fourier makes deliveries while
                // working the bench. Keep the cargo if Fourier has no room.
                let to_fourier = self.take_all;
                if home
                    && to_fourier
                    && cargo(own, raw).is_some()
                    && lane != "filtration"
                    && !owed(obs, good)
                    && reserve(obs, lane).0 > 25.
                {
                    self.phase = "holding for filters";
                    return Ok(None);
                }
                if (home || !to_fourier)
                    && let Some(action) = self.hand_over(obs, own, raw)
                {
                    return self.issue(action, obs.tick);
                }
                if home && to_fourier && cargo(own, raw).is_some() {
                    self.phase = "waiting to hand over";
                    return Ok(None);
                }
                if self.repeat
                    && self.trips > 0
                    && home
                    && !loaded
                    && !needed(obs, lane, good)
                    && !(self.hold.is_some() && owed(obs, good))
                {
                    self.phase = FULL;
                    return Ok(None);
                }
                if self.fill
                    && !self.packed
                    && !home
                    && loaded
                    && empty
                    && self
                        .most
                        .is_none_or(|most| self.given + carried(own, raw, good) < most)
                    && let Some(node) = offers
                        .can_gather
                        .iter()
                        .find(|g| g.resource_type == raw && g.estimated_quantity >= 1.)
                {
                    return self.issue(
                        Action::Gather {
                            resource_node: node.node_id,
                        },
                        obs.tick,
                    );
                }
                self.part |= self.fill
                    && !home
                    && loaded
                    && empty
                    && self
                        .most
                        .is_none_or(|most| self.given + carried(own, raw, good) < most)
                    && obs
                        .visible_resources
                        .iter()
                        .any(|n| n.resource_type == raw && n.zone_id == Some(own.current_zone));
                // A finished stack must not send a mixed pack home while
                // there is still raw cargo to process at this bench.
                if !home
                    && !self.homebound
                    && cargo(own, raw).is_some()
                    && stations(obs, info).any(|(_, zone)| zone == own.current_zone)
                {
                    return self.make_item(obs, info, own, Some(raw), false);
                }
                if let Some(site) = field {
                    let destination = if loaded {
                        // Stop at Moss Hollow on the return leg to work the
                        // bench. A direct move to Nansen passes it without stopping.
                        station(obs, info)
                            .filter(|_| {
                                !self.homebound
                                    && own.current_zone == super::basin::MELTWATER
                                    && cargo(own, raw).is_some()
                            })
                            .unwrap_or(info.outpost.zone_id)
                    } else {
                        site
                    };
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
                        let deposit = deliver(obs, good, slot, self.hold);
                        Some(deposit.ok_or("Nansen cannot accept this cargo")?)
                    }
                } else {
                    return self.make_item(obs, info, own, Some(raw), false);
                }
            }
            Task::Station(site) => {
                let built = stations(obs, info).any(|(_, zone)| zone == site);
                if built {
                    return self.finish();
                }
                let plan = offers
                    .can_build
                    .as_ref()
                    .and_then(|b| {
                        b.buildable
                            .iter()
                            .find(|r| r.structure_type == "FieldStation" && r.unlocked)
                    })
                    .ok_or("A field station is unavailable")?;
                if !plan.can_afford
                    && cargo(own, "GeothermalOre").is_none()
                    && let Some(source) = self.site.filter(|s| *s != own.current_zone)
                {
                    let target = info
                        .zones
                        .iter()
                        .find(|z| z.zone_id == source)
                        .ok_or(NO_SOURCE)?
                        .position;
                    return self.issue(Action::Move { target }, obs.tick);
                }
                if !plan.can_afford {
                    return self.make_item(obs, info, own, Some("GeothermalOre"), true);
                }
                if own.current_zone != site {
                    Some(self.travel(obs, info, own.current_zone, site)?)
                } else {
                    Some(Action::Build {
                        structure_type: StructureType::FieldStation,
                        position: own.position,
                    })
                }
            }
            Task::Bench(site) => return self.work_bench(obs, info, own, site),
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
                self.mark_relay(obs);
                let site = self.site.unwrap_or(own.current_zone);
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

    /// Whether the last handoff ended the trip: at Nansen once the pack is
    /// empty, or out at a field station once the trip's loads are dug.
    fn handed_in(&self, own: &SelfState, info: &EpisodeInfo) -> bool {
        let Task::Supply { raw, good, .. } = self.task else {
            return false;
        };
        let loads = match self.most {
            _ if !self.fill => 1,
            Some(most) => most,
            None => own.inventory.len(),
        };
        let empty = cargo(own, raw).is_none() && cargo(own, good).is_none();
        empty && (own.current_zone == info.outpost.zone_id || self.given >= loads)
    }

    /// A trip is in. A repeating order sets out again.
    fn trip_in(&mut self) -> Result<Option<Action>, String> {
        self.trips += 1;
        self.given = 0;
        self.packed = false;
        self.part = false;
        self.most = self.later.take().unwrap_or(self.most);
        if !self.repeat || self.last {
            return self.finish();
        }
        Ok(None)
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
            Action::Quarantine { .. } => "starting treatment",
            Action::GiveRaw { .. } => "handing over",
            Action::Interact { .. } => "opening the trail",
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
        let (_, hop) = path(obs, info, start, destination).ok_or(NO_ROUTE)?;
        let hop = match self.snow_route {
            SnowRoute::Auto => self.around(obs, info, start, destination).unwrap_or(hop),
            SnowRoute::Wait => {
                // The path finder already excludes a closed direct trail. Wait
                // here if that trail is due to reopen instead of taking its spur.
                let direct = trail(info, start, destination);
                let shut = self.forecast.iter().flatten().any(|&(id, at, until)| {
                    Some(id) == direct
                        && (at..until).contains(&obs.tick)
                        && obs
                            .visible_routes
                            .iter()
                            .any(|r| r.route_id == id && !r.traversable)
                });
                if shut || self.caught(obs, info, start, destination) {
                    return Err(SNOW.into());
                }
                hop
            }
            SnowRoute::Detour if self.caught(obs, info, start, destination) => {
                self.around(obs, info, start, destination).ok_or(SNOW)?
            }
            SnowRoute::Detour => hop,
        };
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

    /// Give a raw load to someone at the bench beside this scientist.
    fn hand_over(&mut self, obs: &Observation, own: &SelfState, raw: &str) -> Option<Action> {
        let slot = cargo(own, raw)?;
        let offers = &obs.available_actions.can_give_raw;
        let refused =
            |id: u32| (self.turned_down.iter()).any(|&(who, until)| who == id && obs.tick < until);
        let target = self.hands.iter().copied().find(|&id| {
            !refused(id)
                && (offers.iter())
                    .any(|t| t.agent_id == id && t.raw_inventory_slots.contains(&slot))
        })?;
        self.turned_down.retain(|(who, _)| *who != target);
        self.turned_down.push((target, 0));
        Some(Action::GiveRaw {
            target,
            slot: slot as usize,
        })
    }

    fn work_bench(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
        own: &SelfState,
        site: Option<u32>,
    ) -> Result<Option<Action>, String> {
        const RAW: [&str; 3] = ["GeothermalOre", "CryoCrystal", "XenofloraSample"];
        const GOODS: [&str; 3] = ["HeatCell", "FuelRod", "FilterCompound"];
        let home = info.outpost.zone_id;
        let here = own.current_zone;
        let place = site.unwrap_or(home);
        let offers = &obs.available_actions;
        // When one person works the entire bench, leave room for new
        // loads and prioritize the longest shipment unless a gauge is low.
        if self.take_all && here == home {
            for name in GOODS {
                if let Some(slot) = cargo(own, name)
                    && let Some(action) = deliver(obs, name, slot, None)
                {
                    return self.issue(action, obs.tick);
                }
            }
        }
        let mut raw_order = RAW;
        if self.take_all {
            let levels = ["thermal", "power", "biofilter"].map(|lane| reserve(obs, lane).0);
            let low = (0..3)
                .min_by(|&a, &b| levels[a].total_cmp(&levels[b]))
                .unwrap();
            raw_order.swap(0, if levels[low] < 18. { low } else { 2 });
        }
        let raw = raw_order.into_iter().find_map(|name| cargo(own, name));
        if let Some(slot) = raw {
            self.busy_at = obs.tick;
            let ready = |p: &ProcessTarget| process(p, slot, false);
            if let Some(action) = offers.can_process.iter().find_map(ready) {
                return self.issue(action, obs.tick);
            }
            if here == place || here == home {
                self.phase = "waiting for a station";
                return Ok(None);
            }
        }
        let good = GOODS.into_iter().find_map(|name| cargo(own, name));
        if let Some(slot) = good {
            if here == home {
                let outpost = (offers.can_deposit.iter())
                    .find(|d| {
                        d.target_type == "outpost" && d.depositable_inventory_slots.contains(&slot)
                    })
                    .ok_or("Nansen cannot accept this cargo")?;
                return self.issue(
                    Action::Deposit {
                        target: outpost.target_id,
                        slot: slot as usize,
                    },
                    obs.tick,
                );
            }
            let full = own.inventory.iter().all(|s| s.item_type.is_some());
            if raw.is_none() && (full || obs.tick >= self.busy_at + BENCH_IDLE) {
                return self.walk(obs, info, here, home);
            }
        }
        if here != place {
            self.busy_at = obs.tick;
            return self.walk(obs, info, here, place);
        }
        self.phase = AT_BENCH;
        Ok(None)
    }

    /// Set out, or wait here while no trail is open or one is about to shut.
    fn walk(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
        from: u32,
        to: u32,
    ) -> Result<Option<Action>, String> {
        if self.caught(obs, info, from, to) && self.around(obs, info, from, to).is_none() {
            self.phase = WAITING;
            return Ok(None);
        }
        match self.travel(obs, info, from, to) {
            Err(reason) if reason == NO_ROUTE => {
                self.phase = WAITING;
                Ok(None)
            }
            step => self.issue(step?, obs.tick),
        }
    }

    /// The next stop on another way there, when snow would catch this scientist
    /// on the shortest one and the other gets them there sooner.
    fn around(&self, obs: &Observation, info: &EpisodeInfo, from: u32, to: u32) -> Option<u32> {
        if self.direct {
            return None;
        }
        let (whole, hop) = path(obs, info, from, to)?;
        let (walk, _) = path(obs, info, from, hop)?;
        let trail = trail(info, from, hop)?;
        let &(_, shut, open) = (self.forecast.iter().flatten())
            .find(|&&(id, shut, _)| id == trail && obs.tick < shut && shut < obs.tick + walk)?;
        let (other, hop) = path_without(obs, info, from, to, Some(trail))?;
        (self.snow_route == SnowRoute::Detour || other < whole + (open - shut)).then_some(hop)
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
            // A field station here saves carrying raw goods home. Building
            // material is made at Nansen.
            let bench = !self.homebound
                && !material
                && stations(obs, info).any(|(_, zone)| zone == own.current_zone);
            if own.current_zone != info.outpost.zone_id && !bench {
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
            if bench {
                self.phase = "waiting for a station";
                return Ok(None);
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
        // From a distance the last piece of obsidian can read a little under
        // one. Other deposits grow back, so nobody sets out for part of a load.
        let least = if raw == Some("obsidian") { 0.5 } else { 1. };
        let sources = || {
            obs.visible_resources.iter().filter(|n| {
                n.accessible && n.estimated_quantity >= least && accepts(&n.resource_type)
            })
        };
        let destination = sources()
            .filter_map(|n| {
                let target = n.zone_id?;
                let action = self.travel(obs, info, own.current_zone, target);
                if action.as_ref().is_err_and(|reason| reason != SNOW) {
                    return None;
                }
                let cost = if self.classic {
                    (n.position.x - own.position.x).hypot(n.position.y - own.position.y)
                } else {
                    round_trip(obs, info, own.current_zone, n)? as f32
                };
                Some((cost, n.node_id, action, target))
            })
            .min_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)))
            .ok_or(if sources().next().is_some() {
                NO_ROUTE
            } else {
                NO_SOURCE
            })?;
        if self.snow_route == SnowRoute::Auto
            && self.repeat
            && self.caught(obs, info, own.current_zone, destination.3)
        {
            self.phase = if self.water { WATER } else { SNOW };
            return Ok(None);
        }
        self.issue(destination.2?, obs.tick)
    }
}

/// Ticks out to a source and home, with a full gather if it is in use.
fn round_trip(
    obs: &Observation,
    info: &EpisodeInfo,
    from: u32,
    node: &thaw_protocol::VisibleResource,
) -> Option<u64> {
    let zone = node.zone_id?;
    let outbound = path(obs, info, from, zone)?.0;
    let inbound = path(obs, info, zone, info.outpost.zone_id)?.0;
    let wait = u64::from(node.being_gathered_by.is_some()) * u64::from(info.params.gather_duration);
    Some(outbound + inbound + wait)
}

/// The site a supply order given now would gather at, by reserve.
pub(super) fn sites(
    obs: &Observation,
    info: &EpisodeInfo,
    samples: Option<u32>,
) -> Vec<(&'static str, String)> {
    let Some(own) = obs.self_state.as_ref() else {
        return Vec::new();
    };
    let site = |raw: &str| {
        if let Some(samples) = samples {
            return Some(basin_site(raw, samples));
        }
        let here = |g: &&thaw_protocol::GatherTarget| g.resource_type == raw;
        if own.current_zone != info.outpost.zone_id
            && obs.available_actions.can_gather.iter().any(|g| here(&g))
        {
            return Some(own.current_zone);
        }
        obs.visible_resources
            .iter()
            .filter(|n| n.accessible && n.estimated_quantity >= 1. && n.resource_type == raw)
            .filter_map(|n| Some((round_trip(obs, info, own.current_zone, n)?, n.node_id, n)))
            .min_by_key(|(cost, id, _)| (*cost, *id))
            .and_then(|(.., n)| n.zone_id)
    };
    [
        ("thermal", "GeothermalOre"),
        ("power", "CryoCrystal"),
        ("biofilter", "XenofloraSample"),
        ("ice", "moon_ice"),
    ]
    .into_iter()
    .filter_map(|(lane, raw)| {
        let id = site(raw)?;
        let zone = info.zones.iter().find(|z| z.zone_id == id)?;
        Some((lane, zone.name.clone()?))
    })
    .collect()
}

fn basin_site(raw: &str, samples: u32) -> u32 {
    match raw {
        "GeothermalOre" => super::basin::RIME,
        "CryoCrystal" => super::basin::GLASS,
        _ => samples,
    }
}

/// Whether the trail underfoot is flooded. Snow clears by itself and a flood
/// may not, so nobody waits for one.
fn flooded(obs: &Observation) -> bool {
    let id = obs.self_state.as_ref().and_then(|o| o.location.route_id);
    obs.visible_routes
        .iter()
        .any(|r| Some(r.route_id) == id && !r.traversable && r.terrain == "flooded")
}

/// Anyone stopped partway along a trail can only go on to its end, so any
/// move sends them there. None while the trail is shut.
pub(super) fn walk_on(obs: &Observation, info: &EpisodeInfo) -> Option<Action> {
    let own = obs.self_state.as_ref()?;
    let id = own.location.route_id?;
    let open = |r: &&thaw_protocol::VisibleRoute| r.route_id == id && r.traversable;
    obs.visible_routes.iter().find(open)?;
    let route = info.routes.iter().find(|r| r.route_id == id)?;
    let end = if route.zone_a == own.current_zone {
        route.zone_b
    } else {
        route.zone_a
    };
    let target = info.zones.iter().find(|z| z.zone_id == end)?.position;
    Some(Action::Move { target })
}

/// Energy comes back only at the station, and an exhausted scientist can
/// still walk there slowly.
pub(super) fn limp_home(obs: &Observation, info: &EpisodeInfo) -> Option<Action> {
    let own = obs.self_state.as_ref()?;
    let (here, home) = (own.location.zone_id?, info.outpost.zone_id);
    let acting = obs
        .last_action_outcome
        .as_ref()
        .is_some_and(|o| matches!(o.result.as_str(), "pending" | "started"));
    if !own.is_exhausted || here == home || acting {
        return None;
    }
    let (_, hop) = path(obs, info, here, home)?;
    let target = info.zones.iter().find(|z| z.zone_id == hop)?.position;
    Some(Action::Move { target })
}

/// How full a supply lane's reserve is and how much it holds, as this
/// scientist reads the station's gauges.
pub(super) fn reserve(obs: &Observation, lane: &str) -> (f32, f32) {
    let base = &obs.base_status;
    let system = match lane {
        "heat" | "thermal" => &base.thermal,
        "power" => &base.power,
        _ => &base.biofilter,
    };
    (system.buffer, system.buffer_max)
}

/// A load fits the reserve, or the mission still counts this item.
pub(super) fn needed(obs: &Observation, lane: &str, good: &str) -> bool {
    // Nothing but the transport takes it.
    if lane == ICE {
        return owed(obs, good);
    }
    let (level, max) = reserve(obs, lane);
    max - level >= LOAD
        || obs
            .scenario_item_progress
            .iter()
            .flatten()
            .any(|g| g.item.observation_id() == good && g.delivered < g.required)
}

/// Whether the transport still wants this.
fn owed(obs: &Observation, good: &str) -> bool {
    obs.base_status.extraction_depot.as_ref().is_some_and(|d| {
        let want = match good {
            "HeatCell" => &d.heat_cells,
            "FuelRod" => &d.fuel_rods,
            "FilterCompound" => &d.filter_compound,
            _ => {
                let goals = obs.scenario_item_progress.iter().flatten();
                let mut goals = goals.filter(|g| g.item.observation_id() == good);
                return goals.any(|g| g.delivered < g.required);
            }
        };
        want.stored < want.required
    })
}

/// Put a finished load in the hold or in its reserve.
fn deliver(obs: &Observation, good: &str, slot: u32, hold: Option<f32>) -> Option<Action> {
    let lane = match good {
        "HeatCell" => "heat",
        "FuelRod" => "power",
        _ => "filtration",
    };
    let (level, max) = reserve(obs, lane);
    let ship =
        good == "frostglass" || hold.is_some_and(|share| level >= share * max && owed(obs, good));
    let target = if ship { "extraction_depot" } else { "outpost" };
    let target = obs
        .available_actions
        .can_deposit
        .iter()
        .find(|d| d.target_type == target && d.depositable_inventory_slots.contains(&slot))?;
    Some(Action::Deposit {
        target: target.target_id,
        slot: slot as usize,
    })
}

fn carried(own: &SelfState, raw: &str, good: &str) -> usize {
    own.inventory
        .iter()
        .filter(|s| {
            s.item_type
                .as_deref()
                .is_some_and(|i| i == raw || i == good)
        })
        .count()
}

/// The next step in delivering supplies left in the pack by another order.
/// Whatever Nansen can't take right now stays in the pack.
fn tidy(
    obs: &Observation,
    own: &SelfState,
    raw: &str,
    good: &str,
    hold: Option<f32>,
) -> Option<Action> {
    let offers = &obs.available_actions;
    let other = |names: [&'static str; 4], mine: &str| {
        let slots = own.inventory.iter().filter_map(move |s| {
            let name = names.iter().find(|n| s.item_type.as_deref() == Some(n))?;
            Some((*name, s.slot_index))
        });
        let mine = mine.to_string();
        slots.filter(move |(name, _)| *name != mine)
    };
    let bring = |(name, slot): (&str, u32)| deliver(obs, name, slot, hold);
    let refine = |(_, slot): (&str, u32)| {
        let mut stations = offers.can_process.iter();
        stations.find_map(|p| process(p, slot, false))
    };
    other(
        ["HeatCell", "FuelRod", "FilterCompound", "frostglass"],
        good,
    )
    .find_map(bring)
    .or_else(|| {
        other(
            [
                "GeothermalOre",
                "CryoCrystal",
                "XenofloraSample",
                "moon_ice",
            ],
            raw,
        )
        .find_map(refine)
    })
}

/// The site with a working field station.
pub(super) fn station(obs: &Observation, info: &EpisodeInfo) -> Option<u32> {
    stations(obs, info).next().map(|(_, zone)| zone)
}

/// The working field stations in sight, and the site each stands on.
fn stations<'a>(
    obs: &'a Observation,
    info: &'a EpisodeInfo,
) -> impl Iterator<Item = (u32, u32)> + 'a {
    (obs.visible_structures.iter())
        .filter(|s| s.operational && s.structure_type == "FieldStation")
        .filter_map(|s| {
            let near = |z: &&thaw_protocol::ZoneInfo| {
                (z.position.x - s.position.x).hypot(z.position.y - s.position.y) <= SITE_RADIUS
            };
            Some((s.structure_id, info.zones.iter().find(near)?.zone_id))
        })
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
                    "obsidian_to_ceramic" | "silica_to_glass" | "moon_ice_to_frostglass"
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

/// The supply runs that snow stops: the lane, and the fewest loads whose trip
/// it would catch on the trail for someone leaving Nansen now. 0 loads means
/// the trail is shut already.
pub(super) fn cut_off(
    obs: &Observation,
    info: &EpisodeInfo,
    closures: &[(u32, u64, u64)],
) -> Vec<(&'static str, usize)> {
    let runs = snowed_runs(obs, info, closures);
    runs.into_iter().map(|(lane, n, ..)| (lane, n)).collect()
}

/// The runs in `cut_off` that come home another way sooner than the trail
/// opens again, with the first stop on it.
pub(super) fn rounds(
    obs: &Observation,
    info: &EpisodeInfo,
    closures: &[(u32, u64, u64)],
) -> Vec<(&'static str, u32)> {
    let runs = snowed_runs(obs, info, closures);
    runs.into_iter()
        .filter_map(|(lane, _, _, round)| Some((lane, round?)))
        .collect()
}

/// The reserves whose next repeating trip can set out before the snow. One that
/// can't waits at Nansen instead.
pub(super) fn sets_out(
    obs: &Observation,
    info: &EpisodeInfo,
    closures: &[(u32, u64, u64)],
) -> Vec<&'static str> {
    let home = walk_left(obs, info).unwrap_or(0) as i64;
    let runs = snowed_runs(obs, info, closures);
    let in_time = runs.into_iter().filter(|(_, _, spare, _)| *spare >= home);
    in_time.map(|(lane, ..)| lane).collect()
}

/// `cut_off`, with how many ticks someone at Nansen can wait and still walk
/// out before the trail shuts, and the way round it.
fn snowed_runs(
    obs: &Observation,
    info: &EpisodeInfo,
    closures: &[(u32, u64, u64)],
) -> Vec<(&'static str, usize, i64, Option<u32>)> {
    let lanes = [
        ("thermal", "GeothermalOre"),
        ("power", "CryoCrystal"),
        ("biofilter", "XenofloraSample"),
        ("ice", "moon_ice"),
    ];
    let home = info.outpost.zone_id;
    let slots = obs.self_state.as_ref().map_or(1, |o| o.inventory.len());
    let shut_now = closures
        .iter()
        .any(|&(_, shut, open)| (shut..open).contains(&obs.tick));
    let caught = |raw: &str| {
        let sites = || {
            obs.visible_resources
                .iter()
                .filter(|n| n.accessible && n.estimated_quantity >= 1. && n.resource_type == raw)
                .filter_map(|n| n.zone_id)
        };
        let Some((walk, hop)) = sites().filter_map(|z| path(obs, info, home, z)).min() else {
            // A trail nobody has opened yet is shut as well.
            let gated = info.routes.iter().any(|r| r.interaction_gate);
            return ((shut_now || gated) && sites().next().is_some()).then_some((0, 0, None));
        };
        let ends = [(home, hop), (hop, home)];
        let trail = info
            .routes
            .iter()
            .find(|r| ends.contains(&(r.zone_a, r.zone_b)))?
            .route_id;
        let (shut, open) = closures
            .iter()
            .filter(|&&(route, shut, _)| route == trail && obs.tick < shut)
            .map(|&(_, shut, open)| (shut, open))
            .min()?;
        let fewest = (1..=slots).find(|n| {
            obs.tick + 2 * walk + *n as u64 * u64::from(info.params.gather_duration) > shut
        })?;
        // As `around` decides it, from the far end of the trail.
        let round = path(obs, info, hop, home).and_then(|(whole, _)| {
            let (other, by) = path_without(obs, info, hop, home, Some(trail))?;
            (other < whole + (open - shut)).then_some(by)
        });
        Some((fewest, shut as i64 - (obs.tick + walk) as i64, round))
    };
    lanes
        .into_iter()
        .filter_map(|(lane, raw)| caught(raw).map(|(n, spare, round)| (lane, n, spare, round)))
        .collect()
}

/// Ticks until this scientist reaches the end of the trail they are on, at
/// the pace the trail allows now. None at a site, on a shut trail, or where
/// a slowdown would end before they arrive.
pub(super) fn walk_left(obs: &Observation, info: &EpisodeInfo) -> Option<u64> {
    let own = obs.self_state.as_ref()?;
    let (id, done) = (own.location.route_id?, own.location.progress?);
    let route = info.routes.iter().find(|r| r.route_id == id)?;
    let trail = obs.visible_routes.iter().find(|r| r.route_id == id)?;
    let speed = obs.own_movement_speed.unwrap_or(info.params.movement_speed)
        * trail.movement_speed_multiplier.unwrap_or(1.);
    if !trail.traversable || speed <= 0. {
        return None;
    }
    let ticks = (route.length * (1. - done) / speed).ceil() as u64;
    let steady = trail
        .slowdown_ends_at_tick
        .is_none_or(|end| obs.tick + ticks <= end);
    steady.then_some(ticks)
}

/// For someone at a site whose trail home snow will shut: how many ticks they
/// can still stay and beat it, or less than 0 if it's too late.
pub(super) fn leave_by(
    obs: &Observation,
    info: &EpisodeInfo,
    closures: &[(u32, u64, u64)],
) -> Option<i64> {
    let home = info.outpost.zone_id;
    let zone = obs.self_state.as_ref()?.location.zone_id?;
    let (_, hop) = path(obs, info, zone, home).filter(|_| zone != home)?;
    let (walk, _) = path(obs, info, zone, hop)?;
    let ends = [(zone, hop), (hop, zone)];
    let trail = info
        .routes
        .iter()
        .find(|r| ends.contains(&(r.zone_a, r.zone_b)))?;
    let shut = closures
        .iter()
        .filter(|&&(route, shut, _)| route == trail.route_id && obs.tick < shut)
        .map(|&(_, shut, _)| shut)
        .min()?;
    Some(shut as i64 - (obs.tick + walk) as i64)
}

/// Travel time in ticks and the next stop. Replan at each arrival. Public
/// lengths alone never grant access to a route outside the scientist's view.
pub(super) fn path(
    obs: &Observation,
    info: &EpisodeInfo,
    start: u32,
    destination: u32,
) -> Option<(u64, u32)> {
    path_without(obs, info, start, destination, None)
}

/// The trail between two neighboring sites.
fn trail(info: &EpisodeInfo, a: u32, b: u32) -> Option<u32> {
    let ends = [(a, b), (b, a)];
    (info.routes.iter())
        .find(|r| ends.contains(&(r.zone_a, r.zone_b)))
        .map(|r| r.route_id)
}

/// The other way home from a site whose trail home snow will shut: the next
/// stop on it.
pub(super) fn way_round(obs: &Observation, info: &EpisodeInfo) -> Option<u32> {
    let home = info.outpost.zone_id;
    let zone = obs.self_state.as_ref()?.location.zone_id?;
    let (_, hop) = path(obs, info, zone, home).filter(|_| zone != home)?;
    let trail = trail(info, zone, hop)?;
    path_without(obs, info, zone, home, Some(trail)).map(|(_, hop)| hop)
}

/// The same, leaving one trail out.
fn path_without(
    obs: &Observation,
    info: &EpisodeInfo,
    start: u32,
    destination: u32,
    without: Option<u32>,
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
        let open_trails =
            (obs.visible_routes.iter()).filter(|r| r.traversable && Some(r.route_id) != without);
        for r in open_trails {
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
    Err(NO_ROUTE.into())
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

    const EXPOSED: &str = include_str!("../../../episodes/exposure_treatment_1x_dev.toml");

    #[test]
    fn a_treat_order_walks_home_and_treats_the_named_scientist() {
        let mut game = LocalGame::new(EXPOSED, None).unwrap();
        let home = game.metadata().outpost.zone_id;
        let mut obs = game.observations()[0].clone();
        let out = obs
            .visible_routes
            .iter()
            .find_map(|r| match r.zone_a == home {
                true => r.traversable.then_some(r.zone_b),
                false => (r.zone_b == home && r.traversable).then_some(r.zone_a),
            });
        let site = game
            .metadata()
            .zones
            .iter()
            .find(|z| Some(z.zone_id) == out);
        let target = site.unwrap().position;
        game.step(vec![(0, Action::Move { target })]).unwrap();
        let away = |obs: &Observation| {
            let own = obs.self_state.as_ref().unwrap();
            own.current_zone == home || own.location.zone_id.is_none()
        };
        while away(&game.observations()[0]) {
            assert!(game.tick() < 400, "Fourier never got out");
            game.step(vec![]).unwrap();
        }
        let mut order = Order::new(&json!({"kind":"treat","target":1}), game.tick()).unwrap();
        assert_eq!(order.status(0).description, "Treat Kepler");

        // A closed trail holds the order. It does not end it.
        obs = game.observations()[0].clone();
        obs.visible_routes
            .iter_mut()
            .for_each(|r| r.traversable = false);
        assert!(order.step(&obs, game.metadata()).unwrap().is_none());
        assert_eq!(order.status(0).phase, "waiting for an open route");

        while !order.finished() {
            assert!(game.tick() < 640, "{}", order.status(0).phase);
            let action = order
                .step(&game.observations()[0], game.metadata())
                .unwrap();
            game.step(action.map(|a| (0, a)).into_iter().collect())
                .unwrap();
        }
        let patients = game.observations()[0].quarantined_until.clone().unwrap();
        assert!(
            patients
                .iter()
                .any(|p| p.agent_id == 1 && p.until_tick.is_some())
        );
        let again = Order::new(&json!({"kind":"treat","target":1}), game.tick())
            .unwrap()
            .step(&game.observations()[0], game.metadata());
        assert_eq!(again.unwrap_err(), "Kepler is already being treated");
    }

    /// A map with samples at 135, where loads can change hands.
    fn benches() -> LocalGame {
        let text = include_str!("../../missions/living_colony.toml");
        let text = text.replace("[params]\n", "[params]\ndirect_raw_handoff = true\n");
        LocalGame::new(&text, None).unwrap()
    }

    /// Play these orders until the first one ends.
    fn play(game: &mut LocalGame, orders: &mut [(u32, Order)], limit: u64) {
        while !orders[0].1.finished() {
            assert!(game.tick() < limit, "{}", orders[0].1.status(0).phase);
            step(game, orders);
        }
    }

    fn step(game: &mut LocalGame, orders: &mut [(u32, Order)]) {
        let mut batch = Vec::new();
        for (k, order) in orders.iter_mut() {
            let obs = &game.observations()[*k as usize];
            let action = order.step(obs, game.metadata()).unwrap();
            batch.extend(action.map(|a| (*k, a)));
        }
        game.step(batch).unwrap();
    }

    fn filters_in(game: &LocalGame) -> u32 {
        let goals = game.observations()[0].scenario_item_progress.iter();
        goals.flatten().map(|g| g.delivered).sum()
    }

    fn holds(game: &LocalGame, id: usize, item: &str) -> usize {
        let own = game.observations()[id].self_state.as_ref().unwrap();
        let slots = own.inventory.iter();
        slots
            .filter(|s| s.item_type.as_deref() == Some(item))
            .count()
    }

    #[test]
    fn a_handoff_ends_the_trip_at_nansen_and_the_bench_delivers_it() {
        let mut game = benches();
        let args =
            json!({"kind":"supply_trip","lane":"biofilter","fill":true,"loads":2,"hand":[2]});
        let mut orders = [
            (0, Order::new(&args, 0).unwrap()),
            (2, Order::new(&json!({"kind":"work_bench"}), 0).unwrap()),
        ];
        play(&mut game, &mut orders, 400);
        assert_eq!(holds(&game, 2, "XenofloraSample"), 2);
        assert_eq!(filters_in(&game), 0);
        // Fourier is free at once. Margulis does the rest.
        while filters_in(&game) == 0 {
            assert!(game.tick() < 800, "{}", orders[1].1.status(2).phase);
            let step = orders[1].1.step(&game.observations()[2], game.metadata());
            let action = step.unwrap().map(|a| (2, a));
            game.step(action.into_iter().collect()).unwrap();
        }
    }

    #[test]
    fn a_field_station_goes_up_and_someone_works_it() {
        let mut game = benches();
        let build = Order::new(&json!({"kind":"build_station","zone":135}), 0).unwrap();
        assert_eq!(build.camp(&game.observations()[0]), None);
        // Margulis may arrive before there is anything to work at.
        let bench = Order::new(&json!({"kind":"work_bench","site":135}), 0).unwrap();
        let mut orders = [(0, build), (2, bench)];
        let mut camped = false;
        while !orders[0].1.finished() {
            assert!(game.tick() < 700, "{}", orders[0].1.status(0).phase);
            step(&mut game, &mut orders);
            // From the first piece of material until the station stands.
            let camp = orders[0].1.camp(&game.observations()[0]);
            assert!(!camped || camp == Some(135) || orders[0].1.finished());
            camped |= camp.is_some();
        }
        assert!(camped);
        let (obs, info) = (&game.observations()[0], game.metadata());
        assert_eq!(station(obs, info), Some(135));
        let args = json!({"kind":"supply_trip","lane":"biofilter","fill":true,"hand":[2]});
        orders[0].1 = Order::new(&args, game.tick()).unwrap();
        // A trip is a full pack, handed over load by load on the spot.
        play(&mut game, &mut orders, 1200);
        let own = game.observations()[0].self_state.as_ref().unwrap();
        assert_eq!(own.current_zone, 135);
        while filters_in(&game) == 0 {
            assert!(game.tick() < 1700, "{}", orders[1].1.status(2).phase);
            let step = orders[1].1.step(&game.observations()[2], game.metadata());
            let action = step.unwrap().map(|a| (2, a));
            game.step(action.into_iter().collect()).unwrap();
        }
    }

    #[test]
    fn a_supply_order_uses_the_field_station_except_in_older_saves() {
        let mut game = benches();
        let build = json!({"kind":"build_station","zone":135});
        let load = json!({"kind":"supply_trip","lane":"biofilter"});
        let mut orders = [(0, Order::new(&build, 0).unwrap())];
        play(&mut game, &mut orders, 700);
        orders[0].1 = Order::new(&load, game.tick()).unwrap();
        while holds(&game, 0, "XenofloraSample") == 0 {
            assert!(game.tick() < 900);
            step(&mut game, &mut orders);
        }
        let first = |old: bool| {
            let mut order = Order::new(&load, game.tick()).unwrap();
            if old {
                order.homebound();
            }
            let step = order.step(&game.observations()[0], game.metadata());
            step.unwrap().unwrap().action_type_str()
        };
        assert_eq!((first(false), first(true)), ("process", "move"));
    }

    #[test]
    fn every_load_uses_the_field_bench_before_the_trip_home() {
        let mut game = benches();
        let build = json!({"kind":"build_station","zone":135});
        let mut orders = [(0, Order::new(&build, 0).unwrap())];
        play(&mut game, &mut orders, 700);
        let load = json!({"kind":"supply_trip","lane":"biofilter","fill":true,"loads":3});
        orders[0].1 = Order::new(&load, game.tick()).unwrap();
        let mut processed = 0;
        while !orders[0].1.finished() {
            assert!(game.tick() < 1500);
            let obs = &game.observations()[0];
            let action = orders[0].1.step(obs, game.metadata()).unwrap();
            if matches!(action, Some(Action::Process { .. })) {
                assert_eq!(obs.self_state.as_ref().unwrap().current_zone, 135);
                processed += 1;
            }
            game.step(action.map(|a| (0, a)).into_iter().collect())
                .unwrap();
        }
        assert_eq!(processed, 3);
        assert!(filters_in(&game) > 0);
    }

    #[test]
    fn a_full_pack_sends_the_load_to_the_next_person() {
        let mut game = benches();
        let load = json!({"kind":"supply_trip","lane":"biofilter"});
        let mut fetch = Order::new(&load, 0).unwrap();
        let home = |game: &LocalGame| {
            let own = game.observations()[0].self_state.as_ref().unwrap();
            own.location.zone_id == Some(100)
        };
        while holds(&game, 0, "XenofloraSample") == 0 || !home(&game) {
            assert!(game.tick() < 400);
            let step = fetch.step(&game.observations()[0], game.metadata());
            let action = step.unwrap().map(|a| (0, a));
            game.step(action.into_iter().collect()).unwrap();
        }
        let args = json!({"kind":"supply_trip","lane":"biofilter","hand":[2,3]});
        let mut order = Order::new(&args, game.tick()).unwrap();
        let mut obs = game.observations()[0].clone();
        let mut given_to = |obs: &Observation| match order.step(obs, game.metadata()) {
            Ok(Some(Action::GiveRaw { target, .. })) => target,
            other => panic!("{other:?}"),
        };
        assert_eq!(given_to(&obs), 2);
        let outcome = obs.last_action_outcome.as_mut().unwrap();
        outcome.action_submitted.action_type = "give_raw".into();
        outcome.result = "failed".into();
        outcome.detail = Some("recipient inventory full".into());
        outcome.outcome_tick = obs.tick + 1;
        obs.tick += 1;
        assert_eq!(given_to(&obs), 3);
    }

    #[test]
    fn only_supply_orders_hand_over() {
        let order = |args: serde_json::Value| Order::new(&args, 0);
        assert!(order(json!({"kind":"work_bench","hand":[2]})).is_none());
        assert!(order(json!({"kind":"supply_trip","lane":"ice","hand":[2]})).is_none());
        assert!(
            order(json!({"kind":"supply_trip","lane":"power","hand":[2],"hold_above":0})).is_none()
        );
        assert!(order(json!({"kind":"supply_trip","lane":"power","hand":true})).is_none());
        assert!(order(json!({"kind":"build_station"})).is_none());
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
        let mut here = obs.clone();
        here.scenario_structure_progress = None;
        here.self_state.as_mut().unwrap().current_zone = 135;
        let mut queued = Order::new(&json!({"kind":"build_relay"}), custom.tick()).unwrap();
        queued.mark_relay(&here);
        queued.mark_relay(obs);
        assert_eq!(queued.site, Some(135));
        let obsidian = obs
            .available_actions
            .can_gather
            .iter()
            .find(|node| node.resource_type == "obsidian")
            .unwrap();
        assert!(matches!(action,Action::Gather{resource_node} if resource_node==obsidian.node_id));
    }

    #[test]
    fn a_supply_order_leaves_part_of_a_load_where_it_is() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[0].clone();
        let mut step = |left: f32| {
            for node in &mut obs.visible_resources {
                node.estimated_quantity = left;
            }
            supply("thermal").step(&obs, game.metadata())
        };
        assert!(matches!(step(1.), Ok(Some(Action::Move { .. }))));
        assert_eq!(step(0.9).unwrap_err(), NO_SOURCE);
    }

    fn line(lane: &str) -> Order {
        Order::new(
            &json!({"kind":"supply_trip","lane":lane,"repeat":true,"fill":true}),
            1,
        )
        .unwrap()
    }

    #[test]
    fn a_supply_line_fills_the_pack_empties_it_and_sets_out_again() {
        let mut game = LocalGame::new(FIRST, None).unwrap();
        let mut order = line("thermal");
        assert_eq!(order.status(0).description, "Supply heat until stopped");
        let mut sent = Vec::new();
        while sent.len() < 15 {
            assert!(game.tick() < 2000, "{sent:?}");
            let action = order
                .step(&game.observations()[0], game.metadata())
                .unwrap();
            if let Some(action) = &action {
                sent.push(action.action_type_str());
            }
            game.step(action.map(|a| (0, a)).into_iter().collect())
                .unwrap();
        }
        assert_eq!(
            sent,
            [
                "move", "gather", "gather", "gather", "gather", "move", "process", "deposit",
                "process", "deposit", "process", "deposit", "process", "deposit", "move"
            ]
        );
        assert!(!order.finished());
        for bad in [
            json!({"kind":"supply_trip","lane":"power","repeat":1}),
            json!({"kind":"maintain","repeat":true}),
        ] {
            assert!(Order::new(&bad, 1).is_none());
        }
    }

    /// First supply with a transport to load and old ice at the thermal site.
    fn transport() -> LocalGame {
        let text = FIRST
            .replace("mode = \"scenario\"", "mode = \"extraction\"")
            .replace(
                "resource_type = \"geothermal_ore\"",
                "resource_type = \"moon_ice\"",
            );
        let goals = text.find("[scenario]").unwrap();
        let tanks = text.find("[outpost.position]").unwrap();
        let text = [&text[..goals], &text[tanks..]].concat();
        let hold = "[extraction]\nextraction_tick = 2000\nrequired_heat_cells = 0\n\
                    required_fuel_rods = 40\nrequired_filter_compound = 0\n\
                    required_goods = { frostglass = 3 }\n";
        LocalGame::new(
            &format!("{text}\n{hold}"),
            Some(include_str!(
                "../../../thaw-sim/content/registry_custom_materials.toml"
            )),
        )
        .unwrap()
    }

    /// The places a repeating order puts its first loads.
    fn drops(lane: &str, hold: Option<u32>) -> Vec<u64> {
        let mut game = transport();
        let mut args = json!({"kind":"supply_trip","lane":lane,"repeat":true,"fill":true});
        if let Some(over) = hold {
            args["hold_above"] = over.into();
        }
        let mut order = Order::new(&args, 1).unwrap();
        let mut targets = Vec::new();
        while targets.len() < 3 {
            assert!(game.tick() < 1500, "{lane} {hold:?}: {targets:?}");
            let action = order
                .step(&game.observations()[0], game.metadata())
                .unwrap();
            if let Some(Action::Deposit { target, .. }) = &action {
                targets.push(*target);
            }
            game.step(action.map(|a| (0, a)).into_iter().collect())
                .unwrap();
        }
        targets
    }

    #[test]
    fn a_supply_line_loads_the_transport_while_its_reserve_is_high_enough() {
        let obs = transport().observations()[0].clone();
        let (level, max) = reserve(&obs, "power");
        let now = (100. * level / max) as u32;
        assert!((10..90).contains(&now), "{now}");
        assert_eq!(drops("power", None), [0, 0, 0]);
        assert_eq!(drops("power", Some(0)), [1, 1, 1]);
        assert_eq!(drops("power", Some(100)), [0, 0, 0]);
        // The first load lifts the reserve over the line and the rest ship.
        let mixed = drops("power", Some(now));
        assert!(mixed.contains(&0) && mixed.contains(&1), "{mixed:?}");
        // The hold wants no filters.
        assert_eq!(drops("biofilter", Some(0)), [0, 0, 0]);
    }

    #[test]
    fn moon_ice_becomes_frostglass_for_the_transport() {
        assert_eq!(drops("ice", None), [1, 1, 1]);
        let mut obs = transport().observations()[0].clone();
        assert!(needed(&obs, ICE, "frostglass"));
        for goal in obs.scenario_item_progress.iter_mut().flatten() {
            goal.delivered = goal.required;
        }
        assert!(!needed(&obs, ICE, "frostglass"));
        assert!(Order::new(&json!({"kind":"maintain","hold_above":50}), 1).is_none());
        let much = json!({"kind":"supply_trip","lane":"power","hold_above":101});
        assert!(Order::new(&much, 1).is_none());
    }

    #[test]
    fn a_load_count_sends_a_supply_line_home_early() {
        let mut game = LocalGame::new(FIRST, None).unwrap();
        let args = |loads: serde_json::Value| json!({"kind":"supply_trip","lane":"thermal","repeat":true,"fill":true,"loads":loads});
        let mut order = Order::new(&args(json!(2)), 1).unwrap();
        assert_eq!(order.status(0).description, "Supply heat, 2 loads a trip");
        let mut sent = Vec::new();
        while sent.len() < 12 {
            assert!(game.tick() < 2000, "{sent:?}");
            let action = order
                .step(&game.observations()[0], game.metadata())
                .unwrap();
            sent.extend(action.as_ref().map(|a| a.action_type_str()));
            game.step(action.map(|a| (0, a)).into_iter().collect())
                .unwrap();
        }
        assert_eq!(
            sent,
            [
                "move", "gather", "gather", "move", "process", "deposit", "process", "deposit",
                "move", "gather", "gather", "move"
            ]
        );
        for bad in [json!(0), json!(-1), json!("two")] {
            assert!(Order::new(&args(bad), 1).is_none());
        }
        // A count without a pack to fill means nothing.
        assert!(Order::new(&json!({"kind":"supply_trip","lane":"power","loads":2}), 1).is_none());
    }

    #[test]
    fn a_supply_order_can_wait_or_take_the_spur_before_snow() {
        let game =
            LocalGame::new(include_str!("../../missions/changing_habitat.toml"), None).unwrap();
        let info = game.metadata();
        let mut obs = game.observations()[0].clone();
        let mut order = line("thermal");
        let shut = obs.tick + 10;
        // A brief closure is normally quicker to wait out.
        order.foresee(&[(0, shut, shut + 5)]);
        assert_eq!(order.around(&obs, info, 100, 107), None);
        let choose = |route| {
            Order::new(
                &json!({"kind":"supply_trip", "lane":"thermal",
            "repeat":true, "snow_route":route}),
                0,
            )
            .unwrap()
        };
        order.set_loads(&choose("detour"), false);
        assert_eq!(order.around(&obs, info, 100, 107), Some(114));
        assert_eq!(order.around(&obs, info, 107, 100), Some(114));
        order.set_loads(&choose("wait"), false);
        assert_eq!(order.travel(&obs, info, 100, 107).unwrap_err(), SNOW);
        obs.tick = shut;
        let trail = obs
            .visible_routes
            .iter()
            .position(|r| r.route_id == 0)
            .unwrap();
        obs.visible_routes[trail].traversable = false;
        assert_eq!(order.travel(&obs, info, 107, 100).unwrap_err(), SNOW);
        obs.tick += 5;
        obs.visible_routes[trail].traversable = true;
        assert!(matches!(
            order.travel(&obs, info, 100, 107),
            Ok(Action::Move { .. })
        ));
        assert!(Order::new(&json!({"kind":"maintain", "snow_route":"wait"}), 0).is_none());
        assert!(
            Order::new(
                &json!({"kind":"supply_trip","lane":"power","snow_route":"unknown"}),
                0
            )
            .is_none()
        );
    }

    #[test]
    fn a_supply_line_waits_out_a_closed_trail_and_a_full_reserve() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let open = game.observations()[0].clone();
        let mut closed = open.clone();
        for route in &mut closed.visible_routes {
            route.traversable = false;
        }
        // A new order that cannot start says so. One underway waits.
        assert!(line("thermal").step(&closed, game.metadata()).is_err());
        let mut order = line("thermal");
        order.phase = "delivering";
        assert!(order.step(&closed, game.metadata()).unwrap().is_none());
        assert_eq!(order.status(0).phase, "waiting for an open route");
        assert!(order.step(&open, game.metadata()).unwrap().is_some());

        let mut full = open.clone();
        full.base_status.thermal.buffer = full.base_status.thermal.buffer_max;
        let mut order = line("thermal");
        order.trips = 1;
        // The mission still counts a heat cell, so the trip goes ahead.
        assert!(order.step(&full, game.metadata()).unwrap().is_some());
        for goal in full.scenario_item_progress.iter_mut().flatten() {
            goal.delivered = goal.required;
        }
        let mut order = line("thermal");
        order.trips = 1;
        assert!(order.step(&full, game.metadata()).unwrap().is_none());
        assert_eq!(order.status(0).phase, "waiting while the reserve is full");
    }

    #[test]
    fn repeated_refusals_stop_a_supply_line_with_the_reason() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[0].clone();
        let mut order = line("thermal");
        for refusal in 1..=MAX_REFUSALS {
            obs.tick += RETRY_TICKS;
            assert!(order.step(&obs, game.metadata()).unwrap().is_some());
            obs.tick += 1;
            let mut refused = obs.clone();
            refused.last_action_outcome = serde_json::from_value(json!({
                "action_submitted": {"action_type": "move", "target": null},
                "action_executed": {"action_type": "noop", "target": null},
                "result": "failed_precondition",
                "detail": "The trail is blocked",
                "outcome_tick": obs.tick,
            }))
            .unwrap();
            let result = order.step(&refused, game.metadata());
            if refusal < MAX_REFUSALS {
                assert!(result.unwrap().is_none());
                assert_eq!(order.status(0).phase, "waiting to try again");
            } else {
                assert_eq!(result.unwrap_err(), "The trail is blocked");
            }
        }
    }

    #[test]
    fn a_line_given_to_follow_another_waits_for_stock() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[0].clone();
        obs.visible_resources.clear();
        let start = |order: Order, rules| super::super::follow(&mut Some(order), rules).unwrap();
        let mut order = start(line("power"), super::super::crew::RULES);
        assert!(order.step(&obs, game.metadata()).unwrap().is_none());
        assert_eq!(order.status(0).phase, "waiting for supplies");
        // One given to an idle scientist says at once that there is nothing,
        // a single trip has nothing to wait with, and so did older saves.
        for mut order in [
            line("power"),
            start(supply("power"), super::super::crew::RULES),
            start(line("power"), super::super::crew::TAKE_TURNS),
        ] {
            let result = order.step(&obs, game.metadata());
            assert_eq!(result.unwrap_err(), NO_SOURCE);
        }
    }

    /// Two lines serve four people, so a full pack often finds both taken.
    #[test]
    fn a_busy_bench_never_ends_a_supply_order() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let own = game.observations()[0].self_state.clone().unwrap();
        for mut order in [line("thermal"), supply("thermal")] {
            for tick in 1..=u64::from(MAX_REFUSALS) * 3 {
                assert!(order.refused("process", tick, &own, BUSY.into()).is_none());
                assert_eq!(order.status(0).phase, "waiting for a station");
            }
        }
        let mut old = line("thermal");
        old.impatient();
        let stopped = (1..=MAX_REFUSALS)
            .find_map(|tick| old.refused("process", tick.into(), &own, BUSY.into()));
        assert_eq!(stopped.as_deref(), Some(BUSY));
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
