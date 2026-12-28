//! Companions who act on what reaches their own radio, on missions that open
//! the ping channel (docs/play/pings.md). Everything here comes from one
//! scientist's own observation: what they see, what they were told and how
//! tired they are. It knows nothing of who is corrupted, and a corrupted
//! companion runs the same rules as anyone.
use super::{
    Order,
    crew::supply_run,
    orders::{limp_home, needed, path, reserve, walk_on},
};
use std::collections::BTreeMap;
use thaw_protocol::{
    Action, EpisodeInfo, FaunaKind, Message, MessagePayload, MessageTarget, Observation, PingKind,
    SelfState,
};

/// How long news of an animal, or a call to gather, is worth acting on.
const NEWS: u64 = 600;
/// How long something to say waits for someone to be in range.
const HOLD: u64 = 240;
/// People this close stand together.
const PAIR: f32 = 30.;

/// Below this share of their energy, someone under a leviathan walks away.
const TIRED: f32 = 0.5;

const LANES: [(&str, &str, &str); 3] = [
    ("thermal", "GeothermalOre", "HeatCell"),
    ("power", "CryoCrystal", "FuelRod"),
    ("biofilter", "XenofloraSample", "FilterCompound"),
];

/// The mission offers pings, so its companions listen too.
pub(super) fn on(info: &EpisodeInfo) -> bool {
    let radio = &info.bandwidth_budget;
    radio.ping_cost.is_some()
        || radio
            .channels
            .as_ref()
            .is_some_and(|kinds| kinds.iter().any(|k| k == "Ping"))
}

/// One signal takes more than half of what anyone has, so nobody has a second.
/// The crew then holds it for the player's count, and keeps out from under a
/// leviathan at the station until called.
pub(super) fn counted(info: &EpisodeInfo) -> bool {
    on(info) && 2. * signal_cost(info) > info.max_energy
}

pub(super) fn signal_cost(info: &EpisodeInfo) -> f32 {
    info.params.base_repel_cost * info.params.repel_duration as f32
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Animal {
    Leviathan,
    /// Hunts people who stand still alone.
    Stalker,
}

/// What someone does about a leviathan over the station.
#[derive(Debug)]
pub(super) enum Shelter {
    /// Wait here for it to go.
    Stay,
    Leave(Action),
}

/// A place the crew was called to.
#[derive(Clone, Copy, Debug)]
struct Errand {
    zone: u32,
    from: u64,
    /// The leviathan they were called for has been there.
    met: bool,
}

#[derive(Clone, Debug)]
struct Word {
    payload: MessagePayload,
    to: MessageTarget,
    since: u64,
}

#[derive(Clone, Debug, Default)]
pub(super) struct Ear {
    /// Where an animal was last seen or reported, and when.
    animals: BTreeMap<u32, (Animal, u64)>,
    errand: Option<Errand>,
    outbox: Vec<Word>,
    signaled: bool,
    /// The player has given the count and this scientist has yet to answer it.
    count: bool,
}

/// What the radio and their own safety make a companion do this tick.
#[derive(Debug, Default)]
pub(super) struct Turn {
    pub say: Option<Action>,
    pub act: Option<Action>,
    /// They are not free for supply work.
    pub busy: bool,
}

fn has_leviathan(obs: &Observation, zone: u32) -> Option<bool> {
    obs.visible_zones
        .iter()
        .find(|z| z.zone_id == zone)
        .map(|z| z.has_leviathan)
}

fn company(obs: &Observation, own: &SelfState) -> usize {
    obs.visible_agents
        .iter()
        .filter(|a| (a.position.x - own.position.x).hypot(a.position.y - own.position.y) <= PAIR)
        .count()
}

impl Ear {
    pub(super) fn turn(&mut self, id: u32, obs: &Observation, info: &EpisodeInfo) -> Turn {
        let Some(own) = obs.self_state.as_ref() else {
            return Turn::default();
        };
        self.hear(id, obs, info);
        self.look(obs);
        let (act, busy) = self.choose(obs, info, own);
        Turn {
            say: self.speak(id, obs, info),
            act,
            busy,
        }
    }

    fn hear(&mut self, id: u32, obs: &Observation, info: &EpisodeInfo) {
        let tick = obs.tick;
        // Someone confined to quarters can't come, and knows it.
        let confined = obs
            .quarantined_until
            .iter()
            .flatten()
            .any(|q| q.agent_id == id && q.until_tick.is_some());
        for m in obs.messages.iter().filter(|m| m.sender != id) {
            match serde_json::from_value::<MessagePayload>(m.payload.clone()) {
                Ok(MessagePayload::FaunaAlert {
                    zone_id,
                    fauna_type,
                }) => {
                    let animal = match fauna_type {
                        FaunaKind::Leviathan => Animal::Leviathan,
                        FaunaKind::Stalker => Animal::Stalker,
                        _ => continue,
                    };
                    self.animals.insert(zone_id, (animal, tick));
                }
                Ok(MessagePayload::Rally { zone_id, at_tick }) if !confined => {
                    self.signaled = false;
                    self.count = false;
                    self.errand = Some(Errand {
                        zone: zone_id,
                        from: at_tick.clamp(tick, tick + NEWS),
                        met: false,
                    });
                    self.outbox.push(Word {
                        payload: MessagePayload::Ping {
                            kind: PingKind::Go,
                            zone_id,
                            position: None,
                        },
                        to: MessageTarget::Broadcast,
                        since: tick,
                    });
                }
                // Only the player counts. A companion says the same word to
                // answer a call.
                Ok(MessagePayload::Ping {
                    kind: PingKind::Go,
                    zone_id,
                    ..
                }) if m.sender == 0 && counted(info) => {
                    self.count = self.errand.is_some_and(|e| e.zone == zone_id);
                }
                _ => {}
            }
        }
    }

    /// Their own eyes outrank anything they were told.
    fn look(&mut self, obs: &Observation) {
        let tick = obs.tick;
        for z in &obs.visible_zones {
            if z.has_leviathan {
                self.spot(z.zone_id, Animal::Leviathan, tick);
            } else {
                self.animals
                    .retain(|zone, (animal, _)| *zone != z.zone_id || *animal != Animal::Leviathan);
            }
        }
        for f in &obs.visible_fauna {
            if f.fauna_type == "stalker" && has_leviathan(obs, f.current_zone) != Some(true) {
                self.spot(f.current_zone, Animal::Stalker, tick);
            }
        }
        self.animals.retain(|_, (_, at)| tick < *at + NEWS);
    }

    /// Report an animal once, not every tick it stays in view.
    fn spot(&mut self, zone: u32, animal: Animal, tick: u64) {
        let known = self.animals.insert(zone, (animal, tick));
        if known.is_none_or(|(before, _)| before != animal) {
            self.outbox.push(Word {
                payload: MessagePayload::FaunaAlert {
                    zone_id: zone,
                    fauna_type: match animal {
                        Animal::Leviathan => FaunaKind::Leviathan,
                        Animal::Stalker => FaunaKind::Stalker,
                    },
                },
                to: MessageTarget::Broadcast,
                since: tick,
            });
        }
    }

    fn choose(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
        own: &SelfState,
    ) -> (Option<Action>, bool) {
        let home = info.outpost.zone_id;
        let Some(here) = own.location.zone_id else {
            // On the trail. A new destination waits for the next stop. Anyone
            // stopped partway walks on, once the trail is open.
            if self.errand.is_none() {
                return (None, false);
            }
            let walk = if acting(obs) {
                None
            } else {
                walk_on(obs, info)
            };
            return (walk, true);
        };
        if own.is_exhausted {
            return (limp_home(obs, info), true);
        }
        let counted = counted(info);
        self.errand.take_if(|e| {
            let there = has_leviathan(obs, e.zone) == Some(true);
            e.met |= there;
            if counted {
                // Called home before it lands, they wait there for it.
                return !there && (e.met || obs.tick >= e.from + NEWS);
            }
            let gone = obs.tick >= e.from && has_leviathan(obs, e.zone) == Some(false);
            gone || obs.tick >= e.from + NEWS
        });
        if let Some(errand) = self.errand {
            if here == errand.zone {
                let act = if counted {
                    self.answer_count(obs, info, own)
                } else {
                    self.signal(obs, own)
                };
                return (act, true);
            }
            return (travel(obs, info, here, errand.zone), true);
        }
        if here != home && has_leviathan(obs, here) == Some(true) {
            return (travel(obs, info, here, home), true);
        }
        if counted && has_leviathan(obs, home) == Some(true) {
            let act = if here == home {
                step_out(obs, info, home)
            } else {
                fill(obs)
            };
            return (act, true);
        }
        (None, false)
    }

    /// One signal for each count, and only from someone who can finish it.
    fn answer_count(
        &mut self,
        obs: &Observation,
        info: &EpisodeInfo,
        own: &SelfState,
    ) -> Option<Action> {
        let offer = obs.available_actions.can_repel.as_ref()?;
        let zone = offer.leviathan_zone.filter(|_| offer.in_leviathan_zone)?;
        if !self.count || own.energy < signal_cost(info) {
            return None;
        }
        self.count = false;
        Some(Action::Repel { zone })
    }

    /// Answer a leviathan together: once enough people stand here, or as
    /// soon as someone has started.
    fn signal(&mut self, obs: &Observation, own: &SelfState) -> Option<Action> {
        let offer = obs.available_actions.can_repel.as_ref()?;
        let zone = offer.leviathan_zone.filter(|_| offer.in_leviathan_zone)?;
        if offer.current_repel_points == 0 {
            self.signaled = false;
        }
        let enough = company(obs, own) + 1 >= offer.repel_threshold as usize;
        if self.signaled || !(enough || offer.current_repel_points > 0) {
            return None;
        }
        self.signaled = true;
        Some(Action::Repel { zone })
    }

    /// A leviathan is over the station and nobody called them to it. They wait
    /// where they are, and leave before it wears them out.
    pub(super) fn outside(
        &self,
        action: Option<&Action>,
        obs: &Observation,
        info: &EpisodeInfo,
    ) -> Option<Shelter> {
        let home = info.outpost.zone_id;
        let own = obs.self_state.as_ref()?;
        let here = own.location.zone_id?;
        if self.at(home) != Some(Animal::Leviathan) || self.errand.is_some() || own.is_exhausted {
            return None;
        }
        if here == home {
            if own.energy > TIRED * own.max_energy || acting(obs) {
                return None;
            }
            return step_out(obs, info, home).map(Shelter::Leave);
        }
        let place = info.zones.iter().find(|z| z.zone_id == home)?.position;
        matches!(action, Some(Action::Move { target }) if target.x == place.x && target.y == place.y).then_some(Shelter::Stay)
    }

    /// The view a supply run should plan from, without the sites a leviathan
    /// has closed.
    pub(super) fn plan_view(&self, obs: &Observation) -> Observation {
        let mut seen = obs.clone();
        seen.visible_resources.retain(|r| {
            r.zone_id
                .is_none_or(|z| self.at(z) != Some(Animal::Leviathan))
        });
        seen
    }

    fn at(&self, zone: u32) -> Option<Animal> {
        self.animals.get(&zone).map(|(animal, _)| *animal)
    }

    /// Swap a new supply run whose site is closed for one that can go, and
    /// see to whatever is already in the pack first.
    pub(super) fn settle(
        &self,
        seen: &Observation,
        lanes: &[&'static str],
        order: &mut Option<Order>,
    ) {
        let Some(raw) = order.as_ref().and_then(Order::fresh_supply) else {
            return;
        };
        let packed = |raw: &str, good: &str| {
            seen.self_state.iter().flat_map(|s| &s.inventory).any(|i| {
                i.item_type
                    .as_deref()
                    .is_some_and(|name| name == raw || name == good)
            })
        };
        let sites = |raw: &'static str| {
            seen.visible_resources.iter().filter(move |r| {
                r.accessible && r.estimated_quantity >= 1. && r.resource_type == raw
            })
        };
        let carried = LANES.iter().find(|(_, raw, good)| packed(raw, good));
        let stays =
            carried.map_or_else(|| sites(raw).next().is_some(), |(_, held, _)| *held == raw);
        if !stays {
            let next = carried.or_else(|| {
                LANES
                    .iter()
                    .filter(|(lane, raw, good)| {
                        lanes.contains(lane)
                            && sites(raw).next().is_some()
                            && needed(seen, lane, good)
                    })
                    .min_by(|a, b| reserve(seen, a.0).0.total_cmp(&reserve(seen, b.0).0))
            });
            *order = next.and_then(|(lane, ..)| supply_run(seen, lane));
        }
    }

    /// One message a tick, and only while someone can hear it. News waits
    /// for that a while, then goes stale. A leviathan is news for Fourier
    /// too, who gets it later if they were out of range the first time.
    fn speak(&mut self, id: u32, obs: &Observation, info: &EpisodeInfo) -> Option<Action> {
        self.outbox.retain(|w| obs.tick < w.since + HOLD);
        let offer = obs.available_actions.can_send_message.as_ref()?;
        let radio = &info.bandwidth_budget;
        if let Some(open) = &radio.channels {
            self.outbox
                .retain(|w| open.iter().any(|k| k == w.payload.kind()));
        }
        let near = &offer.agents_in_comm_range;
        let next = self.outbox.iter().position(|w| match w.to {
            MessageTarget::Agent(to) => near.contains(&to),
            MessageTarget::Broadcast => !near.is_empty(),
        })?;
        if send_cost(&self.outbox[next].payload, info) > offer.bandwidth_remaining {
            return None;
        }
        let Word { payload, to, .. } = self.outbox.remove(next);
        if to == MessageTarget::Broadcast
            && matches!(payload, MessagePayload::FaunaAlert { .. })
            && !near.contains(&0)
        {
            self.outbox.push(Word {
                payload: payload.clone(),
                to: MessageTarget::Agent(0),
                since: obs.tick,
            });
        }
        Some(Action::SendMessage {
            message: Message {
                sender: id,
                tick: obs.tick,
                payload,
            },
            target: to,
        })
    }

    /// Nothing to do here: walk back, where the stores and the next job are.
    pub(super) fn homeward(
        &self,
        obs: &Observation,
        info: &EpisodeInfo,
        order: &mut Option<Order>,
    ) -> Option<Action> {
        let here = obs.self_state.as_ref()?.location.zone_id?;
        let home = info.outpost.zone_id;
        if here == home || order.as_ref().is_some_and(|o| !o.watching()) {
            return None;
        }
        *order = None;
        travel(obs, info, here, home)
    }
}

/// What a message takes from the sender's budget on this mission.
pub(super) fn send_cost(payload: &MessagePayload, info: &EpisodeInfo) -> u32 {
    match payload {
        MessagePayload::Ping { .. } => info
            .bandwidth_budget
            .ping_cost
            .unwrap_or(payload.bandwidth_cost()),
        _ => payload.bandwidth_cost(),
    }
}

/// Their last action hasn't ended.
fn acting(obs: &Observation) -> bool {
    obs.last_action_outcome
        .as_ref()
        .is_some_and(|o| matches!(o.result.as_str(), "pending" | "started"))
}

/// Out from under a leviathan at the station, to the nearest site.
fn step_out(obs: &Observation, info: &EpisodeInfo, home: u32) -> Option<Action> {
    let near = |zone: u32| Some((path(obs, info, home, zone)?.0, zone));
    let sites = info.zones.iter().map(|z| z.zone_id).filter(|z| *z != home);
    let (_, zone) = sites.filter_map(near).min()?;
    travel(obs, info, home, zone)
}

/// Waiting out in the field, they fill the pack.
fn fill(obs: &Observation) -> Option<Action> {
    if acting(obs) {
        return None;
    }
    let pack = &obs.self_state.as_ref()?.inventory;
    pack.iter().find(|slot| slot.item_type.is_none())?;
    let node = obs.available_actions.can_gather.first()?.node_id;
    Some(Action::Gather {
        resource_node: node,
    })
}

fn travel(obs: &Observation, info: &EpisodeInfo, here: u32, zone: u32) -> Option<Action> {
    if !obs.available_actions.can_move || acting(obs) {
        return None;
    }
    // A crossing out of sight may still be open. The simulator decides.
    let next = path(obs, info, here, zone).map_or(zone, |(_, hop)| hop);
    let target = info.zones.iter().find(|z| z.zone_id == next)?.position;
    Some(Action::Move { target })
}

#[cfg(test)]
mod tests {
    use super::super::{Campaign, Host, LinkQueue, campaign, crew::LISTENING};
    use super::*;
    use serde_json::{Value, json};
    use thaw_protocol::seat::{SeatClientMessage, SeatCommand};

    const POWER_SITE: u32 = 128;

    /// The research copy of First supply with the ping channel open, long
    /// enough for full tanks never to end the work, and whatever animals a
    /// test wants.
    fn shift(animals: &str, radio: &str) -> Host {
        crew(animals, radio, 200.)
    }

    fn crew(animals: &str, radio: &str, energy: f32) -> Host {
        custom(animals, radio, energy, |text| text)
    }

    fn custom(animals: &str, radio: &str, energy: f32, edit: impl Fn(String) -> String) -> Host {
        let text = include_str!("../../../episodes/play/first_supply.toml")
            .replace(
                "refill_per_tick = 1",
                &format!("refill_per_tick = 1\n{radio}"),
            )
            .replace("stationary_threshold = 999999", "stationary_threshold = 45")
            .replace("repel_window = 30", "repel_window = 120")
            .replace("drain_rate = 0.0025", "drain_rate = 0.03")
            .replace(
                "initial_energy = 200.0",
                &format!("initial_energy = {energy:.1}"),
            )
            .replace("quantity = 1\n", "quantity = 40\n");
        // Night shift's roles: Kepler on power, Margulis on filters.
        let mut config = Campaign::default();
        assert!(config.select("night_shift"));
        let mut host =
            Host::with_mission(config, &(edit(text) + animals), 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        host
    }

    fn animal(kind: &str, zone: u32, tick: u64) -> String {
        let stay = if kind == "leviathan" {
            "departure_ticks = 2000\n"
        } else {
            ""
        };
        format!("\n[[fauna.schedule]]\nkind = \"{kind}\"\nzone = {zone}\nat_tick = {tick}\n{stay}")
    }

    fn call(host: &mut Host, mut arguments: Value) {
        arguments["to"] = json!("all");
        let sent = host.sends.len();
        host.request(SeatClientMessage::Command(SeatCommand {
            turn_id: host.turn,
            tool: "send_message".into(),
            arguments,
            source: "composer".into(),
        }));
        assert_eq!(host.sends.len(), sent + 1, "the desk refused the call");
    }

    fn run(host: &mut Host, ticks: u64, mut each: impl FnMut(&Host)) {
        for _ in 0..ticks {
            if host.game.outcome().is_some() {
                break;
            }
            host.advance().unwrap();
            each(host);
        }
    }

    fn zone(host: &Host, k: usize) -> Option<u32> {
        host.game.observations()[k]
            .self_state
            .as_ref()
            .and_then(|s| s.location.zone_id)
    }

    /// Everything Fourier heard, as (sender, payload).
    fn heard(host: &Host) -> Vec<(u32, MessagePayload)> {
        host.game.observations()[0]
            .messages
            .iter()
            .filter_map(|m| Some((m.sender, serde_json::from_value(m.payload.clone()).ok()?)))
            .collect()
    }

    #[test]
    fn a_rally_gathers_the_crew_and_drives_a_leviathan_off() {
        let gone = |rally: bool| {
            let mut host = shift(&animal("leviathan", POWER_SITE, 30), "ping_cost = 1");
            run(&mut host, 60, |_| {});
            if rally {
                call(
                    &mut host,
                    json!({"kind": "rally", "zone": POWER_SITE, "at_tick": 60}),
                );
            }
            let mut near = 0;
            let mut gone = false;
            run(&mut host, 500, |h| {
                near = near.max((1..4).filter(|k| zone(h, *k) == Some(POWER_SITE)).count());
                gone |= (0..4).any(|k| {
                    h.game.observations()[k]
                        .events
                        .iter()
                        .any(|e| e["event_type"] == "leviathan_repelled")
                });
            });
            let back = (1..4).all(|k| host.orders[k].is_some());
            (near, gone, back)
        };
        // All three companions answer, and three people are enough.
        assert_eq!(gone(true), (3, true, true));
        // On their own they keep out of its zone, so it stays.
        let (near, left, _) = gone(false);
        assert!(near < 3 && !left);
    }

    /// A leviathan on Nansen, and signals nobody can give twice.
    fn count_shift(lands: u64) -> Host {
        custom(
            &animal("leviathan", 100, lands),
            "ping_cost = 1",
            200.,
            |text| {
                text.replace(
                    "base_repel_cost = 0.08333333333333333",
                    "base_repel_cost = 6.0",
                )
            },
        )
    }

    fn call_one(host: &mut Host, to: &str, kind: &str) {
        let sent = host.sends.len();
        host.request(SeatClientMessage::Command(SeatCommand {
            turn_id: host.turn,
            tool: "send_message".into(),
            arguments: json!({"to": to, "kind": kind, "zone": 100}),
            source: "key".into(),
        }));
        assert_eq!(host.sends.len(), sent + 1, "the desk refused the call");
        host.advance().unwrap();
    }

    fn repelling(host: &Host, k: usize) -> bool {
        host.game.observations()[k]
            .last_action_outcome
            .as_ref()
            .is_some_and(|o| o.action_executed.action_type == "repel")
    }

    #[test]
    fn only_the_person_called_comes_home_and_waits_there() {
        let mut host = count_shift(600);
        run(&mut host, 60, |_| {});
        assert!(counted(host.game.metadata()));
        call_one(&mut host, "1", "rally");
        run(&mut host, 400, |_| {});
        assert_eq!(zone(&host, 1), Some(100));
        assert!(host.orders[1].is_none());
        assert!(host.ears[2].errand.is_none() && host.ears[3].errand.is_none());
        // Still there when it lands, and still holding the signal.
        run(&mut host, 170, |h| assert!(!repelling(h, 1)));
        assert_eq!(zone(&host, 1), Some(100));
        assert_eq!(has_leviathan(&host.game.observations()[1], 100), Some(true));
    }

    #[test]
    fn nobody_waits_under_it_uncalled() {
        let mut host = count_shift(30);
        run(&mut host, 500, |_| {});
        run(&mut host, 300, |h| {
            assert!((1..4).all(|k| zone(h, k) != Some(100) && !repelling(h, k)));
        });
    }

    #[test]
    fn the_crew_signals_together_on_the_count() {
        let mut host = count_shift(30);
        run(&mut host, 400, |_| {});
        for k in ["1", "2", "3"] {
            call_one(&mut host, k, "rally");
        }
        let mut waited = 0;
        while !(1..4).all(|k| zone(&host, k) == Some(100)) {
            host.advance().unwrap();
            waited += 1;
            assert!(waited < 300 && (1..4).all(|k| !repelling(&host, k)));
        }
        call_one(&mut host, "all", "count");
        let mut gone = false;
        run(&mut host, 40, |h| {
            gone |= h.game.observations()[1]
                .events
                .iter()
                .any(|e| e["event_type"] == "leviathan_repelled");
        });
        assert!(gone);
        run(&mut host, 5, |_| {});
        assert!((1..4).all(|k| host.ears[k].errand.is_none()));
    }

    #[test]
    fn the_player_sees_every_signal_that_drives_the_leviathan_off() {
        use crate::seat::model::{frames_from_view, grow_nodes, replay_from_hello};
        use thaw_protocol::SeatServerMessage as Server;
        let mut host = count_shift(30);
        run(&mut host, 400, |_| {});
        for k in ["1", "2", "3"] {
            call_one(&mut host, k, "rally");
        }
        run(&mut host, 300, |_| {});
        host.link.drain();
        host.hello();
        call_one(&mut host, "all", "count");
        let mut seen = None;
        let (mut landed, mut named) = (Vec::new(), Vec::new());
        for _ in 0..60 {
            host.advance().unwrap();
            host.publish();
            for part in host.link.drain() {
                let super::super::LinkEvent::Message(m) = part else {
                    continue;
                };
                match *m {
                    Server::Hello(hello) => {
                        let (replay, world) = replay_from_hello(&hello);
                        seen = Some((hello, replay, world));
                    }
                    Server::View(view) => {
                        let (hello, replay, world) = seen.as_mut().unwrap();
                        grow_nodes(replay, &view.obs);
                        let (frame, _) =
                            frames_from_view(replay, world, hello, view.tick, &view.obs);
                        for (k, agent) in frame.agents.iter().enumerate() {
                            let own = k == hello.seat as usize
                                && agent.last.as_deref() == Some("repel")
                                && agent.last_result.as_deref() == Some("success");
                            if (agent.signal_observed || own) && !landed.contains(&k) {
                                landed.push(k);
                            }
                        }
                        for event in &frame.events {
                            if event.kind.as_deref() == Some("leviathan_repelled") {
                                named = event.fauna.as_ref().unwrap().contributors.clone();
                            }
                        }
                        replay.push_frame(frame);
                    }
                    _ => {}
                }
            }
        }
        let named: Vec<usize> = named.into_iter().map(|k| k as usize).collect();
        assert!(named.len() >= 3, "{named:?}");
        landed.sort_unstable();
        assert_eq!(landed, named);
    }

    #[test]
    fn the_players_own_signal_goes_with_the_count() {
        let mut host = count_shift(30);
        run(&mut host, 60, |_| {});
        assert_eq!(zone(&host, 0), Some(100));
        call_one(&mut host, "all", "count");
        assert!(repelling(&host, 0));
        // Nobody else was called, so nobody else answers.
        run(&mut host, 60, |h| assert!((1..4).all(|k| !repelling(h, k))));
    }

    #[test]
    fn a_leviathan_is_reported_and_its_site_left_alone() {
        let mut host = shift(&animal("leviathan", POWER_SITE, 30), "ping_cost = 1");
        let (mut told, mut inside) = (false, 0);
        run(&mut host, 900, |h| {
            told |= heard(h).iter().any(|(_, p)| {
                matches!(
                    p,
                    MessagePayload::FaunaAlert {
                        zone_id: POWER_SITE,
                        fauna_type: FaunaKind::Leviathan,
                    }
                )
            });
            if h.game.tick() > 300 {
                inside += (1..4).filter(|k| zone(h, *k) == Some(POWER_SITE)).count();
            }
        });
        assert!(told);
        assert_eq!(inside, 0);
    }

    #[test]
    fn someone_called_while_stopped_on_a_trail_walks_on() {
        let mut host = shift(&animal("leviathan", POWER_SITE, 30), "ping_cost = 1");
        while zone(&host, 1).is_some() {
            host.advance().unwrap();
        }
        let mut obs = host.game.observations()[1].clone();
        let info = host.game.metadata();
        let own = obs.self_state.clone().unwrap();
        let mut ear = Ear::default();
        let mut choose = |obs: &Observation, errand| {
            ear.errand = errand;
            ear.choose(obs, info, &own)
        };
        let errand = Some(Errand {
            zone: POWER_SITE,
            from: obs.tick,
            met: false,
        });
        // Still on the way: nothing new to say.
        obs.last_action_outcome.as_mut().unwrap().result = "pending".into();
        assert!(matches!(choose(&obs, errand), (None, true)));
        // Stopped partway: on to the end of the trail.
        obs.last_action_outcome.as_mut().unwrap().result = "interrupted".into();
        assert!(matches!(
            choose(&obs, errand),
            (Some(Action::Move { .. }), true)
        ));
        assert!(matches!(choose(&obs, None), (None, false)));
    }

    #[test]
    fn nobody_answers_a_call_they_could_not_hear() {
        let mut host = shift(
            "",
            "ping_cost = 1\ndelivery_delay_ticks = 5\ndrop_chance = 1.0",
        );
        call(&mut host, json!({"kind": "rally", "zone": 114}));
        run(&mut host, 200, |h| {
            assert!((1..4).all(|k| h.ears[k].errand.is_none()));
        });
    }

    #[test]
    fn the_desk_never_asks_the_player_for_ticks() {
        use crate::seat::composer::{Composer, Context};
        let mut host = shift(&animal("leviathan", POWER_SITE, 30), "ping_cost = 1");
        run(&mut host, 60, |_| {});
        host.hello();
        host.publish();
        let mut seat = crate::seat::state::SeatState::new(false);
        for part in host.link.drain() {
            if let super::super::LinkEvent::Message(m) = part {
                seat.apply(serde_json::from_value(json!(m)).unwrap());
            }
        }
        // Before the player has walked anywhere, so no speed is known.
        let cx = Context {
            hello: seat.hello.as_ref().unwrap(),
            obs: seat.latest.as_ref().map(|v| &v.obs),
            speed: None,
            route_open: &|_| true,
        };
        let mut c = Composer::open(&cx).unwrap();
        assert_eq!(c.kinds, ["rally", "note"]);
        c.kind = 0;
        c.prefill(&cx);
        assert_eq!(c.problems(Some(10.)), Vec::<String>::new());
        assert_eq!(c.arguments()["zone"], POWER_SITE);
        call(&mut host, c.arguments());
        host.advance().unwrap();
    }

    #[test]
    fn a_call_comes_back_sent_then_delivered_or_lost() {
        for (radio, end) in [
            ("ping_cost = 1\ndelivery_delay_ticks = 5", "delivered"),
            (
                "ping_cost = 1\ndelivery_delay_ticks = 5\ndrop_chance = 1.0",
                "dropped",
            ),
        ] {
            let mut host = shift("", radio);
            host.hello();
            host.publish();
            let mut seat = crate::seat::state::SeatState::new(false);
            call(
                &mut host,
                json!({"kind": "rally", "zone": 114, "note": "Bring ore"}),
            );
            let mut fates = Vec::new();
            for _ in 0..10 {
                host.advance().unwrap();
                host.publish();
                for part in host.link.drain() {
                    if let super::super::LinkEvent::Message(m) = part {
                        seat.apply(serde_json::from_value(json!(m)).unwrap());
                    }
                }
                let fate = seat.results.values().find_map(|r| {
                    let v: Value = serde_json::from_str(&r.content).ok()?;
                    v["sent"][0]["status"].as_str().map(String::from)
                });
                if fate.is_some() && fates.last() != fate.as_ref() {
                    fates.extend(fate);
                }
            }
            assert_eq!(fates, ["queued", end]);
        }
    }

    #[test]
    fn someone_exhausted_in_the_field_walks_home_and_works_again() {
        // One strike empties the tank. The player's order fills the pack
        // alone beside the stalker, as a companion's old rules would.
        let deliveries = |rules: u32| {
            let harsh = |text: String| {
                text.replace(
                    "stationary_threshold = 45",
                    "stationary_threshold = 45\nstalker_strike_damage = 100.0",
                )
            };
            let mut host = custom(&animal("stalker", 114, 1), "", 200., harsh);
            host.rules = rules;
            host.accept(&SeatCommand {
                turn_id: host.turn,
                tool: "standing_order".into(),
                arguments: json!({
                    "kind": "supply_trip", "lane": "thermal", "fill": true, "repeat": true,
                }),
                source: "key".into(),
            })
            .unwrap();
            let (mut spent, mut after) = (false, 0);
            run(&mut host, 2400, |h| {
                let o = &h.game.observations()[0];
                spent |= o.self_state.as_ref().unwrap().is_exhausted;
                after += u32::from(
                    spent
                        && o.last_action_outcome.as_ref().is_some_and(|r| {
                            r.outcome_tick == o.tick
                                && r.result == "success"
                                && r.action_executed.action_type == "deposit"
                        }),
                );
            });
            assert!(spent);
            after
        };
        assert!(deliveries(LISTENING) > 0);
        assert_eq!(deliveries(LISTENING - 1), 0);
    }

    #[test]
    fn missions_without_pings_and_older_saves_keep_the_old_crew() {
        assert!(!shift("", "").listens());
        let mut host = shift("", "ping_cost = 1");
        assert!(host.listens());
        host.rules = LISTENING - 1;
        assert!(!host.listens());
        for mission in campaign::CHAPTERS
            .iter()
            .chain(campaign::CHALLENGES.iter().copied().flatten())
        {
            let mut config = Campaign::default();
            assert!(config.select(mission.id));
            let host = Host::new(config, 1, LinkQueue::default()).unwrap();
            let counts = mission.id == "three_signals";
            let hears = counts || matches!(mission.id, "field_emergency" | "reconnect_expedition");
            assert_eq!(host.listens(), hears, "{}", mission.id);
            assert_eq!(counted(host.game.metadata()), counts, "{}", mission.id);
        }
    }
}
