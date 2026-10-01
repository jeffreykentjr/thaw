//! The message layer (M), `docs/reboot/ui_design.md` section 2.2.
//!
//! Who talked to whom, when, at what cost, and what happened to each
//! message. Sends and receipts come from the spectator frames when they
//! carry them (UI-8: every send with the sim's receipt, and the messages
//! corruption injected), which works live too; else from the sidecar's
//! `message` rows; else only the newest delivered message of each
//! scientist is shown, labeled so. Read and uptake always come from the
//! sidecar.
//!
//! - A send: a ring expands from the sender to its comm range over half a
//!   second of screen time at the current speed, then fades; above 480
//!   ticks a second only the static marks remain. The comm range is
//!   derived as the sim computes it (`effective_comm_range`): base range
//!   times one minus 0.8 times the biosphere activity of the sender's zone,
//!   times 0.5 with outpost power down, times 1.5 with an operational relay
//!   in the sender's zone, floored at the shortest route.
//! - Delivered: a solid line in the sender's color to each recipient, with
//!   a chip at its middle ("sighting z2 ore, 2": kind, zone, resource,
//!   cost). A teammate the send was meant for but did not reach: a dashed
//!   warning line ending in a cross. Rejected before charging
//!   (no_bandwidth, too_long, invalid_target): a cross at the sender with
//!   the status word. Marks stay 240 ticks, as bubbles do.
//! - A scientist focused: marks not about it dim; its unread count
//!   (delivered, not yet rendered by its controller) shows as a badge; a
//!   message it took up gets a dotted line from its chip to the zone its
//!   next move went to.
//! - At most three overlay texts on the map (section 4, rule 5), thinking
//!   labels included: past that the oldest chips fold into one "+N" at
//!   their sender.
//! - An injected message draws the same marks; its chip starts with
//!   "injected" and the inspector says so.
//!
//! Lines and rings are `Segment` quads, like the fog layer's (gizmos draw
//! over everything). The inspector's messages section lists the focused
//! scientist's sends, receipts and inbox with read and uptake ticks.

use std::any::Any;
use std::collections::{BTreeMap, HashSet};

use bevy::prelude::*;
use bevy::sprite::Anchor;
use serde_json::Value;

use crate::agents::{BUBBLE_TICKS, spread};
use crate::derived::distance;
use crate::focus::{Focus, Layers};
use crate::inspector::{InspectorCtx, Line, Section, register_section};
use crate::live::ViewState;
use crate::map::label_font;
use crate::overlay_decisions::{DecisionsDraw, ThinkingLabels};
use crate::overlay_fog::perceived;
use crate::palette;
use crate::playback::Playback;
use crate::replay::{DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};
use crate::sidecar::{MessageRow, MsgKey, Sidecar, SidecarRes, Table};
use crate::view::{LEGEND_HEIGHT, ScreenScaled, Segment, ViewScale};

/// Ticks a send's marks stay on the map.
pub const LINE_TICKS: u64 = BUBBLE_TICKS;
/// Screen seconds a send's ring takes to reach the comm range, and to fade.
pub const PULSE_SECONDS: f32 = 0.5;
/// Above this playback speed (ticks a second) the ring is skipped.
pub const PULSE_MAX_SPEED: f32 = 480.0;
/// Overlay texts on the map at once (section 4, rule 5).
pub const TEXT_BUDGET: usize = 3;
/// Statuses of a send refused before it was charged.
pub const REJECTED: [&str; 3] = ["no_bandwidth", "too_long", "invalid_target"];
/// Biosphere interference per unit of activity (the sim's 0.8).
const INTERFERENCE: f32 = 0.8;
/// Range multiplier with an operational relay in the sender's zone.
const RELAY_FACTOR: f32 = 1.5;

const RING_SEGMENTS: usize = 72;
const LINE_PX: f32 = 1.6;
const DASH_PX: f32 = 7.0;
const GAP_PX: f32 = 5.0;
const DOT_PX: f32 = 2.0;
const DOT_GAP_PX: f32 = 4.0;
const CROSS_PX: f32 = 8.0;
/// A line shorter than twice this on screen has its chip under the sender.
const SHORT_LINE_PX: f32 = 30.0;
/// Depths (section 4, rule 1): range rings at 5, lines at 8, chips at 34.
const RING_Z: f32 = 5.2;
const LINE_Z: f32 = 8.0;
const CHIP_Z: f32 = 34.0;
/// Pool sizes: segments (lines, dashes, crosses, rings) and texts.
const STROKES: usize = 900;
const LABELS: usize = 14;

/// What happened to a send.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Fate {
    Delivered,
    OutOfRange,
    Rejected,
    /// A status this viewer does not know, or none.
    Unknown,
}

pub fn fate(status: Option<&str>) -> Fate {
    match status {
        Some("delivered") => Fate::Delivered,
        Some("out_of_range") => Fate::OutOfRange,
        Some(s) if REJECTED.contains(&s) => Fate::Rejected,
        _ => Fate::Unknown,
    }
}

/// The zone whose center is nearest a point.
pub fn nearest_zone(map: &MapData, p: Vec2) -> Option<u32> {
    map.zones
        .iter()
        .min_by(|a, b| {
            distance(Vec2::new(a.x, a.y), p).total_cmp(&distance(Vec2::new(b.x, b.y), p))
        })
        .map(|z| z.id)
}

/// Scientist `agent`'s comm range at a frame, as the sim's
/// `effective_comm_range` computes it. None when the source has no comm
/// base range. A relay counts for the zone its position is nearest.
pub fn comm_range(ep: &EpisodeInfo, map: &MapData, frame: &Frame, agent: usize) -> Option<f32> {
    let base = ep.comm_base_range?;
    let a = frame.agents.get(agent)?;
    let bio = a
        .zone
        .and_then(|z| frame.zones.as_ref()?.iter().find(|zf| zf.id == z))
        .map(|zf| zf.bio)
        .unwrap_or(0.0);
    let mut range = base * (1.0 - INTERFERENCE * bio) * frame.comm_factor();
    let relay = a.zone.is_some_and(|z| {
        frame.structures.iter().any(|s| {
            s.kind == "comm_relay" && s.op && nearest_zone(map, Vec2::new(s.x, s.y)) == Some(z)
        })
    });
    if relay {
        range *= RELAY_FACTOR;
    }
    Some(range.max(ep.shortest_route.unwrap_or(0.0)))
}

/// The teammates a send was meant for: one agent, or every other
/// scientist for a broadcast.
pub fn intended(target: &Value, sender: usize, count: usize) -> Vec<usize> {
    match target {
        Value::String(s) if s == "Broadcast" => (0..count).filter(|k| *k != sender).collect(),
        Value::Object(o) => o
            .get("Agent")
            .and_then(Value::as_u64)
            .map(|k| vec![k as usize])
            .unwrap_or_default(),
        _ => Vec::new(),
    }
}

/// "ore" for GeothermalOre or geothermal_ore.
pub fn resource_short(name: &str) -> String {
    let n = name.to_lowercase().replace('_', "");
    if n.contains("geothermal") || n.contains("ore") {
        "ore".into()
    } else if n.contains("cryo") || n.contains("crystal") {
        "cryo".into()
    } else if n.contains("xeno") || n.contains("flora") {
        "flora".into()
    } else {
        crate::markers::words(name)
    }
}

/// The message's kind, zone and resource as the chip shows them:
/// "sighting z2 ore".
pub fn content_text(m: &MessageRow) -> String {
    let kind = m
        .content
        .get("kind")
        .and_then(Value::as_str)
        .map(crate::markers::words)
        .or_else(|| {
            m.payload
                .as_ref()
                .and_then(Value::as_object)
                .and_then(|o| o.keys().next())
                .map(|k| crate::markers::words(k))
        })
        .unwrap_or_else(|| "message".into());
    let mut s = kind;
    if let Some(z) = m.content.get("zone").and_then(Value::as_u64) {
        s.push_str(&format!(" z{z}"));
    }
    if let Some(r) = m.content.get("resource_type").and_then(Value::as_str) {
        s.push_str(&format!(" {}", resource_short(r)));
    }
    s
}

/// The chip: "sighting z2 ore, 2", with the status when it did not arrive,
/// and "injected" first for a message corruption queued.
pub fn chip_text(m: &MessageRow) -> String {
    let mut s = content_text(m);
    if m.injected {
        s = format!("injected {s}");
    }
    match fate(m.status.as_deref()) {
        Fate::Delivered => {}
        Fate::Rejected | Fate::Unknown => {
            s.push_str(&format!(
                ": {}",
                crate::markers::words(m.status.as_deref().unwrap_or("sent"))
            ));
            return s;
        }
        Fate::OutOfRange => s.push_str(": out of range"),
    }
    if let Some(c) = m.cost {
        s.push_str(&format!(", {c}"));
    }
    // A broadcast is delivered (and charged) with no teammate in range.
    if fate(m.status.as_deref()) == Fate::Delivered
        && m.delivered_to.as_ref().is_some_and(|d| d.is_empty())
    {
        s.push_str(": reached none");
    }
    s
}

/// A line segment to draw, in world units, `width` in pixels.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Stroke {
    pub a: Vec2,
    pub b: Vec2,
    pub width: f32,
    pub color: Color,
    pub z: f32,
}

/// A text on the map, at a world point; `fill` is its background.
#[derive(Debug, Clone, PartialEq)]
pub struct MapText {
    pub at: Vec2,
    pub text: String,
    pub color: Color,
    pub fill: Color,
    /// Counts against the overlay text budget.
    pub chip: bool,
    /// Font size in pixels.
    pub size: f32,
}

/// Everything the layer draws at one playhead.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct MessageScene {
    pub strokes: Vec<Stroke>,
    pub texts: Vec<MapText>,
}

/// Segments of a dashed line from a to b, `dash` and `gap` in world units.
pub fn dashes(a: Vec2, b: Vec2, dash: f32, gap: f32) -> Vec<(Vec2, Vec2)> {
    let len = distance(a, b);
    if len <= 0.0 || dash <= 0.0 {
        return Vec::new();
    }
    let dir = (b - a) / len;
    let step = dash + gap.max(0.0);
    let n = ((len / step).ceil() as usize).min(200);
    (0..n)
        .map(|i| {
            let s = i as f32 * step;
            (a + dir * s, a + dir * (s + dash).min(len))
        })
        .collect()
}

/// A cross glyph at a point, arms `size` world units long.
fn cross(at: Vec2, size: f32) -> [(Vec2, Vec2); 2] {
    let h = size / 2.0;
    [
        (at + Vec2::new(-h, -h), at + Vec2::new(h, h)),
        (at + Vec2::new(-h, h), at + Vec2::new(h, -h)),
    ]
}

/// The messages the controller of `agent` had rendered by `tick`.
pub fn rendered_by(sidecar: &Sidecar, agent: usize, tick: u64) -> HashSet<MsgKey> {
    sidecar
        .inbox
        .for_agent(agent, 0..=tick)
        .iter()
        .flat_map(|r| r.keys.iter().copied())
        .collect()
}

/// When scientist `agent`'s controller first rendered a message.
pub fn read_at(sidecar: &Sidecar, agent: usize, key: MsgKey) -> Option<u64> {
    sidecar
        .inbox
        .for_agent(agent, key.1..=u64::MAX)
        .into_iter()
        .find(|r| r.keys.contains(&key))
        .map(|r| r.tick)
}

/// Messages delivered to `agent` by `tick` (in `sends`) that its
/// controller had not rendered yet (the sidecar's inbox rows).
pub fn unread(sidecar: &Sidecar, sends: &Table<MessageRow>, agent: usize, tick: u64) -> usize {
    let seen = rendered_by(sidecar, agent, tick);
    sends
        .in_range(0..=tick)
        .iter()
        .filter(|m| m.delivered_to.as_ref().is_some_and(|d| d.contains(&agent)))
        .filter(|m| !seen.contains(&m.key()))
        .count()
}

/// The zone a scientist's move decision at `tick` went to.
pub fn move_zone(sidecar: &Sidecar, agent: usize, tick: u64) -> Option<u32> {
    sidecar
        .decisions
        .for_agent(agent, tick..=tick)
        .into_iter()
        .find_map(|d| d.args.get("target_zone").and_then(Value::as_u64))
        .map(|z| z as u32)
}

/// Every send the frames carry (UI-8) as message rows, in tick order,
/// with the zone of a positioned payload (a sighting, a threat) filled in
/// as the zone nearest it. Registered with the model by the layer.
#[derive(Debug, Clone, Default)]
pub struct FrameSends {
    /// Rows by the tick of the frame that brought them, in push order, so a
    /// rewind drops what the lost frames brought.
    pushed: Vec<(u64, MessageRow)>,
    pub table: Table<MessageRow>,
}

/// Fill the zone of a positioned payload from the map.
fn fill_zone(row: &mut MessageRow, map: &MapData) {
    if row.content.get("zone").is_some() {
        return;
    }
    let at = row
        .payload
        .as_ref()
        .and_then(Value::as_object)
        .and_then(|o| o.values().next())
        .and_then(|b| b.get("position"))
        .and_then(|p| {
            Some(Vec2::new(
                p.get("x")?.as_f64()? as f32,
                p.get("y")?.as_f64()? as f32,
            ))
        });
    if let (Some(at), Some(obj)) = (at, row.content.as_object_mut())
        && let Some(z) = nearest_zone(map, at)
    {
        obj.insert("zone".into(), z.into());
    }
}

impl DerivedTable for FrameSends {
    fn push(&mut self, _: &EpisodeInfo, map: &MapData, frame: &Frame) {
        for m in &frame.messages {
            let mut row = m.clone();
            fill_zone(&mut row, map);
            self.pushed.push((frame.tick, row.clone()));
            self.table.push(row);
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        let before = self.pushed.len();
        self.pushed.retain(|(t, _)| *t < tick);
        if self.pushed.len() != before {
            self.table = Table::from_rows(self.pushed.iter().map(|(_, r)| r.clone()).collect());
        }
    }

    fn clear(&mut self) {
        *self = FrameSends::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

/// The sends to show: the frames' when the source carries any (UI-8,
/// every send with the sim's receipt), else the sidecar's `message` rows.
/// None when neither has a send.
pub fn sends<'a>(
    replay: &'a Replay,
    sidecar: Option<&'a Sidecar>,
) -> Option<&'a Table<MessageRow>> {
    replay
        .table::<FrameSends>()
        .map(|t| &t.table)
        .filter(|t| !t.is_empty())
        .or_else(|| sidecar.map(|s| &s.messages).filter(|t| !t.is_empty()))
}

/// Scientist `agent`'s bandwidth left and budget at `tick`: the frames'
/// (UI-8) when they carry it, else the sidecar's metrics log rows.
pub fn bandwidth_at(
    replay: &Replay,
    sidecar: Option<&Sidecar>,
    agent: usize,
    tick: u64,
) -> Option<(u32, u32)> {
    if replay.has_frame_bandwidth() {
        return replay.bandwidth_at(agent, tick);
    }
    sidecar?.bandwidth_at(agent, tick)
}

/// Inputs of the scene besides the model.
#[derive(Debug, Clone, Copy)]
pub struct SceneOpts {
    pub tick: f32,
    /// Playback speed in ticks a second.
    pub speed: f32,
    pub focus: Focus,
    /// World units per pixel.
    pub scale: f32,
    /// Chips allowed (the text budget left by other overlays).
    pub chips: usize,
    /// The art's growth with the zoom (`camera::Grow`), which widens the
    /// spread between scientists on one spot.
    pub grow: f32,
}

/// The layer at one playhead.
pub fn scene(replay: &Replay, sidecar: Option<&Sidecar>, o: SceneOpts) -> MessageScene {
    let mut out = MessageScene::default();
    let count = replay.episode.agent_count;
    let tick = o.tick.max(0.0);
    let now = tick.floor() as u64;
    let px = o.scale.max(f32::EPSILON);
    let pos = |k: usize| {
        replay
            .agent_position(k, tick)
            .map(|p| p + spread(k, count) * px * o.grow)
    };
    let focus = o.focus.scientist();
    let dim = |about: &[usize]| match focus {
        Some(k) if !about.contains(&k) => perceived(0.35),
        _ => 1.0,
    };
    let fade = |age: u64| {
        let tail = LINE_TICKS / 4;
        if age + tail < LINE_TICKS {
            1.0
        } else {
            (LINE_TICKS - age) as f32 / tail as f32
        }
    };
    let pulse_ticks = (PULSE_SECONDS * o.speed).max(1.0);
    let pulses_on = o.speed <= PULSE_MAX_SPEED;
    let from = now.saturating_sub(LINE_TICKS - 1);

    let table = sends(replay, sidecar);
    let sends: Vec<&MessageRow> = table
        .map(|t| t.in_range(from..=now).iter().collect())
        .unwrap_or_default();
    // The newest send of each sender gets the ring.
    let mut ring_of: BTreeMap<usize, (u64, bool)> = BTreeMap::new();
    for m in &sends {
        ring_of.insert(
            m.agent,
            (m.tick, fate(m.status.as_deref()) != Fate::Rejected),
        );
    }
    if table.is_none() {
        // No sends: the frames' delivered messages only.
        if let Some(f) = replay.try_frame(tick) {
            for (k, a) in f.agents.iter().enumerate() {
                if let Some(m) = &a.msg
                    && m.tick <= now
                    && now - m.tick < LINE_TICKS
                {
                    ring_of.insert(k, (m.tick, true));
                }
            }
        }
    }
    if pulses_on {
        for (&k, &(sent, charged)) in &ring_of {
            let age = tick - sent as f32;
            if !charged || !(0.0..2.0 * pulse_ticks).contains(&age) {
                continue;
            }
            let (Some(c), Some(frame)) = (pos(k), replay.try_frame(sent as f32)) else {
                continue;
            };
            let Some(range) = comm_range(&replay.episode, &replay.map, frame, k) else {
                continue;
            };
            let p = age / pulse_ticks;
            let radius = range * p.min(1.0);
            let alpha = if p <= 1.0 { 0.85 } else { 0.85 * (2.0 - p) };
            let color = palette::agent_color(k);
            let a = alpha * dim(&[k]);
            for i in 0..RING_SEGMENTS {
                let (s, e) = crate::overlay_fog::ring_segment(c, radius, i, RING_SEGMENTS);
                out.strokes.push(Stroke {
                    a: s,
                    b: e,
                    width: 1.5,
                    color: color.with_alpha(a),
                    z: RING_Z,
                });
            }
        }
    }

    // Lines, crosses and chips, oldest first so newer ones draw on top.
    let mut chips: Vec<(usize, MapText)> = Vec::new();
    for m in &sends {
        let Some(s) = pos(m.agent) else { continue };
        let age = now - m.tick;
        let meant = intended(&m.target, m.agent, count);
        let delivered = m.delivered_to.clone().unwrap_or_default();
        let mut about = meant.clone();
        about.push(m.agent);
        let a = fade(age) * dim(&about);
        let color = palette::agent_color(m.agent).with_alpha(a);
        let warn = palette::WARN.with_alpha(a);
        let f = fate(m.status.as_deref());
        let mut chip_at = None;
        match f {
            Fate::Rejected => {
                let at = s + Vec2::new(16.0, -16.0) * px;
                for (p, q) in cross(at, CROSS_PX * px) {
                    out.strokes.push(Stroke {
                        a: p,
                        b: q,
                        width: 2.0,
                        color: warn,
                        z: LINE_Z + 0.1,
                    });
                }
                chip_at = Some(at + Vec2::new(0.0, -14.0) * px);
            }
            _ => {
                for j in &delivered {
                    let Some(r) = pos(*j) else { continue };
                    out.strokes.push(Stroke {
                        a: s,
                        b: r,
                        width: LINE_PX,
                        color,
                        z: LINE_Z,
                    });
                    chip_at.get_or_insert((s + r) / 2.0);
                }
                for j in meant.iter().filter(|j| !delivered.contains(j)) {
                    let Some(r) = pos(*j) else { continue };
                    for (p, q) in dashes(s, r, DASH_PX * px, GAP_PX * px) {
                        out.strokes.push(Stroke {
                            a: p,
                            b: q,
                            width: LINE_PX,
                            color: warn,
                            z: LINE_Z,
                        });
                    }
                    for (p, q) in cross(r, CROSS_PX * px) {
                        out.strokes.push(Stroke {
                            a: p,
                            b: q,
                            width: 2.0,
                            color: warn,
                            z: LINE_Z + 0.1,
                        });
                    }
                    chip_at.get_or_insert((s + r) / 2.0);
                }
            }
        }
        let mut at = chip_at.unwrap_or(s + Vec2::new(0.0, 24.0) * px);
        // Sender and recipient on one spot: the middle of the line is on
        // their markers, so the chip goes under them.
        if f != Fate::Rejected && distance(at, s) < SHORT_LINE_PX * px {
            at = s + Vec2::new(0.0, -32.0) * px;
        }
        // The focused recipient took it up: a dotted line from the chip to
        // the zone its next move went to.
        if let (Some(k), Some(sc)) = (focus, sidecar)
            && delivered.contains(&k)
            && let Some(up) = sc
                .uptake
                .for_agent(k, m.tick..=u64::MAX)
                .into_iter()
                .find(|u| u.msg == m.key())
            && up.taken_up
            && let Some(mt) = up.move_tick
            && mt <= now
            && let Some(z) = move_zone(sc, k, mt)
            && let Some(zone) = replay.map.zones.iter().find(|zz| zz.id == z)
        {
            for (p, q) in dashes(at, Vec2::new(zone.x, zone.y), DOT_PX * px, DOT_GAP_PX * px) {
                out.strokes.push(Stroke {
                    a: p,
                    b: q,
                    width: 1.2,
                    color: palette::agent_color(m.agent).with_alpha(0.8 * a),
                    z: LINE_Z + 0.2,
                });
            }
        }
        let text_color = match f {
            Fate::Delivered => palette::agent_color(m.agent),
            _ => palette::WARN,
        };
        chips.push((
            m.agent,
            MapText {
                at,
                text: format!(" {} ", chip_text(m)),
                color: text_color.with_alpha(a),
                fill: palette::PANEL.with_alpha(0.9 * a),
                chip: true,
                size: 10.0,
            },
        ));
    }
    // The newest chips within the budget; the rest fold into "+N" at their
    // sender.
    let keep = chips.len().saturating_sub(o.chips);
    let mut folded: BTreeMap<usize, usize> = BTreeMap::new();
    for (i, (sender, chip)) in chips.into_iter().enumerate() {
        if i < keep {
            *folded.entry(sender).or_default() += 1;
        } else {
            out.texts.push(chip);
        }
    }
    for (k, n) in folded {
        let Some(s) = pos(k) else { continue };
        out.texts.push(MapText {
            at: s + Vec2::new(-26.0, -14.0) * px,
            text: format!(" +{n} "),
            color: palette::agent_color(k),
            fill: palette::PANEL.with_alpha(0.9),
            chip: false,
            size: 10.0,
        });
    }
    // The focused scientist's unread messages.
    if let (Some(k), Some(sc), Some(table)) = (focus, sidecar, table) {
        let n = unread(sc, table, k, now);
        if n > 0
            && let Some(p) = pos(k)
        {
            out.texts.push(MapText {
                at: p + Vec2::new(16.0, -16.0) * px,
                text: format!(" {n} "),
                color: palette::BACKGROUND,
                fill: palette::agent_color(k),
                chip: false,
                size: 13.0,
            });
        }
    }
    stack_texts(&mut out.texts, px);
    out
}

/// Height of a map text row and the width of one of its characters, in
/// pixels (10 px text).
const TEXT_ROW_PX: f32 = 14.0;
const TEXT_CHAR_PX: f32 = 6.1;

/// Move texts that would overprint one already placed down a row at a
/// time (at most six), in order. `px` is world units per pixel.
pub fn stack_texts(texts: &mut [MapText], px: f32) {
    let px = px.max(f32::EPSILON);
    let mut placed: Vec<Rect> = Vec::new();
    for t in texts.iter_mut() {
        let w = t.text.chars().count() as f32 * TEXT_CHAR_PX;
        let mut c = t.at / px;
        for _ in 0..6 {
            let r = Rect::from_center_size(c, Vec2::new(w, TEXT_ROW_PX));
            if !placed.iter().any(|p| !p.intersect(r).is_empty()) {
                break;
            }
            c.y -= TEXT_ROW_PX;
        }
        placed.push(Rect::from_center_size(c, Vec2::new(w, TEXT_ROW_PX)));
        t.at = c * px;
    }
}

/// The line under the legend saying where the messages come from.
pub fn source_line(replay: &Replay, sidecar: Option<&Sidecar>) -> &'static str {
    let frames = replay
        .table::<FrameSends>()
        .is_some_and(|t| !t.table.is_empty());
    match sidecar {
        _ if frames => "messages: every send with its receipt (stream); comm range derived",
        Some(s) if !s.messages.is_empty() => {
            "messages: every send with its receipt (sidecar); comm range derived"
        }
        _ => "messages: delivered messages only (no sends recorded)",
    }
}

/// The inspector's messages section (UI-5): the focused scientist's
/// budget, unread count, recent sends with their receipts, and recent
/// messages it received with when its controller read them and whether it
/// took them up. Shown while the message layer is on.
pub fn messages_section(ctx: &InspectorCtx) -> Option<Section> {
    if !ctx.layers.messages {
        return None;
    }
    let s = ctx.sidecar;
    let table = sends(ctx.replay, s);
    let k = ctx.agent;
    let t = ctx.tick;
    let budget = bandwidth_at(ctx.replay, s, k, t);
    if table.is_none() && budget.is_none() && s.is_none_or(|s| s.bandwidth.is_empty()) {
        return None;
    }
    let empty = Table::default();
    let table = table.unwrap_or(&empty);
    let muted = palette::TEXT_MUTED;
    let mut lines = Vec::new();
    let mut facts = Vec::new();
    if let Some((left, max)) = budget {
        facts.push(format!("bandwidth {left}/{max}"));
    }
    if let Some(s) = s {
        facts.push(format!("unread {}", unread(s, table, k, t)));
    }
    if !facts.is_empty() {
        lines.push(Line::new(facts.join(", "), palette::TEXT));
    }
    let sent: Vec<&MessageRow> = table
        .for_agent(k, 0..=t)
        .into_iter()
        .rev()
        .take(4)
        .collect();
    if !sent.is_empty() {
        lines.push(Line::new("SENT", palette::TEXT_FAINT).size(10.0));
    }
    for m in sent {
        let to = target_text(&m.target);
        let injected = if m.injected { "injected " } else { "" };
        let mut text = format!("{:>5}  {injected}{} to {to}: ", m.tick, content_text(m));
        text.push_str(&crate::markers::words(
            m.status.as_deref().unwrap_or("sent"),
        ));
        if let Some(d) = &m.delivered_to
            && !d.is_empty()
        {
            let who: Vec<String> = d
                .iter()
                .map(|j| crate::ui::words::scientist_name(*j))
                .collect();
            text.push_str(&format!(" {}", who.join(" ")));
        }
        if let Some(c) = m.cost {
            text.push_str(&format!(", cost {c}"));
        }
        let c = match fate(m.status.as_deref()) {
            Fate::Delivered => muted,
            _ => palette::WARN,
        };
        lines.push(Line::new(text, c).jump(m.tick));
    }
    let received: Vec<&MessageRow> = table
        .in_range(0..=t)
        .iter()
        .rev()
        .filter(|m| m.delivered_to.as_ref().is_some_and(|d| d.contains(&k)))
        .take(4)
        .collect();
    if !received.is_empty() {
        lines.push(Line::new("RECEIVED", palette::TEXT_FAINT).size(10.0));
    }
    for m in received {
        let injected = if m.injected { "injected " } else { "" };
        let mut text = format!(
            "{:>5}  {} {injected}{}",
            m.tick,
            crate::ui::words::scientist_name(m.agent),
            content_text(m)
        );
        let mut jump = m.tick;
        let Some(s) = s else {
            lines.push(Line::new(text, palette::agent_color(m.agent)).jump(jump));
            continue;
        };
        text.push_str(": ");
        let read = read_at(s, k, m.key()).filter(|r| *r <= t);
        match read {
            Some(r) => {
                text.push_str(&format!("read t={r}"));
                jump = r;
            }
            None => text.push_str("unread"),
        }
        if let Some(up) = s
            .uptake
            .for_agent(k, m.tick..=t)
            .into_iter()
            .find(|u| u.msg == m.key())
        {
            match (up.taken_up, up.move_tick) {
                (true, Some(mt)) => {
                    text.push_str(&format!(", taken up: move t={mt}"));
                    jump = mt;
                }
                (true, None) => text.push_str(", taken up"),
                (false, _) => text.push_str(", not taken up"),
            }
        }
        lines.push(Line::new(text, palette::agent_color(m.agent)).jump(jump));
    }
    Some(Section {
        title: format!("{} MESSAGES", crate::ui::words::scientist_name(k)),
        lines,
    })
}

/// "all", "Kepler", or the target's name.
fn target_text(target: &Value) -> String {
    match target {
        Value::String(s) if s == "Broadcast" => "all".into(),
        Value::String(s) => s.clone(),
        Value::Object(o) => match o.get("Agent").and_then(Value::as_u64) {
            Some(j) => crate::ui::words::scientist_name(j as usize),
            None => o.keys().next().cloned().unwrap_or_default(),
        },
        _ => "?".into(),
    }
}

pub struct MessagesPlugin;

impl Plugin for MessagesPlugin {
    fn build(&self, app: &mut App) {
        register_section(app, -10, messages_section);
        app.add_systems(Startup, register_table)
            .add_systems(OnEnter(ViewState::Ready), spawn_pools)
            .add_systems(
                Update,
                draw_messages
                    .after(DecisionsDraw)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

/// The frames' sends are derived from every frame the model gets,
/// including the ones already loaded.
fn register_table(mut replay: ResMut<ReplayRes>) {
    replay.register::<FrameSends>();
}

/// A pooled segment, with the color its material has.
#[derive(Component)]
struct StrokeSlot {
    index: usize,
    material: Handle<ColorMaterial>,
    color: Color,
}

#[derive(Component)]
struct TextSlot(usize);

#[derive(Component)]
struct SourceText;

fn spawn_pools(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    for index in 0..STROKES {
        let material = materials.add(Color::NONE);
        commands.spawn((
            scope.clone(),
            StrokeSlot {
                index,
                material: material.clone(),
                color: Color::NONE,
            },
            Mesh2d(quad.clone()),
            MeshMaterial2d(material),
            Transform::default(),
            Segment {
                a: Vec2::ZERO,
                b: Vec2::X,
                width: 1.0,
                z: LINE_Z,
            },
            Visibility::Hidden,
        ));
    }
    for index in 0..LABELS {
        commands.spawn((
            scope.clone(),
            TextSlot(index),
            Text2d::new(""),
            label_font(10.0),
            TextColor(palette::TEXT),
            TextBackgroundColor(palette::PANEL),
            Anchor::CENTER,
            Transform::from_xyz(0.0, 0.0, CHIP_Z + index as f32 * 0.01),
            Visibility::Hidden,
            ScreenScaled,
        ));
    }
    commands.spawn((
        scope,
        SourceText,
        Text::new(""),
        TextFont {
            font_size: FontSize::Px(11.0),
            ..default()
        },
        TextColor(palette::TEXT_MUTED),
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(16.0),
            top: Val::Px(LEGEND_HEIGHT + 6.0),
            ..default()
        },
        Visibility::Hidden,
    ));
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn draw_messages(
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    pb: Res<Playback>,
    layers: Res<Layers>,
    focus: Res<Focus>,
    view: Res<ViewScale>,
    grow: Res<crate::camera::Grow>,
    thinking: Res<ThinkingLabels>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    mut strokes: Query<(&mut StrokeSlot, &mut Segment, &mut Visibility), Without<TextSlot>>,
    mut texts: Query<
        (
            &TextSlot,
            &mut Text2d,
            &mut TextColor,
            &mut TextBackgroundColor,
            &mut TextFont,
            &mut Transform,
            &mut Visibility,
        ),
        Without<StrokeSlot>,
    >,
    mut source: Query<
        (&mut Text, &mut Node, &mut Visibility),
        (With<SourceText>, Without<TextSlot>, Without<StrokeSlot>),
    >,
) {
    let scene = if layers.messages {
        scene(
            &replay,
            sidecar.0.as_ref(),
            SceneOpts {
                tick: pb.tick,
                speed: pb.speed(),
                focus: *focus,
                scale: view.0,
                chips: TEXT_BUDGET.saturating_sub(thinking.0),
                grow: grow.0,
            },
        )
    } else {
        MessageScene::default()
    };
    for (mut slot, mut seg, mut vis) in &mut strokes {
        let target = match scene.strokes.get(slot.index) {
            Some(s) => {
                if seg.a != s.a || seg.b != s.b || seg.width != s.width || seg.z != s.z {
                    seg.a = s.a;
                    seg.b = s.b;
                    seg.width = s.width;
                    seg.z = s.z;
                }
                if slot.color != s.color {
                    slot.color = s.color;
                    if let Some(mut m) = materials.get_mut(&slot.material) {
                        m.color = s.color;
                    }
                }
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    for (slot, mut text, mut color, mut fill, mut font, mut t, mut vis) in &mut texts {
        let target = match scene.texts.get(slot.0) {
            Some(m) => {
                if text.0 != m.text {
                    text.0 = m.text.clone();
                }
                if color.0 != m.color {
                    color.0 = m.color;
                }
                if font.font_size != FontSize::Px(m.size) {
                    font.font_size = FontSize::Px(m.size);
                }
                if fill.0 != m.fill {
                    fill.0 = m.fill;
                }
                t.translation.x = m.at.x;
                t.translation.y = m.at.y;
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    // Under the fog coverage line when that shows.
    let top = Val::Px(LEGEND_HEIGHT + 6.0 + if layers.fog { 17.0 } else { 0.0 });
    for (mut t, mut n, mut vis) in &mut source {
        let target = if layers.messages {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
        let line = source_line(&replay, sidecar.0.as_ref());
        if t.0 != line {
            t.0 = line.to_string();
        }
        if n.top != top {
            n.top = top;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, StructureFrame, Zone, ZoneFrame};

    fn map() -> MapData {
        MapData {
            zones: vec![
                Zone {
                    id: 0,
                    name: "Outpost".into(),
                    x: 0.0,
                    y: 0.0,
                    is_outpost: true,
                    terrain: None,
                },
                Zone {
                    id: 1,
                    name: "Zone 1".into(),
                    x: 100.0,
                    y: 0.0,
                    is_outpost: false,
                    terrain: None,
                },
            ],
            ..default()
        }
    }

    fn episode() -> EpisodeInfo {
        EpisodeInfo {
            agent_count: 2,
            comm_base_range: Some(200.0),
            shortest_route: Some(72.0),
            ..default()
        }
    }

    fn frame(bio: f32, power: bool, relay: bool) -> Frame {
        Frame {
            tick: 10,
            agents: vec![
                AgentFrame {
                    x: Some(100.0),
                    y: Some(0.0),
                    zone: Some(1),
                    ..default()
                },
                AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(0),
                    ..default()
                },
            ],
            zones: Some(vec![ZoneFrame {
                id: 1,
                terrain: "thawed".into(),
                thaw: 1.0,
                bio,
            }]),
            structures: if relay {
                vec![StructureFrame {
                    id: 1,
                    kind: "comm_relay".into(),
                    x: 98.0,
                    y: 3.0,
                    hp: 1.0,
                    op: true,
                }]
            } else {
                Vec::new()
            },
            power_ok: Some(power),
            ..default()
        }
    }

    #[test]
    fn comm_range_follows_the_sims_rule() {
        let (ep, m) = (episode(), map());
        assert_eq!(
            comm_range(&ep, &m, &frame(0.0, true, false), 0),
            Some(200.0)
        );
        // Biosphere activity 0.5 in the sender's zone: 1 - 0.4.
        let r = comm_range(&ep, &m, &frame(0.5, true, false), 0).unwrap();
        assert!((r - 120.0).abs() < 1e-3);
        // Power down halves it; a relay in the zone adds half again.
        let r = comm_range(&ep, &m, &frame(0.5, false, true), 0).unwrap();
        assert!((r - 90.0).abs() < 1e-3);
        // Floored at the shortest route.
        let r = comm_range(&ep, &m, &frame(1.0, false, false), 0).unwrap();
        assert_eq!(r, 72.0);
        // Scientist 1 sits in the outpost zone, with no activity.
        assert_eq!(comm_range(&ep, &m, &frame(0.5, true, true), 1), Some(200.0));
        let bare = EpisodeInfo::default();
        assert_eq!(comm_range(&bare, &m, &frame(0.0, true, false), 0), None);
    }

    fn sidecar(rows: &[&str]) -> Sidecar {
        let mut text =
            vec![r#"{"kind": "header", "schema": 1, "run_id": "r", "config": "c", "seed": 1}"#];
        text.extend(rows.iter().copied());
        Sidecar::parse(&text.join("\n")).unwrap()
    }

    fn replay() -> Replay {
        let mut r = Replay {
            episode: episode(),
            map: map(),
            ..default()
        };
        for t in [0, 100, 200, 300] {
            let mut f = frame(0.0, true, false);
            f.tick = t;
            r.push_frame(f);
        }
        r
    }

    const ROWS: [&str; 6] = [
        r#"{"kind": "message", "agent": 0, "tick": 100, "seq": 0, "target": "Broadcast", "content": {"kind": "sighting", "zone": 1, "resource_type": "GeothermalOre"}, "cost": 2, "status": "delivered", "delivered_to": [1]}"#,
        r#"{"kind": "message", "agent": 1, "tick": 120, "seq": 0, "target": {"Agent": 0}, "content": {"kind": "claim", "zone": 1}, "cost": 1, "status": "out_of_range", "delivered_to": []}"#,
        r#"{"kind": "message", "agent": 0, "tick": 130, "seq": 0, "target": "Broadcast", "content": {"kind": "note"}, "status": "no_bandwidth"}"#,
        r#"{"kind": "inbox", "agent": 1, "tick": 110, "keys": [[0, 100, 0]]}"#,
        r#"{"kind": "uptake", "agent": 1, "tick": 110, "msg": [0, 100, 0], "message_kind": "sighting", "taken_up": true, "move_tick": 115}"#,
        r#"{"kind": "decision", "agent": 1, "tick": 115, "obs_tick": 115, "land_tick": 115, "action": "move_to", "args": {"target_zone": 1}}"#,
    ];

    fn opts(tick: f32, focus: Focus, chips: usize) -> SceneOpts {
        SceneOpts {
            tick,
            speed: 120.0,
            focus,
            scale: 1.0,
            chips,
            grow: 1.0,
        }
    }

    #[test]
    fn chips_name_kind_zone_resource_cost_and_fate() {
        let s = sidecar(&ROWS);
        let m = s.messages.all();
        assert_eq!(chip_text(&m[0]), "sighting z1 ore, 2");
        assert_eq!(chip_text(&m[1]), "claim z1: out of range, 1", "charged");
        assert_eq!(chip_text(&m[2]), "note: no bandwidth");
        assert_eq!(fate(Some("too_long")), Fate::Rejected);
        assert_eq!(fate(None), Fate::Unknown);
        assert_eq!(intended(&serde_json::json!("Broadcast"), 1, 3), vec![0, 2]);
        assert_eq!(intended(&serde_json::json!({"Agent": 2}), 0, 3), vec![2]);
    }

    #[test]
    fn delivered_out_of_range_and_rejected_marks() {
        let r = replay();
        let s = sidecar(&ROWS);
        let colors = |sc: &MessageScene, c: Color| {
            sc.strokes
                .iter()
                .filter(|st| {
                    st.color.to_srgba().red == c.to_srgba().red
                        && st.color.to_srgba().green == c.to_srgba().green
                })
                .count()
        };
        // At 105: only the delivered sighting, a solid line S0 to S1 and
        // its chip at the middle; its ring is expanding.
        let sc = scene(&r, Some(&s), opts(105.0, Focus::Team, 3));
        let solid: Vec<&Stroke> = sc.strokes.iter().filter(|st| st.z == LINE_Z).collect();
        assert_eq!(solid.len(), 1);
        assert_eq!(solid[0].color.with_alpha(1.0), palette::agent_color(0));
        assert_eq!(sc.texts.len(), 1);
        assert_eq!(sc.texts[0].text, " sighting z1 ore, 2 ");
        let ring = sc.strokes.iter().filter(|st| st.z == RING_Z).count();
        assert_eq!(ring, RING_SEGMENTS);
        // At 135: the out-of-range claim (dashes and a cross in the warning
        // color at S0) and the rejected note (a cross at S0 and its word).
        let sc = scene(&r, Some(&s), opts(135.0, Focus::Team, 3));
        assert!(colors(&sc, palette::WARN) > 4);
        let words: Vec<&str> = sc.texts.iter().map(|t| t.text.as_str()).collect();
        assert!(words.contains(&" claim z1: out of range, 1 "));
        assert!(words.contains(&" note: no bandwidth "));
        // Past the line lifetime nothing is left.
        let sc = scene(&r, Some(&s), opts(400.0, Focus::Team, 3));
        assert!(sc.strokes.is_empty() && sc.texts.is_empty());
        // Too fast for the ring: only the static marks.
        let mut o = opts(105.0, Focus::Team, 3);
        o.speed = 960.0;
        let sc = scene(&r, Some(&s), o);
        assert_eq!(sc.strokes.iter().filter(|st| st.z == RING_Z).count(), 0);
    }

    #[test]
    fn the_text_budget_folds_the_oldest_chips() {
        let r = replay();
        let s = sidecar(&ROWS);
        let sc = scene(&r, Some(&s), opts(135.0, Focus::Team, 1));
        let chips: Vec<&MapText> = sc.texts.iter().filter(|t| t.chip).collect();
        assert_eq!(chips.len(), 1);
        assert_eq!(chips[0].text, " note: no bandwidth ", "the newest stays");
        let folded: Vec<&str> = sc
            .texts
            .iter()
            .filter(|t| !t.chip)
            .map(|t| t.text.as_str())
            .collect();
        // S0's sighting and S1's claim fold at their senders.
        assert_eq!(folded, vec![" +1 ", " +1 "]);
    }

    #[test]
    fn focus_shows_unread_read_and_uptake() {
        let r = replay();
        let s = sidecar(&ROWS);
        assert_eq!(unread(&s, &s.messages, 1, 105), 1);
        assert_eq!(unread(&s, &s.messages, 1, 110), 0);
        assert_eq!(read_at(&s, 1, (0, 100, 0)), Some(110));
        assert_eq!(move_zone(&s, 1, 115), Some(1));
        // Focused on S1 before it read the sighting: a badge with 1.
        let sc = scene(&r, Some(&s), opts(105.0, Focus::Scientist(1), 3));
        assert!(sc.texts.iter().any(|t| t.text == " 1 " && !t.chip));
        // After the move it took up: a dotted line to zone 1.
        let sc = scene(&r, Some(&s), opts(118.0, Focus::Scientist(1), 3));
        assert!(sc.strokes.iter().any(|st| st.z == LINE_Z + 0.2));
        assert!(!sc.texts.iter().any(|t| t.text == " 1 "), "read by now");
        // The inspector section, with the layer on.
        let layers = Layers {
            messages: true,
            ..default()
        };
        let ctx = InspectorCtx {
            replay: &r,
            sidecar: Some(&s),
            agent: 1,
            playhead: 130.0,
            tick: 130,
            layers,
        };
        let sec = messages_section(&ctx).unwrap();
        let texts: Vec<&str> = sec.lines.iter().map(|l| l.text.as_str()).collect();
        assert_eq!(texts[0], "unread 0");
        assert!(
            texts.contains(&"  120  claim z1 to Fourier: out of range, cost 1"),
            "{texts:?}"
        );
        let got = sec
            .lines
            .iter()
            .find(|l| l.text.starts_with("  100  Fourier sighting z1 ore"))
            .unwrap();
        assert_eq!(
            got.text,
            "  100  Fourier sighting z1 ore: read t=110, taken up: move t=115"
        );
        assert_eq!(got.jump, Some(115));
        let off = InspectorCtx {
            layers: Layers::default(),
            ..ctx
        };
        assert!(messages_section(&off).is_none(), "only with the layer on");
    }

    #[test]
    fn dashes_cover_the_line() {
        let d = dashes(Vec2::ZERO, Vec2::new(30.0, 0.0), 7.0, 5.0);
        assert_eq!(d.len(), 3);
        assert_eq!(d[0], (Vec2::ZERO, Vec2::new(7.0, 0.0)));
        assert_eq!(d[2], (Vec2::new(24.0, 0.0), Vec2::new(30.0, 0.0)));
        assert!(dashes(Vec2::ZERO, Vec2::ZERO, 7.0, 5.0).is_empty());
    }

    fn row(json: &str) -> MessageRow {
        serde_json::from_str(json).unwrap()
    }

    /// The model of `replay()` with a frame at 400 carrying two sends
    /// (UI-8): S0's sighting near zone 1, delivered, and an injected note
    /// from S1 that found no bandwidth; S0 has 6 units left.
    fn replay_with_frame_sends() -> Replay {
        let mut r = replay();
        r.episode.bandwidth = Some(crate::replay::Bandwidth {
            max: 10,
            refill_per_tick: 1,
            refill_every_ticks: 1,
        });
        r.register::<FrameSends>();
        let mut f = frame(0.0, true, false);
        f.tick = 400;
        f.agents[0].bandwidth = Some(6);
        f.agents[1].bandwidth = Some(10);
        f.messages = vec![
            row(
                r#"{"agent": 0, "tick": 399, "seq": 0, "target": "Broadcast",
                    "payload": {"ResourceSighting": {"position": {"x": 96.0, "y": 4.0},
                                "resource_type": "GeothermalOre", "quantity": 30.0}},
                    "content": {"kind": "sighting", "resource_type": "GeothermalOre"},
                    "cost": 2, "status": "delivered", "delivered_to": [1]}"#,
            ),
            row(
                r#"{"agent": 1, "tick": 399, "seq": 0, "target": "Broadcast",
                    "payload": {"Note": {"text": "x"}}, "content": {"kind": "note"},
                    "cost": 0, "status": "no_bandwidth", "delivered_to": [], "injected": true}"#,
            ),
        ];
        r.push_frame(f);
        r
    }

    #[test]
    fn frame_sends_come_first_and_follow_rewinds() {
        let mut r = replay_with_frame_sends();
        let s = sidecar(&ROWS);
        let table = sends(&r, Some(&s)).unwrap();
        assert_eq!(table.len(), 2, "the frames' sends, not the sidecar's");
        let m = table.all();
        assert_eq!(m[0].content["zone"], 1, "the zone nearest the sighting");
        assert_eq!(chip_text(&m[0]), "sighting z1 ore, 2");
        assert_eq!(chip_text(&m[1]), "injected note: no bandwidth");
        assert!(source_line(&r, Some(&s)).contains("(stream)"));
        // Drawn without a sidecar: a solid line and both chips.
        let sc = scene(&r, None, opts(401.0, Focus::Team, 3));
        let words: Vec<&str> = sc.texts.iter().map(|t| t.text.as_str()).collect();
        assert!(words.contains(&" sighting z1 ore, 2 "), "{words:?}");
        assert!(
            words.contains(&" injected note: no bandwidth "),
            "{words:?}"
        );
        assert_eq!(sc.strokes.iter().filter(|st| st.z == LINE_Z).count(), 1);
        // The frame's bandwidth wins over the sidecar's rows.
        let with_rows = sidecar(&[
            r#"{"kind": "bandwidth", "agent": 0, "tick": 390, "remaining": 1, "max": 10}"#,
        ]);
        assert_eq!(bandwidth_at(&r, Some(&with_rows), 0, 405), Some((6, 10)));
        assert_eq!(
            bandwidth_at(&replay(), Some(&with_rows), 0, 405),
            Some((1, 10))
        );
        // A restore back to 300 drops the frame and its sends: the
        // sidecar's rows are what is left.
        let mut f = frame(0.0, true, false);
        f.tick = 300;
        assert!(r.push_frame(f));
        assert_eq!(sends(&r, Some(&s)).unwrap().len(), s.messages.len());
        assert!(sends(&r, None).is_none());
    }

    #[test]
    fn the_inspector_reads_the_frames_without_a_sidecar() {
        let r = replay_with_frame_sends();
        let ctx = InspectorCtx {
            replay: &r,
            sidecar: None,
            agent: 1,
            playhead: 402.0,
            tick: 402,
            layers: Layers {
                messages: true,
                ..default()
            },
        };
        let sec = messages_section(&ctx).unwrap();
        let texts: Vec<&str> = sec.lines.iter().map(|l| l.text.as_str()).collect();
        assert_eq!(texts[0], "bandwidth 10/10");
        assert!(
            texts.contains(&"  399  injected note to all: no bandwidth, cost 0"),
            "{texts:?}"
        );
        assert!(
            texts.contains(&"  399  Fourier sighting z1 ore"),
            "{texts:?}"
        );
    }

    #[test]
    fn without_sidecar_sends_the_frames_messages_pulse() {
        let mut r = replay();
        let mut f = frame(0.0, true, false);
        f.tick = 400;
        f.agents[0].msg = Some(std::sync::Arc::new(crate::replay::MessageFrame {
            tick: 398,
            payload: serde_json::json!({"Intent": {}}),
            sender: Some(0),
        }));
        r.push_frame(f);
        let sc = scene(&r, None, opts(400.0, Focus::Team, 3));
        assert_eq!(sc.strokes.len(), RING_SEGMENTS);
        assert!(sc.texts.is_empty());
        assert!(source_line(&r, None).contains("delivered messages only"));
    }
}
