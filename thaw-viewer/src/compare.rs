//! Comparison (C), `docs/reboot/ui_design.md` section 2.5. Native only.
//!
//! `--compare B.thawrec` loads a second recording of the same map into its
//! own model (the map is checked at load; a recording of another map is
//! refused). With the layer on:
//!
//! - B's scientists are hollow rings in the same colors, labeled "Fourier B"
//!   left of the rings, with dashed trails; A draws as without comparison.
//! - A strip above the timeline overlays one curve of the two runs, A
//!   filled and B as a line, over the whole episode with a playhead:
//!   team coverage (zones any scientist has seen, derived as the fog
//!   layer derives it), the units gathered so far of each resource type,
//!   and each buffer. Shift+C picks the next curve; `--compare-curve NAME`
//!   picks one at start.
//! - With the fog layer on too, each zone B's team has seen by the
//!   playhead gets an outline ring; A's coverage is the fog layer's own
//!   fill (zones A has not seen stay dim).
//!
//! No divergence tick is drawn: two runs with different controllers
//! diverge almost at once, so the curves carry the comparison.
//!
//! Units gathered are read from the frames: every drop in a node's
//! quantity between two frames counts, by the node's resource type.
//! Regrowth between two frames offsets a drop by at most the node's regen
//! over the stride.

// The web build never loads a second recording.
#![cfg_attr(target_arch = "wasm32", allow(dead_code))]

use std::any::Any;
use std::collections::HashMap;

use bevy::prelude::*;
use bevy::sprite::Anchor;

use crate::agents::spread;
use crate::derived::FogTable;
use crate::focus::Layers;
use crate::hud::text;
use crate::live::ViewState;
use crate::map::{ZONE_RADIUS, label_font};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};
use crate::view::{MARKER_INFO_HEIGHT, PANEL_WIDTH, ScreenScaled, Segment, TIMELINE_HEIGHT};

/// Resource types in the order the gathered curves take them.
pub const RESOURCES: [&str; 3] = ["geothermal_ore", "cryo_crystal", "xenoflora_sample"];
const LANES: [&str; 3] = ["thermal", "power", "biofilter"];

/// Height of the curve strip above the timeline.
pub const STRIP_HEIGHT: f32 = 78.0;
const STRIP_COLUMNS: usize = 220;
const TRAIL_SEGMENTS: usize = 14;
const TRAIL_SPACING: f32 = 10.0;

/// One of the curves the strip can show.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Curve {
    Coverage,
    /// Units gathered so far of `RESOURCES[i]`.
    Gathered(usize),
    /// Buffer fraction of `LANES[i]`.
    Buffer(usize),
}

pub const CURVES: [Curve; 7] = [
    Curve::Coverage,
    Curve::Gathered(0),
    Curve::Gathered(1),
    Curve::Gathered(2),
    Curve::Buffer(0),
    Curve::Buffer(1),
    Curve::Buffer(2),
];

impl Curve {
    pub fn name(self) -> String {
        match self {
            Curve::Coverage => "coverage".into(),
            Curve::Gathered(i) => format!("gathered {}", short(RESOURCES[i])),
            Curve::Buffer(i) => LANES[i].into(),
        }
    }

    /// Parse a `--compare-curve` name: coverage, ore, cryo, flora, thermal,
    /// power or biofilter.
    pub fn parse(name: &str) -> Result<Self, String> {
        let n = name.trim().to_lowercase();
        let n = n.strip_prefix("gathered").map(str::trim).unwrap_or(&n);
        match n {
            "coverage" => Ok(Curve::Coverage),
            "ore" => Ok(Curve::Gathered(0)),
            "cryo" => Ok(Curve::Gathered(1)),
            "flora" => Ok(Curve::Gathered(2)),
            "thermal" => Ok(Curve::Buffer(0)),
            "power" => Ok(Curve::Buffer(1)),
            "biofilter" => Ok(Curve::Buffer(2)),
            other => Err(format!(
                "unknown curve: {other} (coverage, ore, cryo, flora, thermal, power, biofilter)"
            )),
        }
    }

    pub fn next(self) -> Self {
        let i = CURVES.iter().position(|c| *c == self).unwrap_or(0);
        CURVES[(i + 1) % CURVES.len()]
    }
}

fn short(resource: &str) -> &'static str {
    match resource {
        "geothermal_ore" => "ore",
        "cryo_crystal" => "cryo",
        _ => "flora",
    }
}

/// Units gathered so far by resource type, from node quantity drops
/// between frames. A derived table: extended as frames are pushed.
#[derive(Debug, Clone, Default)]
pub struct Gathered {
    /// (tick, cumulative units by `RESOURCES` index), one per frame.
    entries: Vec<(u64, [f32; 3])>,
    /// Quantities at the last frame, by node id. None after a rewind: the
    /// next frame sets the baseline.
    last: Option<HashMap<u64, f32>>,
}

impl Gathered {
    /// Units of `RESOURCES[kind]` gathered at or before `tick`.
    pub fn at(&self, kind: usize, tick: u64) -> f32 {
        let i = self.entries.partition_point(|(t, _)| *t <= tick);
        i.checked_sub(1)
            .map(|i| self.entries[i].1[kind])
            .unwrap_or(0.0)
    }

    pub fn total(&self, kind: usize) -> f32 {
        self.entries.last().map(|e| e.1[kind]).unwrap_or(0.0)
    }
}

impl DerivedTable for Gathered {
    fn push(&mut self, _: &EpisodeInfo, map: &MapData, frame: &Frame) {
        let Some(nodes) = frame.nodes.as_ref() else {
            return;
        };
        let mut sums = self.entries.last().map(|e| e.1).unwrap_or([0.0; 3]);
        let now: HashMap<u64, f32> = nodes.iter().map(|n| (n.id, n.q)).collect();
        if let Some(last) = &self.last {
            for n in nodes {
                let Some(prev) = last.get(&n.id) else {
                    continue;
                };
                let drop = prev - n.q;
                if drop <= 0.0 {
                    continue;
                }
                let kind = map
                    .resources
                    .iter()
                    .find(|r| r.id == n.id)
                    .and_then(|r| RESOURCES.iter().position(|k| *k == r.resource_type));
                if let Some(kind) = kind {
                    sums[kind] += drop;
                }
            }
        }
        self.last = Some(now);
        self.entries.push((frame.tick, sums));
    }

    fn truncate_from(&mut self, tick: u64) {
        let keep = self.entries.partition_point(|(t, _)| *t < tick);
        self.entries.truncate(keep);
        self.last = None;
    }

    fn clear(&mut self) {
        *self = Gathered::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

/// A curve's value for one run at a tick, in the curve's own unit: a
/// fraction for coverage and buffers, units for gathers. None when the run
/// cannot say (no fog table, no buffers).
pub fn value(replay: &Replay, curve: Curve, tick: u64) -> Option<f32> {
    match curve {
        Curve::Coverage => {
            let fog = replay.table::<FogTable>()?;
            if !fog.derived_any {
                return None;
            }
            let zones = replay.map.zones.len().max(1) as f32;
            Some(fog.team_zones_seen(tick) as f32 / zones)
        }
        Curve::Gathered(kind) => Some(replay.table::<Gathered>()?.at(kind, tick)),
        Curve::Buffer(lane) => {
            let frame = replay.try_frame(tick as f32)?;
            let v = frame.buffers.as_ref()?.get(LANES[lane])?;
            let max = replay.subsystems.get(LANES[lane])?.buffer_max;
            (max > 0.0).then(|| (v / max).clamp(0.0, 1.0))
        }
    }
}

/// The value that fills the strip's height: 1 for fractions, the larger
/// run's total for gathers.
pub fn scale(a: &Replay, b: &Replay, curve: Curve) -> f32 {
    match curve {
        Curve::Gathered(kind) => {
            let total = |r: &Replay| r.table::<Gathered>().map(|g| g.total(kind)).unwrap_or(0.0);
            total(a).max(total(b)).max(1.0)
        }
        _ => 1.0,
    }
}

/// The curve as the strip shows it: in text at a tick.
pub fn value_text(curve: Curve, replay: &Replay, tick: u64) -> String {
    match (curve, value(replay, curve, tick)) {
        (_, None) => "-".into(),
        (Curve::Coverage, Some(v)) => {
            let zones = replay.map.zones.len();
            format!("{:.0}/{zones}", v * zones as f32)
        }
        (Curve::Gathered(_), Some(v)) => format!("{v:.0}"),
        (Curve::Buffer(_), Some(v)) => format!("{:.0}%", 100.0 * v),
    }
}

/// Why two recordings cannot be compared: a different map. Zones by id
/// and center, routes by their end points, nodes by id, zone, type and
/// position must agree.
pub fn same_map(a: &MapData, b: &MapData) -> Result<(), String> {
    let close = |p: f32, q: f32| (p - q).abs() < 1e-3;
    if a.zones.len() != b.zones.len() {
        return Err(format!(
            "different maps: {} zones against {}",
            a.zones.len(),
            b.zones.len()
        ));
    }
    for za in &a.zones {
        let Some(zb) = b.zones.iter().find(|z| z.id == za.id) else {
            return Err(format!("different maps: zone {} is missing", za.id));
        };
        if !close(za.x, zb.x) || !close(za.y, zb.y) {
            return Err(format!(
                "different maps: zone {} at ({:.0}, {:.0}) against ({:.0}, {:.0})",
                za.id, za.x, za.y, zb.x, zb.y
            ));
        }
    }
    if a.routes.len() != b.routes.len() {
        return Err(format!(
            "different maps: {} routes against {}",
            a.routes.len(),
            b.routes.len()
        ));
    }
    for (ra, rb) in a.routes.iter().zip(&b.routes) {
        let same = (0..2).all(|i| close(ra.a[i], rb.a[i]) && close(ra.b[i], rb.b[i]));
        if !same {
            return Err("different maps: the routes differ".into());
        }
    }
    if a.resources.len() != b.resources.len() {
        return Err(format!(
            "different maps: {} resource nodes against {}",
            a.resources.len(),
            b.resources.len()
        ));
    }
    for na in &a.resources {
        let same = b.resources.iter().any(|nb| {
            nb.id == na.id
                && nb.zone_id == na.zone_id
                && nb.resource_type == na.resource_type
                && na.x.zip(nb.x).is_none_or(|(p, q)| close(p, q))
                && na.y.zip(nb.y).is_none_or(|(p, q)| close(p, q))
        });
        if !same {
            return Err(format!("different maps: resource node {} differs", na.id));
        }
    }
    Ok(())
}

/// The second run.
pub struct Compare {
    pub replay: Replay,
    /// What the strip calls B, and A: config and seed, or the recordings'
    /// file names when the caller has them.
    pub name: String,
    pub a_name: String,
}

impl Compare {
    /// Make B comparable with A: refuse another map, then derive what the
    /// curves need.
    pub fn new(a: &Replay, mut b: Replay) -> Result<Self, String> {
        same_map(&a.map, &b.map)?;
        b.register::<FogTable>();
        b.register::<Gathered>();
        let name = run_name(&b);
        Ok(Compare {
            replay: b,
            name,
            a_name: run_name(a),
        })
    }
}

fn run_name(r: &Replay) -> String {
    match r.episode.seed {
        Some(seed) => format!("{} seed {seed}", r.episode.config),
        None => r.episode.config.clone(),
    }
}

#[derive(Resource, Default)]
pub struct CompareRes(pub Option<Compare>);

/// The curve the strip shows.
#[derive(Resource, Debug, Clone, Copy)]
pub struct CompareCurve(pub Curve);

pub struct ComparePlugin {
    pub curve: Curve,
}

impl Plugin for ComparePlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(CompareCurve(self.curve))
            .init_resource::<CompareRes>()
            .add_systems(Startup, register_tables)
            .add_systems(OnEnter(ViewState::Ready), spawn_compare)
            .add_systems(
                Update,
                (curve_keys, update_strip, update_b_agents, update_b_coverage)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

fn register_tables(mut replay: ResMut<ReplayRes>) {
    replay.register::<FogTable>();
    replay.register::<Gathered>();
}

fn curve_keys(keys: Res<ButtonInput<KeyCode>>, mut curve: ResMut<CompareCurve>) {
    let shift = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
    if shift && keys.just_pressed(KeyCode::KeyC) {
        curve.0 = curve.0.next();
    }
}

#[derive(Component)]
struct Strip;
#[derive(Component)]
struct StripTitle;
#[derive(Component)]
struct StripFill(usize);
#[derive(Component)]
struct StripLine(usize);
#[derive(Component)]
struct StripPlayhead;
#[derive(Component)]
struct BMarker(usize);
#[derive(Component)]
struct BLabel(usize);
#[derive(Component)]
struct BTrail {
    agent: usize,
    step: usize,
}
#[derive(Component)]
struct BZoneRing(u32);

/// A's fill and B's line in the strip: styles, not hues, tell them apart.
const A_FILL: Color = Color::srgba(0.50, 0.60, 0.69, 0.45);
const B_LINE: Color = palette::TEXT;

fn spawn_compare(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    compare: Res<CompareRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    commands
        .spawn((
            scope.clone(),
            Strip,
            Node {
                position_type: PositionType::Absolute,
                left: Val::Px(16.0),
                right: Val::Px(PANEL_WIDTH + 16.0),
                bottom: Val::Px(TIMELINE_HEIGHT + 6.0),
                height: Val::Px(STRIP_HEIGHT),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(3.0),
                padding: UiRect::all(Val::Px(6.0)),
                border_radius: BorderRadius::all(Val::Px(6.0)),
                ..default()
            },
            BackgroundColor(palette::PANEL),
            Visibility::Hidden,
        ))
        .with_children(|s| {
            s.spawn((text("", 11.0, palette::TEXT), StripTitle));
            s.spawn((
                Node {
                    flex_grow: 1.0,
                    width: Val::Percent(100.0),
                    overflow: Overflow::clip(),
                    ..default()
                },
                BackgroundColor(palette::TRACK),
            ))
            .with_children(|plot| {
                for c in 0..STRIP_COLUMNS {
                    let left = Val::Percent(100.0 * c as f32 / STRIP_COLUMNS as f32);
                    let width = Val::Percent(100.0 / STRIP_COLUMNS as f32 + 0.05);
                    plot.spawn((
                        StripFill(c),
                        Node {
                            position_type: PositionType::Absolute,
                            left,
                            width,
                            bottom: Val::Px(0.0),
                            height: Val::Percent(0.0),
                            ..default()
                        },
                        BackgroundColor(A_FILL),
                    ));
                    plot.spawn((
                        StripLine(c),
                        Node {
                            position_type: PositionType::Absolute,
                            left,
                            width,
                            bottom: Val::Percent(0.0),
                            height: Val::Px(2.0),
                            ..default()
                        },
                        BackgroundColor(B_LINE),
                        Visibility::Hidden,
                    ));
                }
                plot.spawn((
                    StripPlayhead,
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Percent(0.0),
                        top: Val::Px(0.0),
                        bottom: Val::Px(0.0),
                        width: Val::Px(2.0),
                        ..default()
                    },
                    BackgroundColor(palette::OUTPOST),
                ));
            });
        });

    let Some(b) = compare.0.as_ref() else {
        return;
    };
    let ring = meshes.add(Annulus::new(8.0, 10.5));
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    for k in 0..b.replay.episode.agent_count {
        let color = palette::agent_color(k);
        commands.spawn((
            scope.clone(),
            BMarker(k),
            Mesh2d(ring.clone()),
            MeshMaterial2d(materials.add(color)),
            Transform::from_xyz(0.0, 0.0, 19.0 + k as f32 * 0.1),
            Visibility::Hidden,
            ScreenScaled,
        ));
        commands.spawn((
            scope.clone(),
            BLabel(k),
            Text2d::new(format!("{} B", crate::ui::words::scientist_name(k))),
            label_font(11.0),
            TextColor(color),
            TextBackgroundColor(palette::BACKGROUND.with_alpha(0.8)),
            Anchor::CENTER_RIGHT,
            Transform::from_xyz(0.0, 0.0, 29.0 + k as f32 * 0.1),
            Visibility::Hidden,
            ScreenScaled,
        ));
        for step in 0..TRAIL_SEGMENTS {
            let fade = 1.0 - step as f32 / TRAIL_SEGMENTS as f32;
            commands.spawn((
                scope.clone(),
                BTrail { agent: k, step },
                Mesh2d(quad.clone()),
                MeshMaterial2d(materials.add(color.with_alpha(0.55 * fade))),
                Transform::default(),
                Segment {
                    a: Vec2::ZERO,
                    b: Vec2::X,
                    width: 2.0,
                    z: 9.5,
                },
                Visibility::Hidden,
            ));
        }
    }
    let outline = meshes.add(Annulus::new(ZONE_RADIUS + 5.0, ZONE_RADIUS + 7.0));
    let material = materials.add(palette::TEXT.with_alpha(0.85));
    for zone in &replay.map.zones {
        commands.spawn((
            scope.clone(),
            BZoneRing(zone.id),
            Mesh2d(outline.clone()),
            MeshMaterial2d(material.clone()),
            Transform::from_xyz(zone.x, zone.y, 4.8),
            Visibility::Hidden,
            ScreenScaled,
        ));
    }
}

/// One strip column: A's value and B's, in [0, 1] of the strip's height.
pub type Column = (Option<f32>, Option<f32>);

/// The strip's columns: A's value and B's (None where a run has no
/// frames or cannot say), each in [0, 1] of the strip's height.
pub fn strip_columns(
    a: &Replay,
    b: &Replay,
    curve: Curve,
    columns: usize,
) -> (f32, f32, Vec<Column>) {
    let first = a.first_tick().min(b.first_tick());
    let end = a.timeline_end().max(b.timeline_end()).max(first + 1.0);
    let top = scale(a, b, curve);
    let at = |r: &Replay, t: f32| {
        if r.frames.is_empty() || t > r.last_tick() || t < r.first_tick() {
            return None;
        }
        value(r, curve, t as u64).map(|v| (v / top).clamp(0.0, 1.0))
    };
    let cols = (0..columns)
        .map(|c| {
            let t = first + (end - first) * (c as f32 + 0.5) / columns as f32;
            (at(a, t), at(b, t))
        })
        .collect();
    (first, end, cols)
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_strip(
    replay: Res<ReplayRes>,
    compare: Res<CompareRes>,
    curve: Res<CompareCurve>,
    layers: Res<Layers>,
    pb: Res<Playback>,
    mut strip: Query<(&mut Node, &mut Visibility), With<Strip>>,
    mut title: Query<&mut Text, With<StripTitle>>,
    mut fills: Query<(&StripFill, &mut Node), (Without<Strip>, Without<StripLine>)>,
    mut lines: Query<
        (&StripLine, &mut Node, &mut Visibility),
        (Without<Strip>, Without<StripFill>),
    >,
    mut playhead: Query<
        &mut Node,
        (
            With<StripPlayhead>,
            Without<Strip>,
            Without<StripFill>,
            Without<StripLine>,
        ),
    >,
    mut seen: Local<Option<(Curve, usize, u64)>>,
) {
    let on = layers.compare;
    for (mut node, mut vis) in &mut strip {
        let target = if on {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
        let bottom = Val::Px(
            TIMELINE_HEIGHT
                + 6.0
                + if layers.markers {
                    MARKER_INFO_HEIGHT
                } else {
                    0.0
                },
        );
        if node.bottom != bottom {
            node.bottom = bottom;
        }
    }
    if !on {
        return;
    }
    let tick = pb.tick.max(0.0) as u64;
    let Some(b) = compare.0.as_ref() else {
        for mut t in &mut title {
            let s = "compare: no second recording (--compare B.thawrec, native only)";
            if t.0 != s {
                t.0 = s.into();
            }
        }
        return;
    };
    let c = curve.0;
    let line = format!(
        "compare {}  (shift+C next)   A {} (fill): {}   B {} (line): {}   at tick {tick}",
        c.name(),
        b.a_name,
        value_text(c, &replay, tick),
        b.name,
        value_text(c, &b.replay, tick),
    );
    for mut t in &mut title {
        if t.0 != line {
            t.0 = line.clone();
        }
    }
    let (first, end, _) = strip_columns(&replay, &b.replay, c, 0);
    let frac = ((pb.tick - first) / (end - first)).clamp(0.0, 1.0);
    for mut n in &mut playhead {
        n.left = Val::Percent(100.0 * frac);
    }
    let key = (c, replay.frames.len(), replay.generation);
    if *seen == Some(key) {
        return;
    }
    *seen = Some(key);
    let (_, _, cols) = strip_columns(&replay, &b.replay, c, STRIP_COLUMNS);
    for (f, mut n) in &mut fills {
        let v = cols.get(f.0).and_then(|c| c.0).unwrap_or(0.0);
        n.height = Val::Percent(100.0 * v);
    }
    for (l, mut n, mut vis) in &mut lines {
        match cols.get(l.0).and_then(|c| c.1) {
            Some(v) => {
                // The line's 2 px sit on the value, inside the plot.
                n.bottom = Val::Percent(100.0 * v * 0.96);
                *vis = Visibility::Inherited;
            }
            None => *vis = Visibility::Hidden,
        }
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn update_b_agents(
    compare: Res<CompareRes>,
    layers: Res<Layers>,
    pb: Res<Playback>,
    view: Res<crate::view::ViewScale>,
    grow: Res<crate::camera::Grow>,
    mut markers: Query<(&BMarker, &mut Transform, &mut Visibility), Without<BLabel>>,
    mut labels: Query<(&BLabel, &mut Transform, &mut Visibility), Without<BMarker>>,
    mut trails: Query<
        (&BTrail, &mut Segment, &mut Visibility),
        (Without<BMarker>, Without<BLabel>),
    >,
) {
    let Some(b) = compare.0.as_ref().filter(|_| layers.compare) else {
        for (_, _, mut v) in &mut markers {
            *v = Visibility::Hidden;
        }
        for (_, _, mut v) in &mut labels {
            *v = Visibility::Hidden;
        }
        for (_, _, mut v) in &mut trails {
            *v = Visibility::Hidden;
        }
        return;
    };
    let r = &b.replay;
    let count = r.episode.agent_count;
    let in_run = |t: f32| t >= r.first_tick() && t <= r.last_tick();
    let pos = |k: usize, t: f32| {
        if !in_run(t) {
            return None;
        }
        r.agent_position(k, t)
            .map(|p| p + spread(k, count) * view.0 * grow.0)
    };
    for (m, mut t, mut vis) in &mut markers {
        match pos(m.0, pb.tick) {
            Some(p) => {
                t.translation.x = p.x;
                t.translation.y = p.y;
                *vis = Visibility::Inherited;
            }
            None => *vis = Visibility::Hidden,
        }
    }
    for (l, mut t, mut vis) in &mut labels {
        match pos(l.0, pb.tick) {
            Some(p) => {
                // Left of the rings, one row per scientist, clear of A's
                // labels above and the zone name below.
                let p = p + Vec2::new(-14.0 - 20.0 * l.0 as f32, 13.0 * l.0 as f32) * view.0;
                t.translation.x = p.x;
                t.translation.y = p.y;
                *vis = Visibility::Inherited;
            }
            None => *vis = Visibility::Hidden,
        }
    }
    // Dashed: every segment spans half of its sampling step.
    for (tr, mut seg, mut vis) in &mut trails {
        let t0 = pb.tick - (tr.step as f32 + 1.0) * TRAIL_SPACING;
        let t1 = t0 + TRAIL_SPACING * 0.5;
        match (pos(tr.agent, t0), pos(tr.agent, t1)) {
            (Some(a), Some(c)) if a.distance(c) > 0.01 => {
                seg.a = a;
                seg.b = c;
                *vis = Visibility::Inherited;
            }
            _ => *vis = Visibility::Hidden,
        }
    }
}

fn update_b_coverage(
    compare: Res<CompareRes>,
    layers: Res<Layers>,
    pb: Res<Playback>,
    mut rings: Query<(&BZoneRing, &mut Visibility)>,
) {
    let tick = pb.tick.max(0.0) as u64;
    let fog = compare
        .0
        .as_ref()
        .filter(|_| layers.compare && layers.fog)
        .and_then(|b| b.replay.table::<FogTable>());
    for (ring, mut vis) in &mut rings {
        let seen = fog.is_some_and(|f| {
            f.team_zone_first
                .get(&ring.0)
                .is_some_and(|first| *first <= tick)
        });
        let target = if seen {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, NodeFrame, ResourceNode, Route, SubsystemInfo, Zone};
    use std::collections::BTreeMap;

    fn zone(id: u32, x: f32) -> Zone {
        Zone {
            id,
            name: format!("Zone {id}"),
            x,
            y: 0.0,
            is_outpost: id == 0,
            terrain: None,
        }
    }

    fn node(id: u64, zone_id: u32, kind: &str, x: f32) -> ResourceNode {
        ResourceNode {
            id,
            zone_id,
            resource_type: kind.into(),
            quantity_max: Some(80.0),
            requires_thaw_level: 0.0,
            x: Some(x),
            y: Some(0.0),
            regen_rate: Some(0.0),
            quality: None,
        }
    }

    fn map() -> MapData {
        MapData {
            zones: vec![zone(0, 0.0), zone(1, 100.0), zone(2, 200.0), zone(3, 300.0)],
            routes: vec![Route {
                id: Some(0),
                a: [0.0, 0.0],
                b: [100.0, 0.0],
                length: Some(100.0),
            }],
            resources: vec![
                node(1, 1, "geothermal_ore", 100.0),
                node(2, 2, "cryo_crystal", 200.0),
            ],
        }
    }

    /// A run on `map()` with perception 10: the scientist stands at the
    /// given x on each frame (ticks 0, 10, 20, 30); node quantities and
    /// the thermal buffer per frame.
    fn run(xs: [f32; 4], ore: [f32; 4], cryo: [f32; 4], thermal: [f32; 4]) -> Replay {
        let mut r = Replay {
            episode: EpisodeInfo {
                agent_count: 1,
                perception_range: Some(10.0),
                config: "fog_test".into(),
                seed: Some(1),
                ..Default::default()
            },
            map: map(),
            subsystems: BTreeMap::from([(
                "thermal".to_string(),
                SubsystemInfo { buffer_max: 40.0 },
            )]),
            ..Default::default()
        };
        r.register::<FogTable>();
        r.register::<Gathered>();
        for i in 0..4 {
            r.push_frame(Frame {
                tick: 10 * i as u64,
                agents: vec![AgentFrame {
                    x: Some(xs[i]),
                    y: Some(0.0),
                    ..Default::default()
                }],
                nodes: Some(vec![
                    NodeFrame {
                        id: 1,
                        q: ore[i],
                        acc: true,
                        by: None,
                    },
                    NodeFrame {
                        id: 2,
                        q: cryo[i],
                        acc: true,
                        by: None,
                    },
                ]),
                buffers: Some(BTreeMap::from([("thermal".to_string(), thermal[i])])),
                power_ok: Some(true),
                ..Default::default()
            });
        }
        r
    }

    fn pair() -> (Replay, Replay) {
        // A walks out to zone 3; B stays home.
        let a = run(
            [0.0, 100.0, 200.0, 300.0],
            [80.0, 70.0, 70.0, 75.0],
            [80.0, 80.0, 60.0, 50.0],
            [40.0, 30.0, 20.0, 10.0],
        );
        let b = run(
            [0.0, 0.0, 0.0, 0.0],
            [80.0, 78.0, 76.0, 74.0],
            [80.0, 80.0, 80.0, 80.0],
            [40.0, 40.0, 40.0, 40.0],
        );
        (a, b)
    }

    #[test]
    fn curves_match_hand_computed_values() {
        let (a, b) = pair();
        // Coverage: A sees zone 0, then 1, 2, 3; B only zone 0.
        let cov = |r: &Replay, t| value(r, Curve::Coverage, t).unwrap();
        assert_eq!(
            [cov(&a, 0), cov(&a, 10), cov(&a, 25), cov(&a, 30)],
            [0.25, 0.5, 0.75, 1.0]
        );
        assert_eq!([cov(&b, 0), cov(&b, 30)], [0.25, 0.25]);
        // Gathered ore: drops of 10 then none, then a rise (regrowth, not
        // counted); cryo: 20 then 10.
        let ore = |r: &Replay, t| value(r, Curve::Gathered(0), t).unwrap();
        let cryo = |r: &Replay, t| value(r, Curve::Gathered(1), t).unwrap();
        assert_eq!(
            [ore(&a, 0), ore(&a, 10), ore(&a, 20), ore(&a, 30)],
            [0.0, 10.0, 10.0, 10.0]
        );
        assert_eq!(
            [cryo(&a, 10), cryo(&a, 20), cryo(&a, 30)],
            [0.0, 20.0, 30.0]
        );
        assert_eq!([ore(&b, 10), ore(&b, 30)], [2.0, 6.0]);
        assert_eq!(value(&b, Curve::Gathered(2), 30), Some(0.0));
        // Buffers as fractions of the maximum; a lane the run lacks is None.
        let th = |r: &Replay, t| value(r, Curve::Buffer(0), t).unwrap();
        assert_eq!([th(&a, 0), th(&a, 15), th(&a, 30)], [1.0, 0.75, 0.25]);
        assert_eq!(th(&b, 30), 1.0);
        assert_eq!(value(&a, Curve::Buffer(1), 30), None);
        // Texts in the strip's title.
        assert_eq!(value_text(Curve::Coverage, &a, 25), "3/4");
        assert_eq!(value_text(Curve::Gathered(1), &a, 30), "30");
        assert_eq!(value_text(Curve::Buffer(0), &a, 15), "75%");
        // Gathers fill the strip to the larger total.
        assert_eq!(scale(&a, &b, Curve::Gathered(0)), 10.0);
        assert_eq!(scale(&a, &b, Curve::Coverage), 1.0);
        let (first, end, cols) = strip_columns(&a, &b, Curve::Gathered(0), 3);
        assert_eq!((first, end), (0.0, 30.0));
        // Column centers at ticks 5, 15 and 25.
        assert_eq!(
            cols,
            vec![
                (Some(0.0), Some(0.0)),
                (Some(1.0), Some(0.2)),
                (Some(1.0), Some(0.4))
            ]
        );
    }

    #[test]
    fn a_recording_of_another_map_is_refused() {
        let (a, b) = pair();
        assert!(Compare::new(&a, b).is_ok());
        let mut moved = map();
        moved.zones[2].x = 210.0;
        let err = same_map(&a.map, &moved).unwrap_err();
        assert_eq!(err, "different maps: zone 2 at (200, 0) against (210, 0)");
        let mut fewer = map();
        fewer.zones.pop();
        assert!(
            same_map(&a.map, &fewer)
                .unwrap_err()
                .contains("4 zones against 3")
        );
        let mut other = map();
        other.resources[1].resource_type = "xenoflora_sample".into();
        assert!(same_map(&a.map, &other).unwrap_err().contains("node 2"));
        let mut b = run([0.0; 4], [80.0; 4], [80.0; 4], [40.0; 4]);
        b.map = moved;
        assert!(Compare::new(&a, b).is_err());
    }

    #[test]
    fn curves_parse_and_cycle() {
        assert_eq!(Curve::parse("coverage"), Ok(Curve::Coverage));
        assert_eq!(Curve::parse("cryo"), Ok(Curve::Gathered(1)));
        assert_eq!(Curve::parse("gathered flora"), Ok(Curve::Gathered(2)));
        assert_eq!(Curve::parse("Power"), Ok(Curve::Buffer(1)));
        assert!(Curve::parse("speed").is_err());
        let mut c = Curve::Coverage;
        for _ in 0..CURVES.len() {
            c = c.next();
        }
        assert_eq!(c, Curve::Coverage);
        assert_eq!(Curve::Gathered(0).name(), "gathered ore");
    }

    #[test]
    fn gathered_forgets_a_rewind() {
        let (mut a, _) = pair();
        let g = a.table::<Gathered>().unwrap();
        assert_eq!(g.total(1), 30.0);
        // A restore back to tick 20 drops the frame at 30 and what it
        // counted; the frame at 20 again sets a new baseline.
        a.push_frame(Frame {
            tick: 20,
            nodes: Some(vec![NodeFrame {
                id: 2,
                q: 5.0,
                acc: true,
                by: None,
            }]),
            ..Default::default()
        });
        let g = a.table::<Gathered>().unwrap();
        assert_eq!(g.entries.len(), 3);
        assert_eq!(g.total(0), 10.0);
        assert_eq!(g.total(1), 0.0, "the drop to 5 is the new baseline");
    }
}
