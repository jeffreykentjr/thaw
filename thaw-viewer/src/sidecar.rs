//! Controller-side data for a recording: the sidecar.
//!
//! The spectator stream is the sim's truth; it has no notion of what a
//! controller decided, what it was shown or what the fog readouts found.
//! `tools/viewer/build_sidecar.py` writes those into a JSON Lines file next
//! to the recording, `X.sidecar.jsonl` for `X.thawrec`
//! (docs/reboot/ui_design.md section 3.2). This module parses it into tables
//! indexed by tick and scientist, and refuses a sidecar whose run id, seed
//! or config differ from the recording's. The viewer never parses raw
//! traces: the builder is the one place that knows their schema.
//!
//! Native only for now (the web build has no file access): `--sidecar PATH`,
//! or `X.sidecar.jsonl` found next to `--frames X.thawrec`.

#![allow(
    dead_code,
    reason = "the tables are read by the timeline markers (UI-4) and the inspector (UI-6)"
)]

use std::collections::BTreeMap;
use std::ops::RangeInclusive;
use std::path::{Path, PathBuf};

use bevy::prelude::*;
use serde::Deserialize;
use serde::de::DeserializeOwned;
use serde_json::Value;

use crate::replay::EpisodeInfo;

/// The newest sidecar schema this viewer reads.
pub const SIDECAR_SCHEMA: u32 = 1;

/// The loaded sidecar, if any.
#[derive(Resource, Default)]
pub struct SidecarRes(pub Option<Sidecar>);

#[derive(Debug, Clone, Default, Deserialize)]
pub struct SidecarHeader {
    pub schema: u32,
    #[serde(default)]
    pub run_id: String,
    #[serde(default)]
    pub config: Option<String>,
    #[serde(default)]
    pub seed: Option<u64>,
    #[serde(default)]
    pub spectate_every: Option<u32>,
    #[serde(default)]
    pub controller: Option<String>,
    /// `trace` or `action_log`.
    #[serde(default)]
    pub source: Option<String>,
    #[serde(default)]
    pub clock: Option<String>,
    #[serde(default)]
    pub messaging: Option<String>,
    #[serde(default)]
    pub perception_range: Option<f32>,
    #[serde(default)]
    pub episode_config: Option<String>,
    #[serde(default)]
    pub power_modeled: bool,
    /// Row and readout counts, as the builder wrote them.
    #[serde(default)]
    pub counts: BTreeMap<String, u64>,
}

/// A row at one tick, about one or more scientists.
pub trait Row {
    fn tick(&self) -> u64;
    /// The scientists the row is indexed under.
    fn agents(&self) -> Vec<usize>;
}

/// One controller call (LLM trace) or dispatch (scripted action log).
#[derive(Debug, Clone, Deserialize)]
pub struct Decision {
    pub agent: usize,
    pub tick: u64,
    /// The observation the call answered.
    pub obs_tick: u64,
    /// When the command landed: obs_tick plus the charged latency.
    pub land_tick: u64,
    pub action: String,
    #[serde(default)]
    pub args: Value,
    #[serde(default)]
    pub result: Option<String>,
    #[serde(default)]
    pub valid: Option<bool>,
    #[serde(default)]
    pub latency_ticks: u64,
    #[serde(default)]
    pub wall_ms: Option<f64>,
    #[serde(default)]
    pub tokens: Option<Tokens>,
    #[serde(default)]
    pub reasoning: Option<String>,
    #[serde(default)]
    pub reasoning_summary: Option<String>,
    #[serde(default)]
    pub note: Option<Value>,
}

#[derive(Debug, Clone, Copy, Deserialize)]
pub struct Tokens {
    #[serde(default)]
    pub prompt: Option<u64>,
    #[serde(default)]
    pub completion: Option<u64>,
}

/// A message key: sender, the message's sim tick, position among the
/// sender's messages of that tick.
pub type MsgKey = (usize, u64, u32);

/// One send and its receipt.
#[derive(Debug, Clone, Deserialize)]
pub struct MessageRow {
    pub agent: usize,
    pub tick: u64,
    pub seq: u32,
    #[serde(default)]
    pub target: Value,
    #[serde(default)]
    pub payload: Option<Value>,
    #[serde(default)]
    pub content: Value,
    #[serde(default)]
    pub cost: Option<u32>,
    #[serde(default)]
    pub status: Option<String>,
    #[serde(default)]
    pub delivered_to: Option<Vec<usize>>,
    /// Queued by corruption, not by the controller. Only the spectator
    /// stream carries these (UI-8); a sidecar never does.
    #[serde(default)]
    pub injected: bool,
}

impl MessageRow {
    pub fn key(&self) -> MsgKey {
        (self.agent, self.tick, self.seq)
    }
}

/// The messages a scientist's controller rendered at a tick.
#[derive(Debug, Clone, Deserialize)]
pub struct InboxRow {
    pub agent: usize,
    pub tick: u64,
    pub keys: Vec<MsgKey>,
}

/// Whether a rendered sighting or claim changed the recipient's next move
/// (`fog_readouts.message_uptake`).
#[derive(Debug, Clone, Deserialize)]
pub struct UptakeRow {
    pub agent: usize,
    /// The tick it was first rendered to the recipient.
    pub tick: u64,
    pub msg: MsgKey,
    pub message_kind: String,
    #[serde(default)]
    pub zone: Option<u32>,
    #[serde(default)]
    pub resource_type: Option<String>,
    pub taken_up: bool,
    #[serde(default)]
    pub move_tick: Option<u64>,
}

/// A message cut a scientist's wait short.
#[derive(Debug, Clone, Deserialize)]
pub struct WakeRow {
    pub agent: usize,
    pub tick: u64,
    #[serde(default)]
    pub cut_ticks: Option<u64>,
    #[serde(default)]
    pub call: Option<String>,
}

/// The memory an LLM was shown, written when it changes.
#[derive(Debug, Clone, Deserialize)]
pub struct MemoryRow {
    pub agent: usize,
    pub tick: u64,
    #[serde(default)]
    pub nodes: Vec<MemoryNode>,
    #[serde(default)]
    pub unseen_zones: Option<Vec<u32>>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct MemoryNode {
    #[serde(default)]
    pub node: Option<u64>,
    #[serde(default)]
    pub zone: Option<u32>,
    #[serde(default, rename = "type")]
    pub resource_type: Option<String>,
    #[serde(default)]
    pub q: Option<f32>,
    /// Tick the quantity was seen or told.
    #[serde(default)]
    pub at: Option<u64>,
    #[serde(default)]
    pub source: Option<String>,
}

/// A scientist's message budget left after a tick, from the metrics log
/// (written when it changes).
#[derive(Debug, Clone, Copy, Deserialize)]
pub struct BandwidthRow {
    pub agent: usize,
    pub tick: u64,
    pub remaining: u32,
    pub max: u32,
}

/// One item of a fog readout: a dry arrival, a node's sighting-to-gather
/// wait, a duplicate trip pair.
#[derive(Debug, Clone, Deserialize)]
pub struct ReadoutItem {
    pub name: String,
    pub tick: u64,
    pub span: [u64; 2],
    #[serde(default)]
    pub agent: Option<usize>,
    #[serde(default)]
    pub agents: Vec<usize>,
    #[serde(default)]
    pub zone: Option<u32>,
    #[serde(default)]
    pub node: Option<u64>,
    #[serde(default, rename = "type")]
    pub resource_type: Option<String>,
    #[serde(default)]
    pub latency: Option<u64>,
}

impl ReadoutItem {
    /// Every scientist the item is about.
    pub fn scientists(&self) -> Vec<usize> {
        let mut out = self.agents.clone();
        if let Some(a) = self.agent
            && !out.contains(&a)
        {
            out.push(a);
        }
        out
    }
}

macro_rules! agent_row {
    ($($t:ty),*) => {$(
        impl Row for $t {
            fn tick(&self) -> u64 {
                self.tick
            }
            fn agents(&self) -> Vec<usize> {
                vec![self.agent]
            }
        }
    )*};
}
agent_row!(
    Decision,
    MessageRow,
    InboxRow,
    UptakeRow,
    WakeRow,
    MemoryRow,
    BandwidthRow
);

impl Row for ReadoutItem {
    fn tick(&self) -> u64 {
        self.tick
    }
    fn agents(&self) -> Vec<usize> {
        self.scientists()
    }
}

/// Rows sorted by tick, with each scientist's rows indexed, found by
/// binary search.
#[derive(Debug, Clone)]
pub struct Table<T> {
    rows: Vec<T>,
    /// Per scientist, indices into `rows`, tick-ascending.
    by_agent: BTreeMap<usize, Vec<usize>>,
}

impl<T> Default for Table<T> {
    fn default() -> Self {
        Table {
            rows: Vec::new(),
            by_agent: BTreeMap::new(),
        }
    }
}

impl<T: Row> Table<T> {
    /// Append a row. A row older than the last one is inserted in tick
    /// order (after the rows of its tick) and the index rebuilt.
    pub fn push(&mut self, row: T) {
        let at = self.rows.partition_point(|r| r.tick() <= row.tick());
        if at == self.rows.len() {
            for a in row.agents() {
                self.by_agent.entry(a).or_default().push(at);
            }
            self.rows.push(row);
        } else {
            self.rows.insert(at, row);
            *self = Table::from_rows(std::mem::take(&mut self.rows));
        }
    }

    pub fn from_rows(mut rows: Vec<T>) -> Self {
        // Stable, so rows of one tick keep the file's order.
        rows.sort_by_key(|r| r.tick());
        let mut by_agent: BTreeMap<usize, Vec<usize>> = BTreeMap::new();
        for (i, r) in rows.iter().enumerate() {
            for a in r.agents() {
                by_agent.entry(a).or_default().push(i);
            }
        }
        Table { rows, by_agent }
    }

    pub fn all(&self) -> &[T] {
        &self.rows
    }

    pub fn len(&self) -> usize {
        self.rows.len()
    }

    pub fn is_empty(&self) -> bool {
        self.rows.is_empty()
    }

    /// Rows whose tick is in the range, tick-ascending.
    pub fn in_range(&self, ticks: RangeInclusive<u64>) -> &[T] {
        let lo = self.rows.partition_point(|r| r.tick() < *ticks.start());
        let hi = self.rows.partition_point(|r| r.tick() <= *ticks.end());
        &self.rows[lo..hi.max(lo)]
    }

    /// One scientist's rows whose tick is in the range, tick-ascending.
    pub fn for_agent(&self, agent: usize, ticks: RangeInclusive<u64>) -> Vec<&T> {
        let Some(idx) = self.by_agent.get(&agent) else {
            return Vec::new();
        };
        let lo = idx.partition_point(|&i| self.rows[i].tick() < *ticks.start());
        let hi = idx.partition_point(|&i| self.rows[i].tick() <= *ticks.end());
        idx[lo..hi.max(lo)].iter().map(|&i| &self.rows[i]).collect()
    }

    /// A scientist's first row after tick.
    pub fn first_after(&self, agent: usize, tick: u64) -> Option<&T> {
        let idx = self.by_agent.get(&agent)?;
        let i = idx.partition_point(|&i| self.rows[i].tick() <= tick);
        idx.get(i).map(|&i| &self.rows[i])
    }

    /// A scientist's last `n` rows at or before tick, oldest first.
    pub fn last_n_for_agent(&self, agent: usize, tick: u64, n: usize) -> Vec<&T> {
        let Some(idx) = self.by_agent.get(&agent) else {
            return Vec::new();
        };
        let hi = idx.partition_point(|&i| self.rows[i].tick() <= tick);
        idx[hi.saturating_sub(n)..hi]
            .iter()
            .map(|&i| &self.rows[i])
            .collect()
    }

    /// A scientist's last row at or before tick.
    pub fn last_for_agent(&self, agent: usize, tick: u64) -> Option<&T> {
        let idx = self.by_agent.get(&agent)?;
        let i = idx.partition_point(|&i| self.rows[i].tick() <= tick);
        i.checked_sub(1).map(|i| &self.rows[idx[i]])
    }
}

/// The fog readouts' items, by name and in tick order.
#[derive(Debug, Clone, Default)]
pub struct Readouts {
    pub items: Table<ReadoutItem>,
}

impl Readouts {
    /// Items of one readout (`dry_arrival`, `sighting_to_gather`,
    /// `duplicate_trip`), tick-ascending.
    pub fn named<'a>(&'a self, name: &'a str) -> impl Iterator<Item = &'a ReadoutItem> + 'a {
        self.items.all().iter().filter(move |r| r.name == name)
    }

    /// Items whose span covers the tick.
    pub fn spanning(&self, tick: u64) -> impl Iterator<Item = &ReadoutItem> + '_ {
        // Spans start at or before their tick, so only items up to `tick`
        // can cover it.
        self.items
            .in_range(0..=tick)
            .iter()
            .filter(move |r| r.span[0] <= tick && tick <= r.span[1])
    }

    /// How many items each readout has.
    pub fn counts(&self) -> BTreeMap<&str, usize> {
        let mut out = BTreeMap::new();
        for r in self.items.all() {
            *out.entry(r.name.as_str()).or_default() += 1;
        }
        out
    }
}

/// A parsed sidecar.
#[derive(Debug, Clone, Default)]
pub struct Sidecar {
    pub header: SidecarHeader,
    pub decisions: Table<Decision>,
    pub messages: Table<MessageRow>,
    pub inbox: Table<InboxRow>,
    pub uptake: Table<UptakeRow>,
    pub wakes: Table<WakeRow>,
    pub memory: Table<MemoryRow>,
    /// The budget left, from the metrics log.
    pub bandwidth: Table<BandwidthRow>,
    pub readouts: Readouts,
    /// Rows of a kind this viewer does not know (a newer builder).
    pub skipped: usize,
}

fn row<T: DeserializeOwned>(value: Value, line: usize) -> Result<T, String> {
    serde_json::from_value(value).map_err(|e| format!("sidecar line {line}: {e}"))
}

impl Sidecar {
    /// Parse a sidecar. The first row must be its header, of a schema this
    /// viewer reads; any row that does not parse fails the whole file.
    pub fn parse(text: &str) -> Result<Sidecar, String> {
        let mut lines = text
            .lines()
            .enumerate()
            .filter(|(_, l)| !l.trim().is_empty());
        let (_, first) = lines.next().ok_or("sidecar is empty")?;
        let head: Value =
            serde_json::from_str(first).map_err(|e| format!("sidecar line 1: {e}"))?;
        if head.get("kind").and_then(Value::as_str) != Some("header") {
            return Err("sidecar does not start with its header".into());
        }
        let header: SidecarHeader = row(head, 1)?;
        if header.schema > SIDECAR_SCHEMA {
            return Err(format!(
                "sidecar schema {} is newer than this viewer's ({SIDECAR_SCHEMA})",
                header.schema
            ));
        }
        let mut decisions = Vec::new();
        let mut messages = Vec::new();
        let mut inbox = Vec::new();
        let mut uptake = Vec::new();
        let mut wakes = Vec::new();
        let mut memory = Vec::new();
        let mut bandwidth = Vec::new();
        let mut readouts = Vec::new();
        let mut skipped = 0;
        for (i, line) in lines {
            let n = i + 1;
            let value: Value =
                serde_json::from_str(line).map_err(|e| format!("sidecar line {n}: {e}"))?;
            match value.get("kind").and_then(Value::as_str) {
                Some("decision") => decisions.push(row(value, n)?),
                Some("message") => messages.push(row(value, n)?),
                Some("inbox") => inbox.push(row(value, n)?),
                Some("uptake") => uptake.push(row(value, n)?),
                Some("wake") => wakes.push(row(value, n)?),
                Some("memory") => memory.push(row(value, n)?),
                Some("bandwidth") => bandwidth.push(row(value, n)?),
                Some("readout") => readouts.push(row(value, n)?),
                Some("header") => return Err(format!("sidecar line {n}: a second header")),
                _ => skipped += 1,
            }
        }
        Ok(Sidecar {
            header,
            decisions: Table::from_rows(decisions),
            messages: Table::from_rows(messages),
            inbox: Table::from_rows(inbox),
            uptake: Table::from_rows(uptake),
            wakes: Table::from_rows(wakes),
            memory: Table::from_rows(memory),
            bandwidth: Table::from_rows(bandwidth),
            readouts: Readouts {
                items: Table::from_rows(readouts),
            },
            skipped,
        })
    }

    /// Ok when the sidecar's run id, seed and config are the recording's;
    /// otherwise a message naming every field that differs.
    pub fn check_identity(&self, episode: &EpisodeInfo) -> Result<(), String> {
        let h = &self.header;
        let mut diffs = Vec::new();
        let recording_run = episode.run_id.as_deref().unwrap_or("");
        if h.run_id != recording_run {
            diffs.push(format!(
                "run_id: sidecar {:?}, recording {:?}",
                h.run_id, recording_run
            ));
        }
        if h.seed != episode.seed {
            diffs.push(format!(
                "seed: sidecar {}, recording {}",
                show(h.seed),
                show(episode.seed)
            ));
        }
        if h.config.as_deref() != Some(episode.config.as_str()) {
            diffs.push(format!(
                "config: sidecar {:?}, recording {:?}",
                h.config.as_deref().unwrap_or(""),
                episode.config
            ));
        }
        if diffs.is_empty() {
            Ok(())
        } else {
            Err(format!(
                "sidecar belongs to another run ({})",
                diffs.join("; ")
            ))
        }
    }

    /// The memory scientist `agent` was shown last at or before tick.
    pub fn memory_at(&self, agent: usize, tick: u64) -> Option<&MemoryRow> {
        self.memory.last_for_agent(agent, tick)
    }

    /// Scientist `agent`'s budget left after `tick`: (remaining, max).
    pub fn bandwidth_at(&self, agent: usize, tick: u64) -> Option<(u32, u32)> {
        self.bandwidth
            .last_for_agent(agent, tick)
            .map(|b| (b.remaining, b.max))
    }

    /// The send a message key names.
    pub fn message(&self, key: MsgKey) -> Option<&MessageRow> {
        self.messages
            .in_range(key.1..=key.1)
            .iter()
            .find(|m| m.key() == key)
    }

    /// One line for the log: what was loaded.
    pub fn summary(&self) -> String {
        let h = &self.header;
        format!(
            "sidecar {} ({}): {} decisions, {} messages, {} inbox, {} wakes, {} memory, {} readout items",
            h.controller.as_deref().unwrap_or("?"),
            h.source.as_deref().unwrap_or("?"),
            self.decisions.len(),
            self.messages.len(),
            self.inbox.len(),
            self.wakes.len(),
            self.memory.len(),
            self.readouts.items.len(),
        )
    }
}

fn show(v: Option<u64>) -> String {
    v.map(|s| s.to_string()).unwrap_or_else(|| "none".into())
}

/// `X.sidecar.jsonl` next to `X.thawrec`.
pub fn path_for(recording: &Path) -> PathBuf {
    let stem = recording
        .file_stem()
        .map(|s| s.to_string_lossy().into_owned())
        .unwrap_or_default();
    recording.with_file_name(format!("{stem}.sidecar.jsonl"))
}

/// Read, parse and check a sidecar against the recording it is for.
pub fn load(path: &Path, episode: &EpisodeInfo) -> Result<Sidecar, String> {
    let text = std::fs::read_to_string(path)
        .map_err(|e| format!("cannot read {}: {e}", path.display()))?;
    let sidecar = Sidecar::parse(&text).map_err(|e| format!("{}: {e}", path.display()))?;
    sidecar
        .check_identity(episode)
        .map_err(|e| format!("{}: {e}", path.display()))?;
    Ok(sidecar)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn episode(run_id: &str, seed: u64, config: &str) -> EpisodeInfo {
        EpisodeInfo {
            config: config.into(),
            seed: Some(seed),
            run_id: Some(run_id.into()),
            ..Default::default()
        }
    }

    fn fixture() -> Sidecar {
        let path =
            Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/sidecar_trace_r60.jsonl");
        let text = std::fs::read_to_string(&path)
            .unwrap_or_else(|e| panic!("cannot read {}: {e}", path.display()));
        Sidecar::parse(&text).expect("fixture sidecar parses")
    }

    #[test]
    fn builder_output_loads() {
        // Written by tools/viewer/build_sidecar.py from the fog readouts'
        // trace fixture; tools/viewer/test_build_sidecar.py keeps it current.
        let s = fixture();
        assert_eq!(s.header.schema, 1);
        assert_eq!(s.header.run_id, "fixture-run");
        assert_eq!(s.header.config.as_deref(), Some("fog_tiny_r60"));
        assert_eq!(s.header.seed, Some(1));
        assert_eq!(s.skipped, 0);
        assert_eq!(s.messages.len(), 8);
        assert_eq!(s.wakes.len(), 4);
        assert_eq!(s.inbox.len(), 5);
        assert_eq!(s.uptake.len(), 5);
        assert_eq!(s.header.counts.get("messages"), Some(&8));
        assert_eq!(s.bandwidth.len(), 18);
        assert_eq!(s.header.counts.get("bandwidth"), Some(&18));
        let counts = s.readouts.counts();
        assert_eq!(counts.get("dry_arrival"), Some(&2));
        assert_eq!(counts.get("sighting_to_gather"), Some(&1));
        assert_eq!(counts.get("duplicate_trip"), Some(&1));
        assert!(
            s.check_identity(&episode("fixture-run", 1, "fog_tiny_r60"))
                .is_ok()
        );
    }

    #[test]
    fn rows_are_found_by_agent_and_tick_range() {
        let s = fixture();
        // Agent 0's decisions from 100 to 160: the sighting send at 112,
        // the gather at 115, the move home at 150, the send at 159.
        let d: Vec<(u64, &str)> = s
            .decisions
            .for_agent(0, 100..=160)
            .iter()
            .map(|d| (d.tick, d.action.as_str()))
            .collect();
        assert_eq!(
            d,
            vec![
                (112, "send_message"),
                (115, "gather"),
                (150, "move_to"),
                (159, "send_message")
            ]
        );
        assert!(s.decisions.for_agent(7, 0..=1000).is_empty());
        let ticks: Vec<u64> = s
            .decisions
            .in_range(20..=21)
            .iter()
            .map(|d| d.tick)
            .collect();
        assert_eq!(ticks, vec![20]);
        assert!(s.decisions.in_range(600..=700).is_empty());
        // The next row after a tick, and the last few up to one.
        assert_eq!(s.decisions.first_after(0, 112).map(|d| d.tick), Some(115));
        assert!(s.decisions.first_after(0, 10_000).is_none());
        let last: Vec<u64> = s
            .decisions
            .last_n_for_agent(0, 150, 2)
            .iter()
            .map(|d| d.tick)
            .collect();
        assert_eq!(last, vec![115, 150]);
        assert!(s.decisions.last_n_for_agent(9, 150, 2).is_empty());
        // Messages by key, and the wake of agent 0 at or before 300.
        let m = s.message((0, 113, 1)).expect("the note after the sighting");
        assert_eq!(m.status.as_deref(), Some("delivered"));
        assert_eq!(m.content["kind"], "note");
        assert_eq!(s.wakes.last_for_agent(0, 300).map(|w| w.tick), Some(290));
        assert_eq!(s.wakes.last_for_agent(0, 289).map(|w| w.tick), None);
        // Inbox keys come through as (from, tick, seq).
        let inbox = s.inbox.for_agent(1, 125..=125);
        assert_eq!(inbox[0].keys, vec![(0, 113, 0), (0, 113, 1)]);
        // Uptake: the zone 2 sighting rendered to agent 1 at 180.
        let up = s.uptake.for_agent(1, 180..=180);
        assert_eq!(up.len(), 1);
        assert!(up[0].taken_up);
        assert_eq!(up[0].move_tick, Some(200));
        // The duplicate trip pair spans 20 to 110.
        let spanning: Vec<&str> = s.readouts.spanning(60).map(|r| r.name.as_str()).collect();
        assert!(spanning.contains(&"duplicate_trip"));
        let dup = s.readouts.named("duplicate_trip").next().unwrap();
        assert_eq!(dup.span, [20, 110]);
        assert_eq!(dup.scientists(), vec![0, 1]);
        // A pair is found under both of its scientists.
        for agent in [0, 1] {
            let found = s.readouts.items.for_agent(agent, 0..=600);
            assert!(found.iter().any(|r| r.name == "duplicate_trip"), "{agent}");
        }
        // Each dry arrival is found under its own scientist only: agent 0
        // at the empty zone 3, agent 1 at zone 2.
        for (agent, zone) in [(0, 3), (1, 2)] {
            let dry: Vec<Option<u32>> = s
                .readouts
                .items
                .for_agent(agent, 0..=600)
                .iter()
                .filter(|r| r.name == "dry_arrival")
                .map(|r| r.zone)
                .collect();
            assert_eq!(dry, vec![Some(zone)], "{agent}");
        }
    }

    #[test]
    fn a_sidecar_of_another_run_is_refused() {
        let s = fixture();
        let err = s
            .check_identity(&episode("other-run", 1, "fog_tiny_r60"))
            .unwrap_err();
        assert!(err.contains("run_id"), "{err}");
        assert!(!err.contains("seed"), "{err}");
        let err = s
            .check_identity(&episode("fixture-run", 2, "fog_tiny_r60"))
            .unwrap_err();
        assert!(err.contains("seed: sidecar 1, recording 2"), "{err}");
        let err = s
            .check_identity(&episode("fixture-run", 1, "fog_r60_1x"))
            .unwrap_err();
        assert!(err.contains("config"), "{err}");
        // All three at once are all named.
        let err = s.check_identity(&episode("x", 9, "y")).unwrap_err();
        assert!(err.contains("run_id") && err.contains("seed") && err.contains("config"));
        // A recording without a run id (an older sim) does not match one.
        let mut old = episode("", 1, "fog_tiny_r60");
        old.run_id = None;
        assert!(s.check_identity(&old).is_err());
    }

    #[test]
    fn memory_is_looked_up_at_the_playhead() {
        let text = [
            r#"{"kind": "header", "schema": 1, "run_id": "r", "config": "c", "seed": 1}"#,
            r#"{"kind": "memory", "agent": 0, "tick": 10, "nodes": [], "unseen_zones": [1, 2]}"#,
            r#"{"kind": "memory", "agent": 0, "tick": 50, "nodes": [{"node": 3, "zone": 1, "type": "CryoCrystal", "q": 40.0, "at": 45, "source": "seen"}], "unseen_zones": [2]}"#,
            r#"{"kind": "memory", "agent": 1, "tick": 20, "nodes": []}"#,
            r#"{"kind": "future_row", "tick": 3}"#,
        ]
        .join("\n");
        let s = Sidecar::parse(&text).unwrap();
        assert_eq!(s.skipped, 1);
        assert!(s.memory_at(0, 9).is_none());
        assert_eq!(s.memory_at(0, 49).unwrap().tick, 10);
        let m = s.memory_at(0, 5000).unwrap();
        assert_eq!(m.tick, 50);
        assert_eq!(m.nodes[0].resource_type.as_deref(), Some("CryoCrystal"));
        assert_eq!(m.nodes[0].q, Some(40.0));
        assert_eq!(s.memory_at(1, 20).unwrap().tick, 20);
    }

    #[test]
    fn malformed_sidecars_are_refused() {
        assert!(Sidecar::parse("").is_err());
        assert!(Sidecar::parse(r#"{"kind": "decision", "agent": 0}"#).is_err());
        let newer = r#"{"kind": "header", "schema": 2, "run_id": "r"}"#;
        assert!(Sidecar::parse(newer).unwrap_err().contains("newer"));
        let bad_row = concat!(
            r#"{"kind": "header", "schema": 1}"#,
            "\n",
            r#"{"kind": "decision", "agent": "zero"}"#
        );
        assert!(Sidecar::parse(bad_row).unwrap_err().contains("line 2"));
        let two_headers = concat!(
            r#"{"kind": "header", "schema": 1}"#,
            "\n",
            r#"{"kind": "header", "schema": 1}"#
        );
        assert!(Sidecar::parse(two_headers).is_err());
    }

    #[test]
    fn sidecar_path_sits_next_to_the_recording() {
        assert_eq!(
            path_for(Path::new("/runs/a/x_s1_a1.thawrec")),
            PathBuf::from("/runs/a/x_s1_a1.sidecar.jsonl")
        );
    }
}
