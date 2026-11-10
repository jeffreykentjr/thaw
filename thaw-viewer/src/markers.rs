//! Timeline markers (E), `docs/reboot/ui_design.md` section 2.4.
//!
//! Where in a long episode the interesting things happened, and a way to
//! get there. Six categories:
//!
//! | category | markers | source |
//! |---|---|---|
//! | world | subsystem failures, disasters (floods, surges, plagues), zone terrain changes, power down and up | frame events; power from the base |
//! | fauna | spawns, repel attempts, fauna that left the map (departed, repelled or drowned) | frame events and flips |
//! | scientists | exhaustion starts, corruption phase changes, the outcome | frame flips; the end message |
//! | messages | sends by status | the frames' sends (UI-8), else sidecar `message` rows, else the frames' delivered messages |
//! | decisions | wakes by message, long stalls (a gap over eight times the scientist's median) | sidecar |
//! | readouts | dry arrivals, sighting-to-gather waits, duplicate trips, with their spans | sidecar `readout` rows |
//!
//! The frame categories are derived incrementally as frames are pushed
//! (`FrameMarkers`, a `DerivedTable`), so a live stream extends them; the
//! index merges them with the sidecar's rows whenever the model changes.
//!
//! Up to four rows of 2 px ticks sit over the scrub track, one per shown
//! category, in the category's muted shade; markers in one pixel column
//! merge, and hovering one shows what it is and how many share it. A
//! marker with a span also draws the span as a faint bar. Clicking a
//! marker jumps to it. Keys: N picks the next category (and shows it),
//! shift+N hides or shows the picked category, `[` and `]` jump to the
//! previous and next marker in it. A jump to a marker with a span focuses
//! the scientist it is about (the team when it is about several).

use crate::ui::interaction::UiInteraction;
use std::any::Any;

use bevy::prelude::*;
use bevy::ui::RelativeCursorPosition;
use serde_json::Value;

use crate::focus::{Focus, Layers};
use crate::hud::text;
use crate::live::ViewState;
use crate::palette;
use crate::playback::Playback;
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};
use crate::sidecar::{Sidecar, SidecarRes};
use crate::view::{PANEL_WIDTH, TIMELINE_HEIGHT};

/// A marker category: one row on the track.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum Category {
    World,
    Fauna,
    Scientists,
    Messages,
    Decisions,
    Readouts,
}

/// Every category, in the order rows and the legend list them.
pub const CATEGORIES: [Category; 6] = [
    Category::World,
    Category::Fauna,
    Category::Scientists,
    Category::Messages,
    Category::Decisions,
    Category::Readouts,
];

/// Rows the track shows at once.
pub const MAX_ROWS: usize = 4;

/// The order default rows are picked in: controller-side readouts first,
/// then the world, then what the team said and did.
const DEFAULT_PRIORITY: [Category; 6] = [
    Category::Readouts,
    Category::World,
    Category::Messages,
    Category::Decisions,
    Category::Fauna,
    Category::Scientists,
];

/// A decision gap longer than this many times the scientist's median gap
/// is a stall. Scripted runs have gaps of a few times the median whenever
/// an action takes long (a trip across the map), so the bar is high: a
/// `heuristic_comms` fog run at K = 16 has 75 gaps over four times its
/// median and 43 over eight.
pub const STALL_FACTOR: u64 = 8;

impl Category {
    pub fn name(self) -> &'static str {
        match self {
            Category::World => "world",
            Category::Fauna => "fauna",
            Category::Scientists => "scientists",
            Category::Messages => "messages",
            Category::Decisions => "decisions",
            Category::Readouts => "readouts",
        }
    }

    pub fn parse(name: &str) -> Option<Category> {
        CATEGORIES.into_iter().find(|c| c.name() == name)
    }

    pub fn index(self) -> usize {
        self as usize
    }

    /// Muted category shades: distinct from each other and from the
    /// scientists' colors, and never the only cue (rows sit in legend
    /// order, and the legend names them).
    pub fn color(self) -> Color {
        let rgb = |r: u8, g: u8, b: u8| Color::srgb_u8(r, g, b);
        match self {
            Category::World => rgb(214, 176, 120),
            Category::Fauna => rgb(170, 204, 122),
            Category::Scientists => rgb(214, 150, 176),
            Category::Messages => rgb(128, 184, 228),
            Category::Decisions => rgb(176, 156, 228),
            Category::Readouts => rgb(140, 222, 210),
        }
    }
}

/// One marker: a tick, what happened, and who it is about.
#[derive(Debug, Clone, PartialEq)]
pub struct Marker {
    pub tick: u64,
    pub category: Category,
    pub text: String,
    /// A stretch of time the marker stands for (a trip, a wait, a stall).
    pub span: Option<[u64; 2]>,
    pub agents: Vec<usize>,
}

impl Marker {
    fn new(tick: u64, category: Category, text: impl Into<String>) -> Self {
        Marker {
            tick,
            category,
            text: text.into(),
            span: None,
            agents: Vec::new(),
        }
    }

    fn about(mut self, agents: Vec<usize>) -> Self {
        self.agents = agents;
        self
    }

    fn spanning(mut self, span: [u64; 2]) -> Self {
        self.span = Some(span);
        self
    }

    /// The focus a jump to this marker sets: the scientist a span is about,
    /// or the team when it is about several. None leaves the focus alone.
    pub fn jump_focus(&self) -> Option<Focus> {
        self.span?;
        match self.agents.as_slice() {
            [] => None,
            [k] => Some(Focus::Scientist(*k)),
            _ => Some(Focus::Team),
        }
    }
}

/// "GeothermalOre" and "geothermal_ore" as "geothermal ore".
pub fn words(name: &str) -> String {
    let mut out = String::new();
    for (i, c) in name.chars().enumerate() {
        if c == '_' {
            if !out.ends_with(' ') {
                out.push(' ');
            }
            continue;
        }
        if c.is_uppercase() && i > 0 && !out.ends_with(' ') {
            out.push(' ');
        }
        out.extend(c.to_lowercase());
    }
    out
}

/// What the frame categories watch for flips.
#[derive(Debug, Clone, Default, PartialEq)]
struct Watch {
    power_ok: Option<bool>,
    exhausted: Vec<bool>,
    corruption: Vec<Option<String>>,
    repelling: Vec<bool>,
    msg: Vec<Option<u64>>,
    fauna: Vec<(u32, String)>,
}

/// Markers derived from the frames (world, fauna, scientists, and the
/// delivered messages the frames carry), extended by every pushed frame.
#[derive(Debug, Clone, Default)]
pub struct FrameMarkers {
    /// (tick of the frame that produced it, marker), in push order.
    markers: Vec<(u64, Marker)>,
    watch: ChangeList<Watch>,
}

impl FrameMarkers {
    pub fn all(&self) -> impl Iterator<Item = &Marker> {
        self.markers.iter().map(|(_, m)| m)
    }
}

fn event_category(kind: Option<&str>) -> Category {
    match kind {
        Some("fauna_spawned") => Category::Fauna,
        _ => Category::World,
    }
}

impl DerivedTable for FrameMarkers {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
        let prev = self.watch.last().cloned().unwrap_or_default();
        let t = frame.tick;
        let mut out: Vec<Marker> = Vec::new();
        for e in &frame.events {
            out.push(Marker::new(
                e.tick.unwrap_or(t),
                event_category(e.kind.as_deref()),
                words(&e.text),
            ));
        }
        match (prev.power_ok, frame.power_ok) {
            (Some(true) | None, Some(false)) => {
                out.push(Marker::new(t, Category::World, "power down"));
            }
            (Some(false), Some(true)) => out.push(Marker::new(t, Category::World, "power up")),
            _ => {}
        }
        let mut now = Watch {
            power_ok: frame.power_ok,
            ..default()
        };
        for (k, a) in frame.agents.iter().enumerate() {
            if a.exhausted && !prev.exhausted.get(k).copied().unwrap_or(false) {
                out.push(
                    Marker::new(
                        t,
                        Category::Scientists,
                        format!("{} exhausted", crate::ui::words::scientist_name(k)),
                    )
                    .about(vec![k]),
                );
            }
            let before = prev.corruption.get(k).cloned().flatten();
            if a.corruption != before
                && let Some(phase) = &a.corruption
                && (before.is_some() || phase != "clean")
            {
                out.push(
                    Marker::new(
                        t,
                        Category::Scientists,
                        format!(
                            "{} corruption: {phase}",
                            crate::ui::words::scientist_name(k)
                        ),
                    )
                    .about(vec![k]),
                );
            }
            let repelling = a.action == "repel";
            if repelling && !prev.repelling.get(k).copied().unwrap_or(false) {
                let target = a.target.as_deref().unwrap_or("");
                let text = format!("{} repel {target}", crate::ui::words::scientist_name(k));
                out.push(Marker::new(t, Category::Fauna, text.trim_end()).about(vec![k]));
            }
            let msg = a.msg.as_ref().map(|m| m.tick);
            if let Some(m) = &a.msg
                && msg != prev.msg.get(k).copied().flatten()
            {
                let text = format!(
                    "{} {}: delivered",
                    crate::ui::words::scientist_name(k),
                    crate::adapter::message_text(&m.payload)
                );
                out.push(Marker::new(m.tick, Category::Messages, text).about(vec![k]));
            }
            now.exhausted.push(a.exhausted);
            now.corruption.push(a.corruption.clone());
            now.repelling.push(repelling);
            now.msg.push(msg);
        }
        now.fauna = frame.fauna.iter().map(|f| (f.id, f.kind.clone())).collect();
        now.fauna.sort();
        for (id, kind) in &prev.fauna {
            if !now.fauna.iter().any(|(n, _)| n == id) {
                out.push(Marker::new(t, Category::Fauna, format!("{kind} {id} left")));
            }
        }
        out.sort_by_key(|m| m.tick);
        self.markers.extend(out.into_iter().map(|m| (t, m)));
        self.watch.set(t, now);
    }

    fn truncate_from(&mut self, tick: u64) {
        let keep = self.markers.partition_point(|(f, _)| *f < tick);
        self.markers.truncate(keep);
        self.watch.truncate_from(tick);
    }

    fn clear(&mut self) {
        *self = FrameMarkers::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

/// What the model looked like when the index was built.
#[derive(Debug, Clone, PartialEq)]
struct IndexKey {
    generation: u64,
    frames: usize,
    last_tick: u64,
    outcome: Option<String>,
    sidecar: bool,
}

fn index_key(replay: &Replay, sidecar: Option<&Sidecar>) -> IndexKey {
    IndexKey {
        generation: replay.generation,
        frames: replay.frames.len(),
        last_tick: replay.frames.last().map(|f| f.tick).unwrap_or(0),
        outcome: replay.episode.outcome.clone(),
        sidecar: sidecar.is_some(),
    }
}

/// Every marker by category, each list sorted by tick.
#[derive(Resource, Debug, Clone, Default)]
pub struct MarkerIndex {
    key: Option<IndexKey>,
    by_category: [Vec<Marker>; 6],
}

fn target_text(target: &Value) -> String {
    match target {
        Value::String(s) if s == "Broadcast" => "all".into(),
        Value::String(s) => words(s),
        Value::Object(o) => match o.get("Agent").and_then(Value::as_u64) {
            Some(k) => crate::ui::words::scientist_name(k as usize),
            None => o.keys().next().map(|k| words(k)).unwrap_or_default(),
        },
        _ => String::new(),
    }
}

/// "Fourier claim Zone 2 to all: delivered".
fn message_marker(replay: &Replay, m: &crate::sidecar::MessageRow) -> Marker {
    let kind = m
        .content
        .get("kind")
        .and_then(Value::as_str)
        .map(words)
        .or_else(|| {
            m.payload
                .as_ref()
                .and_then(Value::as_object)
                .and_then(|o| o.keys().next())
                .map(|k| words(k))
        })
        .unwrap_or_else(|| "message".into());
    let zone = m
        .content
        .get("zone")
        .and_then(Value::as_u64)
        .map(|z| format!(" {}", replay.target_label_zone(z as u32)))
        .unwrap_or_default();
    let to = target_text(&m.target);
    let to = if to.is_empty() {
        String::new()
    } else {
        format!(" to {to}")
    };
    let status = m
        .status
        .as_deref()
        .map(words)
        .unwrap_or_else(|| "sent".into());
    let injected = if m.injected { "injected " } else { "" };
    Marker::new(
        m.tick,
        Category::Messages,
        format!(
            "{} {injected}{kind}{zone}{to}: {status}",
            crate::ui::words::scientist_name(m.agent)
        ),
    )
    .about(vec![m.agent])
}

fn readout_marker(replay: &Replay, r: &crate::sidecar::ReadoutItem) -> Marker {
    let who = r
        .scientists()
        .iter()
        .map(|k| crate::ui::words::scientist_name(*k))
        .collect::<Vec<_>>()
        .join(" ");
    let zone = r
        .zone
        .map(|z| replay.target_label_zone(z).to_string())
        .unwrap_or_else(|| "?".into());
    let kind = r.resource_type.as_deref().map(words);
    let what = kind.map(|k| format!(" ({k})")).unwrap_or_default();
    let text = match r.name.as_str() {
        "dry_arrival" => format!("{who} dry arrival at {zone}{what}, trip from {}", r.span[0]),
        "sighting_to_gather" => {
            let wait = r.latency.unwrap_or(r.span[1].saturating_sub(r.span[0]));
            let node = r.node.map(|n| format!("node {n} ")).unwrap_or_default();
            format!("{node}at {zone}{what} seen by {who}, gathered {wait} t later")
        }
        "duplicate_trip" => format!("{who} duplicate trip to {zone}{what}"),
        other => format!("{} {who}", words(other)),
    };
    Marker::new(r.tick, Category::Readouts, text)
        .about(r.scientists())
        .spanning(r.span)
}

/// Stalls: a gap between a scientist's decisions over `STALL_FACTOR`
/// times its median gap, marked at the decision that ended it.
pub fn stall_markers(sidecar: &Sidecar) -> Vec<Marker> {
    let mut agents: Vec<usize> = sidecar.decisions.all().iter().map(|d| d.agent).collect();
    agents.sort_unstable();
    agents.dedup();
    let mut out = Vec::new();
    for k in agents {
        let ticks: Vec<u64> = sidecar
            .decisions
            .for_agent(k, 0..=u64::MAX)
            .iter()
            .map(|d| d.tick)
            .collect();
        let mut gaps: Vec<u64> = ticks.windows(2).map(|w| w[1] - w[0]).collect();
        if gaps.len() < 2 {
            continue;
        }
        gaps.sort_unstable();
        let median = gaps[gaps.len() / 2].max(1);
        for w in ticks.windows(2) {
            let gap = w[1] - w[0];
            if gap > STALL_FACTOR * median {
                out.push(
                    Marker::new(
                        w[1],
                        Category::Decisions,
                        format!(
                            "{} no decision for {gap} t (median gap {median} t)",
                            crate::ui::words::scientist_name(k)
                        ),
                    )
                    .about(vec![k])
                    .spanning([w[0], w[1]]),
                );
            }
        }
    }
    out
}

impl MarkerIndex {
    /// Index the model's frame markers, the episode outcome and the
    /// sidecar's rows. Messages are every send with its status, from the
    /// frames when they carry sends (UI-8) or else the sidecar
    /// (`overlay_messages::sends`); without either, the frames' delivered
    /// messages only.
    pub fn build(replay: &Replay, sidecar: Option<&Sidecar>) -> Self {
        let mut by: [Vec<Marker>; 6] = Default::default();
        let sent = crate::overlay_messages::sends(replay, sidecar);
        if let Some(table) = replay.table::<FrameMarkers>() {
            for m in table.all() {
                if m.category == Category::Messages && sent.is_some() {
                    continue;
                }
                by[m.category.index()].push(m.clone());
            }
        }
        if let (Some(outcome), Some(last)) = (&replay.episode.outcome, replay.frames.last()) {
            by[Category::Scientists.index()].push(Marker::new(
                last.tick,
                Category::Scientists,
                format!("outcome: {}", words(outcome)),
            ));
        }
        for m in sent.map(|t| t.all()).unwrap_or_default() {
            by[Category::Messages.index()].push(message_marker(replay, m));
        }
        if let Some(s) = sidecar {
            for w in s.wakes.all() {
                let cut = w
                    .cut_ticks
                    .map(|c| format!(", {c} t early"))
                    .unwrap_or_default();
                let call = w
                    .call
                    .as_deref()
                    .map(|c| format!(" ({c})"))
                    .unwrap_or_default();
                by[Category::Decisions.index()].push(
                    Marker::new(
                        w.tick,
                        Category::Decisions,
                        format!(
                            "{} woken by a message{cut}{call}",
                            crate::ui::words::scientist_name(w.agent)
                        ),
                    )
                    .about(vec![w.agent]),
                );
            }
            by[Category::Decisions.index()].extend(stall_markers(s));
            for r in s.readouts.items.all() {
                by[Category::Readouts.index()].push(readout_marker(replay, r));
            }
        }
        for list in &mut by {
            // Stable: markers of one tick keep their source order.
            list.sort_by_key(|m| m.tick);
        }
        MarkerIndex {
            key: Some(index_key(replay, sidecar)),
            by_category: by,
        }
    }

    pub fn is_built(&self) -> bool {
        self.key.is_some()
    }

    pub fn markers(&self, c: Category) -> &[Marker] {
        &self.by_category[c.index()]
    }

    pub fn count(&self, c: Category) -> usize {
        self.markers(c).len()
    }

    /// Categories that have at least one marker.
    pub fn nonempty(&self) -> Vec<Category> {
        CATEGORIES
            .into_iter()
            .filter(|c| self.count(*c) > 0)
            .collect()
    }

    /// The first marker after the playhead (a marker at the playhead's own
    /// tick is where the last jump landed, so it is skipped).
    pub fn next(&self, c: Category, tick: f32) -> Option<&Marker> {
        let list = self.markers(c);
        let i = list.partition_point(|m| m.tick as f32 <= tick + 0.01);
        list.get(i)
    }

    /// The last marker before the playhead.
    pub fn prev(&self, c: Category, tick: f32) -> Option<&Marker> {
        let list = self.markers(c);
        let i = list.partition_point(|m| (m.tick as f32) < tick - 0.01);
        i.checked_sub(1).map(|i| &list[i])
    }

    /// Position of a marker in its category, from 1, for "3 of 41".
    pub fn ordinal(&self, m: &Marker) -> usize {
        let list = self.markers(m.category);
        let start = list.partition_point(|x| x.tick < m.tick);
        list[start..]
            .iter()
            .position(|x| x == m)
            .map(|p| start + p + 1)
            .unwrap_or(0)
    }
}

/// Ticks that land in one pixel column, merged.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Bucket {
    /// Pixel column from the left of the track.
    pub col: u32,
    /// Markers in the column.
    pub count: usize,
    /// Index of its first marker in the category's list.
    pub first: usize,
}

/// The pixel column of a tick on a track `width` pixels wide spanning
/// [first, end].
pub fn column(tick: u64, first: f32, end: f32, width: f32) -> u32 {
    let cols = width.floor().max(1.0);
    let frac = (tick as f32 - first) / (end - first).max(1.0);
    (frac * cols).floor().clamp(0.0, cols - 1.0) as u32
}

/// Merge a sorted marker list into one bucket per pixel column.
pub fn buckets(markers: &[Marker], first: f32, end: f32, width: f32) -> Vec<Bucket> {
    let mut out: Vec<Bucket> = Vec::new();
    for (i, m) in markers.iter().enumerate() {
        let col = column(m.tick, first, end, width);
        match out.last_mut() {
            Some(b) if b.col == col => b.count += 1,
            _ => out.push(Bucket {
                col,
                count: 1,
                first: i,
            }),
        }
    }
    out
}

/// The spans of a marker list as merged runs of pixel columns, inclusive.
pub fn span_runs(markers: &[Marker], first: f32, end: f32, width: f32) -> Vec<(u32, u32)> {
    let mut runs: Vec<(u32, u32)> = markers
        .iter()
        .filter_map(|m| m.span)
        .map(|[a, b]| (column(a, first, end, width), column(b, first, end, width)))
        .collect();
    runs.sort_unstable();
    let mut out: Vec<(u32, u32)> = Vec::new();
    for (a, b) in runs {
        match out.last_mut() {
            Some(last) if a <= last.1 + 1 => last.1 = last.1.max(b),
            _ => out.push((a, b)),
        }
    }
    out
}

/// Which categories are shown as rows, which one N, `[` and `]` work on,
/// and where the last jump landed.
#[derive(Resource, Debug, Clone, Default, PartialEq)]
pub struct MarkerState {
    /// Shown categories, least recently shown first; at most `MAX_ROWS`.
    pub shown: Vec<Category>,
    pub selected: Option<Category>,
    /// The rows were picked by a key or `--markers`; otherwise they follow
    /// the index (the first four of `DEFAULT_PRIORITY` that have markers).
    pub chosen: bool,
    pub landed: Option<Marker>,
}

impl MarkerState {
    /// Rows picked with `--markers world,readouts`: shown in that order,
    /// the first one picked.
    pub fn parse(list: &str) -> Result<Self, String> {
        let mut state = MarkerState {
            chosen: true,
            ..default()
        };
        for name in list.split(',').map(str::trim).filter(|n| !n.is_empty()) {
            let c =
                Category::parse(name).ok_or_else(|| format!("unknown marker category: {name}"))?;
            state.show(c);
        }
        state.selected = state.shown.first().copied();
        Ok(state)
    }

    /// Show a category, hiding the least recently shown one past four.
    pub fn show(&mut self, c: Category) {
        if !self.shown.contains(&c) {
            self.shown.push(c);
        }
        while self.shown.len() > MAX_ROWS {
            let drop = self.shown.iter().position(|x| *x != c).unwrap_or(0);
            self.shown.remove(drop);
        }
    }

    /// Hide or show the picked category.
    pub fn toggle_selected(&mut self) {
        let Some(c) = self.selected else { return };
        self.chosen = true;
        if let Some(i) = self.shown.iter().position(|x| *x == c) {
            self.shown.remove(i);
        } else {
            self.show(c);
        }
    }

    /// Pick the next category that has markers, and show it.
    pub fn cycle(&mut self, index: &MarkerIndex) {
        let mut pool = index.nonempty();
        if pool.is_empty() {
            pool = CATEGORIES.to_vec();
        }
        let next = match self.selected {
            Some(s) => pool.iter().copied().find(|c| *c > s).unwrap_or(pool[0]),
            None => pool[0],
        };
        self.selected = Some(next);
        self.chosen = true;
        self.show(next);
    }

    /// Follow the index when nothing was chosen.
    pub fn follow(&mut self, index: &MarkerIndex) {
        if self.chosen {
            return;
        }
        self.shown = DEFAULT_PRIORITY
            .into_iter()
            .filter(|c| index.count(*c) > 0)
            .take(MAX_ROWS)
            .collect();
        if self.selected.is_none_or(|s| !self.shown.contains(&s)) {
            self.selected = self.shown.first().copied();
        }
    }

    /// Shown categories in row order (top to bottom).
    pub fn rows(&self) -> Vec<Category> {
        CATEGORIES
            .into_iter()
            .filter(|c| self.shown.contains(c))
            .collect()
    }

    /// Jump to the next (or previous) marker of the picked category from
    /// `tick`. Returns the marker; the caller moves the playhead.
    pub fn jump(&mut self, index: &MarkerIndex, tick: f32, forward: bool) -> Option<Marker> {
        let c = self.selected?;
        let m = if forward {
            index.next(c, tick)
        } else {
            index.prev(c, tick)
        }?
        .clone();
        self.landed = Some(m.clone());
        Some(m)
    }
}

/// Move the playhead to a marker, and focus whoever a span is about.
pub fn land(m: &Marker, replay: &Replay, pb: &mut Playback, focus: &mut Focus) {
    pb.tick = (m.tick as f32).clamp(replay.first_tick(), replay.last_tick());
    pb.playing = false;
    pb.following = false;
    if let Some(f) = m.jump_focus()
        && *focus != f
    {
        *focus = f;
    }
}

/// `--jump N`: jump N markers forward (negative: back) once the index is
/// built.
#[derive(Resource, Debug, Clone, Copy, Default)]
pub struct PendingJump(pub i32);

/// Set while a press on a marker holds the mouse, so the press does not
/// also start a scrub.
#[derive(Resource, Debug, Default)]
pub struct MarkerGrab(pub bool);

/// Row geometry inside the 46 px scrub track, below its tick labels.
pub const ROW_TOP: f32 = 17.0;
pub const ROW_STEP: f32 = 7.0;
pub const ROW_H: f32 = 5.0;
pub const TICK_PX: f32 = 2.0;
/// How far from a tick, in pixels, the cursor still hits it.
const HIT_SLOP: f32 = 3.0;

/// The rows as drawn: for hover and click.
#[derive(Resource, Debug, Clone, Default, PartialEq)]
pub struct MarkerLayout {
    pub width: f32,
    pub rows: Vec<(Category, Vec<Bucket>)>,
}

impl MarkerLayout {
    /// The bucket under a point in track pixels (y down from the track's
    /// top), and its category.
    pub fn hit(&self, x: f32, y: f32) -> Option<(Category, Bucket)> {
        let r = ((y - ROW_TOP + (ROW_STEP - ROW_H) / 2.0) / ROW_STEP).floor();
        if r < 0.0 {
            return None;
        }
        let (c, list) = self.rows.get(r as usize)?;
        let nearest = list
            .iter()
            .min_by(|a, b| {
                let da = (a.col as f32 + TICK_PX / 2.0 - x).abs();
                let db = (b.col as f32 + TICK_PX / 2.0 - x).abs();
                da.total_cmp(&db)
            })
            .copied()?;
        ((nearest.col as f32 + TICK_PX / 2.0 - x).abs() <= HIT_SLOP).then_some((*c, nearest))
    }
}

/// One row container on the track.
#[derive(Component)]
pub struct MarkerRow(pub usize);

#[derive(Component)]
struct MarkerInfo;
#[derive(Component)]
struct LegendSpan(usize);
#[derive(Component)]
struct DetailText;

pub struct MarkersPlugin {
    pub state: MarkerState,
    pub jump: i32,
}

/// Ordering: marker keys and jumps move the playhead before the views read
/// it.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct MarkerInput;

impl Plugin for MarkersPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(self.state.clone())
            .insert_resource(PendingJump(self.jump))
            .init_resource::<MarkerIndex>()
            .init_resource::<MarkerLayout>()
            .init_resource::<MarkerGrab>()
            .add_systems(Startup, register_table)
            .add_systems(OnEnter(ViewState::Ready), spawn_info)
            .add_systems(
                PreUpdate,
                (build_index, marker_keys, pending_jump, click_markers)
                    .chain()
                    .in_set(MarkerInput)
                    .in_set(crate::playback::StateWrite::Markers)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                Update,
                (update_rows, update_info).run_if(in_state(ViewState::Ready)),
            );
    }
}

fn register_table(mut replay: ResMut<ReplayRes>) {
    replay.register::<FrameMarkers>();
}

fn build_index(
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    mut index: ResMut<MarkerIndex>,
    mut state: ResMut<MarkerState>,
) {
    let key = index_key(&replay, sidecar.0.as_ref());
    if index.key.as_ref() == Some(&key) {
        return;
    }
    *index = MarkerIndex::build(&replay, sidecar.0.as_ref());
    let mut s = state.clone();
    s.follow(&index);
    if s != *state {
        *state = s;
    }
}

#[allow(clippy::too_many_arguments)]
fn marker_keys(
    keys: Res<ButtonInput<KeyCode>>,
    replay: Res<ReplayRes>,
    index: Res<MarkerIndex>,
    mut state: ResMut<MarkerState>,
    mut layers: ResMut<Layers>,
    mut pb: ResMut<Playback>,
    mut focus: ResMut<Focus>,
) {
    let shift = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
    let n = keys.just_pressed(KeyCode::KeyN);
    let back = keys.just_pressed(KeyCode::BracketLeft);
    let fwd = keys.just_pressed(KeyCode::BracketRight);
    if !(n || back || fwd) {
        return;
    }
    if !layers.markers {
        layers.markers = true;
    }
    if n && shift {
        state.toggle_selected();
    } else if n {
        state.cycle(&index);
    }
    let directions = [(back, false), (fwd, true)];
    for (_, forward) in directions.into_iter().filter(|(pressed, _)| *pressed) {
        if let Some(m) = state.jump(&index, pb.tick, forward) {
            let mut f = *focus;
            land(&m, &replay, &mut pb, &mut f);
            if f != *focus {
                *focus = f;
            }
        }
    }
}

fn pending_jump(
    mut pending: ResMut<PendingJump>,
    replay: Res<ReplayRes>,
    index: Res<MarkerIndex>,
    mut state: ResMut<MarkerState>,
    mut pb: ResMut<Playback>,
    mut focus: ResMut<Focus>,
) {
    if pending.0 == 0 || !index.is_built() {
        return;
    }
    let forward = pending.0 > 0;
    for _ in 0..pending.0.unsigned_abs() {
        match state.jump(&index, pb.tick, forward) {
            Some(m) => land(&m, &replay, &mut pb, &mut focus),
            None => break,
        }
    }
    pending.0 = 0;
}

/// A press on a marker tick jumps to it instead of scrubbing.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn click_markers(
    track: Query<
        (&UiInteraction, &RelativeCursorPosition, &ComputedNode),
        (Changed<UiInteraction>, With<crate::timeline::ScrubTrack>),
    >,
    mouse: Res<ButtonInput<MouseButton>>,
    layers: Res<Layers>,
    layout: Res<MarkerLayout>,
    index: Res<MarkerIndex>,
    replay: Res<ReplayRes>,
    mut state: ResMut<MarkerState>,
    mut grab: ResMut<MarkerGrab>,
    mut pb: ResMut<Playback>,
    mut focus: ResMut<Focus>,
) {
    if grab.0 && !mouse.pressed(MouseButton::Left) {
        grab.0 = false;
    }
    if !layers.markers {
        return;
    }
    for (interaction, cursor, node) in &track {
        if *interaction != UiInteraction::Pressed {
            continue;
        }
        let Some((x, y)) = track_point(cursor, node) else {
            continue;
        };
        let Some((c, b)) = layout.hit(x, y) else {
            continue;
        };
        let Some(m) = index.markers(c).get(b.first).cloned() else {
            continue;
        };
        state.selected = Some(c);
        state.landed = Some(m.clone());
        land(&m, &replay, &mut pb, &mut focus);
        grab.0 = true;
    }
}

/// The cursor in track pixels, y down from the top.
fn track_point(cursor: &RelativeCursorPosition, node: &ComputedNode) -> Option<(f32, f32)> {
    let n = cursor.normalized?;
    let size = node.size() * node.inverse_scale_factor();
    Some(((n.x + 0.5) * size.x, (n.y + 0.5) * size.y))
}

/// Rebuild the row ticks when the index, the rows or the track width
/// change.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_rows(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    index: Res<MarkerIndex>,
    layers: Res<Layers>,
    state: Res<MarkerState>,
    track: Query<&ComputedNode, With<crate::timeline::ScrubTrack>>,
    mut rows: Query<(Entity, &MarkerRow, &mut Node)>,
    mut layout: ResMut<MarkerLayout>,
    mut seen: Local<Option<(Option<IndexKey>, u32, Vec<Category>, Option<Category>, bool)>>,
) {
    let Ok(node) = track.single() else { return };
    let width = (node.size().x * node.inverse_scale_factor()).floor();
    let shown = if layers.markers {
        state.rows()
    } else {
        Vec::new()
    };
    let key = (
        index.key.clone(),
        width as u32,
        shown.clone(),
        state.selected,
        layers.markers,
    );
    if seen.as_ref() == Some(&key) {
        return;
    }
    *seen = Some(key);
    let (first, end) = (replay.first_tick(), replay.timeline_end());
    let next = MarkerLayout {
        width,
        rows: shown
            .iter()
            .filter(|_| width > 0.0)
            .map(|c| (*c, buckets(index.markers(*c), first, end, width)))
            .collect(),
    };
    for (entity, row, mut n) in &mut rows {
        commands.entity(entity).despawn_children();
        let Some((c, list)) = next.rows.get(row.0) else {
            n.display = Display::None;
            continue;
        };
        n.display = Display::Flex;
        let c = *c;
        let markers = index.markers(c);
        let color = c.color();
        let strong = if state.selected == Some(c) { 1.0 } else { 0.6 };
        commands.entity(entity).with_children(|r| {
            for (a, b) in span_runs(markers, first, end, width) {
                r.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(a as f32),
                        width: Val::Px((b - a) as f32 + TICK_PX),
                        top: Val::Px(1.0),
                        bottom: Val::Px(1.0),
                        ..default()
                    },
                    BackgroundColor(color.with_alpha(0.22)),
                ));
            }
            for bucket in list {
                r.spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(bucket.col as f32),
                        width: Val::Px(TICK_PX),
                        top: Val::Px(0.0),
                        bottom: Val::Px(0.0),
                        ..default()
                    },
                    BackgroundColor(color.with_alpha(strong)),
                ));
            }
        });
    }
    if *layout != next {
        *layout = next;
    }
}

/// Spawn the row containers inside the scrub track. `timeline.rs` calls
/// it while building the track, above the sparkline and its dimming.
pub fn spawn_rows(t: &mut ChildSpawnerCommands) {
    for r in 0..MAX_ROWS {
        t.spawn((
            MarkerRow(r),
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(0.0),
                right: Val::Px(0.0),
                top: Val::Px(ROW_TOP + r as f32 * ROW_STEP),
                height: Val::Px(ROW_H),
                display: Display::None,
                ..default()
            },
            // A dark band under each row keeps its ticks readable over a
            // full sparkline.
            BackgroundColor(palette::BACKGROUND.with_alpha(0.45)),
        ));
    }
}

/// The legend and detail lines above the timeline, over the map.
fn spawn_info(mut commands: Commands) {
    commands
        .spawn((
            DespawnOnExit(ViewState::Ready),
            MarkerInfo,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(16.0),
                right: Val::Px(PANEL_WIDTH + 16.0),
                bottom: Val::Px(TIMELINE_HEIGHT + 8.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(3.0),
                display: Display::None,
                ..default()
            },
        ))
        .with_children(|c| {
            c.spawn((
                text("MARKERS  ", 11.0, palette::TEXT_FAINT),
                TextBackgroundColor(palette::BACKGROUND.with_alpha(0.75)),
            ))
            .with_children(|l| {
                for i in 0..=CATEGORIES.len() {
                    l.spawn((
                        TextSpan::new(""),
                        TextFont {
                            font_size: FontSize::Px(11.0),
                            ..default()
                        },
                        TextColor(palette::TEXT_MUTED),
                        TextBackgroundColor(palette::BACKGROUND.with_alpha(0.75)),
                        LegendSpan(i),
                    ));
                }
            });
            c.spawn((
                text("", 12.0, palette::TEXT),
                TextBackgroundColor(palette::BACKGROUND.with_alpha(0.75)),
                DetailText,
            ));
        });
}

/// The legend: each category with markers, its count, shown or hidden,
/// the picked one in capitals; then the keys.
pub fn legend_parts(index: &MarkerIndex, state: &MarkerState) -> Vec<(String, Color)> {
    let mut out: Vec<(String, Color)> = CATEGORIES
        .into_iter()
        .map(|c| {
            let n = index.count(c);
            if n == 0 {
                return (String::new(), palette::TEXT_FAINT);
            }
            let name = if state.selected == Some(c) {
                c.name().to_uppercase()
            } else {
                c.name().to_string()
            };
            if state.shown.contains(&c) {
                (format!("{name} {n}   "), c.color())
            } else {
                (format!("{name} {n} (hidden)   "), palette::TEXT_FAINT)
            }
        })
        .collect();
    let keys = if index.nonempty().is_empty() {
        "none in this recording".to_string()
    } else {
        " N category, shift+N hide, [ ] jump".to_string()
    };
    out.push((keys, palette::TEXT_FAINT));
    out
}

/// "tick 1756  readouts 2 of 7: Fourier Kepler duplicate trip to Zone 3".
pub fn describe(index: &MarkerIndex, m: &Marker, more: usize) -> String {
    let span = m
        .span
        .map(|[a, b]| format!(" [{a} to {b}]"))
        .unwrap_or_default();
    let more = if more > 0 {
        format!(" (+{more} more here)")
    } else {
        String::new()
    };
    format!(
        "tick {}  {} {} of {}: {}{span}{more}",
        m.tick,
        m.category.name(),
        index.ordinal(m),
        index.count(m.category),
        m.text
    )
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_info(
    layers: Res<Layers>,
    index: Res<MarkerIndex>,
    state: Res<MarkerState>,
    layout: Res<MarkerLayout>,
    pb: Res<Playback>,
    track: Query<(&RelativeCursorPosition, &ComputedNode), With<crate::timeline::ScrubTrack>>,
    mut info: Query<&mut Node, With<MarkerInfo>>,
    mut spans: Query<(&LegendSpan, &mut TextSpan, &mut TextColor)>,
    mut detail: Query<(&mut Text, &mut Visibility), With<DetailText>>,
) {
    let display = if layers.markers {
        Display::Flex
    } else {
        Display::None
    };
    for mut n in &mut info {
        if n.display != display {
            n.display = display;
        }
    }
    if !layers.markers {
        return;
    }
    let parts = legend_parts(&index, &state);
    for (span, mut t, mut color) in &mut spans {
        if let Some((value, c)) = parts.get(span.0) {
            if t.0 != *value {
                t.0 = value.clone();
            }
            if color.0 != *c {
                color.0 = *c;
            }
        }
    }
    let hovered = track.single().ok().and_then(|(cursor, node)| {
        if !cursor.cursor_over {
            return None;
        }
        let (x, y) = track_point(cursor, node)?;
        let (c, b) = layout.hit(x, y)?;
        let m = index.markers(c).get(b.first)?;
        Some(describe(&index, m, b.count - 1))
    });
    let landed = state
        .landed
        .as_ref()
        .filter(|m| (pb.tick - m.tick as f32).abs() < 0.5)
        .map(|m| describe(&index, m, 0));
    let line = hovered.or(landed);
    for (mut t, mut vis) in &mut detail {
        let target = if line.is_some() {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
        if let Some(line) = &line
            && t.0 != *line
        {
            t.0 = line.clone();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, EventFrame, FaunaFrame, MessageFrame};

    fn frame(tick: u64) -> Frame {
        Frame {
            tick,
            agents: vec![AgentFrame::default(), AgentFrame::default()],
            ..default()
        }
    }

    fn event(kind: &str, tick: u64, text: &str) -> EventFrame {
        EventFrame {
            text: text.into(),
            kind: Some(kind.into()),
            tick: Some(tick),
            zones: vec![2],
            fauna: None,
            effect: None,
        }
    }

    /// A model with one of each frame marker, and a sidecar with messages,
    /// a wake, a stall and readouts.
    fn model() -> Replay {
        let mut r = Replay::default();
        r.register::<FrameMarkers>();
        let leviathan = vec![FaunaFrame {
            id: 4,
            kind: "leviathan".into(),
            x: 0.0,
            y: 0.0,
            state: "patrolling".into(),
            zone: None,
            ..Default::default()
        }];
        let mut f = frame(10);
        f.power_ok = Some(true);
        f.fauna = leviathan.clone();
        r.push_frame(f);
        let mut f = frame(20);
        f.fauna = leviathan;
        f.events = vec![
            event("subsystem_failed", 17, "subsystem_failed: power"),
            event("disaster", 19, "disaster 1: flood"),
            event("fauna_spawned", 20, "fauna_spawned: stalker"),
        ];
        f.power_ok = Some(false);
        f.agents[1].exhausted = true;
        f.agents[0].action = "repel".into();
        f.agents[0].target = Some("leviathan 4".into());
        r.push_frame(f);
        let mut f = frame(30);
        f.power_ok = Some(true);
        f.agents[1].exhausted = true;
        f.agents[0].msg = Some(std::sync::Arc::new(MessageFrame {
            tick: 28,
            payload: serde_json::json!({"RoleDeclaration": {"role": "hauler"}}),
            sender: Some(0),
        }));
        r.push_frame(f);
        r.episode.outcome = Some("survived".into());
        r
    }

    fn sidecar() -> Sidecar {
        let rows = [
            r#"{"kind": "header", "schema": 1, "run_id": "r", "config": "c", "seed": 1}"#,
            r#"{"kind": "message", "agent": 0, "tick": 12, "seq": 0, "target": "Broadcast", "content": {"kind": "claim", "zone": 2}, "status": "delivered", "delivered_to": [1]}"#,
            r#"{"kind": "message", "agent": 1, "tick": 14, "seq": 0, "target": {"Agent": 0}, "content": {"kind": "sighting"}, "status": "out_of_range"}"#,
            r#"{"kind": "wake", "agent": 1, "tick": 13, "cut_ticks": 40, "call": "wait_for"}"#,
            r#"{"kind": "decision", "agent": 0, "tick": 0, "obs_tick": 0, "land_tick": 0, "action": "a"}"#,
            r#"{"kind": "decision", "agent": 0, "tick": 10, "obs_tick": 10, "land_tick": 10, "action": "a"}"#,
            r#"{"kind": "decision", "agent": 0, "tick": 20, "obs_tick": 20, "land_tick": 20, "action": "a"}"#,
            r#"{"kind": "decision", "agent": 0, "tick": 120, "obs_tick": 120, "land_tick": 120, "action": "a"}"#,
            r#"{"kind": "readout", "name": "dry_arrival", "agent": 1, "tick": 25, "span": [15, 25], "zone": 2, "type": "CryoCrystal"}"#,
            r#"{"kind": "readout", "name": "duplicate_trip", "agents": [0, 1], "tick": 11, "span": [11, 29], "zone": 2, "type": "CryoCrystal"}"#,
        ]
        .join("\n");
        Sidecar::parse(&rows).unwrap()
    }

    fn ticks(index: &MarkerIndex, c: Category) -> Vec<u64> {
        index.markers(c).iter().map(|m| m.tick).collect()
    }

    #[test]
    fn index_has_the_right_categories_and_ticks() {
        let r = model();
        let index = MarkerIndex::build(&r, None);
        // Events at their own ticks; power down at 20 and up at 30.
        assert_eq!(ticks(&index, Category::World), vec![17, 19, 20, 30]);
        let world: Vec<&str> = index
            .markers(Category::World)
            .iter()
            .map(|m| m.text.as_str())
            .collect();
        assert_eq!(
            world,
            vec![
                "subsystem failed: power",
                "disaster 1: flood",
                "power down",
                "power up"
            ]
        );
        // The spawn and the repel start at 20; the leviathan is gone at 30.
        assert_eq!(ticks(&index, Category::Fauna), vec![20, 20, 30]);
        assert_eq!(index.markers(Category::Fauna)[2].text, "leviathan 4 left");
        // Exhaustion starts once (it holds at 30), then the outcome.
        assert_eq!(ticks(&index, Category::Scientists), vec![20, 30]);
        assert_eq!(
            index.markers(Category::Scientists)[1].text,
            "outcome: survived"
        );
        // Without a sidecar the frames' delivered message is the marker.
        assert_eq!(ticks(&index, Category::Messages), vec![28]);
        assert!(index.markers(Category::Decisions).is_empty());
        assert!(index.markers(Category::Readouts).is_empty());

        let s = sidecar();
        let index = MarkerIndex::build(&r, Some(&s));
        // The sidecar's sends replace the frames' delivered-only view.
        assert_eq!(ticks(&index, Category::Messages), vec![12, 14]);
        let msgs = index.markers(Category::Messages);
        assert_eq!(msgs[0].text, "Fourier claim ? to all: delivered");
        assert_eq!(msgs[1].text, "Kepler sighting to Fourier: out of range");
        // The wake at 13, and the stall: a 100-tick gap against a median
        // of 10.
        assert_eq!(ticks(&index, Category::Decisions), vec![13, 120]);
        let stall = &index.markers(Category::Decisions)[1];
        assert_eq!(stall.span, Some([20, 120]));
        assert_eq!(stall.jump_focus(), Some(Focus::Scientist(0)));
        assert_eq!(ticks(&index, Category::Readouts), vec![11, 25]);
        let dup = &index.markers(Category::Readouts)[0];
        assert_eq!(dup.span, Some([11, 29]));
        assert_eq!(dup.jump_focus(), Some(Focus::Team));
        let dry = &index.markers(Category::Readouts)[1];
        assert_eq!(dry.jump_focus(), Some(Focus::Scientist(1)));
        assert!(dry.text.contains("dry arrival") && dry.text.contains("cryo crystal"));
        // A marker without a span leaves the focus alone.
        assert_eq!(index.markers(Category::World)[0].jump_focus(), None);
    }

    #[test]
    fn frame_markers_follow_a_rewind() {
        let mut r = model();
        // Restored to tick 20: the markers of the frames at 20 and 30 go,
        // and the flips are judged against the frame at 10 again.
        let mut f = frame(20);
        f.power_ok = Some(false);
        r.push_frame(f);
        let index = MarkerIndex::build(&r, None);
        assert_eq!(ticks(&index, Category::World), vec![20]);
        // The new frame at 20 has no leviathan and no one repelling.
        assert_eq!(ticks(&index, Category::Fauna), vec![20]);
        assert_eq!(index.markers(Category::Fauna)[0].text, "leviathan 4 left");
        assert_eq!(
            ticks(&index, Category::Scientists),
            vec![20],
            "outcome at the new end"
        );
    }

    fn at(ticks: &[u64]) -> Vec<Marker> {
        ticks
            .iter()
            .map(|t| Marker::new(*t, Category::World, "x"))
            .collect()
    }

    #[test]
    fn markers_in_one_pixel_column_merge() {
        // 1000 ticks over 100 px: 10 ticks a column.
        let list = at(&[0, 3, 9, 10, 55, 999, 1000]);
        let b = buckets(&list, 0.0, 1000.0, 100.0);
        assert_eq!(
            b,
            vec![
                Bucket {
                    col: 0,
                    count: 3,
                    first: 0
                },
                Bucket {
                    col: 1,
                    count: 1,
                    first: 3
                },
                Bucket {
                    col: 5,
                    count: 1,
                    first: 4
                },
                Bucket {
                    col: 99,
                    count: 2,
                    first: 5
                },
            ]
        );
        assert_eq!(b.iter().map(|b| b.count).sum::<usize>(), list.len());
        // Spans merge where they touch or overlap.
        let mut spans = at(&[0, 0, 0]);
        spans[0].span = Some([0, 100]);
        spans[1].span = Some([105, 200]);
        spans[2].span = Some([500, 520]);
        assert_eq!(
            span_runs(&spans, 0.0, 1000.0, 100.0),
            vec![(0, 20), (50, 52)]
        );
    }

    #[test]
    fn hover_and_click_find_the_bucket_under_the_cursor() {
        let layout = MarkerLayout {
            width: 100.0,
            rows: vec![
                (
                    Category::World,
                    vec![Bucket {
                        col: 10,
                        count: 2,
                        first: 0,
                    }],
                ),
                (
                    Category::Readouts,
                    vec![Bucket {
                        col: 50,
                        count: 1,
                        first: 3,
                    }],
                ),
            ],
        };
        let row = |r: f32| ROW_TOP + r * ROW_STEP + ROW_H / 2.0;
        assert_eq!(
            layout.hit(11.0, row(0.0)).map(|h| h.0),
            Some(Category::World)
        );
        assert_eq!(layout.hit(13.5, row(0.0)).map(|h| h.1.count), Some(2));
        assert_eq!(layout.hit(20.0, row(0.0)), None, "too far from the tick");
        assert_eq!(layout.hit(51.0, row(1.0)).map(|h| h.1.first), Some(3));
        assert_eq!(layout.hit(51.0, row(0.0)), None, "the other row");
        assert_eq!(layout.hit(11.0, 3.0), None, "above the rows");
        assert_eq!(layout.hit(11.0, row(2.0)), None, "no third row");
    }

    #[test]
    fn brackets_land_on_markers() {
        let s = sidecar();
        let index = MarkerIndex::build(&model(), Some(&s));
        let mut state = MarkerState::default();
        state.follow(&index);
        assert_eq!(state.selected, Some(Category::Readouts));
        // From the start: ] lands on 11, then 25, then nothing.
        let m = state.jump(&index, 0.0, true).unwrap();
        assert_eq!(m.tick, 11);
        assert_eq!(state.landed.as_ref(), Some(&m));
        assert_eq!(state.jump(&index, 11.0, true).unwrap().tick, 25);
        assert!(state.jump(&index, 25.0, true).is_none());
        // [ goes back, skipping the marker the playhead sits on.
        assert_eq!(state.jump(&index, 25.0, false).unwrap().tick, 11);
        assert!(state.jump(&index, 11.0, false).is_none());
        // Between frames too.
        assert_eq!(state.jump(&index, 11.4, true).unwrap().tick, 25);
        assert_eq!(state.jump(&index, 24.6, false).unwrap().tick, 11);
        assert_eq!(
            describe(&index, &index.markers(Category::Readouts)[1], 0)
                .split(':')
                .next(),
            Some("tick 25  readouts 2 of 2")
        );

        // The landing moves the playhead and focuses the scientists.
        let r = model();
        let mut pb = Playback {
            tick: 0.0,
            playing: true,
            speed_idx: 0,
            following: false,
        };
        let mut focus = Focus::Scientist(0);
        let dry = index.markers(Category::Readouts)[1].clone();
        land(&dry, &r, &mut pb, &mut focus);
        assert_eq!(pb.tick, 25.0);
        assert!(!pb.playing);
        assert_eq!(focus, Focus::Scientist(1));
    }

    #[test]
    fn categories_cycle_show_and_hide() {
        let s = sidecar();
        let index = MarkerIndex::build(&model(), Some(&s));
        let mut state = MarkerState::default();
        state.follow(&index);
        // Every category has markers here; the default four by priority.
        assert_eq!(
            state.rows(),
            vec![
                Category::World,
                Category::Messages,
                Category::Decisions,
                Category::Readouts
            ]
        );
        // N from readouts wraps to world (already shown), then fauna,
        // which pushes out the least recently shown row.
        state.cycle(&index);
        assert_eq!(state.selected, Some(Category::World));
        state.cycle(&index);
        assert_eq!(state.selected, Some(Category::Fauna));
        assert_eq!(state.shown.len(), MAX_ROWS);
        assert!(state.shown.contains(&Category::Fauna));
        assert!(!state.shown.contains(&Category::Readouts));
        // Shift+N hides the picked category and shows it again.
        state.toggle_selected();
        assert!(!state.shown.contains(&Category::Fauna));
        state.toggle_selected();
        assert!(state.shown.contains(&Category::Fauna));
        // Chosen rows no longer follow the index.
        let before = state.clone();
        state.follow(&index);
        assert_eq!(state, before);

        let parsed = MarkerState::parse("readouts, world").unwrap();
        assert_eq!(parsed.selected, Some(Category::Readouts));
        assert_eq!(parsed.rows(), vec![Category::World, Category::Readouts]);
        assert!(MarkerState::parse("world,bogus").is_err());
        let legend = legend_parts(&index, &parsed);
        assert_eq!(legend[Category::Readouts.index()].0, "READOUTS 2   ");
        assert!(legend[Category::Fauna.index()].0.contains("(hidden)"));
    }

    #[test]
    fn names_read_as_words() {
        assert_eq!(words("GeothermalOre"), "geothermal ore");
        assert_eq!(words("geothermal_ore"), "geothermal ore");
        assert_eq!(words("subsystem_failed: power"), "subsystem failed: power");
        assert_eq!(words("out_of_range"), "out of range");
    }
}
