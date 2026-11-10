//! The inspector, `docs/reboot/ui_design.md` sections 2.0 and 2.3.
//!
//! When a scientist is focused, the lower part of the right panel (the
//! team log, the fauna line and the key list) is covered by an inspector
//! for that scientist. It is a stack of sections; each overlay package
//! adds its own with `register_section`, so packages do not edit each
//! other's files. This module registers the decisions section (UI-6): the
//! decision at the playhead with its tool call, receipt, observation and
//! landing ticks, charged latency, command gap, wall time, tokens and the
//! controller's text (the reasoning summary and the reasoning, each cut at
//! 400 characters), then the recent decisions, runs of one repeated call
//! folded into one row. Rows with a tick are clickable and move the
//! playhead there. The text is the sidecar's, never paraphrased; a field
//! the sidecar does not carry is left out. Reasoning appears here only,
//! never on the map (decision 7).

use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::prelude::*;
use serde_json::Value;

use crate::focus::{Focus, Layers};
use crate::hud::ScientistBlockEnd;
use crate::live::ViewState;
use crate::overlay_decisions::{decision_at, is_wait, pending_at};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use crate::sidecar::{Decision, Sidecar, SidecarRes};
use crate::view::{PANEL_WIDTH, TIMELINE_HEIGHT};

/// Text fields are cut at this many characters (decision 7).
pub const TEXT_LIMIT: usize = 400;
/// Recent decisions listed under the one at the playhead.
pub const RECENT_ROWS: usize = 8;
/// The inspector never starts higher than this far above the timeline.
const MAX_HEIGHT: f32 = 520.0;
/// Nor gets shorter than this.
const MIN_HEIGHT: f32 = 180.0;
/// The panel color without its transparency, so the log under the
/// inspector does not show through.
const BACKGROUND: Color = Color::srgb(14.0 / 255.0, 24.0 / 255.0, 40.0 / 255.0);

/// What a section is computed from.
#[allow(
    dead_code,
    reason = "for sections that read the model (zone names, frames)"
)]
pub struct InspectorCtx<'a> {
    pub replay: &'a Replay,
    pub sidecar: Option<&'a Sidecar>,
    pub agent: usize,
    /// The playhead, and the tick it is on.
    pub playhead: f32,
    pub tick: u64,
    /// The layers that are on: a section can show only with its layer.
    pub layers: Layers,
}

/// One line of a section. A line with a tick jumps the playhead there when
/// clicked.
#[derive(Debug, Clone, PartialEq)]
pub struct Line {
    pub text: String,
    pub color: Color,
    pub size: f32,
    pub jump: Option<u64>,
}

impl Line {
    pub fn new(text: impl Into<String>, color: Color) -> Self {
        Line {
            text: text.into(),
            color,
            size: 11.0,
            jump: None,
        }
    }

    pub fn size(mut self, size: f32) -> Self {
        self.size = size;
        self
    }

    pub fn jump(mut self, tick: u64) -> Self {
        self.jump = Some(tick);
        self
    }
}

#[derive(Debug, Clone, PartialEq)]
pub struct Section {
    pub title: String,
    pub lines: Vec<Line>,
}

/// A section: None when it has nothing to show for this scientist.
pub type SectionFn = fn(&InspectorCtx) -> Option<Section>;

/// The registered sections, shown in ascending order.
#[derive(Resource, Default)]
pub struct InspectorSections(Vec<(i32, SectionFn)>);

/// Add a section to the inspector. Lower orders show first; the decisions
/// section is 0.
pub fn register_section(app: &mut App, order: i32, section: SectionFn) {
    app.init_resource::<InspectorSections>();
    let mut sections = app.world_mut().resource_mut::<InspectorSections>();
    sections.0.push((order, section));
    sections.0.sort_by_key(|(o, _)| *o);
}

/// Every section's content for a scientist.
pub fn sections(registered: &InspectorSections, ctx: &InspectorCtx) -> Vec<Section> {
    registered.0.iter().filter_map(|(_, f)| f(ctx)).collect()
}

/// Cut a text at `TEXT_LIMIT` characters.
pub fn cap(text: &str) -> String {
    text.chars().take(TEXT_LIMIT).collect()
}

/// JSON with a space after each comma and colon, so a long argument list
/// wraps at word breaks in the panel.
pub fn json_text(v: &Value) -> String {
    match v {
        Value::Object(o) => {
            let items: Vec<String> = o
                .iter()
                .map(|(k, v)| format!("{}: {}", Value::String(k.clone()), json_text(v)))
                .collect();
            format!("{{{}}}", items.join(", "))
        }
        Value::Array(a) => {
            let items: Vec<String> = a.iter().map(json_text).collect();
            format!("[{}]", items.join(", "))
        }
        other => other.to_string(),
    }
}

/// A tool call as the sidecar has it: the name and its arguments as JSON,
/// cut at `TEXT_LIMIT`.
pub fn call_text(d: &Decision) -> String {
    let args = match &d.args {
        Value::Null => String::new(),
        Value::Object(o) if o.is_empty() => String::new(),
        other => format!(" {}", json_text(other)),
    };
    cap(&format!("{}{args}", d.action))
}

fn receipt_text(m: &crate::sidecar::MessageRow) -> String {
    let status = m.status.as_deref().unwrap_or("sent");
    let mut s = format!("receipt t {}: {status}", m.tick);
    if let Some(to) = &m.delivered_to
        && !to.is_empty()
    {
        let who: Vec<String> = to
            .iter()
            .map(|k| crate::ui::words::scientist_name(*k))
            .collect();
        s.push_str(&format!(" to {}", who.join(" ")));
    }
    if let Some(cost) = m.cost {
        s.push_str(&format!(", cost {cost}"));
    }
    s
}

/// The facts line of a decision: when it observed and landed, what it was
/// charged, the gap since the scientist's previous decision, wall time and
/// tokens. Absent fields are left out.
pub fn timing_text(d: &Decision, gap: Option<u64>) -> String {
    let mut parts = vec![format!("observed {}, landed {}", d.obs_tick, d.land_tick)];
    parts.push(format!("latency {} t", d.latency_ticks));
    if let Some(g) = gap {
        parts.push(format!("gap {g} t"));
    }
    if let Some(ms) = d.wall_ms {
        parts.push(format!("wall {ms:.0} ms"));
    }
    if let Some(t) = d.tokens {
        match (t.prompt, t.completion) {
            (Some(p), Some(c)) => parts.push(format!("tokens {p}/{c}")),
            (Some(p), None) => parts.push(format!("tokens {p} in")),
            (None, Some(c)) => parts.push(format!("tokens {c} out")),
            (None, None) => {}
        }
    }
    parts.join(", ")
}

/// "explore, target_zone 2" from a scripted dispatch's note.
fn note_text(note: &Value) -> Option<String> {
    let o = note.as_object()?;
    let parts: Vec<String> = o
        .iter()
        .filter_map(|(k, v)| match v {
            Value::Bool(true) => Some(k.clone()),
            Value::Bool(false) | Value::Null => None,
            Value::Array(a) if a.is_empty() => None,
            Value::String(s) => Some(format!("{k} {s}")),
            Value::Number(n) => Some(format!("{k} {n}")),
            other => Some(format!("{k} {other}")),
        })
        .collect();
    (!parts.is_empty()).then(|| cap(&parts.join(", ")))
}

/// The recent decisions at or before the tick, newest first, runs of one
/// call with the same arguments folded: (first tick, last tick, count,
/// decision of the run's last row).
pub fn recent_runs(
    sidecar: &Sidecar,
    agent: usize,
    tick: u64,
    rows: usize,
) -> Vec<(u64, u64, usize, &Decision)> {
    // Folding needs more raw rows than it shows: a scientist that waits a
    // tick at a time writes hundreds of identical calls.
    let window = sidecar
        .decisions
        .last_n_for_agent(agent, tick, rows * 64 + 64);
    let mut out: Vec<(u64, u64, usize, &Decision)> = Vec::new();
    for d in window.into_iter().rev() {
        match out.last_mut() {
            Some((first, _, n, last)) if last.action == d.action && last.args == d.args => {
                *first = d.tick;
                *n += 1;
            }
            _ => {
                if out.len() == rows {
                    break;
                }
                out.push((d.tick, d.tick, 1, d));
            }
        }
    }
    out
}

/// The decisions section (UI-6).
pub fn decisions_section(ctx: &InspectorCtx) -> Option<Section> {
    let s = ctx.sidecar?;
    let k = ctx.agent;
    let muted = palette::TEXT_MUTED;
    let color = palette::agent_color(k);
    let source = s.header.source.as_deref().unwrap_or("?");
    let clock = s
        .header
        .clock
        .as_deref()
        .map(|c| format!(", {c}"))
        .unwrap_or_default();
    let mut lines = Vec::new();
    if let Some(p) = pending_at(s, k, ctx.tick) {
        let next = s.decisions.first_after(k, ctx.tick);
        let what = next.map(call_text).unwrap_or_default();
        lines.push(Line::new(format!("{}: {what}", p.label(ctx.playhead)), color).jump(p.end));
    }
    match decision_at(s, k, ctx.tick) {
        None => lines.push(Line::new("no decision yet", muted)),
        Some(d) => {
            let lane_prev = s.decisions.last_n_for_agent(k, d.tick, 2);
            let gap = match lane_prev.as_slice() {
                [prev, cur] if std::ptr::eq(*cur, d) => Some(d.tick - prev.tick),
                _ => None,
            };
            lines.push(
                Line::new(format!("t {}  {}", d.tick, call_text(d)), palette::TEXT)
                    .size(12.0)
                    .jump(d.tick),
            );
            lines.push(Line::new(timing_text(d, gap), muted));
            let mut result = Vec::new();
            if let Some(r) = &d.result {
                result.push(format!("result: {}", cap(r)));
            }
            if d.valid == Some(false) {
                result.push("invalid".into());
            }
            if !result.is_empty() {
                lines.push(Line::new(result.join(", "), muted));
            }
            // The receipts of the sends this decision made: the sender's
            // message rows from its landing to its next decision's landing
            // (a receipt carries the tick after the command landed, and
            // the next decision's own receipts come a tick after it).
            let until = s
                .decisions
                .first_after(k, d.tick)
                .map(|n| n.tick)
                .unwrap_or(d.tick + 1);
            for m in s.messages.for_agent(k, d.tick..=until) {
                let status = m.status.as_deref();
                let c = match status {
                    Some("delivered") => palette::OK,
                    Some(_) => palette::WARN,
                    None => muted,
                };
                lines.push(Line::new(receipt_text(m), c).jump(m.tick));
            }
            if let Some(n) = d.note.as_ref().and_then(note_text) {
                lines.push(Line::new(format!("note: {n}"), muted));
            }
            if let Some(t) = &d.reasoning_summary {
                lines.push(Line::new(
                    format!("summary: {}", cap(t)),
                    palette::TEXT_FAINT,
                ));
            }
            if let Some(t) = &d.reasoning {
                lines.push(Line::new(
                    format!("reasoning: {}", cap(t)),
                    palette::TEXT_FAINT,
                ));
            }
        }
    }
    let runs = recent_runs(s, k, ctx.tick, RECENT_ROWS);
    if runs.len() > 1 {
        lines.push(Line::new("RECENT", palette::TEXT_FAINT).size(10.0));
        for (first, last, n, d) in runs {
            let when = if n > 1 {
                format!("{first:>5}-{last}")
            } else {
                format!("{last:>5}")
            };
            let times = if n > 1 {
                format!(" x{n}")
            } else {
                String::new()
            };
            let lat = if d.latency_ticks > 0 {
                format!("  lat {}", d.latency_ticks)
            } else {
                String::new()
            };
            let result = d
                .result
                .as_deref()
                .map(|r| format!("  {}", r.chars().take(24).collect::<String>()))
                .unwrap_or_default();
            let c = if is_wait(&d.action) {
                palette::TEXT_FAINT
            } else {
                muted
            };
            // One line a row: the call's name only; a click shows it whole.
            lines
                .push(Line::new(format!("{when}{times}  {}{lat}{result}", d.action), c).jump(last));
        }
    }
    Some(Section {
        title: format!(
            "{} DECISIONS ({source}{clock})",
            crate::ui::words::scientist_name(k)
        ),
        lines,
    })
}

pub struct InspectorPlugin;

impl Plugin for InspectorPlugin {
    fn build(&self, app: &mut App) {
        register_section(app, 0, decisions_section);
        app.add_systems(OnEnter(ViewState::Ready), spawn_inspector)
            .add_systems(
                PreUpdate,
                inspector_clicks
                    .in_set(crate::playback::StateWrite::Inspector)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                Update,
                (place_inspector, update_inspector)
                    .chain()
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

#[derive(Component)]
struct InspectorRoot;

/// A clickable line: moves the playhead to its tick.
#[derive(Component)]
struct InspectorJump(u64);

fn spawn_inspector(mut commands: Commands) {
    commands.spawn((
        DespawnOnExit(ViewState::Ready),
        InspectorRoot,
        Node {
            position_type: PositionType::Absolute,
            right: Val::Px(0.0),
            bottom: Val::Px(TIMELINE_HEIGHT),
            width: Val::Px(PANEL_WIDTH),
            height: Val::Px(MIN_HEIGHT),
            flex_direction: FlexDirection::Column,
            padding: UiRect::new(Val::Px(20.0), Val::Px(16.0), Val::Px(10.0), Val::Px(10.0)),
            row_gap: Val::Px(3.0),
            border: UiRect::new(Val::Px(1.0), Val::Px(0.0), Val::Px(1.0), Val::Px(0.0)),
            overflow: Overflow::clip(),
            display: Display::None,
            ..default()
        },
        BackgroundColor(BACKGROUND),
        BorderColor::all(palette::PANEL_EDGE),
        // Above the panel it covers.
        GlobalZIndex(5),
    ));
}

/// Cover the panel from just under the last scientist's block (the HUD
/// marks where each block ends) to the timeline.
fn place_inspector(
    ends: Query<(&ComputedNode, &UiGlobalTransform), With<ScientistBlockEnd>>,
    windows: Query<&Window>,
    mut root: Query<&mut Node, With<InspectorRoot>>,
) {
    let bottom = ends
        .iter()
        .map(|(n, t)| (t.translation.y + n.size().y / 2.0) * n.inverse_scale_factor())
        .fold(0.0_f32, f32::max);
    let Some(height) = windows.iter().next().map(|w| w.height()) else {
        return;
    };
    if bottom <= 0.0 {
        return;
    }
    let want = (height - TIMELINE_HEIGHT - bottom - 6.0).clamp(MIN_HEIGHT, MAX_HEIGHT);
    for mut node in &mut root {
        if node.height != Val::Px(want) {
            node.height = Val::Px(want);
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn update_inspector(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    registered: Res<InspectorSections>,
    focus: Res<Focus>,
    layers: Res<Layers>,
    pb: Res<Playback>,
    mut root: Query<(Entity, &mut Node), With<InspectorRoot>>,
    mut shown: Local<Option<(usize, Vec<Section>)>>,
) {
    let Ok((entity, mut node)) = root.single_mut() else {
        return;
    };
    let content = focus.scientist().and_then(|agent| {
        let ctx = InspectorCtx {
            replay: &replay,
            sidecar: sidecar.0.as_ref(),
            agent,
            playhead: pb.tick,
            tick: pb.tick.max(0.0).floor() as u64,
            layers: *layers,
        };
        let list = sections(&registered, &ctx);
        (!list.is_empty()).then_some((agent, list))
    });
    let display = if content.is_some() {
        Display::Flex
    } else {
        Display::None
    };
    if node.display != display {
        node.display = display;
    }
    if *shown == content {
        return;
    }
    commands.entity(entity).despawn_children();
    if let Some((_, list)) = &content {
        commands.entity(entity).with_children(|p| {
            for section in list {
                p.spawn((
                    Text::new(section.title.clone()),
                    TextFont {
                        font_size: FontSize::Px(11.0),
                        ..default()
                    },
                    TextColor(palette::TEXT_FAINT),
                ));
                for line in &section.lines {
                    let mut row = p.spawn((
                        Text::new(line.text.clone()),
                        TextFont {
                            font_size: FontSize::Px(line.size),
                            ..default()
                        },
                        TextColor(line.color),
                        Node {
                            width: Val::Percent(100.0),
                            ..default()
                        },
                    ));
                    if let Some(t) = line.jump {
                        row.insert((ControlButton, InspectorJump(t)));
                    }
                }
            }
        });
    }
    *shown = content;
}

fn inspector_clicks(
    rows: Query<(&UiInteraction, &InspectorJump), Changed<UiInteraction>>,
    replay: Res<ReplayRes>,
    mut pb: ResMut<Playback>,
) {
    for (interaction, jump) in &rows {
        if *interaction == UiInteraction::Pressed {
            pb.tick = (jump.0 as f32).clamp(replay.first_tick(), replay.last_tick());
            pb.playing = false;
            pb.following = false;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sidecar() -> Sidecar {
        let long = "because ".repeat(80);
        let rows = [
            r#"{"kind": "header", "schema": 1, "run_id": "r", "config": "c", "seed": 1, "source": "trace", "clock": "assigned32"}"#.to_string(),
            r#"{"kind": "decision", "agent": 0, "tick": 33, "obs_tick": 1, "land_tick": 33, "action": "move_to", "args": {"target_zone": 2}, "result": "pending", "latency_ticks": 32, "wall_ms": 850.4, "tokens": {"prompt": 5229, "completion": 60}, "reasoning_summary": "heuristic: move_to"}"#.to_string(),
            format!(
                r#"{{"kind": "decision", "agent": 0, "tick": 66, "obs_tick": 34, "land_tick": 66, "action": "send_message", "args": {{"kind": "claim", "to": "all", "zone": 2}}, "result": "delivered", "latency_ticks": 32, "reasoning": "{long}"}}"#
            ),
            r#"{"kind": "message", "agent": 0, "tick": 67, "seq": 0, "target": "Broadcast", "content": {"kind": "claim"}, "cost": 1, "status": "delivered", "delivered_to": [1]}"#.to_string(),
            r#"{"kind": "decision", "agent": 0, "tick": 67, "obs_tick": 67, "land_tick": 67, "action": "advance_ticks", "args": {"ticks": 1}, "result": "success", "latency_ticks": 0}"#.to_string(),
            r#"{"kind": "decision", "agent": 0, "tick": 68, "obs_tick": 68, "land_tick": 68, "action": "advance_ticks", "args": {"ticks": 1}, "result": "success", "latency_ticks": 0}"#.to_string(),
            r#"{"kind": "decision", "agent": 0, "tick": 69, "obs_tick": 69, "land_tick": 69, "action": "advance_ticks", "args": {"ticks": 1}, "result": "success", "latency_ticks": 0}"#.to_string(),
            r#"{"kind": "decision", "agent": 0, "tick": 101, "obs_tick": 69, "land_tick": 101, "action": "gather", "args": {"resource_node": 9}, "result": "started", "latency_ticks": 32}"#.to_string(),
        ];
        Sidecar::parse(&rows.join("\n")).unwrap()
    }

    fn ctx<'a>(replay: &'a Replay, s: &'a Sidecar, tick: u64) -> InspectorCtx<'a> {
        InspectorCtx {
            replay,
            sidecar: Some(s),
            agent: 0,
            playhead: tick as f32,
            tick,
            layers: Layers::default(),
        }
    }

    fn texts(section: &Section) -> Vec<&str> {
        section.lines.iter().map(|l| l.text.as_str()).collect()
    }

    #[test]
    fn the_decision_at_the_playhead_with_its_receipt_and_text() {
        let replay = Replay::default();
        let s = sidecar();
        let sec = decisions_section(&ctx(&replay, &s, 66)).unwrap();
        assert_eq!(sec.title, "Fourier DECISIONS (trace, assigned32)");
        let t = texts(&sec);
        assert_eq!(
            t[0],
            r#"t 66  send_message {"kind": "claim", "to": "all", "zone": 2}"#
        );
        assert_eq!(t[1], "observed 34, landed 66, latency 32 t, gap 33 t");
        assert_eq!(t[2], "result: delivered");
        assert_eq!(t[3], "receipt t 67: delivered to Kepler, cost 1");
        // The reasoning is the sidecar's text, cut at 400 characters.
        let reasoning = t.iter().find(|l| l.starts_with("reasoning: ")).unwrap();
        let body = reasoning.strip_prefix("reasoning: ").unwrap();
        assert_eq!(body, &"because ".repeat(80)[..TEXT_LIMIT]);
        assert_eq!(body.chars().count(), 400);
        // Rows with a tick jump there.
        assert_eq!(sec.lines[0].jump, Some(66));
        assert_eq!(sec.lines[3].jump, Some(67));
    }

    #[test]
    fn a_pending_decision_leads_and_absent_fields_are_left_out() {
        let replay = Replay::default();
        let s = sidecar();
        let sec = decisions_section(&ctx(&replay, &s, 20)).unwrap();
        let t = texts(&sec);
        assert_eq!(t[0], r#"thinking 19/32 t: move_to {"target_zone": 2}"#);
        assert_eq!(sec.lines[0].jump, Some(33));
        assert_eq!(t[1], "no decision yet");
        let sec = decisions_section(&ctx(&replay, &s, 40)).unwrap();
        let t = texts(&sec);
        assert_eq!(
            t[0],
            r#"thinking 6/32 t: send_message {"kind": "claim", "to": "all", "zone": 2}"#
        );
        assert_eq!(t[1], r#"t 33  move_to {"target_zone": 2}"#);
        assert_eq!(
            t[2],
            "observed 1, landed 33, latency 32 t, wall 850 ms, tokens 5229/60"
        );
        assert!(t.contains(&"summary: heuristic: move_to"));
        assert!(
            !t.iter().any(|l| l.starts_with("reasoning")),
            "none in the row"
        );
    }

    #[test]
    fn repeated_waits_fold_into_one_recent_row() {
        let replay = Replay::default();
        let s = sidecar();
        let runs = recent_runs(&s, 0, 101, RECENT_ROWS);
        let got: Vec<(u64, u64, usize, &str)> = runs
            .iter()
            .map(|(a, b, n, d)| (*a, *b, *n, d.action.as_str()))
            .collect();
        assert_eq!(
            got,
            vec![
                (101, 101, 1, "gather"),
                (67, 69, 3, "advance_ticks"),
                (66, 66, 1, "send_message"),
                (33, 33, 1, "move_to"),
            ]
        );
        let sec = decisions_section(&ctx(&replay, &s, 101)).unwrap();
        let recent = sec
            .lines
            .iter()
            .skip_while(|l| l.text != "RECENT")
            .skip(1)
            .map(|l| (l.text.as_str(), l.jump))
            .collect::<Vec<_>>();
        assert_eq!(recent.len(), 4);
        assert!(
            recent[1]
                .0
                .starts_with("   67-69 x3  advance_ticks  success")
        );
        assert_eq!(recent[1].1, Some(69));
        assert!(recent[0].0.contains("lat 32"));
    }

    #[test]
    fn sections_register_in_order_and_skip_empty_ones() {
        fn a(_: &InspectorCtx) -> Option<Section> {
            Some(Section {
                title: "A".into(),
                lines: Vec::new(),
            })
        }
        fn none(_: &InspectorCtx) -> Option<Section> {
            None
        }
        let mut app = App::new();
        register_section(&mut app, 10, a);
        register_section(&mut app, 5, none);
        register_section(&mut app, 0, decisions_section);
        let registered = app.world().resource::<InspectorSections>();
        let replay = Replay::default();
        let s = sidecar();
        let titles: Vec<String> = sections(registered, &ctx(&replay, &s, 66))
            .into_iter()
            .map(|s| s.title)
            .collect();
        assert_eq!(titles, vec!["Fourier DECISIONS (trace, assigned32)", "A"]);
        // Without a sidecar the decisions section has nothing to show.
        let bare = InspectorCtx {
            replay: &replay,
            sidecar: None,
            agent: 0,
            playhead: 0.0,
            tick: 0,
            layers: Layers::default(),
        };
        assert!(decisions_section(&bare).is_none());
    }
}
