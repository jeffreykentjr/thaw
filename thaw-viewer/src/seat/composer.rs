//! The message composer (HS-4b, `docs/reboot/human_seat_design.md`
//! section 4.3): the kinds the arm offers the model, the fields a model
//! must fill, filled from the seat's own data, and the cost before sending.
//!
//! - sighting: a node from the seat's memory (`known_nodes`): its zone,
//!   type and remembered quantity;
//! - claim: a zone, an optional resource type and an ETA the person can
//!   edit, prefilled from the route lengths and the speed the rules state;
//! - note: free text, with a live byte count against the 120-byte limit;
//! - threat and rally (the P3 fauna arms): a zone and a fauna type, or a
//!   zone and the tick to meet there.
//!
//! The kinds come from the `send_message` schema in `hello` (its `kind`
//! enum), so the composer offers what this seat's model is offered. The
//! costs mirror the tool's own rule (`openreward/server.py`
//! `MESSAGE_KIND_COSTS`, `FAUNA_MESSAGE_KIND_COSTS`, `note_cost`), which a
//! test checks against the tool description the model reads. The checks
//! are the runner's (`plan_message`): a call it would refuse is not sent.

use serde_json::{Map, Value, json};
use thaw_protocol::seat::{SeatEpisode, SeatHello, SeatObservation};

use super::input::{eta_ticks, way_to};

/// Bytes of note text the base cost covers.
pub const NOTE_FREE_BYTES: usize = 16;
/// The longest note the channel carries.
pub const NOTE_MAX_BYTES: usize = 120;
pub const RESOURCE_TYPES: [&str; 3] = ["GeothermalOre", "CryoCrystal", "XenofloraSample"];
pub const FAUNA_TYPES: [&str; 3] = ["leviathan", "stalker", "grazer"];

/// The bandwidth a kind costs before any note.
pub fn kind_cost(kind: &str) -> Option<u32> {
    match kind {
        "sighting" => Some(2),
        "claim" => Some(1),
        "note" => Some(1),
        "threat" => Some(1),
        "rally" => Some(2),
        "ping" => Some(1),
        _ => None,
    }
}

/// A note's cost: 1 plus 1 per started 16 bytes past the first 16.
pub fn note_cost(text: &str) -> u32 {
    let extra = text.len().saturating_sub(NOTE_FREE_BYTES);
    1 + extra.div_ceil(NOTE_FREE_BYTES) as u32
}

/// The kinds the seat's `send_message` offers, in the schema's order.
pub fn offered_kinds(hello: &SeatHello) -> Vec<String> {
    hello
        .tools
        .iter()
        .find(|t| t.name == "send_message")
        .and_then(|t| t.parameters.pointer("/properties/kind/enum"))
        .and_then(Value::as_array)
        .map(|a| {
            a.iter()
                .filter_map(Value::as_str)
                .filter(|kind| channel_open(hello, kind))
                .map(String::from)
                .collect()
        })
        .unwrap_or_default()
}

pub fn channel_open(hello: &SeatHello, kind: &str) -> bool {
    let wire = match kind {
        "sighting" => "ResourceSighting",
        "claim" => "Intent",
        "note" => "Note",
        "threat" => "FaunaAlert",
        "rally" => "Rally",
        "ping" => "Ping",
        _ => return false,
    };
    hello
        .episode
        .bandwidth_budget
        .channels
        .as_ref()
        .is_none_or(|channels| channels.iter().any(|channel| channel == wire))
}

/// Only current observed zones are offered for ping placement.
pub fn visible_zones(obs: Option<&SeatObservation>) -> Vec<u32> {
    let mut zones: Vec<u32> = obs
        .into_iter()
        .flat_map(|o| o.world.iter().filter_map(|z| z.zone_id).chain(o.agent.zone))
        .collect();
    zones.sort_unstable();
    zones.dedup();
    zones
}

/// A map point names its nearest public zone, with the sim's tie rule.
/// Exact placement also needs the scientist's current observed position.
pub fn point_zone(hello: &SeatHello, obs: &SeatObservation, x: f64, y: f64) -> Option<u32> {
    if !x.is_finite() || !y.is_finite() {
        return None;
    }
    let here = obs.agent.position.as_ref()?;
    let range = obs
        .agent
        .perception_range
        .unwrap_or(hello.episode.perception_range);
    if (x - here.x).hypot(y - here.y) > range {
        return None;
    }
    let zone = hello
        .episode
        .zones
        .iter()
        .min_by(|a, b| {
            (x - a.position.x)
                .hypot(y - a.position.y)
                .total_cmp(&(x - b.position.x).hypot(y - b.position.y))
                .then(a.zone_id.cmp(&b.zone_id))
        })?
        .zone_id;
    visible_zones(Some(obs)).contains(&zone).then_some(zone)
}

/// The composer's fields.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Field {
    Kind,
    To,
    /// Sighting: a remembered node.
    Subject,
    Zone,
    Ping,
    Resource,
    Quantity,
    Eta,
    Fauna,
    AtTick,
    Note,
}

impl Field {
    pub fn label(self) -> &'static str {
        match self {
            Field::Kind => "Kind",
            Field::To => "To",
            Field::Subject => "Find",
            Field::Zone => "Place",
            Field::Ping => "Signal",
            Field::Resource => "Resource",
            Field::Quantity => "Amount",
            Field::Eta => "Arriving in",
            Field::Fauna => "Creature",
            Field::AtTick => "When",
            Field::Note => "Note",
        }
    }

    /// Typed text rather than a choice.
    pub fn typed(self) -> bool {
        matches!(
            self,
            Field::Quantity | Field::Eta | Field::AtTick | Field::Note
        )
    }
}

/// The fields of a kind, in order.
pub fn fields(kind: &str) -> Vec<Field> {
    let mut f = vec![Field::Kind, Field::To];
    f.extend(match kind {
        "sighting" => vec![Field::Subject, Field::Quantity],
        "claim" => vec![Field::Zone, Field::Resource, Field::Eta],
        "threat" => vec![Field::Zone, Field::Fauna],
        "rally" => vec![Field::Zone, Field::AtTick],
        "ping" => vec![Field::Ping, Field::Zone],
        _ => vec![],
    });
    f.push(Field::Note);
    f
}

/// A remembered node a sighting can report.
#[derive(Debug, Clone, PartialEq)]
pub struct Subject {
    pub zone: u32,
    pub resource_type: String,
    pub quantity: f64,
    pub known_at_tick: u64,
}

/// A key the composer handles (from the keyboard natively, from the DOM
/// text field on the web).
#[derive(Debug, Clone, PartialEq)]
pub enum Key {
    Char(char),
    Backspace,
    Next,
    Prev,
    Left,
    Right,
}

/// The composer: a draft, the field in focus, and the choices it cycles.
#[derive(Debug, Clone, PartialEq)]
pub struct Composer {
    pub kinds: Vec<String>,
    pub kind: usize,
    /// "all" or a teammate id.
    pub recipients: Vec<String>,
    pub to: usize,
    pub subjects: Vec<Subject>,
    pub subject: usize,
    pub zones: Vec<u32>,
    pub zone: usize,
    pub ping: usize,
    pub point: Option<(f64, f64)>,
    pub ping_cost: u32,
    pub note_open: bool,
    /// The person gives a claim's arrival and a rally's time. Off where the
    /// tool states a default for them.
    pub timed: bool,
    /// None, then the three raw types.
    pub resource: usize,
    pub fauna: usize,
    pub quantity: String,
    pub eta: String,
    pub at_tick: String,
    pub note: String,
    pub field: usize,
    /// The seat's scientist, for the checks.
    pub me: u32,
    pub agent_count: u32,
    /// Set when the draft is the scientist's note for the team board
    /// (`set_team_marker`), not a radio message: the board's byte limit
    /// and the ticks a note stays up. The card then has the note row only.
    pub board: Option<(usize, u64)>,
}

/// What the composer reads from the seat at the moment it opens.
pub struct Context<'a> {
    pub hello: &'a SeatHello,
    pub obs: Option<&'a SeatObservation>,
    pub speed: Option<f64>,
    pub route_open: &'a dyn Fn(u32) -> bool,
}

impl Composer {
    /// A composer prefilled from the seat's own data. None when the seat
    /// is offered no message kind.
    pub fn open(ctx: &Context) -> Option<Composer> {
        let kinds = offered_kinds(ctx.hello);
        if kinds.is_empty() {
            return None;
        }
        let hello = ctx.hello;
        let mut recipients = vec!["all".to_string()];
        recipients.extend(hello.teammates.iter().map(|t| t.agent_id.to_string()));
        let mut subjects: Vec<Subject> = ctx
            .obs
            .map(|o| {
                o.known_nodes
                    .iter()
                    .filter_map(|n| {
                        Some(Subject {
                            zone: n.zone?,
                            resource_type: n.resource_type.clone()?,
                            quantity: n.quantity,
                            known_at_tick: n.known_at_tick,
                        })
                    })
                    .filter(|s| s.quantity > 0.0)
                    .collect()
            })
            .unwrap_or_default();
        // Newest first; one line per zone and type.
        subjects.sort_by(|a, b| {
            b.known_at_tick
                .cmp(&a.known_at_tick)
                .then(a.zone.cmp(&b.zone))
        });
        subjects.dedup_by(|a, b| a.zone == b.zone && a.resource_type == b.resource_type);
        let zones: Vec<u32> = hello.episode.zones.iter().map(|z| z.zone_id).collect();
        let mut c = Composer {
            kinds,
            kind: 0,
            recipients,
            to: 0,
            subjects,
            subject: 0,
            zones,
            zone: 0,
            ping: 0,
            point: None,
            ping_cost: hello.episode.bandwidth_budget.ping_cost.unwrap_or(1),
            note_open: channel_open(hello, "note"),
            timed: !hello.tools.iter().any(|t| {
                t.name == "send_message"
                    && t.parameters
                        .pointer("/properties/at_tick/default")
                        .is_some()
            }),
            resource: 0,
            fauna: 0,
            quantity: String::new(),
            eta: String::new(),
            at_tick: String::new(),
            note: String::new(),
            field: 0,
            me: hello.seat,
            agent_count: hello.episode.agent_count,
            board: None,
        };
        c.prefill(ctx);
        Some(c)
    }

    /// A draft of the scientist's note for the team board. None when the
    /// newest view does not offer one (`can_set_team_marker`).
    pub fn board(ctx: &Context) -> Option<Composer> {
        let info = ctx.obs?.available_actions.can_set_team_marker.as_ref()?;
        Some(Composer {
            kinds: vec!["team note".into()],
            kind: 0,
            recipients: vec!["all".into()],
            to: 0,
            subjects: Vec::new(),
            subject: 0,
            zones: Vec::new(),
            zone: 0,
            ping: 0,
            point: None,
            ping_cost: 0,
            note_open: true,
            timed: true,
            resource: 0,
            fauna: 0,
            quantity: String::new(),
            eta: String::new(),
            at_tick: String::new(),
            note: String::new(),
            field: 0,
            me: ctx.hello.seat,
            agent_count: ctx.hello.episode.agent_count,
            board: Some((info.max_text_bytes as usize, info.ttl_ticks)),
        })
    }

    /// The most bytes the note row takes: the board's limit for a team
    /// note, the channel's for a message.
    pub fn note_limit(&self) -> usize {
        self.board.map_or(NOTE_MAX_BYTES, |(limit, _)| limit)
    }

    /// Fill the fields a model must fill from the seat's data: the newest
    /// remembered node, the zone the scientist is heading for with the
    /// ETA along the public route lengths, a leviathan in view.
    pub fn prefill(&mut self, ctx: &Context) {
        let ping = self.kind_name() == "ping";
        self.zones = if ping {
            visible_zones(ctx.obs)
        } else {
            ctx.hello.episode.zones.iter().map(|z| z.zone_id).collect()
        };
        self.point = None;
        self.zone = 0;
        if let Some(s) = self.subjects.first() {
            self.quantity = format!("{}", round1(s.quantity));
        }
        let Some(obs) = ctx.obs else { return };
        // A claim is about where the scientist is going: the zone it was
        // sent to, else the newest remembered node elsewhere, else here.
        let here = obs.agent.zone;
        let heading = obs
            .agent
            .location
            .as_ref()
            .and_then(|l| l.commanded_target_zone.or(l.heading_to_zone))
            .filter(|z| Some(*z) != here)
            .or_else(|| {
                self.subjects
                    .iter()
                    .find(|s| Some(s.zone) != here)
                    .map(|s| s.zone)
            })
            .or(here);
        let lev = obs
            .visible_fauna
            .iter()
            .find(|f| f.fauna_type.as_deref() == Some("leviathan"))
            .and_then(|f| f.zone_id);
        let fauna = obs.visible_fauna.first();
        let focus = match self.kind_name() {
            "ping" => obs.agent.zone,
            "threat" => fauna.and_then(|f| f.zone_id).or(obs.agent.zone),
            "rally" => lev.or(obs.agent.zone),
            _ => heading,
        };
        if let Some(z) = focus.and_then(|z| self.zones.iter().position(|q| *q == z)) {
            self.zone = z;
        }
        if let Some(t) = fauna
            .and_then(|f| f.fauna_type.as_deref())
            .and_then(|t| FAUNA_TYPES.iter().position(|q| *q == t))
        {
            self.fauna = t;
        }
        let zone = self.zones.get(self.zone).copied();
        // A claim names the type the seat remembers in that zone.
        if let Some(z) = zone {
            self.resource = self
                .subjects
                .iter()
                .find(|s| s.zone == z)
                .and_then(|s| RESOURCE_TYPES.iter().position(|r| *r == s.resource_type))
                .map_or(0, |i| i + 1);
        }
        self.refresh_eta(ctx);
    }

    /// The ETA and the rally tick from the zone chosen now.
    pub fn refresh_eta(&mut self, ctx: &Context) {
        let (Some(obs), Some(speed), Some(z)) = (ctx.obs, ctx.speed, self.zones.get(self.zone))
        else {
            return;
        };
        if let Some((d, _)) = way_to(&ctx.hello.episode, obs, ctx.route_open, *z) {
            let eta = eta_ticks(d, speed);
            self.eta = eta.to_string();
            self.at_tick = (obs.tick + eta).to_string();
        }
    }

    pub fn kind_name(&self) -> &str {
        self.kinds.get(self.kind).map_or("note", String::as_str)
    }

    pub fn fields(&self) -> Vec<Field> {
        if self.board.is_some() {
            return vec![Field::Note];
        }
        let mut out = fields(self.kind_name());
        if !self.note_open {
            out.retain(|f| *f != Field::Note);
        }
        if !self.timed {
            out.retain(|f| !matches!(f, Field::Eta | Field::AtTick));
        }
        out
    }

    pub fn focused(&self) -> Field {
        let f = self.fields();
        f[self.field.min(f.len() - 1)]
    }

    /// Whether the arrows change the field in focus.
    pub fn arrows(&self) -> bool {
        match self.focused() {
            Field::Kind => self.kinds.len() > 1,
            Field::To => self.recipients.len() > 1,
            Field::Subject => self.subjects.len() > 1,
            Field::Zone => self.zones.len() > 1,
            Field::Note => false,
            _ => true,
        }
    }

    /// Handle one key. Returns true when the draft changed.
    pub fn key(&mut self, key: Key, ctx: &Context) -> bool {
        let n = self.fields().len();
        let field = self.focused();
        match key {
            Key::Next => {
                self.field = (self.field + 1) % n;
                false
            }
            Key::Prev => {
                self.field = (self.field + n - 1) % n;
                false
            }
            Key::Left | Key::Right => {
                let step: i64 = if key == Key::Right { 1 } else { -1 };
                self.cycle(field, step, ctx);
                true
            }
            Key::Backspace => {
                if let Some(t) = self.text_mut(field) {
                    t.pop();
                    true
                } else {
                    false
                }
            }
            Key::Char(c) => {
                let numeric = matches!(field, Field::Eta | Field::AtTick);
                let decimal = field == Field::Quantity;
                match self.text_mut(field) {
                    Some(t) if field == Field::Note => {
                        if !c.is_control() {
                            t.push(c);
                        }
                        true
                    }
                    Some(t)
                        if (numeric && c.is_ascii_digit())
                            || (decimal && (c.is_ascii_digit() || c == '.')) =>
                    {
                        t.push(c);
                        true
                    }
                    _ => false,
                }
            }
        }
    }

    fn text_mut(&mut self, field: Field) -> Option<&mut String> {
        match field {
            Field::Quantity => Some(&mut self.quantity),
            Field::Eta => Some(&mut self.eta),
            Field::AtTick => Some(&mut self.at_tick),
            Field::Note => Some(&mut self.note),
            _ => None,
        }
    }

    fn cycle(&mut self, field: Field, step: i64, ctx: &Context) {
        let wrap = |i: usize, n: usize| -> usize {
            if n == 0 {
                0
            } else {
                (i as i64 + step).rem_euclid(n as i64) as usize
            }
        };
        match field {
            Field::Kind => {
                self.kind = wrap(self.kind, self.kinds.len());
                self.field = 0;
                self.prefill(ctx);
            }
            Field::To => self.to = wrap(self.to, self.recipients.len()),
            Field::Subject => {
                self.subject = wrap(self.subject, self.subjects.len());
                if let Some(s) = self.subjects.get(self.subject) {
                    self.quantity = format!("{}", round1(s.quantity));
                }
            }
            Field::Zone => {
                self.zone = wrap(self.zone, self.zones.len());
                self.point = None;
                self.refresh_eta(ctx);
            }
            Field::Ping => self.ping = wrap(self.ping, crate::pings::KINDS.len()),
            Field::Resource => self.resource = wrap(self.resource, RESOURCE_TYPES.len() + 1),
            Field::Fauna => self.fauna = wrap(self.fauna, FAUNA_TYPES.len()),
            Field::Quantity | Field::Eta | Field::AtTick => {
                let (text, by) = match field {
                    Field::Quantity => (&mut self.quantity, 1.0),
                    Field::Eta => (&mut self.eta, 10.0),
                    _ => (&mut self.at_tick, 50.0),
                };
                let v = text.parse::<f64>().unwrap_or(0.0) + by * step as f64;
                *text = format!("{}", round1(v.max(0.0)));
            }
            Field::Note => {}
        }
    }

    /// A field's value as the card shows it.
    pub fn value(&self, field: Field, ep: &SeatEpisode) -> String {
        let zone_words = |z: u32| {
            ep.zones
                .iter()
                .find(|q| q.zone_id == z)
                .map(|q| crate::ui::words::zone_name(q.name.as_deref(), z, ep.outpost.zone_id))
                .unwrap_or_else(|| format!("Zone {z}"))
        };
        match field {
            Field::Kind => self.kind_name().to_string(),
            Field::To => match self.recipients.get(self.to).map(String::as_str) {
                Some("all") | None => "all".into(),
                Some(id) => id
                    .parse::<usize>()
                    .map(crate::ui::words::scientist_name)
                    .unwrap_or_else(|_| id.to_string()),
            },
            Field::Subject => self.subjects.get(self.subject).map_or_else(
                || "no remembered node".into(),
                |s| {
                    format!(
                        "{} at {}, seen at {}",
                        crate::seat::state::resource_words(&s.resource_type),
                        zone_words(s.zone),
                        crate::ui::words::mission_clock(
                            s.known_at_tick as f64,
                            crate::ui::words::DEFAULT_TICK_RATE
                        )
                    )
                },
            ),
            Field::Zone => self.zones.get(self.zone).map_or_else(
                || "none visible".into(),
                |z| {
                    let place = zone_words(*z);
                    if self.point.is_some() {
                        format!("{place} (map point)")
                    } else {
                        place
                    }
                },
            ),
            Field::Ping => crate::pings::KINDS[self.ping.min(5)].to_string(),
            Field::Resource => match self.resource {
                0 => "none".into(),
                i => crate::seat::state::resource_words(RESOURCE_TYPES[i - 1]),
            },
            Field::Fauna => FAUNA_TYPES[self.fauna.min(2)].to_string(),
            Field::Quantity => self.quantity.clone(),
            Field::Eta => self.eta.clone(),
            Field::AtTick => self.at_tick.clone(),
            Field::Note => self.note.clone(),
        }
    }

    /// The tool's arguments, in the model's shape (the schema's names and
    /// types: `to` a string, ids and ticks integers, quantity a number).
    pub fn arguments(&self) -> Value {
        let kind = self.kind_name();
        let mut a = Map::new();
        a.insert(
            "to".into(),
            Value::String(
                self.recipients
                    .get(self.to)
                    .cloned()
                    .unwrap_or("all".into()),
            ),
        );
        a.insert("kind".into(), Value::String(kind.to_string()));
        let zone = self.zones.get(self.zone).copied();
        match kind {
            "ping" => {
                a.insert("ping".into(), json!(crate::pings::KINDS[self.ping.min(5)]));
                if let Some(z) = zone {
                    a.insert("zone".into(), json!(z));
                }
                if let Some((x, y)) = self.point {
                    a.insert("x".into(), json!(x));
                    a.insert("y".into(), json!(y));
                }
            }
            "sighting" => {
                if let Some(s) = self.subjects.get(self.subject) {
                    a.insert("zone".into(), json!(s.zone));
                    a.insert("resource_type".into(), json!(s.resource_type));
                }
                if let Ok(q) = self.quantity.parse::<f64>() {
                    a.insert("quantity".into(), json!(q));
                }
            }
            "claim" => {
                if let Some(z) = zone {
                    a.insert("zone".into(), json!(z));
                }
                if self.resource > 0 {
                    a.insert(
                        "resource_type".into(),
                        json!(RESOURCE_TYPES[self.resource - 1]),
                    );
                }
                if let Ok(t) = self.eta.parse::<f64>()
                    && self.timed
                {
                    a.insert("eta_ticks".into(), json!(t as u64));
                }
            }
            "threat" => {
                if let Some(z) = zone {
                    a.insert("zone".into(), json!(z));
                }
                a.insert("fauna_type".into(), json!(FAUNA_TYPES[self.fauna.min(2)]));
            }
            "rally" => {
                if let Some(z) = zone {
                    a.insert("zone".into(), json!(z));
                }
                if let Ok(t) = self.at_tick.parse::<f64>()
                    && self.timed
                {
                    a.insert("at_tick".into(), json!(t as u64));
                }
            }
            _ => {}
        }
        if !self.note.is_empty() {
            a.insert("note".into(), Value::String(self.note.clone()));
        }
        Value::Object(a)
    }

    /// The call's cost: the kind's base cost, and a note's cost when a
    /// note is attached or is the message (a note on a sighting or a claim
    /// goes as a second message, charged separately).
    pub fn cost(&self) -> u32 {
        if self.board.is_some() {
            // The board is not the radio: a note there uses no bandwidth.
            return 0;
        }
        let kind = self.kind_name();
        let base = if kind == "ping" {
            self.ping_cost
        } else if kind == "note" {
            0
        } else {
            kind_cost(kind).unwrap_or(0)
        };
        let note = if self.note.is_empty() {
            0
        } else {
            note_cost(&self.note)
        };
        base + note
    }

    /// The cost as words: "Costs 3 (claim 1, note 2)".
    #[cfg(test)]
    pub fn cost_words(&self) -> String {
        let kind = self.kind_name();
        let total = self.cost();
        if kind != "note" && !self.note.is_empty() {
            format!(
                "Costs {total} ({kind} {}, note {})",
                kind_cost(kind).unwrap_or(0),
                note_cost(&self.note)
            )
        } else {
            format!("Costs {total}")
        }
    }

    /// Why the runner would refuse this call before sending it (its
    /// `plan_message` checks), empty when it would go out.
    pub fn problems(&self, bandwidth_remaining: Option<f64>) -> Vec<String> {
        let mut out = Vec::new();
        if let Some((limit, _)) = self.board {
            // The runner's own checks for set_team_marker.
            if self.note.trim().is_empty() {
                out.push("a team note needs text".into());
            }
            if self.note.len() > limit {
                out.push(format!(
                    "the note is {} bytes; the limit is {limit}",
                    self.note.len()
                ));
            }
            return out;
        }
        let kind = self.kind_name();
        if kind_cost(kind).is_none() {
            out.push(format!("unknown kind {kind}"));
        }
        if let Some(id) = self.recipients.get(self.to).filter(|t| *t != "all") {
            match id.parse::<u32>() {
                Ok(a) if a == self.me => out.push("that is you".into()),
                Ok(a) if a >= self.agent_count => out.push(format!("no teammate {a}")),
                Ok(_) => {}
                Err(_) => out.push(format!("no teammate {id}")),
            }
        }
        match kind {
            "sighting" => {
                if self.subjects.get(self.subject).is_none() {
                    out.push("a sighting needs a remembered node".into());
                }
                if self.quantity.parse::<f64>().is_err() {
                    out.push("a sighting needs a quantity".into());
                }
            }
            "claim" | "threat" | "ping" if self.zones.get(self.zone).is_none() => {
                out.push(format!("a {kind} needs a zone"));
            }
            "rally" => {
                if self.zones.get(self.zone).is_none() {
                    out.push("a rally needs a zone".into());
                }
                if self.timed && self.at_tick.parse::<f64>().is_err() {
                    out.push("a rally needs the tick to meet".into());
                }
            }
            "note" if self.note.is_empty() => out.push("a note needs text".into()),
            _ => {}
        }
        if !self.note_open && !self.note.is_empty() {
            out.push("the note channel is closed on this mission; send no note".into());
        }
        if self.note.len() > NOTE_MAX_BYTES {
            out.push(format!(
                "the note is {} bytes; the limit is {NOTE_MAX_BYTES}",
                self.note.len()
            ));
        }
        if let Some(left) = bandwidth_remaining
            && f64::from(self.cost()) > left
        {
            out.push(format!(
                "the call costs {} units and {left:.0} remain",
                self.cost()
            ));
        }
        out
    }

    /// Recheck the current offers and observation immediately before a send.
    pub fn current_problems(&self, ctx: &Context) -> Vec<String> {
        if self.board.is_some() {
            let mut out = self.problems(None);
            if ctx
                .obs
                .is_none_or(|o| o.available_actions.can_set_team_marker.is_none())
            {
                out.push("no team note can be left here now".into());
            }
            return out;
        }
        let left = ctx
            .obs
            .and_then(|o| o.available_actions.can_send_message.as_ref())
            .and_then(|s| s.bandwidth_remaining);
        let mut draft = self.clone();
        draft.ping_cost = ctx.hello.episode.bandwidth_budget.ping_cost.unwrap_or(1);
        draft.note_open = channel_open(ctx.hello, "note");
        let mut out = draft.problems(left);
        if ctx
            .obs
            .is_none_or(|o| o.available_actions.can_send_message.is_none())
        {
            out.push("no message channel now".into());
        }
        if !offered_kinds(ctx.hello)
            .iter()
            .any(|k| k == self.kind_name())
        {
            out.push("this message channel is no longer offered".into());
        }
        if self.kind_name() == "ping" {
            let zone = self.zones.get(self.zone).copied();
            if !zone.is_some_and(|z| visible_zones(ctx.obs).contains(&z)) {
                out.push("choose a currently visible place".into());
            }
            if let Some((x, y)) = self.point
                && ctx.obs.and_then(|o| point_zone(ctx.hello, o, x, y)) != zone
            {
                out.push("the map point is no longer visible".into());
            }
        }
        out
    }
}

fn round1(v: f64) -> f64 {
    (v * 10.0).round() / 10.0
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use thaw_protocol::seat::{SeatServerMessage, SeatView};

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

    fn ctx<'a>(hello: &'a SeatHello, obs: Option<&'a SeatObservation>) -> Context<'a> {
        Context {
            hello,
            obs,
            speed: Some(0.5),
            route_open: &|_| true,
        }
    }

    #[test]
    fn pings_use_current_schema_cost_channels_and_visible_places() {
        let (mut hello, views) = session();
        hello
            .tools
            .iter_mut()
            .find(|t| t.name == "send_message")
            .unwrap()
            .parameters["properties"]["kind"]["enum"] = json!(["note", "ping"]);
        hello.episode.bandwidth_budget.ping_cost = Some(0);
        hello.episode.bandwidth_budget.channels = Some(vec!["Ping".into()]);
        let mut obs = views[0].obs.clone();
        obs.agent.zone = Some(0);
        obs.agent.position = Some(thaw_protocol::seat::SeatPoint { x: 0.0, y: 0.0 });
        obs.world.retain(|z| z.zone_id == Some(0));
        let cx = ctx(&hello, Some(&obs));
        let mut c = Composer::open(&cx).unwrap();
        assert_eq!(c.kinds, vec!["ping"]);
        assert_eq!(c.zones, vec![0]);
        assert!(!c.fields().contains(&Field::Note));
        assert_eq!(c.cost(), 0);
        c.ping = 3;
        c.point = Some((1.0, 2.0));
        c.to = 1;
        assert_eq!(
            c.arguments(),
            json!({"to":"1", "kind":"ping", "ping":"danger", "zone":0, "x":1.0, "y":2.0})
        );
        assert!(c.current_problems(&cx).is_empty());
        c.note = "hidden note".into();
        assert!(
            c.current_problems(&cx)
                .iter()
                .any(|p| p.contains("note channel is closed"))
        );
        c.note.clear();
        hello.episode.bandwidth_budget.ping_cost = Some(7);
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .bandwidth_remaining = Some(2.0);
        let cx = ctx(&hello, Some(&obs));
        assert!(
            c.current_problems(&cx)
                .iter()
                .any(|p| p.contains("costs 7 units"))
        );
        c.point = Some((1000.0, 1000.0));
        assert!(
            c.current_problems(&cx)
                .iter()
                .any(|p| p.contains("no longer visible"))
        );
        hello.episode.bandwidth_budget.channels = Some(vec![]);
        assert!(Composer::open(&ctx(&hello, Some(&obs))).is_none());
    }

    #[test]
    fn each_ping_word_and_zone_choice_make_exact_tool_arguments() {
        let (mut hello, views) = session();
        hello
            .tools
            .iter_mut()
            .find(|t| t.name == "send_message")
            .unwrap()
            .parameters["properties"]["kind"]["enum"] = json!(["ping"]);
        let cx = ctx(&hello, Some(&views[0].obs));
        let mut c = Composer::open(&cx).unwrap();
        c.field = c.fields().iter().position(|f| *f == Field::Ping).unwrap();
        for word in crate::pings::KINDS {
            assert_eq!(
                c.arguments(),
                json!({"to":"all", "kind":"ping", "ping":word, "zone":c.zones[c.zone]})
            );
            c.key(Key::Right, &cx);
        }
        assert_eq!(c.ping, 0);
        c.point = Some((0.0, 0.0));
        c.field = c.fields().iter().position(|f| *f == Field::Zone).unwrap();
        c.key(Key::Right, &cx);
        assert_eq!(c.point, None);
        assert!(c.arguments().get("x").is_none());
    }

    /// The costs are the ones the model's tool description states.
    #[test]
    fn the_costs_are_the_tools_own() {
        let (hello, _) = session();
        let desc = &hello
            .tools
            .iter()
            .find(|t| t.name == "send_message")
            .unwrap()
            .description;
        for (kind, cost) in [("sighting", 2), ("claim", 1)] {
            let unit = if cost == 1 { "unit" } else { "units" };
            assert!(
                desc.contains(&format!("kind {kind}"))
                    && desc.contains(&format!("costs {cost} {unit}")),
                "{kind}: {desc}"
            );
            assert_eq!(kind_cost(kind), Some(cost));
        }
        assert!(desc.contains("costs 1 plus 1 per started 16 bytes past the first 16"));
        assert!(desc.contains("a 40-byte note costs 3"));
        assert!(desc.contains("at most 120 bytes"));
        assert_eq!(note_cost(&"x".repeat(40)), 3);
        assert_eq!(note_cost(""), 1);
        assert_eq!(note_cost(&"x".repeat(16)), 1);
        assert_eq!(note_cost(&"x".repeat(17)), 2);
        assert_eq!(note_cost(&"x".repeat(32)), 2);
        assert_eq!(note_cost(&"x".repeat(33)), 3);
        // Bytes, not characters.
        assert_eq!(note_cost(&"\u{e9}".repeat(9)), 2);
        // The fauna kinds (the P3 tool text states them as threat 1, rally
        // 2).
        assert_eq!(kind_cost("threat"), Some(1));
        assert_eq!(kind_cost("rally"), Some(2));
        assert_eq!(kind_cost("gossip"), None);
    }

    #[test]
    fn the_kinds_are_the_arms() {
        let (mut hello, views) = session();
        assert_eq!(offered_kinds(&hello), vec!["sighting", "claim", "note"]);
        let c = Composer::open(&ctx(&hello, Some(&views[0].obs))).unwrap();
        assert_eq!(c.kinds, vec!["sighting", "claim", "note"]);
        // A fauna arm's schema adds threat and rally.
        for t in &mut hello.tools {
            if t.name == "send_message" {
                t.parameters["properties"]["kind"]["enum"] =
                    json!(["sighting", "claim", "note", "threat", "rally"]);
            }
        }
        let c = Composer::open(&ctx(&hello, Some(&views[0].obs))).unwrap();
        assert_eq!(c.kinds.len(), 5);
        // No send_message tool: no composer.
        hello.tools.retain(|t| t.name != "send_message");
        assert!(Composer::open(&ctx(&hello, None)).is_none());
    }

    fn with_memory(views: &[SeatView]) -> &SeatObservation {
        views
            .iter()
            .map(|v| &v.obs)
            .find(|o| o.known_nodes.len() >= 2 && o.agent.zone == Some(0))
            .unwrap()
    }

    #[test]
    fn each_kind_makes_the_models_call_with_its_cost() {
        let (hello, views) = session();
        let obs = with_memory(&views);
        let cx = ctx(&hello, Some(obs));
        let mut c = Composer::open(&cx).unwrap();
        // Sighting: the newest remembered node, its quantity.
        assert_eq!(c.kind_name(), "sighting");
        let s = c.subjects[0].clone();
        let args = c.arguments();
        assert_eq!(args["to"], "all");
        assert_eq!(args["kind"], "sighting");
        assert_eq!(args["zone"], json!(s.zone));
        assert_eq!(args["resource_type"], json!(s.resource_type));
        assert!(args.get("note").is_none());
        assert_eq!(c.cost(), 2);
        assert!(
            c.problems(Some(10.0)).is_empty(),
            "{:?}",
            c.problems(Some(10.0))
        );
        assert_eq!(
            c.problems(Some(1.0)),
            vec!["the call costs 2 units and 1 remain"]
        );
        // A note on it goes as a second message, charged separately.
        c.field = c.fields().iter().position(|f| *f == Field::Note).unwrap();
        for ch in "ore here, heavy".chars() {
            c.key(Key::Char(ch), &cx);
        }
        assert_eq!(c.arguments()["note"], "ore here, heavy");
        assert_eq!(c.cost(), 3);
        assert_eq!(c.cost_words(), "Costs 3 (sighting 2, note 1)");
        // Claim: a zone, the remembered type there, an ETA from the way.
        c.field = 0;
        c.key(Key::Right, &cx);
        assert_eq!(c.kind_name(), "claim");
        let args = c.arguments();
        let zone = args["zone"].as_u64().unwrap() as u32;
        let (d, _) = super::super::input::way_to(&hello.episode, obs, &|_| true, zone).unwrap();
        assert_eq!(args["eta_ticks"], json!(eta_ticks(d, 0.5)));
        assert_eq!(c.cost(), 1 + note_cost("ore here, heavy"));
        // The ETA is the person's to edit.
        c.field = c.fields().iter().position(|f| *f == Field::Eta).unwrap();
        c.key(Key::Backspace, &cx);
        c.key(Key::Backspace, &cx);
        c.key(Key::Backspace, &cx);
        c.key(Key::Backspace, &cx);
        c.key(Key::Char('9'), &cx);
        c.key(Key::Char('x'), &cx);
        assert_eq!(c.arguments()["eta_ticks"], json!(9));
        // Note: text only, 1 plus 1 per started 16 bytes past 16.
        c.field = 0;
        c.key(Key::Right, &cx);
        assert_eq!(c.kind_name(), "note");
        c.note.clear();
        assert_eq!(c.problems(Some(10.0)), vec!["a note needs text"]);
        c.note = "x".repeat(40);
        assert_eq!(c.cost(), 3);
        assert_eq!(c.cost_words(), "Costs 3");
        assert_eq!(
            c.arguments(),
            json!({"to": "all", "kind": "note", "note": "x".repeat(40)})
        );
        c.note = "x".repeat(121);
        assert_eq!(c.cost(), 8);
        assert_eq!(
            c.problems(Some(10.0)),
            vec!["the note is 121 bytes; the limit is 120"]
        );
        // A teammate by id, as the schema's string.
        c.note = "hi".into();
        c.field = 1;
        c.key(Key::Right, &cx);
        assert_eq!(c.arguments()["to"], "1");
        assert!(c.problems(Some(10.0)).is_empty());
    }

    #[test]
    fn the_fauna_kinds_fill_their_fields() {
        let (mut hello, views) = session();
        for t in &mut hello.tools {
            if t.name == "send_message" {
                t.parameters["properties"]["kind"]["enum"] =
                    json!(["sighting", "claim", "note", "threat", "rally"]);
            }
        }
        let obs = with_memory(&views);
        let cx = ctx(&hello, Some(obs));
        let mut c = Composer::open(&cx).unwrap();
        c.kind = 3;
        c.prefill(&cx);
        assert_eq!(
            c.fields(),
            vec![
                Field::Kind,
                Field::To,
                Field::Zone,
                Field::Fauna,
                Field::Note
            ]
        );
        let a = c.arguments();
        assert_eq!(a["kind"], "threat");
        assert_eq!(a["zone"], json!(obs.agent.zone.unwrap()));
        assert_eq!(a["fauna_type"], "leviathan");
        assert_eq!(c.cost(), 1);
        c.kind = 4;
        c.prefill(&cx);
        let a = c.arguments();
        assert_eq!(a["kind"], "rally");
        assert!(a["at_tick"].as_u64().unwrap() >= obs.tick);
        assert_eq!(c.cost(), 2);
    }
}
