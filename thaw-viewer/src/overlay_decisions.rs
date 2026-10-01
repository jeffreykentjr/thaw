//! Model insight on the map (D), `docs/reboot/ui_design.md` section 2.3.
//!
//! The decision index every view of the controller's decisions reads: per
//! scientist, the sidecar's decisions in tick order, which of them only let
//! time pass, and the median gap between them. The decision lanes under
//! the scrub track (`timeline.rs`) and the inspector (`inspector.rs`) draw
//! from it; this module draws the thinking indicator.
//!
//! Thinking indicator: while a decision is pending, between the
//! observation it answered and the tick its command landed, a ring around
//! the scientist fills clockwise, with "thinking 12/32 t" beside it: the
//! clock the model is charged. A scripted run charges no latency; there the
//! ring spans the command gap, from one dispatch to the next, and reads
//! "gate". The ring is drawn with `Segment` quads like the fog layer's
//! view rings (gizmos draw over everything). It is hidden when no decision
//! is pending and while the decisions layer is off.
//!
//! Controller data only: nothing is drawn without a sidecar.

use bevy::prelude::*;
use bevy::sprite::Anchor;

use crate::agents::spread;
use crate::focus::Layers;
use crate::live::ViewState;
use crate::map::label_font;
use crate::overlay_fog::FogView;
use crate::palette;
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::sidecar::{Decision, Sidecar, SidecarRes};
use crate::view::{ScreenScaled, Segment, ViewScale};

/// Tool calls that only let time pass or read the channel. The lanes draw
/// them short and faint, so the commands stand out.
pub const WAIT_ACTIONS: [&str; 6] = [
    "advance_ticks",
    "wait_for",
    "wait",
    "noop",
    "observe",
    "read_inbox",
];

/// A gap between decisions over this many times the scientist's median
/// gap is shaded in its lane.
pub const LONG_GAP_FACTOR: u64 = 2;

/// Ring geometry, in pixels around the marker center.
const RING_RADIUS_PX: f32 = 17.0;
const RING_PX: f32 = 2.5;
const RING_SEGMENTS: usize = 40;
/// Depth of the thinking rings (section 4, rule 1).
const RING_Z: f32 = 25.0;

pub fn is_wait(action: &str) -> bool {
    WAIT_ACTIONS.contains(&action)
}

/// One scientist's decisions in tick order.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Lane {
    pub agent: usize,
    /// Tick of each decision (the tick its command landed).
    pub ticks: Vec<u64>,
    /// Whether each decision only let time pass.
    pub wait: Vec<bool>,
    /// Median gap between consecutive commands (every decision when the
    /// lane has fewer than three commands), when there are two gaps.
    pub median_gap: Option<u64>,
    /// Gaps between commands over `LONG_GAP_FACTOR` times the median, as
    /// [from, to].
    pub long_gaps: Vec<[u64; 2]>,
}

impl Lane {
    /// Gap before decision `i`: its tick minus the previous decision's.
    pub fn gap_before(&self, i: usize) -> Option<u64> {
        let prev = i.checked_sub(1)?;
        Some(self.ticks.get(i)? - self.ticks.get(prev)?)
    }
}

/// Median of a list of gaps (the upper one of an even count), when there
/// are at least two.
pub fn median(gaps: &[u64]) -> Option<u64> {
    if gaps.len() < 2 {
        return None;
    }
    let mut sorted = gaps.to_vec();
    sorted.sort_unstable();
    Some(sorted[sorted.len() / 2])
}

/// Per scientist decision lanes, built once per sidecar.
#[derive(Resource, Debug, Clone, Default)]
pub struct DecisionIndex {
    built: bool,
    pub lanes: Vec<Lane>,
}

impl DecisionIndex {
    pub fn build(sidecar: Option<&Sidecar>, agent_count: usize) -> Self {
        let Some(s) = sidecar else {
            return DecisionIndex {
                built: true,
                lanes: Vec::new(),
            };
        };
        let top = s
            .decisions
            .all()
            .iter()
            .map(|d| d.agent + 1)
            .max()
            .unwrap_or(0);
        let lanes = (0..agent_count.max(top))
            .map(|k| {
                let rows = s.decisions.for_agent(k, 0..=u64::MAX);
                let ticks: Vec<u64> = rows.iter().map(|d| d.tick).collect();
                let wait: Vec<bool> = rows.iter().map(|d| is_wait(&d.action)).collect();
                // Stalls are judged between commands: a controller that
                // waits a tick at a time would otherwise set a median of
                // one tick and shade every trip. A lane of waits only is
                // judged on all its calls.
                let commands: Vec<u64> = ticks
                    .iter()
                    .zip(&wait)
                    .filter(|(_, w)| !**w)
                    .map(|(t, _)| *t)
                    .collect();
                let judged = if commands.len() >= 3 {
                    commands
                } else {
                    ticks.clone()
                };
                let gaps: Vec<u64> = judged.windows(2).map(|w| w[1] - w[0]).collect();
                let median_gap = median(&gaps);
                let long_gaps = match median_gap {
                    Some(m) => judged
                        .windows(2)
                        .filter(|w| w[1] - w[0] > LONG_GAP_FACTOR * m.max(1))
                        .map(|w| [w[0], w[1]])
                        .collect(),
                    None => Vec::new(),
                };
                Lane {
                    agent: k,
                    ticks,
                    wait,
                    median_gap,
                    long_gaps,
                }
            })
            .collect();
        DecisionIndex { built: true, lanes }
    }

    pub fn lane(&self, agent: usize) -> Option<&Lane> {
        self.lanes.get(agent)
    }

    /// Whether any scientist has a decision.
    pub fn any(&self) -> bool {
        self.lanes.iter().any(|l| !l.ticks.is_empty())
    }
}

/// What the ring shows.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum RingKind {
    /// A model call is pending: charged latency from observation to
    /// landing.
    Thinking,
    /// A scripted controller between two dispatches.
    Gate,
}

/// A span the ring fills over.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Pending {
    pub kind: RingKind,
    pub start: u64,
    pub end: u64,
}

impl Pending {
    /// Share of the span elapsed at a (fractional) playhead tick.
    pub fn fraction(&self, tick: f32) -> f32 {
        let len = self.end.saturating_sub(self.start).max(1) as f32;
        ((tick - self.start as f32) / len).clamp(0.0, 1.0)
    }

    /// "thinking 12/32 t" or "gate 5/16 t".
    pub fn label(&self, tick: f32) -> String {
        let word = match self.kind {
            RingKind::Thinking => "thinking",
            RingKind::Gate => "gate",
        };
        let len = self.end.saturating_sub(self.start);
        let elapsed = (tick.floor() - self.start as f32).clamp(0.0, len as f32) as u64;
        format!("{word} {elapsed}/{len} t")
    }
}

/// Scientist `agent`'s pending decision at `tick`: a model decision whose
/// observation is at or before the tick and whose command lands after it;
/// for a scripted source (which charges no latency), the gap from the last
/// dispatch at or before the tick to the next one. None when nothing is
/// pending.
pub fn pending_at(sidecar: &Sidecar, agent: usize, tick: u64) -> Option<Pending> {
    let scripted = sidecar.header.source.as_deref() == Some("action_log");
    let next = sidecar.decisions.first_after(agent, tick)?;
    if scripted {
        let prev = sidecar.decisions.last_for_agent(agent, tick)?;
        return (next.tick > prev.tick).then_some(Pending {
            kind: RingKind::Gate,
            start: prev.tick,
            end: next.tick,
        });
    }
    // Decisions are indexed by their landing tick, and a scientist's next
    // call observes no earlier than its last one landed: the pending one is
    // the next to land, when it observed at or before the playhead.
    (next.obs_tick <= tick && next.land_tick > next.obs_tick).then_some(Pending {
        kind: RingKind::Thinking,
        start: next.obs_tick,
        end: next.land_tick,
    })
}

/// The decision at the playhead: the last one that landed at or before the
/// tick.
pub fn decision_at(sidecar: &Sidecar, agent: usize, tick: u64) -> Option<&Decision> {
    sidecar.decisions.last_for_agent(agent, tick)
}

/// Drawing the rings: systems that share the map's text budget run after.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct DecisionsDraw;

/// How many thinking labels are on the map, for the overlay text budget
/// (section 4, rule 5) that the message chips share.
#[derive(Resource, Debug, Default, Clone, Copy, PartialEq, Eq)]
pub struct ThinkingLabels(pub usize);

pub struct DecisionsPlugin;

impl Plugin for DecisionsPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<DecisionIndex>()
            .init_resource::<ThinkingLabels>()
            .add_systems(OnEnter(ViewState::Ready), spawn_rings)
            .add_systems(
                Update,
                (build_index, update_rings.in_set(DecisionsDraw))
                    .chain()
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

fn build_index(sidecar: Res<SidecarRes>, replay: Res<ReplayRes>, mut index: ResMut<DecisionIndex>) {
    if index.built && !sidecar.is_changed() {
        return;
    }
    *index = DecisionIndex::build(sidecar.0.as_ref(), replay.episode.agent_count);
}

#[derive(Component)]
struct RingSegment {
    agent: usize,
    index: usize,
}

#[derive(Component)]
struct RingLabel(usize);

fn spawn_rings(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    // No sidecar, nothing to draw: the plain view spawns what it did.
    if sidecar.0.is_none() {
        return;
    }
    let scope = DespawnOnExit(ViewState::Ready);
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    for k in 0..replay.episode.agent_count {
        let color = palette::agent_color(k);
        let filled = materials.add(color.with_alpha(0.95));
        let empty = materials.add(color.with_alpha(crate::overlay_fog::perceived(0.3)));
        for index in 0..RING_SEGMENTS {
            commands.spawn((
                scope.clone(),
                RingSegment { agent: k, index },
                Mesh2d(quad.clone()),
                MeshMaterial2d(empty.clone()),
                RingLook {
                    filled: filled.clone(),
                    empty: empty.clone(),
                },
                Transform::default(),
                Segment {
                    a: Vec2::ZERO,
                    b: Vec2::X,
                    width: RING_PX,
                    z: RING_Z + k as f32 * 0.01,
                },
                Visibility::Hidden,
            ));
        }
        commands.spawn((
            scope.clone(),
            RingLabel(k),
            Text2d::new(""),
            label_font(10.0),
            TextColor(color),
            TextBackgroundColor(palette::BACKGROUND.with_alpha(0.8)),
            Anchor::CENTER_LEFT,
            Transform::from_xyz(0.0, 0.0, RING_Z + 0.5),
            Visibility::Hidden,
            ScreenScaled,
        ));
    }
}

#[derive(Component)]
struct RingLook {
    filled: Handle<ColorMaterial>,
    empty: Handle<ColorMaterial>,
}

/// Height of a thinking label and the width of one of its characters, in
/// pixels (10 px text).
const LABEL_H: f32 = 13.0;
const LABEL_CHAR_PX: f32 = 6.1;

fn label_width(text: &str) -> f32 {
    text.chars().count() as f32 * LABEL_CHAR_PX
}

/// Where a label of width `w` goes for a ring centered at `c` (pixels, y
/// up): its left middle, right of the ring and level with its bottom,
/// moved down a row at a time until it clears every placed label.
pub fn place_label(c: Vec2, w: f32, placed: &[Rect]) -> Vec2 {
    let mut at = c + Vec2::new(RING_RADIUS_PX + 3.0, -RING_RADIUS_PX);
    loop {
        let r = Rect::new(at.x, at.y - LABEL_H / 2.0, at.x + w, at.y + LABEL_H / 2.0);
        let hit = placed.iter().any(|p| {
            r.min.x < p.max.x && p.min.x < r.max.x && r.min.y < p.max.y && p.min.y < r.max.y
        });
        if !hit {
            return at;
        }
        at.y -= LABEL_H;
    }
}

/// Segment `index` of `n` of a ring that starts at twelve o'clock and runs
/// clockwise.
pub fn clockwise_segment(center: Vec2, radius: f32, index: usize, n: usize) -> (Vec2, Vec2) {
    let step = std::f32::consts::TAU / n as f32;
    let at = |i: usize| {
        let angle = std::f32::consts::FRAC_PI_2 - step * i as f32;
        center + Vec2::from_angle(angle) * radius
    };
    (at(index), at(index + 1))
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_rings(
    replay: Res<ReplayRes>,
    sidecar: Res<SidecarRes>,
    pb: Res<Playback>,
    layers: Res<Layers>,
    view: Res<ViewScale>,
    grow: Res<crate::camera::Grow>,
    fog: Option<Res<FogView>>,
    mut segments: Query<
        (
            &RingSegment,
            &RingLook,
            &mut Segment,
            &mut MeshMaterial2d<ColorMaterial>,
            &mut Visibility,
        ),
        Without<RingLabel>,
    >,
    mut labels: Query<
        (&RingLabel, &mut Text2d, &mut Transform, &mut Visibility),
        Without<RingSegment>,
    >,
    mut shown: ResMut<ThinkingLabels>,
) {
    let count = replay.episode.agent_count;
    let tick = pb.tick.max(0.0);
    let at = tick.floor() as u64;
    let scale = view.0;
    // Where each scientist's ring sits and what it shows, or None.
    let rings: Vec<Option<(Vec2, Pending)>> = (0..count)
        .map(|k| {
            if !layers.decisions {
                return None;
            }
            // A teammate out of the focused scientist's view keeps its
            // ring hidden: the focused view is about one scientist.
            if fog.as_ref().is_some_and(|f| f.agent_alpha(k) < 1.0) {
                return None;
            }
            let s = sidecar.0.as_ref()?;
            let pending = pending_at(s, k, at)?;
            let p = replay.agent_position(k, tick)? + spread(k, count) * scale * grow.0;
            Some((p, pending))
        })
        .collect();
    for (seg, look, mut s, mut material, mut vis) in &mut segments {
        let target = match rings.get(seg.agent).copied().flatten() {
            Some((center, pending)) => {
                let (a, b) =
                    clockwise_segment(center, RING_RADIUS_PX * scale, seg.index, RING_SEGMENTS);
                if s.a != a || s.b != b {
                    s.a = a;
                    s.b = b;
                }
                let lit =
                    (seg.index as f32 + 0.5) / (RING_SEGMENTS as f32) <= pending.fraction(tick);
                let want = if lit { &look.filled } else { &look.empty };
                if material.0 != *want {
                    material.0 = want.clone();
                }
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    // Labels right of their ring, stacked downwards where they would
    // overprint (scientists on one spot).
    let texts: Vec<Option<String>> = rings
        .iter()
        .map(|r| r.map(|(_, p)| format!(" {} ", p.label(tick))))
        .collect();
    let spots: Vec<Option<Vec2>> = rings
        .iter()
        .zip(&texts)
        .map(|(r, text)| Some((r.as_ref()?.0 / scale.max(f32::EPSILON), text.as_ref()?)))
        .map(|r| r.map(|(c, text)| (c, label_width(text))))
        .scan(Vec::<Rect>::new(), |placed, r| {
            Some(r.map(|(c, w)| {
                let at = place_label(c, w, placed);
                placed.push(Rect::new(
                    at.x,
                    at.y - LABEL_H / 2.0,
                    at.x + w,
                    at.y + LABEL_H / 2.0,
                ));
                at * scale
            }))
        })
        .collect();
    let mut n = 0;
    for (label, mut text, mut t, mut vis) in &mut labels {
        let target = match (
            texts.get(label.0).cloned().flatten(),
            spots.get(label.0).copied().flatten(),
        ) {
            (Some(value), Some(p)) => {
                n += 1;
                if text.0 != value {
                    text.0 = value;
                }
                t.translation.x = p.x;
                t.translation.y = p.y;
                Visibility::Inherited
            }
            _ => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    if shown.0 != n {
        shown.0 = n;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sidecar(source: &str, rows: &[&str]) -> Sidecar {
        let mut text = vec![format!(
            r#"{{"kind": "header", "schema": 1, "run_id": "r", "config": "c", "seed": 1, "source": "{source}"}}"#
        )];
        text.extend(rows.iter().map(|r| r.to_string()));
        Sidecar::parse(&text.join("\n")).unwrap()
    }

    fn decision(agent: usize, obs: u64, land: u64, action: &str) -> String {
        format!(
            r#"{{"kind": "decision", "agent": {agent}, "tick": {land}, "obs_tick": {obs}, "land_tick": {land}, "action": "{action}", "latency_ticks": {}}}"#,
            land - obs
        )
    }

    #[test]
    fn lanes_hold_one_tick_per_dispatch_and_mark_waits_and_long_gaps() {
        let mut rows = vec![
            decision(0, 0, 10, "move_to"),
            decision(0, 10, 20, "gather"),
            decision(0, 20, 30, "gather"),
            decision(0, 30, 100, "deposit"),
            decision(1, 5, 5, "move_to"),
        ];
        // Scientist 2 waits a tick at a time between its commands.
        for t in 1..=60 {
            let action = if t % 20 == 0 {
                "gather"
            } else {
                "advance_ticks"
            };
            rows.push(decision(2, t, t, action));
        }
        rows.push(decision(2, 200, 200, "deposit"));
        let rows: Vec<&str> = rows.iter().map(String::as_str).collect();
        let s = sidecar("trace", &rows);
        let index = DecisionIndex::build(Some(&s), 3);
        assert_eq!(index.lanes.len(), 3);
        let l0 = index.lane(0).unwrap();
        assert_eq!(l0.ticks, vec![10, 20, 30, 100]);
        assert_eq!(l0.wait, vec![false; 4]);
        // Gaps 10, 10, 70: median 10, and 70 is over twice it.
        assert_eq!(l0.median_gap, Some(10));
        assert_eq!(l0.long_gaps, vec![[30, 100]]);
        assert_eq!(l0.gap_before(3), Some(70));
        assert_eq!(l0.gap_before(0), None);
        assert_eq!(index.lane(1).unwrap().ticks, vec![5]);
        assert_eq!(index.lane(1).unwrap().median_gap, None);
        // One tick per call, the waits marked; the stall is judged between
        // commands (20, 40, 60, 200: gaps 20, 20, 140), not the one-tick
        // waits.
        let l2 = index.lane(2).unwrap();
        assert_eq!(l2.ticks.len(), 61);
        assert_eq!(l2.wait.iter().filter(|w| !**w).count(), 4);
        assert_eq!(l2.median_gap, Some(20));
        assert_eq!(l2.long_gaps, vec![[60, 200]]);
        assert!(index.any());
        assert!(!DecisionIndex::build(None, 2).any());
    }

    #[test]
    fn the_ring_spans_observation_to_landing() {
        let rows = [
            decision(0, 1, 33, "move_to"),
            decision(0, 34, 66, "send_message"),
            decision(0, 67, 67, "wait_for"),
            decision(0, 194, 226, "gather"),
        ];
        let rows: Vec<&str> = rows.iter().map(String::as_str).collect();
        let s = sidecar("trace", &rows);
        // Every tick of each decision's span shows it, and none outside.
        for (obs, land) in [(1, 33), (34, 66), (194, 226)] {
            for t in obs..land {
                let p = pending_at(&s, 0, t).unwrap_or_else(|| panic!("tick {t}"));
                assert_eq!((p.kind, p.start, p.end), (RingKind::Thinking, obs, land));
            }
        }
        for t in [0, 33, 66, 67, 100, 193, 226, 300] {
            assert_eq!(pending_at(&s, 0, t), None, "tick {t}");
        }
        let p = pending_at(&s, 0, 50).unwrap();
        assert_eq!(p.label(50.4), "thinking 16/32 t");
        assert!((p.fraction(50.0) - 0.5).abs() < 1e-6);
        assert_eq!(p.fraction(0.0), 0.0);
        assert_eq!(p.fraction(1000.0), 1.0);
        assert_eq!(decision_at(&s, 0, 70).unwrap().action, "wait_for");
        assert_eq!(decision_at(&s, 0, 65).unwrap().action, "move_to");
        assert!(decision_at(&s, 0, 10).is_none());
    }

    #[test]
    fn a_scripted_ring_spans_the_command_gap() {
        let rows = [
            decision(0, 16, 16, "move_to"),
            decision(0, 48, 48, "gather"),
        ];
        let rows: Vec<&str> = rows.iter().map(String::as_str).collect();
        let s = sidecar("action_log", &rows);
        let p = pending_at(&s, 0, 20).unwrap();
        assert_eq!((p.kind, p.start, p.end), (RingKind::Gate, 16, 48));
        assert_eq!(p.label(20.0), "gate 4/32 t");
        assert_eq!(pending_at(&s, 0, 10), None, "before the first dispatch");
        assert_eq!(pending_at(&s, 0, 48), None, "after the last");
    }

    #[test]
    fn labels_of_scientists_on_one_spot_stack() {
        let a = place_label(Vec2::ZERO, 80.0, &[]);
        let placed = [Rect::new(
            a.x,
            a.y - LABEL_H / 2.0,
            a.x + 80.0,
            a.y + LABEL_H / 2.0,
        )];
        let b = place_label(Vec2::new(20.0, 0.0), 80.0, &placed);
        assert_eq!(b.y, a.y - LABEL_H, "one row down");
        // Far apart, no stacking.
        let c = place_label(Vec2::new(500.0, 0.0), 80.0, &placed);
        assert_eq!(c.y, a.y);
    }

    #[test]
    fn a_ring_starts_at_twelve_and_runs_clockwise() {
        let (a, b) = clockwise_segment(Vec2::ZERO, 10.0, 0, 4);
        assert!((a - Vec2::new(0.0, 10.0)).length() < 1e-4);
        assert!((b - Vec2::new(10.0, 0.0)).length() < 1e-4);
        let (_, end) = clockwise_segment(Vec2::ZERO, 10.0, 3, 4);
        assert!((end - a).length() < 1e-4);
    }
}
