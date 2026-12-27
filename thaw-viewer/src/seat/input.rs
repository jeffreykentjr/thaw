//! The seat's gestures and the tool calls they become (HS-4b,
//! `docs/reboot/human_seat_design.md` section 4.1).
//!
//! Every gesture is exactly one of the model's tool calls, with the model's
//! argument shape, and nothing else: a click on a zone is `move_to` with
//! `target_zone`, the gather button `gather` with `resource_node`, and so
//! on. A gesture is enabled only when the open turn offers its tool and the
//! newest view's `available_actions` allows it, the same list the model is
//! given. This module is plain logic with no Bevy systems, so every mapping
//! and every enable rule is tested here; `controls.rs` draws it and reads
//! the keys and the mouse.

use std::collections::{BTreeMap, BinaryHeap};

use serde_json::{Value, json};
use thaw_protocol::seat::{SeatArm, SeatAvailableActions, SeatEpisode, SeatObservation, SeatTurn};

/// The cap an automatic or "until done" wait carries (the runner's
/// `AUTO_WAIT_TICKS` and the tool's maximum).
pub const WAIT_CAP_TICKS: u32 = 1000;
/// The ticks an explicit wait starts at.
pub const DEFAULT_WAIT_TICKS: u32 = 100;

/// One tool call, as a model makes it.
#[derive(Debug, Clone, PartialEq)]
pub struct Call {
    pub tool: String,
    pub arguments: Value,
}

impl Call {
    fn new(tool: &str, arguments: Value) -> Self {
        Call {
            tool: tool.to_string(),
            arguments,
        }
    }

    /// `move_to {"target_zone":3}`: the call as the model makes it.
    #[cfg(test)]
    pub fn text(&self) -> String {
        format!(
            "{} {}",
            self.tool,
            serde_json::to_string(&self.arguments).unwrap_or_default()
        )
    }

    /// The call as a player reads it: "Move to Moss Hollow", "Gather",
    /// "Wait 2 s". `hello` names the zones.
    pub fn words(&self, hello: Option<&thaw_protocol::seat::SeatHello>) -> String {
        let zone = |key: &str| {
            let id = self.arguments.get(key).and_then(Value::as_u64)? as u32;
            Some(match hello {
                Some(h) => {
                    let name = h
                        .episode
                        .zones
                        .iter()
                        .find(|z| z.zone_id == id)
                        .and_then(|z| z.name.as_deref());
                    super::model::zone_name(name, id, h.episode.outpost.zone_id)
                }
                None => format!("Zone {id}"),
            })
        };
        match self.tool.as_str() {
            "move_to" => match zone("target_zone") {
                Some(z) => format!("Move to {z}"),
                None => "Move along a route".into(),
            },
            "gather" => "Gather".into(),
            "process" => match self.arguments.get("recipe_id").and_then(Value::as_str) {
                // Registry recipes are named "<input>_to_<output>"; the player reads the output.
                Some(id) => {
                    let product = id.rsplit_once("_to_").map_or(id, |(_, out)| out);
                    format!("Process into {}", product.replace('_', " "))
                }
                None => "Process cargo".into(),
            },
            "deposit" => "Deposit cargo".into(),
            "repel" => match zone("zone") {
                Some(z) => format!("Repel at {z}"),
                None => "Repel".into(),
            },
            "interact" => "Use world control".into(),
            "store_raw" => "Store cargo at the station".into(),
            "take_raw" => "Take stored cargo".into(),
            "give_raw" => match self.arguments.get("target").and_then(Value::as_u64) {
                Some(who) => format!(
                    "Give cargo to {}",
                    crate::ui::words::scientist_name(who as usize)
                ),
                None => "Give cargo".into(),
            },
            "set_team_marker" => "Leave a team note".into(),
            "claim_team_task" => match self.arguments.get("owner").and_then(Value::as_u64) {
                Some(who) => format!(
                    "Claim the note from {}",
                    crate::ui::words::scientist_name(who as usize)
                ),
                None => "Claim a team note".into(),
            },
            "release_team_task" => "Release a claimed note".into(),
            "publish_route" => "Share a route with the team".into(),
            "wait_for" => "Wait".into(),
            "advance_ticks" => {
                let ticks = self
                    .arguments
                    .get("ticks")
                    .and_then(Value::as_u64)
                    .unwrap_or(0);
                format!(
                    "Wait {}",
                    crate::ui::words::span(ticks, crate::ui::words::DEFAULT_TICK_RATE)
                )
            }
            "send_message"
                if self.arguments.get("kind").and_then(Value::as_str) == Some("ping") =>
            {
                crate::pings::ping_words(
                    self.arguments
                        .get("ping")
                        .and_then(Value::as_str)
                        .unwrap_or("ping"),
                    zone("zone").as_deref(),
                )
            }
            "send_message" => "Send a message".into(),
            "standing_order" => self.order_words(),
            "cancel_order" => "Stop current work".into(),
            "select_scientist" => match self.arguments["scientist"].as_u64() {
                Some(who) => format!(
                    "Switch to {}",
                    crate::ui::words::scientist_name(who as usize)
                ),
                None => "Switch scientist".into(),
            },
            "start_game" => "Start the mission".into(),
            super::research::TOOL => "Choose research".into(),
            other => crate::ui::words::verb(other).to_string(),
        }
    }

    /// A standing order, named as the scientist's card names it.
    fn order_words(&self) -> String {
        let a = &self.arguments;
        let words = match a["kind"].as_str().unwrap_or_default() {
            "supply_trip" => {
                let lane = match a["lane"].as_str().unwrap_or_default() {
                    "thermal" => "heat",
                    "biofilter" => "filters",
                    "ice" => "moon ice",
                    other => other,
                };
                let until = if a["repeat"] == true {
                    " until stopped"
                } else {
                    ""
                };
                return format!("Supply {lane}{until}");
            }
            "gather" => "Gather samples",
            "process" => "Process cargo",
            "deposit" => "Deliver cargo",
            "build_relay" => "Build relay",
            "build_station" => "Build field station",
            "work_bench" => "Work the bench",
            "open_trail" => "Open the trail",
            "maintain" => match a["subsystem"].as_str() {
                Some(system) => return format!("Maintain {system}"),
                None => "Watch the station",
            },
            "treat" => match a["target"].as_u64() {
                Some(who) => {
                    let name = crate::ui::words::scientist_name(who as usize);
                    return format!("Treat {name}");
                }
                None => "Treat a scientist",
            },
            _ => "Give an order",
        };
        words.into()
    }
}

/// What a person can do on the seat's turn.
#[derive(Debug, Clone, PartialEq)]
pub enum Gesture {
    Controller {
        tool: String,
        arguments: Value,
    },
    /// Click a zone (on the map or its edge marker).
    MoveZone(u32),
    /// Click a route.
    MoveRoute(u32),
    /// A node in view, from the gather button.
    Gather(u64),
    /// A raw slot processed at a station.
    Process {
        slot: u32,
        station: u64,
    },
    /// A raw slot processed with one of the recipes offered by the sim.
    ProcessRecipe {
        slot: u32,
        station: u64,
        recipe_id: String,
        output_item: String,
        yield_factor: f64,
    },
    /// A goods slot deposited into a target (the outpost).
    Deposit {
        target: u64,
        slot: u32,
    },
    /// Help repel the leviathan in a zone.
    Repel(u32),
    /// Use one of the episode's visible world controls.
    Interact(u32),
    Build {
        structure_type: String,
        x: f64,
        y: f64,
    },
    Repair(u32),
    Maintain(String),
    Quarantine(u32),
    ProcessMaterial {
        slot: u32,
        station: u64,
    },
    /// A raw slot stored in the station's shared cache.
    StoreRaw(u32),
    /// A stack taken from a slot of the station's shared cache.
    TakeRaw(u32),
    /// A raw slot handed to a teammate in reach.
    GiveRaw {
        target: u32,
        slot: u32,
    },
    /// The scientist's one note on the team board, at the zone it stands in.
    SetMarker(String),
    /// Take a teammate's (or one's own) note as a task: the note's owner,
    /// the tick it was last written and its exact text, as the board shows.
    ClaimTask {
        owner: u32,
        updated_tick: u64,
        text: String,
    },
    /// Give up a task this scientist claimed.
    ReleaseTask {
        owner: u32,
        updated_tick: u64,
    },
    /// Publish a route in view to the team route board.
    PublishRoute(u32),
    /// Wait until the scientist's action resolves.
    WaitDone,
    /// Wait until a message wakes the seat (arms with wake on message).
    WaitMessage,
    /// Pass the turn for a number of ticks.
    WaitTicks(u32),
    /// A message from the composer, in the tool's argument shape.
    Send(Value),
}

impl Gesture {
    /// The tool call this gesture makes: the model's call, byte for byte.
    pub fn call(&self) -> Call {
        match self {
            Gesture::Controller { tool, arguments } => Call::new(tool, arguments.clone()),
            Gesture::MoveZone(z) => Call::new("move_to", json!({ "target_zone": z })),
            Gesture::MoveRoute(r) => Call::new("move_to", json!({ "target_route": r })),
            Gesture::Gather(n) => Call::new("gather", json!({ "resource_node": n })),
            Gesture::Process { slot, station } => {
                Call::new("process", json!({ "input_slot": slot, "station": station }))
            }
            Gesture::ProcessRecipe {
                slot,
                station,
                recipe_id,
                ..
            } => Call::new(
                "process",
                json!({ "input_slot": slot, "station": station, "recipe_id": recipe_id }),
            ),
            Gesture::Deposit { target, slot } => {
                Call::new("deposit", json!({ "target": target, "slot": slot }))
            }
            Gesture::Repel(z) => Call::new("repel", json!({ "zone": z })),
            Gesture::Interact(id) => Call::new("interact", json!({ "interaction_id": id })),
            Gesture::Build {
                structure_type,
                x,
                y,
            } => Call::new(
                "build",
                json!({ "structure_type": structure_type, "x": x, "y": y }),
            ),
            Gesture::Repair(target) => Call::new("repair", json!({ "target": target })),
            Gesture::Maintain(subsystem) => {
                Call::new("maintain", json!({ "subsystem": subsystem }))
            }
            Gesture::Quarantine(target) => Call::new("quarantine", json!({ "target": target })),
            Gesture::ProcessMaterial { slot, station } => Call::new(
                "process",
                json!({ "input_slot": slot, "station": station, "building_material": true }),
            ),
            Gesture::StoreRaw(slot) => Call::new("store_raw", json!({ "slot": slot })),
            Gesture::TakeRaw(slot) => Call::new("take_raw", json!({ "cache_slot": slot })),
            Gesture::GiveRaw { target, slot } => {
                Call::new("give_raw", json!({ "target": target, "slot": slot }))
            }
            Gesture::SetMarker(text) => Call::new("set_team_marker", json!({ "text": text })),
            Gesture::ClaimTask {
                owner,
                updated_tick,
                text,
            } => Call::new(
                "claim_team_task",
                json!({ "owner": owner, "updated_tick": updated_tick, "text": text }),
            ),
            Gesture::ReleaseTask {
                owner,
                updated_tick,
            } => Call::new(
                "release_team_task",
                json!({ "owner": owner, "updated_tick": updated_tick }),
            ),
            Gesture::PublishRoute(route) => {
                Call::new("publish_route", json!({ "route_id": route }))
            }
            Gesture::WaitDone | Gesture::WaitMessage => {
                Call::new("wait_for", json!({ "max_ticks": WAIT_CAP_TICKS }))
            }
            Gesture::WaitTicks(n) => Call::new(
                "advance_ticks",
                json!({ "ticks": (*n).clamp(1, WAIT_CAP_TICKS) }),
            ),
            Gesture::Send(args) => Call::new("send_message", args.clone()),
        }
    }

    /// A concise human-readable confirmation for a registry recipe choice.
    pub fn recipe_selection(&self) -> Option<String> {
        match self {
            Gesture::ProcessRecipe {
                slot,
                station,
                output_item,
                yield_factor,
                ..
            } => Some(format!(
                "selected {output_item} (effective yield x{yield_factor:.2}) from slot {slot} at station {station}"
            )),
            _ => None,
        }
    }

    /// The source the runner records for this gesture when it is sent.
    pub fn source(&self, key: bool) -> &'static str {
        match (self, key) {
            (Gesture::Send(_) | Gesture::SetMarker(_), _) => "composer",
            (_, true) => "key",
            (_, false) => "click",
        }
    }
}

/// The action bar's entries, each with its key.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum ActionKind {
    Move,
    Gather,
    Process,
    Deposit,
    Repel,
    WaitDone,
    WaitMessage,
    WaitTicks,
    Message,
    /// Put a raw stack into the station's shared cache.
    Store,
    /// Take a stack out of the station's shared cache.
    Take,
    /// Hand a raw stack to a teammate in reach.
    Give,
    /// Write the scientist's note on the team board.
    Note,
    /// Take a note on the team board as a task.
    Claim,
    /// Give a claimed task back.
    Release,
    /// Publish a route in view to the team route board.
    ShareRoute,
}

impl ActionKind {
    /// The keys that follow an opt-in mechanic: each shows only while the
    /// newest view offers it (`Offer::kind`), never from the tool list alone.
    pub const OPT_IN: [ActionKind; 7] = [
        ActionKind::Store,
        ActionKind::Take,
        ActionKind::Give,
        ActionKind::Note,
        ActionKind::Claim,
        ActionKind::Release,
        ActionKind::ShareRoute,
    ];

    #[cfg(test)]
    pub const ALL: [ActionKind; 16] = [
        ActionKind::Move,
        ActionKind::Gather,
        ActionKind::Process,
        ActionKind::Deposit,
        ActionKind::Repel,
        ActionKind::WaitDone,
        ActionKind::WaitMessage,
        ActionKind::WaitTicks,
        ActionKind::Message,
        ActionKind::Store,
        ActionKind::Take,
        ActionKind::Give,
        ActionKind::Note,
        ActionKind::Claim,
        ActionKind::Release,
        ActionKind::ShareRoute,
    ];

    pub fn label(self) -> &'static str {
        match self {
            ActionKind::Move => "move",
            ActionKind::Gather => "gather",
            ActionKind::Process => "process",
            ActionKind::Deposit => "deposit",
            ActionKind::Repel => "repel",
            ActionKind::WaitDone => "wait until done",
            ActionKind::WaitMessage => "wait for a message",
            ActionKind::WaitTicks => "wait ticks",
            ActionKind::Message => "message",
            ActionKind::Store => "store",
            ActionKind::Take => "take",
            ActionKind::Give => "give",
            ActionKind::Note => "note",
            ActionKind::Claim => "claim",
            ActionKind::Release => "release",
            ActionKind::ShareRoute => "share route",
        }
    }

    /// The pick list's caption: "CHOOSE WHAT TO STORE".
    pub fn pick_words(self) -> String {
        match self {
            ActionKind::Store => "choose what to store".into(),
            ActionKind::Take => "choose what to take".into(),
            ActionKind::Give => "choose cargo and a teammate".into(),
            ActionKind::Claim => "choose a note to claim".into(),
            ActionKind::Release => "choose a note to release".into(),
            ActionKind::ShareRoute => "choose a route to share".into(),
            other => format!("choose {}", other.label()),
        }
    }

    pub fn tool(self) -> &'static str {
        match self {
            ActionKind::Move => "move_to",
            ActionKind::Gather => "gather",
            ActionKind::Process => "process",
            ActionKind::Deposit => "deposit",
            ActionKind::Repel => "repel",
            ActionKind::WaitDone | ActionKind::WaitMessage => "wait_for",
            ActionKind::WaitTicks => "advance_ticks",
            ActionKind::Message => "send_message",
            ActionKind::Store => "store_raw",
            ActionKind::Take => "take_raw",
            ActionKind::Give => "give_raw",
            ActionKind::Note => "set_team_marker",
            ActionKind::Claim => "claim_team_task",
            ActionKind::Release => "release_team_task",
            ActionKind::ShareRoute => "publish_route",
        }
    }

    /// Whether the key follows an opt-in mechanic (`OPT_IN`).
    pub fn opt_in(self) -> bool {
        ActionKind::OPT_IN.contains(&self)
    }

    /// Whether the arm has this entry at all: waiting for a message needs
    /// the arm's wake on message, and the composer needs messaging.
    pub fn in_arm(self, arm: &SeatArm) -> bool {
        match self {
            ActionKind::WaitMessage => arm.wake_on_message,
            ActionKind::Message => arm.messaging,
            _ => true,
        }
    }
}

/// Why a gesture is not enabled.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Off {
    /// The turn does not offer the tool.
    Unoffered(&'static str),
    /// `available_actions` does not allow it now.
    Unavailable(String),
    /// The arm has no such entry.
    OutsideArm,
}

impl Off {
    pub fn words(&self) -> String {
        match self {
            Off::Unoffered(t) => format!("{t} is not offered on this turn"),
            Off::Unavailable(why) => why.clone(),
            Off::OutsideArm => "not in this arm".into(),
        }
    }
}

/// The inputs every enable rule reads: the tools the turn offers (or,
/// with no turn open, every tool of the seat, for the queue) and the
/// newest view.
pub struct Offer<'a> {
    pub tools: &'a [String],
    pub obs: Option<&'a SeatObservation>,
    pub arm: &'a SeatArm,
}

impl<'a> Offer<'a> {
    fn offered(&self, tool: &'static str) -> Result<(), Off> {
        if self.tools.iter().any(|t| t == tool) {
            Ok(())
        } else {
            Err(Off::Unoffered(tool))
        }
    }

    fn actions(&self) -> Result<&'a SeatAvailableActions, Off> {
        self.obs
            .map(|o| &o.available_actions)
            .ok_or_else(|| Off::Unavailable("no view yet".into()))
    }

    /// Whether the bar entry has anything to do now.
    pub fn kind(&self, kind: ActionKind) -> Result<(), Off> {
        if !kind.in_arm(self.arm) {
            return Err(Off::OutsideArm);
        }
        self.offered(kind.tool())?;
        let aa = self.actions();
        match kind {
            ActionKind::Move => {
                if aa?.can_move {
                    Ok(())
                } else {
                    Err(Off::Unavailable("cannot move now".into()))
                }
            }
            ActionKind::Gather => {
                if aa?.can_gather.iter().any(|g| g.node_id.is_some()) {
                    Ok(())
                } else {
                    Err(Off::Unavailable("no node to gather here".into()))
                }
            }
            ActionKind::Process => {
                if process_options(self.obs).is_empty() {
                    Err(Off::Unavailable("nothing to process here".into()))
                } else {
                    Ok(())
                }
            }
            ActionKind::Deposit => {
                if deposit_options(self.obs).is_empty() {
                    Err(Off::Unavailable(NO_DELIVERY.into()))
                } else {
                    Ok(())
                }
            }
            ActionKind::Repel => {
                if repel_zone(aa?).is_some() {
                    Ok(())
                } else {
                    Err(Off::Unavailable("no leviathan here to repel".into()))
                }
            }
            ActionKind::Message => {
                if aa?.can_send_message.is_some() {
                    Ok(())
                } else {
                    Err(Off::Unavailable("no channel now".into()))
                }
            }
            ActionKind::WaitDone | ActionKind::WaitMessage | ActionKind::WaitTicks => Ok(()),
            ActionKind::Store => {
                if aa?.can_store_raw.is_empty() {
                    Err(Off::Unavailable("nothing to store here".into()))
                } else {
                    Ok(())
                }
            }
            ActionKind::Take => {
                if aa?.can_take_raw.is_empty() {
                    Err(Off::Unavailable("nothing to take here".into()))
                } else {
                    Ok(())
                }
            }
            ActionKind::Give => {
                if aa?
                    .can_give_raw
                    .iter()
                    .any(|t| !t.raw_inventory_slots.is_empty())
                {
                    Ok(())
                } else {
                    Err(Off::Unavailable(give_reason(self.obs).into()))
                }
            }
            ActionKind::Note => {
                if aa?.can_set_team_marker.is_some() {
                    Ok(())
                } else {
                    Err(Off::Unavailable("no team note can be left here".into()))
                }
            }
            ActionKind::Claim => {
                if claim_options(self.obs).is_empty() {
                    Err(Off::Unavailable("no open team note to claim".into()))
                } else {
                    Ok(())
                }
            }
            ActionKind::Release => {
                if release_options(self.obs).is_empty() {
                    Err(Off::Unavailable("you hold no claimed note".into()))
                } else {
                    Ok(())
                }
            }
            ActionKind::ShareRoute => {
                if aa?.can_publish_route.is_empty() {
                    Err(Off::Unavailable("no route in view to share".into()))
                } else {
                    Ok(())
                }
            }
        }
    }

    /// Whether this exact gesture is allowed now.
    pub fn gesture(&self, g: &Gesture, ep: &SeatEpisode) -> Result<(), Off> {
        match g {
            Gesture::Controller { tool, .. } => self.offered(match tool.as_str() {
                "select_scientist" => "select_scientist",
                "standing_order" => "standing_order",
                "cancel_order" => "cancel_order",
                "start_game" => "start_game",
                super::research::TOOL => super::research::TOOL,
                _ => return Err(Off::Unavailable("unsupported controller command".into())),
            }),
            Gesture::MoveZone(z) => {
                self.kind(ActionKind::Move)?;
                if ep.zones.iter().any(|q| q.zone_id == *z) {
                    Ok(())
                } else {
                    Err(Off::Unavailable(format!("no zone {z}")))
                }
            }
            Gesture::MoveRoute(r) => {
                self.kind(ActionKind::Move)?;
                let here = self.obs.and_then(|o| o.agent.zone);
                let route = ep.routes.iter().find(|q| q.route_id == *r);
                match (route, here) {
                    (None, _) => Err(Off::Unavailable(format!("no route {r}"))),
                    (Some(q), Some(z)) if q.zone_a == z || q.zone_b == z => Ok(()),
                    _ => Err(Off::Unavailable(format!(
                        "route {r} does not leave your zone"
                    ))),
                }
            }
            Gesture::Gather(n) => {
                self.kind(ActionKind::Gather)?;
                if self
                    .actions()?
                    .can_gather
                    .iter()
                    .any(|o| o.node_id == Some(*n))
                {
                    Ok(())
                } else {
                    Err(Off::Unavailable(format!("node {n} is not gatherable")))
                }
            }
            Gesture::Process { .. } | Gesture::ProcessRecipe { .. } => {
                self.kind(ActionKind::Process)?;
                if process_options(self.obs).iter().any(|(o, _)| o == g) {
                    Ok(())
                } else {
                    Err(Off::Unavailable("that slot cannot be processed".into()))
                }
            }
            Gesture::Deposit { .. } => {
                self.kind(ActionKind::Deposit)?;
                if deposit_options(self.obs).iter().any(|(o, _)| o == g) {
                    Ok(())
                } else {
                    Err(Off::Unavailable("that slot cannot be deposited".into()))
                }
            }
            Gesture::Repel(z) => {
                self.kind(ActionKind::Repel)?;
                if repel_zone(self.actions()?) == Some(*z) {
                    Ok(())
                } else {
                    Err(Off::Unavailable(format!("no leviathan in zone {z}")))
                }
            }
            Gesture::Interact(id) => {
                self.offered("interact")?;
                if self
                    .actions()?
                    .can_interact
                    .iter()
                    .any(|offer| offer.interaction_id == *id && offer.available)
                {
                    Ok(())
                } else {
                    Err(Off::Unavailable(format!(
                        "world control {id} is not available now"
                    )))
                }
            }
            Gesture::Build {
                structure_type,
                x,
                y,
            } => {
                self.offered("build")?;
                if self.actions()?.can_build.as_ref().is_some_and(|info| {
                    info.position.x == *x
                        && info.position.y == *y
                        && info.buildable.iter().any(|b| {
                            b.structure_type == *structure_type && b.can_afford && b.unlocked
                        })
                }) {
                    Ok(())
                } else {
                    Err(Off::Unavailable(
                        "construction is not affordable or unlocked here".into(),
                    ))
                }
            }
            Gesture::Repair(target) => {
                self.offered("repair")?;
                if self
                    .actions()?
                    .can_repair
                    .iter()
                    .any(|r| r.structure_id == *target)
                {
                    Ok(())
                } else {
                    Err(Off::Unavailable("structure cannot be repaired now".into()))
                }
            }
            Gesture::Maintain(subsystem) => {
                self.offered("maintain")?;
                if self
                    .actions()?
                    .can_maintain
                    .iter()
                    .any(|s| s.eq_ignore_ascii_case(subsystem))
                {
                    Ok(())
                } else {
                    Err(Off::Unavailable(
                        "subsystem cannot be maintained now".into(),
                    ))
                }
            }
            Gesture::Quarantine(target) => {
                self.offered("quarantine")?;
                if self
                    .actions()?
                    .can_quarantine
                    .as_ref()
                    .and_then(|q| q.get("targets"))
                    .and_then(Value::as_array)
                    .is_some_and(|targets| {
                        targets.iter().any(|v| v.as_u64() == Some(*target as u64))
                    })
                {
                    Ok(())
                } else if self.obs.is_some_and(super::treatment::treats) {
                    Err(Off::Unavailable("scientist cannot be treated now".into()))
                } else if let Some(obs) = self
                    .obs
                    .filter(|o| o.agent.zone != Some(ep.outpost.zone_id))
                {
                    // The picker can still be open when a repeating trip leaves home.
                    let home = ep.outpost.zone_id;
                    let name = ep
                        .zones
                        .iter()
                        .find(|z| z.zone_id == home)
                        .and_then(|z| z.name.as_deref());
                    let place = crate::ui::words::zone_name(name, home, home);
                    let filer = crate::ui::words::scientist_name(obs.agent.id as usize);
                    let mut why = format!("{filer} must file at {place}.");
                    if *target != obs.agent.id {
                        let other = crate::ui::words::scientist_name(*target as usize);
                        why.push_str(&format!(" {other} can be away."));
                    }
                    Err(Off::Unavailable(why))
                } else {
                    Err(Off::Unavailable(
                        "scientist cannot be quarantined now".into(),
                    ))
                }
            }
            Gesture::ProcessMaterial { slot, station } => {
                self.kind(ActionKind::Process)?;
                if process_options(self.obs).iter().any(|(g, _)|
                    matches!(g, Gesture::Process { slot: s, station: t } if s == slot && t == station)) &&
                    self.obs.is_some_and(|o| o.agent.inventory.iter().any(|s|
                        s.slot == *slot && s.item.as_deref() == Some("GeothermalOre"))) {
                    Ok(())
                } else { Err(Off::Unavailable("raw ore and a processing station are required".into())) }
            }
            Gesture::StoreRaw(slot) => {
                self.kind(ActionKind::Store)?;
                if self.actions()?.can_store_raw.contains(slot) {
                    Ok(())
                } else {
                    Err(Off::Unavailable("that cargo cannot be stored".into()))
                }
            }
            Gesture::TakeRaw(slot) => {
                self.kind(ActionKind::Take)?;
                if self.actions()?.can_take_raw.contains(slot) {
                    Ok(())
                } else {
                    Err(Off::Unavailable("that stored cargo cannot be taken".into()))
                }
            }
            Gesture::GiveRaw { target, slot } => {
                self.kind(ActionKind::Give)?;
                if self
                    .actions()?
                    .can_give_raw
                    .iter()
                    .any(|t| t.agent_id == *target && t.raw_inventory_slots.contains(slot))
                {
                    Ok(())
                } else {
                    Err(Off::Unavailable(
                        "that teammate is not in reach for this cargo".into(),
                    ))
                }
            }
            Gesture::SetMarker(text) => {
                self.kind(ActionKind::Note)?;
                let limit = self
                    .actions()?
                    .can_set_team_marker
                    .as_ref()
                    .map_or(MARKER_MAX_BYTES, |m| m.max_text_bytes as usize);
                if text.trim().is_empty() {
                    Err(Off::Unavailable("a team note needs text".into()))
                } else if text.len() > limit {
                    Err(Off::Unavailable(format!(
                        "the note is {} bytes; the limit is {limit}",
                        text.len()
                    )))
                } else {
                    Ok(())
                }
            }
            Gesture::ClaimTask { .. } => {
                self.kind(ActionKind::Claim)?;
                if claim_options(self.obs).iter().any(|(o, _)| o == g) {
                    Ok(())
                } else {
                    Err(Off::Unavailable(
                        "that note changed or is already claimed".into(),
                    ))
                }
            }
            Gesture::ReleaseTask { .. } => {
                self.kind(ActionKind::Release)?;
                if release_options(self.obs).iter().any(|(o, _)| o == g) {
                    Ok(())
                } else {
                    Err(Off::Unavailable("that note is not yours to release".into()))
                }
            }
            Gesture::PublishRoute(route) => {
                self.kind(ActionKind::ShareRoute)?;
                if self.actions()?.can_publish_route.contains(route) {
                    Ok(())
                } else {
                    Err(Off::Unavailable(
                        "that route is not in view to share".into(),
                    ))
                }
            }
            Gesture::WaitDone => self.kind(ActionKind::WaitDone),
            Gesture::WaitMessage => self.kind(ActionKind::WaitMessage),
            Gesture::WaitTicks(_) => self.kind(ActionKind::WaitTicks),
            Gesture::Send(_) => self.kind(ActionKind::Message),
        }
    }
}

/// The tools the seat can be offered at all (the hello's tool list): what
/// the queue checks against when no turn is open.
pub fn all_tools(tools: &[thaw_protocol::seat::SeatTool]) -> Vec<String> {
    tools.iter().map(|t| t.name.clone()).collect()
}

/// The open turn's tools, else none.
pub fn turn_tools(turn: Option<&SeatTurn>) -> Vec<String> {
    turn.map(|t| t.tools.clone()).unwrap_or_default()
}

/// The zone of the leviathan the seat can help repel, from `can_repel`
/// (`in_leviathan_zone` and `leviathan_zone`, as the sim sends it).
pub fn repel_zone(aa: &SeatAvailableActions) -> Option<u32> {
    let r = aa.can_repel.as_ref()?;
    if r.get("in_leviathan_zone").and_then(Value::as_bool) != Some(true) {
        return None;
    }
    r.get("leviathan_zone")
        .and_then(Value::as_u64)
        .map(|z| z as u32)
}

fn words(item: &str) -> String {
    crate::seat::state::resource_words(item)
}

fn slot_words(obs: &SeatObservation, slot: u32) -> String {
    obs.agent
        .inventory
        .iter()
        .find(|s| s.slot == slot)
        .and_then(|s| {
            s.item
                .as_deref()
                .map(|i| format!("{} x{:.0}", words(i), s.quantity))
        })
        .unwrap_or_else(|| "empty".into())
}

fn u64_list(v: &Value, key: &str) -> Vec<u64> {
    v.get(key)
        .and_then(Value::as_array)
        .into_iter()
        .flatten()
        .filter_map(Value::as_u64)
        .collect()
}

/// Every node the seat can gather from, with a label.
pub fn gather_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    obs.available_actions
        .can_gather
        .iter()
        .filter_map(|o| {
            let n = o.node_id?;
            let resource = words(o.resource_type.as_deref().unwrap_or("resource"));
            let what = crate::ui::words::node(
                &resource,
                o.estimated_quantity.map(|q| q as f32),
                o.estimated_quality.map(|q| q as f32),
            );
            let mut chars = what.chars();
            let what: String = chars
                .next()
                .map(|f| f.to_uppercase().chain(chars).collect())
                .unwrap_or_default();
            Some((Gesture::Gather(n), what))
        })
        .collect()
}

/// Every valid (slot, station, recipe) the seat can process, from `can_process`.
pub fn process_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    let mut out = Vec::new();
    for station in &obs.available_actions.can_process {
        let Some(id) = station.get("station_id").and_then(Value::as_u64) else {
            continue;
        };
        let slots = u64_list(station, "processable_inventory_slots");
        if let Some(recipe_data) = station.get("recipes") {
            let Some(recipes) = recipe_data.as_array() else {
                continue;
            };
            for recipe in recipes {
                let Some(slot) = recipe.get("input_slot").and_then(Value::as_u64) else {
                    continue;
                };
                let Some(recipe_id) = recipe.get("recipe_id").and_then(Value::as_str) else {
                    continue;
                };
                let Some(output_item) = recipe.get("output_item").and_then(Value::as_str) else {
                    continue;
                };
                let Some(yield_factor) = recipe.get("yield_factor").and_then(Value::as_f64) else {
                    continue;
                };
                if !slots.contains(&slot) || yield_factor <= 0.0 {
                    continue;
                }
                let slot = slot as u32;
                let output = words(output_item);
                let station_name = if id == 0 {
                    "station".into()
                } else {
                    format!("field station {id}")
                };
                out.push((
                    Gesture::ProcessRecipe {
                        slot,
                        station: id,
                        recipe_id: recipe_id.to_string(),
                        output_item: output.clone(),
                        yield_factor,
                    },
                    format!(
                        "{} into {output} (yield x{yield_factor:.2}) at the {station_name}",
                        slot_words(obs, slot),
                    ),
                ));
            }
        } else {
            for slot in slots {
                let slot = slot as u32;
                out.push((
                    Gesture::Process { slot, station: id },
                    format!(
                        "{} at the {}",
                        slot_words(obs, slot),
                        if id == 0 {
                            "station".into()
                        } else {
                            format!("field station {id}")
                        }
                    ),
                ));
            }
        }
    }
    out
}

/// Every (target, slot) the seat can deposit, from `can_deposit`.
pub fn deposit_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    let mut out = Vec::new();
    for target in &obs.available_actions.can_deposit {
        let Some(id) = target.get("target_id").and_then(Value::as_u64) else {
            continue;
        };
        let kind = target
            .get("target_type")
            .and_then(Value::as_str)
            .unwrap_or("target");
        for slot in u64_list(target, "depositable_inventory_slots") {
            let slot = slot as u32;
            out.push((
                Gesture::Deposit { target: id, slot },
                format!("{} into the {}", slot_words(obs, slot), words(kind)),
            ));
        }
    }
    out
}

/// The longest team note the board takes when the view does not say.
pub const MARKER_MAX_BYTES: usize = 64;

/// Every raw slot the seat can store in the station's cache, from
/// `can_store_raw`.
pub fn store_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    obs.available_actions
        .can_store_raw
        .iter()
        .map(|slot| (Gesture::StoreRaw(*slot), slot_words(obs, *slot)))
        .collect()
}

/// Every stack the seat can take from the station's cache, from
/// `can_take_raw` and the public `raw_cache`.
pub fn take_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    obs.available_actions
        .can_take_raw
        .iter()
        .map(|slot| {
            let what = obs
                .raw_cache
                .as_ref()
                .and_then(|c| c.slots.iter().find(|s| s.slot_index == *slot))
                .and_then(|s| {
                    s.item_type
                        .as_deref()
                        .map(|i| format!("{} x{}", words(i), s.quantity))
                })
                .unwrap_or_else(|| "stored cargo".into());
            (Gesture::TakeRaw(*slot), what)
        })
        .collect()
}

pub(super) const EMPTY_PACK: &str = "pack empty. Finish gathering before walking back";
pub(super) const NO_HANDOFF: &str = "bring raw cargo within reach of a teammate";
pub(super) const NO_DELIVERY: &str = "nothing to deposit here";

pub(super) fn give_reason(obs: Option<&SeatObservation>) -> &'static str {
    if obs.is_some_and(|o| {
        o.agent
            .inventory
            .iter()
            .all(|s| s.item.is_none() || s.quantity <= 0.)
    }) {
        EMPTY_PACK
    } else {
        NO_HANDOFF
    }
}

/// Every (teammate, raw slot) the seat can hand over, from `can_give_raw`:
/// the sim lists only teammates in reach and in this scientist's sight.
pub fn give_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    let mut out = Vec::new();
    for target in &obs.available_actions.can_give_raw {
        let name = crate::ui::words::scientist_name(target.agent_id as usize);
        for slot in &target.raw_inventory_slots {
            out.push((
                Gesture::GiveRaw {
                    target: target.agent_id,
                    slot: *slot,
                },
                format!("{} to {name}", slot_words(obs, *slot)),
            ));
        }
    }
    out
}

/// Whether the seat's scientist is quarantined in this view; a quarantined
/// scientist is offered no claim or release, as the model's board shows.
fn quarantined(obs: &SeatObservation) -> bool {
    obs.quarantined_until.as_ref().is_some_and(|rows| {
        rows.iter()
            .any(|r| r.agent_id == obs.agent.id && r.until_tick.is_some())
    })
}

fn note_words(marker: &thaw_protocol::wire::TeamMarkerWire) -> String {
    format!(
        "\"{}\" from {}",
        marker.text,
        crate::ui::words::scientist_name(marker.owner as usize)
    )
}

/// Every unclaimed note on the team board, as a claim.
pub fn claim_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    if quarantined(obs) {
        return Vec::new();
    }
    obs.team_markers
        .iter()
        .filter(|m| m.claimed_by.is_none())
        .map(|m| {
            (
                Gesture::ClaimTask {
                    owner: m.owner,
                    updated_tick: m.updated_tick,
                    text: m.text.clone(),
                },
                note_words(m),
            )
        })
        .collect()
}

/// Every note this scientist has claimed, as a release.
pub fn release_options(obs: Option<&SeatObservation>) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    if quarantined(obs) {
        return Vec::new();
    }
    obs.team_markers
        .iter()
        .filter(|m| m.claimed_by == Some(obs.agent.id))
        .map(|m| {
            (
                Gesture::ReleaseTask {
                    owner: m.owner,
                    updated_tick: m.updated_tick,
                },
                note_words(m),
            )
        })
        .collect()
}

/// Every route in view the seat can publish, from `can_publish_route`,
/// named by the zones it joins and its state as this scientist sees it.
pub fn route_options(obs: Option<&SeatObservation>, ep: &SeatEpisode) -> Vec<(Gesture, String)> {
    let Some(obs) = obs else { return Vec::new() };
    let zone = |id: u32| {
        let name = ep
            .zones
            .iter()
            .find(|z| z.zone_id == id)
            .and_then(|z| z.name.as_deref());
        crate::ui::words::zone_name(name, id, ep.outpost.zone_id)
    };
    obs.available_actions
        .can_publish_route
        .iter()
        .map(|id| {
            let ends = ep
                .routes
                .iter()
                .find(|r| r.route_id == *id)
                .map(|r| format!("{} to {}", zone(r.zone_a), zone(r.zone_b)))
                .unwrap_or_else(|| "a route in view".into());
            let state = obs
                .visible_routes
                .iter()
                .find(|r| r.route_id == Some(*id))
                .map(|r| if r.traversable { ", open" } else { ", blocked" })
                .unwrap_or_default();
            (Gesture::PublishRoute(*id), format!("{ends}{state}"))
        })
        .collect()
}

/// Whether the seat's own action is still running in this view: the sim's
/// last outcome is started or pending (the runner's own test for "in
/// flight"), or the scientist is on a route.
pub fn in_flight(obs: Option<&SeatObservation>) -> bool {
    let Some(obs) = obs else { return false };
    let result = obs
        .agent
        .last_action_outcome
        .as_ref()
        .and_then(|o| o.get("result"))
        .and_then(Value::as_str);
    let on_route = obs
        .agent
        .location
        .as_ref()
        .is_some_and(|l| l.kind == "on_route");
    matches!(result, Some("started" | "pending")) || on_route
}

/// The movement speed the seat's rules state ("speed=0.500 units/tick"),
/// which the model reads in the same prompt.
pub fn move_speed(system_prompt: &str) -> Option<f64> {
    for (i, _) in system_prompt.match_indices("speed=") {
        let rest = &system_prompt[i + "speed=".len()..];
        let num: String = rest
            .chars()
            .take_while(|c| c.is_ascii_digit() || *c == '.')
            .collect();
        if let Ok(v) = num.parse::<f64>()
            && v > 0.0
            && rest[num.len()..].trim_start().starts_with("units/tick")
        {
            return Some(v);
        }
    }
    None
}

#[derive(PartialEq)]
struct Visit(f64, u32);

impl Eq for Visit {}

impl PartialOrd for Visit {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Visit {
    // A min-heap on distance, then zone id, so ties resolve the same way
    // on every run.
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        other
            .0
            .total_cmp(&self.0)
            .then_with(|| other.1.cmp(&self.1))
    }
}

/// The shortest way between two zones over the routes `open` allows: its
/// length and the routes in order.
pub fn shortest(
    ep: &SeatEpisode,
    open: &dyn Fn(u32) -> bool,
    from: u32,
    to: u32,
) -> Option<(f64, Vec<u32>)> {
    let mut best: BTreeMap<u32, (f64, Option<(u32, u32)>)> = BTreeMap::new();
    let mut heap = BinaryHeap::new();
    best.insert(from, (0.0, None));
    heap.push(Visit(0.0, from));
    while let Some(Visit(d, z)) = heap.pop() {
        if z == to {
            break;
        }
        if best.get(&z).is_some_and(|(b, _)| d > *b) {
            continue;
        }
        for r in &ep.routes {
            if !open(r.route_id) {
                continue;
            }
            let next = if r.zone_a == z {
                r.zone_b
            } else if r.zone_b == z {
                r.zone_a
            } else {
                continue;
            };
            let nd = d + r.length;
            if best.get(&next).is_none_or(|(b, _)| nd < *b) {
                best.insert(next, (nd, Some((z, r.route_id))));
                heap.push(Visit(nd, next));
            }
        }
    }
    let (total, _) = *best.get(&to)?;
    let mut routes = Vec::new();
    let mut at = to;
    while let Some((_, Some((prev, route)))) = best.get(&at) {
        routes.push(*route);
        at = *prev;
    }
    routes.reverse();
    Some((total, routes))
}

/// The way from where the seat's scientist is to a zone: from its zone,
/// or along its route to the zone it is heading for first (the current
/// edge is committed, as the tool says).
pub fn way_to(
    ep: &SeatEpisode,
    obs: &SeatObservation,
    open: &dyn Fn(u32) -> bool,
    to: u32,
) -> Option<(f64, Vec<u32>)> {
    let loc = obs.agent.location.as_ref();
    if let Some(l) = loc.filter(|l| l.kind == "on_route")
        && let (Some(route), Some(head)) = (l.route_id, l.heading_to_zone)
    {
        let len = ep
            .routes
            .iter()
            .find(|r| r.route_id == route)
            .map_or(0.0, |r| r.length);
        let left = len * (1.0 - l.progress.unwrap_or(0.0)).clamp(0.0, 1.0);
        let (rest, mut routes) = shortest(ep, open, head, to)?;
        routes.insert(0, route);
        return Some((left + rest, routes));
    }
    let here = obs.agent.zone.or_else(|| loc.and_then(|l| l.zone_id))?;
    shortest(ep, open, here, to)
}

/// Ticks to cover a distance at the stated speed, rounded up.
pub fn eta_ticks(distance: f64, speed: f64) -> u64 {
    if speed <= 0.0 {
        return 0;
    }
    (distance / speed - 1e-9).ceil().max(0.0) as u64
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use thaw_protocol::seat::{SeatHello, SeatServerMessage, SeatView};

    fn session() -> (SeatHello, Vec<SeatView>) {
        let mut hello = None;
        let mut views = Vec::new();
        for m in fixtures::session() {
            match m {
                SeatServerMessage::Hello(h) => hello = Some(h),
                SeatServerMessage::View(v) => views.push(v),
                _ => {}
            }
        }
        (hello.unwrap(), views)
    }

    #[test]
    fn orders_have_names_in_the_sent_log() {
        let said = |tool, arguments| Call::new(tool, arguments).words(None);
        for (order, words) in [
            (
                json!({"kind":"supply_trip","lane":"thermal"}),
                "Supply heat",
            ),
            (json!({"kind":"supply_trip","lane":"power"}), "Supply power"),
            (
                json!({"kind":"supply_trip","lane":"biofilter","repeat":true}),
                "Supply filters until stopped",
            ),
            (json!({"kind":"build_relay"}), "Build relay"),
            (json!({"kind":"open_trail","control":4}), "Open the trail"),
            (json!({"kind":"treat","target":1}), "Treat Kepler"),
            (json!({"kind":"maintain"}), "Watch the station"),
        ] {
            assert_eq!(said("standing_order", order), words);
        }
        assert_eq!(said("cancel_order", json!({})), "Stop current work");
        assert_eq!(
            said("select_scientist", json!({"scientist":1})),
            "Switch to Kepler"
        );
    }

    /// The exact call of every gesture, as the model's tool schema shapes
    /// it (compare `server_hello.json` and the runner capture's tools).
    #[test]
    fn every_gesture_makes_the_models_tool_call() {
        let cases = [
            (Gesture::MoveZone(3), r#"move_to {"target_zone":3}"#),
            (Gesture::MoveRoute(1), r#"move_to {"target_route":1}"#),
            (Gesture::Gather(9), r#"gather {"resource_node":9}"#),
            (
                Gesture::Process {
                    slot: 2,
                    station: 0,
                },
                r#"process {"input_slot":2,"station":0}"#,
            ),
            (
                Gesture::Deposit { target: 0, slot: 1 },
                r#"deposit {"slot":1,"target":0}"#,
            ),
            (Gesture::Repel(4), r#"repel {"zone":4}"#),
            (Gesture::Interact(12), r#"interact {"interaction_id":12}"#),
            (Gesture::WaitDone, r#"wait_for {"max_ticks":1000}"#),
            (Gesture::WaitMessage, r#"wait_for {"max_ticks":1000}"#),
            (Gesture::WaitTicks(40), r#"advance_ticks {"ticks":40}"#),
            (Gesture::WaitTicks(0), r#"advance_ticks {"ticks":1}"#),
            (Gesture::WaitTicks(5000), r#"advance_ticks {"ticks":1000}"#),
            (
                Gesture::Send(json!({"to": "all", "kind": "claim", "zone": 2, "eta_ticks": 160})),
                r#"send_message {"eta_ticks":160,"kind":"claim","to":"all","zone":2}"#,
            ),
        ];
        for (g, want) in cases {
            assert_eq!(g.call().text(), want, "{g:?}");
        }
        assert_eq!(Gesture::MoveZone(1).source(false), "click");
        assert_eq!(Gesture::WaitDone.source(true), "key");
        assert_eq!(Gesture::Send(json!({})).source(true), "composer");
    }

    /// The runner's own calls in the recorded session use these shapes:
    /// every argument name a gesture makes appears in the session's
    /// results for that tool, and in the tool's schema.
    #[test]
    fn gesture_arguments_match_the_schemas_and_the_recorded_calls() {
        let (hello, _) = session();
        let schema = |tool: &str| -> Vec<String> {
            hello
                .tools
                .iter()
                .find(|t| t.name == tool)
                .and_then(|t| t.parameters.get("properties"))
                .and_then(Value::as_object)
                .map(|o| o.keys().cloned().collect())
                .unwrap_or_default()
        };
        let gestures = [
            Gesture::MoveZone(3),
            Gesture::MoveRoute(1),
            Gesture::Gather(9),
            Gesture::Process {
                slot: 0,
                station: 0,
            },
            Gesture::Deposit { target: 0, slot: 0 },
            Gesture::Repel(4),
            Gesture::WaitDone,
            Gesture::WaitTicks(12),
        ];
        for g in gestures {
            let call = g.call();
            let props = schema(&call.tool);
            for key in call.arguments.as_object().unwrap().keys() {
                assert!(props.contains(key), "{} has no {key}", call.tool);
            }
        }
        let mut recorded = BTreeMap::new();
        for m in fixtures::session() {
            if let SeatServerMessage::Result(r) = m {
                recorded
                    .entry(r.tool.clone())
                    .or_insert(r.arguments.clone());
            }
        }
        // The heuristic bot's calls: the same shape as the gestures'.
        assert_eq!(recorded["move_to"], Gesture::MoveZone(2).call().arguments);
        assert_eq!(recorded["gather"], Gesture::Gather(9).call().arguments);
        assert_eq!(
            recorded["process"],
            Gesture::Process {
                slot: 0,
                station: 0
            }
            .call()
            .arguments
        );
        assert_eq!(
            recorded["deposit"],
            Gesture::Deposit { target: 0, slot: 0 }.call().arguments
        );
        assert_eq!(recorded["wait_for"], Gesture::WaitDone.call().arguments);
        assert_eq!(
            recorded["advance_ticks"],
            Gesture::WaitTicks(12).call().arguments
        );
    }

    fn turn(tools: &[&str]) -> Vec<String> {
        tools.iter().map(|t| t.to_string()).collect()
    }

    #[test]
    fn quarantine_needs_the_filer_at_home_even_if_the_picker_is_still_open() {
        let (mut hello, views) = session();
        let ep = &mut hello.episode;
        let home = ep.outpost.zone_id;
        ep.zones
            .iter_mut()
            .find(|z| z.zone_id == home)
            .unwrap()
            .name = Some("Nansen".into());
        let mut obs = views[0].obs.clone();
        obs.agent.id = 0;
        obs.agent.zone = None;
        obs.available_actions.can_quarantine = None;
        let tools = turn(&["quarantine"]);
        let file = |obs: &SeatObservation, id| {
            Offer {
                tools: &tools,
                obs: Some(obs),
                arm: &hello.arm,
            }
            .gesture(&Gesture::Quarantine(id), ep)
        };
        assert_eq!(
            file(&obs, 1),
            Err(Off::Unavailable(
                "Fourier must file at Nansen. Kepler can be away.".into()
            ))
        );
        assert_eq!(
            file(&obs, 0),
            Err(Off::Unavailable("Fourier must file at Nansen.".into()))
        );
        obs.agent.zone = Some(home);
        obs.available_actions.can_quarantine = Some(json!({"targets": [1]}));
        assert_eq!(file(&obs, 1), Ok(()));
    }

    #[test]
    fn gestures_are_enabled_from_the_turns_tools_and_the_newest_view() {
        let (hello, views) = session();
        let ep = &hello.episode;
        // A view with a gather option, one with process options and one
        // with a deposit option.
        let find = |f: &dyn Fn(&SeatObservation) -> bool| {
            views.iter().map(|v| &v.obs).find(|o| f(o)).unwrap()
        };
        let gather = find(&|o| !o.available_actions.can_gather.is_empty());
        let process = find(&|o| !o.available_actions.can_process.is_empty());
        let deposit = find(&|o| !o.available_actions.can_deposit.is_empty());
        let all = turn(&[
            "observe",
            "advance_ticks",
            "wait_for",
            "move_to",
            "gather",
            "process",
            "deposit",
            "repel",
            "interact",
            "get_rules",
            "send_message",
        ]);
        fn offer<'a>(tools: &'a [String], obs: &'a SeatObservation, arm: &'a SeatArm) -> Offer<'a> {
            Offer {
                tools,
                obs: Some(obs),
                arm,
            }
        }
        let arm = &hello.arm;
        let o = offer(&all, gather, arm);
        let node = gather.available_actions.can_gather[0].node_id.unwrap();
        assert_eq!(o.gesture(&Gesture::Gather(node), ep), Ok(()));
        assert!(matches!(
            o.gesture(&Gesture::Gather(node + 1000), ep),
            Err(Off::Unavailable(_))
        ));
        assert!(matches!(
            o.kind(ActionKind::Repel),
            Err(Off::Unavailable(_))
        ));
        assert_eq!(o.kind(ActionKind::WaitDone), Ok(()));
        assert_eq!(o.kind(ActionKind::WaitTicks), Ok(()));
        assert_eq!(o.kind(ActionKind::Message), Ok(()));
        let mut interaction_obs = gather.clone();
        interaction_obs.available_actions.can_interact = vec![
            serde_json::from_value(json!({
                "interaction_id": 12,
                "name": "Release the ice gate",
                "description": "Open the crossing",
                "zone_id": 0,
                "available": true
            }))
            .unwrap(),
        ];
        let interaction_offer = offer(&all, &interaction_obs, arm);
        assert_eq!(
            interaction_offer.gesture(&Gesture::Interact(12), ep),
            Ok(())
        );
        assert!(
            interaction_offer
                .gesture(&Gesture::Interact(13), ep)
                .is_err()
        );
        let without_interact = turn(&["wait_for", "move_to"]);
        assert_eq!(
            offer(&without_interact, &interaction_obs, arm).gesture(&Gesture::Interact(12), ep),
            Err(Off::Unoffered("interact"))
        );
        interaction_obs.available_actions.can_interact[0].available = false;
        assert!(matches!(
            offer(&all, &interaction_obs, arm).gesture(&Gesture::Interact(12), ep),
            Err(Off::Unavailable(_))
        ));
        // The same view on a turn that offers no gather.
        let no_gather = turn(&["wait_for", "move_to"]);
        assert_eq!(
            offer(&no_gather, gather, arm).gesture(&Gesture::Gather(node), ep),
            Err(Off::Unoffered("gather"))
        );
        // No turn open: nothing.
        let none: Vec<String> = Vec::new();
        for k in ActionKind::ALL {
            if k.in_arm(&hello.arm) {
                assert!(
                    matches!(offer(&none, gather, arm).kind(k), Err(Off::Unoffered(_))),
                    "{k:?}"
                );
            }
        }
        // Process and deposit from the sim's own options.
        let p = process_options(Some(process));
        assert!(!p.is_empty());
        assert_eq!(offer(&all, process, arm).gesture(&p[0].0, ep), Ok(()));
        assert!(
            offer(&all, process, arm)
                .gesture(
                    &Gesture::Process {
                        slot: 99,
                        station: 0
                    },
                    ep
                )
                .is_err()
        );
        let d = deposit_options(Some(deposit));
        assert!(!d.is_empty());
        assert_eq!(offer(&all, deposit, arm).gesture(&d[0].0, ep), Ok(()));
        assert!(d[0].1.contains("into the outpost"), "{}", d[0].1);
        // A route leaves the seat's zone, or it is not a gesture.
        let at_outpost = views
            .iter()
            .map(|v| &v.obs)
            .find(|o| o.agent.zone == Some(0) && o.available_actions.can_move)
            .unwrap();
        let o = offer(&all, at_outpost, arm);
        assert_eq!(o.gesture(&Gesture::MoveRoute(1), ep), Ok(()));
        assert!(o.gesture(&Gesture::MoveRoute(6), ep).is_err());
        assert!(o.gesture(&Gesture::MoveZone(99), ep).is_err());
        // The arm decides the message entries.
        let mut arm = hello.arm.clone();
        arm.messaging = false;
        arm.wake_on_message = false;
        let o = Offer {
            tools: &all,
            obs: Some(at_outpost),
            arm: &arm,
        };
        assert_eq!(o.kind(ActionKind::Message), Err(Off::OutsideArm));
        assert_eq!(o.kind(ActionKind::WaitMessage), Err(Off::OutsideArm));
    }

    #[test]
    fn process_picker_lists_and_sends_only_offered_recipes() {
        let (hello, views) = session();
        let mut obs = views
            .iter()
            .map(|view| &view.obs)
            .find(|obs| !obs.available_actions.can_process.is_empty())
            .unwrap()
            .clone();
        obs.available_actions.can_process = vec![json!({
            "station_id": 7,
            "processable_inventory_slots": [0],
            "recipes": [
                {"input_slot": 0, "recipe_id": "ore_to_heat_cell", "output_item": "HeatCell", "yield_factor": 0.8},
                {"input_slot": 0, "recipe_id": "ore_to_fuel_rod", "output_item": "FuelRod", "yield_factor": 0.45},
                {"input_slot": 1, "recipe_id": "not_for_this_slot", "output_item": "FuelRod", "yield_factor": 1.0},
                {"input_slot": 0, "output_item": "missing id", "yield_factor": 1.0}
            ]
        })];

        let choices = process_options(Some(&obs));
        assert_eq!(choices.len(), 2);
        assert!(choices[0].1.contains("heat cell (yield x0.80)"));
        assert!(choices[1].1.contains("fuel rod (yield x0.45)"));

        let tools = turn(&["process"]);
        let offer = Offer {
            tools: &tools,
            obs: Some(&obs),
            arm: &hello.arm,
        };
        for (gesture, _) in &choices {
            assert_eq!(offer.gesture(gesture, &hello.episode), Ok(()));
        }
        assert_eq!(
            choices[1].0.call().arguments,
            json!({"input_slot": 0, "station": 7, "recipe_id": "ore_to_fuel_rod"})
        );
        assert!(
            offer
                .gesture(
                    &Gesture::ProcessRecipe {
                        slot: 0,
                        station: 7,
                        recipe_id: "unoffered_recipe".into(),
                        output_item: "FuelRod".into(),
                        yield_factor: 0.45,
                    },
                    &hello.episode,
                )
                .is_err()
        );
    }

    #[test]
    fn repel_reads_the_sims_option() {
        let (_, views) = session();
        let mut aa = views[0].obs.available_actions.clone();
        assert_eq!(repel_zone(&aa), None);
        aa.can_repel = Some(json!({"in_leviathan_zone": true, "leviathan_zone": 4,
            "current_repel_points": 1, "repel_threshold": 3}));
        assert_eq!(repel_zone(&aa), Some(4));
        aa.can_repel = Some(json!({"in_leviathan_zone": false, "leviathan_zone": 4}));
        assert_eq!(repel_zone(&aa), None);
    }

    #[test]
    fn the_way_and_the_eta_come_from_public_route_lengths() {
        let (hello, views) = session();
        let ep = &hello.episode;
        let open = |_: u32| true;
        assert_eq!(move_speed(&hello.system_prompt), Some(0.5));
        let (d, routes) = shortest(ep, &open, 0, 2).unwrap();
        assert_eq!(routes, vec![1]);
        assert_eq!(d, 80.0);
        // The recorded claim: zone 2 from the outpost at speed 0.5.
        assert_eq!(eta_ticks(d, 0.5), 160);
        let (_, routes) = shortest(ep, &open, 2, 4).unwrap();
        assert_eq!(routes, vec![1, 3, 4]);
        // A closed route is avoided.
        let closed = |r: u32| r != 1;
        let (d2, routes) = shortest(ep, &closed, 0, 2).unwrap();
        assert_eq!(routes, vec![0, 2]);
        assert!(d2 > d);
        // On a route: the rest of the edge, then the way on.
        let on_route = views
            .iter()
            .map(|v| &v.obs)
            .find(|o| {
                o.agent
                    .location
                    .as_ref()
                    .is_some_and(|l| l.kind == "on_route" && l.route_id == Some(1))
            })
            .unwrap();
        let loc = on_route.agent.location.as_ref().unwrap();
        let (d, routes) = way_to(ep, on_route, &open, loc.heading_to_zone.unwrap()).unwrap();
        assert_eq!(routes, vec![1]);
        assert!(d < 80.0 && d > 0.0);
        assert_eq!(move_speed("no speed here"), None);
    }
}
