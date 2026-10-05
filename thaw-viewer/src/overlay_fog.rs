//! The fog layer (F), `docs/reboot/ui_design.md` section 2.1.
//!
//! Team focus: each scientist's view disc in its color (fill at 8 percent,
//! a 1.5 px ring), zones and nodes no one has seen yet at 30 percent, and a
//! coverage line. Scientist k focused: only k's disc, and every zone and
//! node in one of three states shown by brightness and outline, not hue:
//! in view (as without fog), remembered (outline only, the quantity bar
//! showing the remembered value hollow over a thin bar of the true value;
//! V switches to the true value or the difference) and never seen (25
//! percent, no quantity). Teammates out of k's view get a hollow marker
//! where k last saw them, with the age of that sighting, and their true
//! markers (with label, bubble and trail) dim to 35 percent; fauna out of
//! k's view are hidden.
//!
//! Everything here is derived (`derived.rs`) at the recorded frame at or
//! before the playhead. `FogView` carries the per-object states to the map
//! and fauna views, which apply them (the fog hooks in `map.rs`).

use std::collections::{HashMap, HashSet};

use bevy::prelude::*;
use bevy::sprite::Anchor;

use crate::derived::{FogTable, effective_range, visible};
use crate::focus::{Focus, Layers, MemoryDisplay};
use crate::live::ViewState;
use crate::map::label_font;
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use crate::view::{LEGEND_HEIGHT, ScreenScaled, Segment};

/// How strong the view disc's fill looks (see `perceived`).
const DISC_FILL: f32 = 0.08;
/// Ring width in pixels, and the segments a ring is drawn with.
const RING_PX: f32 = 1.5;
const RING_SEGMENTS: usize = 72;
/// Depth of the view discs and rings: above zones, below trails.
const DISC_Z: f32 = 5.0;
/// Depth of the hollow markers of teammates out of view: below the live
/// markers (20 and up).
const GHOST_Z: f32 = 19.0;

/// How the focused (or team) view shows an object.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum FogState {
    InView,
    Remembered,
    Never,
}

/// Alphas an object is drawn with: its fill and its outline and text.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct FogAlpha {
    pub fill: f32,
    pub line: f32,
}

impl FogAlpha {
    pub const FULL: FogAlpha = FogAlpha {
        fill: 1.0,
        line: 1.0,
    };
}

/// The alpha that makes a color look `fraction` as strong over the dark
/// background. The renderer blends in linear light, where alpha a shows a
/// bright color at about a^(1/2.2) of its strength in sRGB, so the spec's
/// percentages (section 4, rule 3) are taken as how the result looks.
pub fn perceived(fraction: f32) -> f32 {
    fraction.clamp(0.0, 1.0).powf(2.2)
}

/// The alphas of a state: in the team view only never-seen objects dim
/// (30 percent); in a focused view remembered objects are outline only at
/// 60 percent and never-seen ones are at 25 percent (section 4, rule 3).
pub fn fog_alpha(state: FogState, focused: bool) -> FogAlpha {
    let both = |p: f32| FogAlpha {
        fill: perceived(p),
        line: perceived(p),
    };
    match (state, focused) {
        (FogState::Never, false) => both(0.3),
        (_, false) | (FogState::InView, true) => FogAlpha::FULL,
        (FogState::Remembered, true) => FogAlpha {
            fill: 0.0,
            line: perceived(0.6),
        },
        (FogState::Never, true) => both(0.25),
    }
}

/// A node's fog state and, in a focused view, what the scientist
/// remembers of it.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct NodeFog {
    pub state: FogState,
    /// Remembered (predicted) quantity at the frame tick.
    pub remembered: Option<f32>,
    /// Tick the scientist last saw the node.
    pub seen: Option<u64>,
}

/// What the fog layer shows at the playhead, read by the map and fauna
/// views. Empty and off unless the fog layer is on and the source carries
/// a perception range.
#[derive(Resource, Debug, Clone, Default, PartialEq)]
pub struct FogView {
    pub on: bool,
    pub focus: Option<usize>,
    pub memory: MemoryDisplay,
    pub zones: HashMap<u32, FogState>,
    pub nodes: HashMap<u64, NodeFog>,
    /// Fauna out of the focused scientist's view.
    pub hidden_fauna: HashSet<u32>,
    /// Teammates out of the focused scientist's view: their true markers
    /// dim (the hollow last-seen marker shows what the scientist knows).
    pub dimmed_agents: HashSet<usize>,
}

/// How strong a teammate's true marker, label, bubble and trail look while
/// it is out of the focused scientist's view.
pub const OUT_OF_VIEW: f32 = 0.35;

impl FogView {
    /// A zone's alphas; full when fog is off or the zone is unknown.
    pub fn zone_alpha(&self, zone: u32) -> FogAlpha {
        match (self.on, self.zones.get(&zone)) {
            (true, Some(s)) => fog_alpha(*s, self.focus.is_some()),
            _ => FogAlpha::FULL,
        }
    }

    pub fn node(&self, node: u64) -> Option<NodeFog> {
        if self.on {
            self.nodes.get(&node).copied()
        } else {
            None
        }
    }

    pub fn node_alpha(&self, node: u64) -> FogAlpha {
        match self.node(node) {
            Some(n) => fog_alpha(n.state, self.focus.is_some()),
            None => FogAlpha::FULL,
        }
    }

    pub fn fauna_hidden(&self, id: u32) -> bool {
        self.on && self.hidden_fauna.contains(&id)
    }

    /// Alpha factor for scientist k's true marker: dimmed while it is a
    /// teammate out of the focused scientist's view, else 1.
    pub fn agent_alpha(&self, k: usize) -> f32 {
        if self.on && self.dimmed_agents.contains(&k) {
            perceived(OUT_OF_VIEW)
        } else {
            1.0
        }
    }
}

/// Ordering: the fog view is computed (in PreUpdate, `StateWrite::Fog`)
/// before the map applies it. Update systems may still name it in `.after`.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct FogCompute;

pub struct FogPlugin;

impl Plugin for FogPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<FogView>()
            .insert_resource(crate::ego::FogLayerAt(fog_layer_at))
            .add_systems(Startup, register_table)
            .add_systems(OnEnter(ViewState::Ready), spawn_fog)
            .add_systems(
                PreUpdate,
                compute_fog_view
                    .in_set(FogCompute)
                    .in_set(crate::playback::StateWrite::Fog)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                Update,
                (update_discs, update_ghosts, update_coverage).run_if(in_state(ViewState::Ready)),
            );
    }
}

/// The fog table is derived from every frame the model gets, including the
/// ones already loaded.
fn register_table(mut replay: ResMut<ReplayRes>) {
    replay.register::<FogTable>();
}

/// The fog layer at `tick` for `focus`, as the playhead would show it with
/// the fog layer on: the first-person eye's history reads it for each past
/// step (`ego::FogLayerAt`).
pub fn fog_layer_at(replay: &Replay, tick: f32, focus: Focus) -> FogView {
    let layers = Layers {
        fog: true,
        ..default()
    };
    fog_view_at(replay, tick, focus, &layers)
}

/// Compute the fog states at the recorded frame at or before `tick`.
pub fn fog_view_at(replay: &Replay, tick: f32, focus: Focus, layers: &Layers) -> FogView {
    let mut view = FogView {
        memory: layers.memory,
        ..default()
    };
    if !layers.fog {
        return view;
    }
    let (Some(frame), Some(table)) = (replay.try_frame(tick), replay.table::<FogTable>()) else {
        return view;
    };
    if effective_range(&replay.episode, frame).is_none() {
        return view;
    }
    view.on = true;
    let now = frame.tick;
    let count = frame.agents.len();
    let sets: Vec<_> = (0..count)
        .map(|k| visible(&replay.episode, &replay.map, frame, k))
        .collect();
    match focus.scientist().filter(|k| *k < count) {
        None => {
            let in_view_zone = |z: u32| sets.iter().flatten().any(|v| v.zones.contains(&z));
            let in_view_node = |n: u64| sets.iter().flatten().any(|v| v.nodes.contains(&n));
            for z in &replay.map.zones {
                let state = if in_view_zone(z.id) {
                    FogState::InView
                } else if table.team_zone_first.get(&z.id).is_some_and(|t| *t <= now) {
                    FogState::Remembered
                } else {
                    FogState::Never
                };
                view.zones.insert(z.id, state);
            }
            for n in &replay.map.resources {
                let state = if in_view_node(n.id) {
                    FogState::InView
                } else if table.team_node_first.get(&n.id).is_some_and(|t| *t <= now) {
                    FogState::Remembered
                } else {
                    FogState::Never
                };
                view.nodes.insert(
                    n.id,
                    NodeFog {
                        state,
                        remembered: None,
                        seen: None,
                    },
                );
            }
        }
        Some(k) => {
            view.focus = Some(k);
            let mine = sets[k].clone().unwrap_or_default();
            let fog = table.agent(k);
            for z in &replay.map.zones {
                let state = if mine.zones.contains(&z.id) {
                    FogState::InView
                } else if fog.is_some_and(|f| f.zone_first.get(&z.id).is_some_and(|t| *t <= now)) {
                    FogState::Remembered
                } else {
                    FogState::Never
                };
                view.zones.insert(z.id, state);
            }
            for n in &replay.map.resources {
                let key = (n.zone_id, n.resource_type.clone());
                let memory = fog
                    .and_then(|f| f.remembered(&key, now))
                    .filter(|m| m.node == n.id);
                let state = if mine.nodes.contains(&n.id) {
                    FogState::InView
                } else if memory.is_some() {
                    FogState::Remembered
                } else {
                    FogState::Never
                };
                view.nodes.insert(
                    n.id,
                    NodeFog {
                        state,
                        remembered: memory.map(|m| m.predicted(now)),
                        seen: memory.map(|m| m.tick),
                    },
                );
            }
            view.hidden_fauna = frame
                .fauna
                .iter()
                .map(|f| f.id)
                .filter(|id| !mine.fauna.contains(id))
                .collect();
            view.dimmed_agents = (0..count)
                .filter(|j| *j != k && !mine.agents.contains(&(*j as u32)))
                .collect();
        }
    }
    view
}

fn compute_fog_view(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    focus: Res<Focus>,
    layers: Res<Layers>,
    mut fog: ResMut<FogView>,
) {
    let view = fog_view_at(&replay, pb.tick, *focus, &layers);
    if *fog != view {
        *fog = view;
    }
}

/// View disc fill of scientist k.
#[derive(Component)]
struct ViewDisc(usize);

/// One segment of scientist k's view ring.
#[derive(Component)]
struct RingSegment {
    agent: usize,
    index: usize,
}

/// Hollow marker at where the focused scientist last saw teammate k.
#[derive(Component)]
struct Ghost(usize);

#[derive(Component)]
struct GhostLabel(usize);

#[derive(Component)]
struct CoverageText;

fn spawn_fog(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let disc = meshes.add(Circle::new(1.0));
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    let hollow = meshes.add(Annulus::new(8.0, 10.5));
    for k in 0..replay.episode.agent_count {
        let color = palette::agent_color(k);
        commands.spawn((
            scope.clone(),
            ViewDisc(k),
            Mesh2d(disc.clone()),
            MeshMaterial2d(materials.add(color.with_alpha(perceived(DISC_FILL)))),
            Transform::from_xyz(0.0, 0.0, DISC_Z + k as f32 * 0.01),
            Visibility::Hidden,
        ));
        let ring = materials.add(color.with_alpha(0.85));
        for index in 0..RING_SEGMENTS {
            commands.spawn((
                scope.clone(),
                RingSegment { agent: k, index },
                Mesh2d(quad.clone()),
                MeshMaterial2d(ring.clone()),
                Transform::default(),
                Segment {
                    a: Vec2::ZERO,
                    b: Vec2::X,
                    width: RING_PX,
                    z: DISC_Z + 0.005 + k as f32 * 0.01,
                },
                Visibility::Hidden,
            ));
        }
        commands.spawn((
            scope.clone(),
            Ghost(k),
            Transform::from_xyz(0.0, 0.0, GHOST_Z),
            Visibility::Hidden,
            ScreenScaled,
            children![
                (
                    Mesh2d(hollow.clone()),
                    MeshMaterial2d(materials.add(color.with_alpha(0.7))),
                    Transform::default(),
                ),
                (
                    GhostLabel(k),
                    Text2d::new(""),
                    label_font(10.0),
                    TextColor(color.with_alpha(0.8)),
                    TextBackgroundColor(palette::BACKGROUND.with_alpha(0.7)),
                    Anchor::CENTER_LEFT,
                    Transform::from_xyz(13.0, 0.0, 0.1),
                ),
            ],
        ));
    }
    commands.spawn((
        scope,
        CoverageText,
        Text::new(""),
        TextFont {
            font_size: FontSize::Px(11.0),
            ..default()
        },
        TextColor(palette::TEXT_MUTED),
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(16.0),
            right: Val::Px(340.0),
            top: Val::Px(LEGEND_HEIGHT + 6.0),
            ..default()
        },
        Visibility::Hidden,
    ));
}

/// The ring's segment `index` of `n` around `center` at `radius`.
pub fn ring_segment(center: Vec2, radius: f32, index: usize, n: usize) -> (Vec2, Vec2) {
    let step = std::f32::consts::TAU / n as f32;
    let a = Vec2::from_angle(step * index as f32) * radius + center;
    let b = Vec2::from_angle(step * (index + 1) as f32) * radius + center;
    (a, b)
}

#[allow(clippy::type_complexity)]
fn update_discs(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    mut discs: Query<(&ViewDisc, &mut Transform, &mut Visibility), Without<RingSegment>>,
    mut rings: Query<(&RingSegment, &mut Segment, &mut Visibility), Without<ViewDisc>>,
) {
    let frame = replay.try_frame(pb.tick);
    let range = frame.and_then(|f| effective_range(&replay.episode, f));
    // Discs sit where the scientist was at the recorded frame, the
    // position the view was derived from.
    let place = |k: usize| -> Option<(Vec2, f32)> {
        if !fog.on || fog.focus.is_some_and(|f| f != k) {
            return None;
        }
        let a = frame?.agents.get(k)?;
        Some((Vec2::new(a.x?, a.y?), range?))
    };
    for (disc, mut t, mut vis) in &mut discs {
        let target = match place(disc.0) {
            Some((c, r)) => {
                t.translation.x = c.x;
                t.translation.y = c.y;
                t.scale = Vec3::new(r, r, 1.0);
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    for (seg, mut s, mut vis) in &mut rings {
        let target = match place(seg.agent) {
            Some((c, r)) => {
                let (a, b) = ring_segment(c, r, seg.index, RING_SEGMENTS);
                if s.a != a || s.b != b {
                    s.a = a;
                    s.b = b;
                }
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
}

/// "Kepler seen 320 t ago" at where the focused scientist last saw Kepler.
#[allow(clippy::type_complexity)]
fn update_ghosts(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    mut ghosts: Query<(&Ghost, &mut Transform, &mut Visibility)>,
    mut labels: Query<(&GhostLabel, &mut Text2d)>,
) {
    let frame = replay.try_frame(pb.tick);
    let table = replay.table::<FogTable>();
    let sighting = |j: usize| {
        let k = fog.focus.filter(|k| fog.on && *k != j)?;
        let frame = frame?;
        let seen = visible(&replay.episode, &replay.map, frame, k)?;
        if seen.agents.contains(&(j as u32)) {
            return None;
        }
        table?
            .agent(k)?
            .teammate(j as u32, frame.tick)
            .map(|s| (s, frame.tick))
    };
    let mut texts: HashMap<usize, String> = HashMap::new();
    for (ghost, mut t, mut vis) in &mut ghosts {
        let target = match sighting(ghost.0) {
            Some((s, now)) => {
                t.translation.x = s.at.x;
                t.translation.y = s.at.y;
                texts.insert(
                    ghost.0,
                    format!(
                        " {} seen {} t ago ",
                        crate::ui::words::scientist_name(ghost.0),
                        now.saturating_sub(s.tick)
                    ),
                );
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    for (label, mut text) in &mut labels {
        if let Some(value) = texts.remove(&label.0)
            && text.0 != value
        {
            text.0 = value;
        }
    }
}

/// The compact coverage line under the legend. The legend already reports
/// that fog is derived and states its frame stride.
pub fn coverage_line(replay: &Replay, tick: f32, fog: &FogView) -> Option<String> {
    if !fog.on {
        return None;
    }
    let frame = replay.try_frame(tick)?;
    let table = replay.table::<FogTable>()?;
    let now = frame.tick;
    let zones = replay.map.zones.len();
    let power = if frame.power_ok == Some(false) {
        " · power down: range 75%"
    } else {
        ""
    };
    let body = match fog.focus {
        None => {
            let mut s = format!("seen: team {}/{zones}", table.team_zones_seen(now));
            for k in 0..frame.agents.len() {
                let seen = table.agent(k).map(|f| f.zones_seen(now).len()).unwrap_or(0);
                s.push_str(&format!(
                    " · {} {seen}/{zones}",
                    crate::ui::words::scientist_name(k)
                ));
            }
            s
        }
        Some(k) => {
            let fog_k = table.agent(k);
            let seen = fog_k.map(|f| f.zones_seen(now).len()).unwrap_or(0);
            let known = fog_k.map(|f| f.memory_at(now).len()).unwrap_or(0);
            let in_view = fog
                .nodes
                .values()
                .filter(|n| n.state == FogState::InView)
                .count();
            format!(
                "{}: {in_view} visible · {known} remembered · zones {seen}/{zones} · memory {} (V)",
                crate::ui::words::scientist_name(k),
                fog.memory.label()
            )
        }
    };
    Some(format!("{body}{power}"))
}

fn update_coverage(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    mut text: Query<(&mut Text, &mut Visibility), With<CoverageText>>,
) {
    let line = coverage_line(&replay, pb.tick, &fog);
    for (mut t, mut vis) in &mut text {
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
    use crate::replay::{AgentFrame, Frame, NodeFrame, ResourceNode, Zone};

    fn model() -> Replay {
        let mut r = Replay::default();
        r.episode.perception_range = Some(60.0);
        r.map.zones = vec![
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
            Zone {
                id: 2,
                name: "Zone 2".into(),
                x: -100.0,
                y: 0.0,
                is_outpost: false,
                terrain: None,
            },
        ];
        r.map.resources = vec![ResourceNode {
            id: 7,
            zone_id: 1,
            resource_type: "cryo_crystal".into(),
            quantity_max: Some(80.0),
            requires_thaw_level: 0.0,
            x: Some(100.0),
            y: Some(0.0),
            regen_rate: Some(1.0),
            quality: None,
        }];
        r.register::<FogTable>();
        r
    }

    fn frame(tick: u64, s0: f32, q: f32) -> Frame {
        Frame {
            tick,
            agents: vec![
                AgentFrame {
                    x: Some(s0),
                    y: Some(0.0),
                    ..default()
                },
                AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    ..default()
                },
            ],
            nodes: Some(vec![NodeFrame {
                id: 7,
                q,
                acc: true,
                by: None,
            }]),
            ..default()
        }
    }

    fn fog_layers() -> Layers {
        Layers {
            fog: true,
            ..default()
        }
    }

    #[test]
    fn team_and_focused_states() {
        let mut r = model();
        r.push_frame(frame(10, 90.0, 40.0));
        r.push_frame(frame(20, 0.0, 10.0));
        let off = fog_view_at(&r, 20.0, Focus::Team, &Layers::default());
        assert!(!off.on);
        assert_eq!(off.zone_alpha(2), FogAlpha::FULL);

        let team = fog_view_at(&r, 20.0, Focus::Team, &fog_layers());
        assert_eq!(team.zones[&0], FogState::InView);
        assert_eq!(team.zones[&1], FogState::Remembered);
        assert_eq!(team.zones[&2], FogState::Never);
        assert_eq!(team.zone_alpha(2).line, perceived(0.3));
        assert_eq!(team.zone_alpha(1), FogAlpha::FULL);

        let s0 = fog_view_at(&r, 20.0, Focus::Scientist(0), &fog_layers());
        assert_eq!(s0.focus, Some(0));
        assert_eq!(s0.zones[&1], FogState::Remembered);
        let n = s0.node(7).unwrap();
        assert_eq!(n.state, FogState::Remembered);
        assert_eq!(n.seen, Some(10));
        assert_eq!(n.remembered, Some(50.0), "40 seen plus 10 ticks of regen");
        assert_eq!(
            s0.zone_alpha(1),
            FogAlpha {
                fill: 0.0,
                line: perceived(0.6)
            }
        );
        assert_eq!(s0.zone_alpha(2).fill, perceived(0.25));

        // S1 stayed at the outpost: it never saw zone 1 or its node.
        let s1 = fog_view_at(&r, 20.0, Focus::Scientist(1), &fog_layers());
        assert_eq!(s1.zones[&1], FogState::Never);
        assert_eq!(s1.node(7).unwrap().state, FogState::Never);
        assert!(s1.node(7).unwrap().remembered.is_none());

        // Between frames the view holds the recorded frame's state.
        let mid = fog_view_at(&r, 15.0, Focus::Scientist(0), &fog_layers());
        assert_eq!(mid.node(7).unwrap().state, FogState::InView);
    }

    #[test]
    fn teammates_out_of_view_dim_in_the_focused_view() {
        let mut r = model();
        // S0 at 90, S1 at the outpost: 90 apart, beyond the 60 range.
        r.push_frame(frame(10, 90.0, 40.0));
        // Both at the outpost.
        r.push_frame(frame(20, 0.0, 10.0));
        let s0 = fog_view_at(&r, 10.0, Focus::Scientist(0), &fog_layers());
        assert_eq!(s0.dimmed_agents, HashSet::from([1]));
        assert_eq!(s0.agent_alpha(1), perceived(OUT_OF_VIEW));
        assert_eq!(s0.agent_alpha(0), 1.0, "the focused scientist never dims");
        let s1 = fog_view_at(&r, 10.0, Focus::Scientist(1), &fog_layers());
        assert_eq!(s1.dimmed_agents, HashSet::from([0]));
        // In view again: nobody dims.
        let s0 = fog_view_at(&r, 20.0, Focus::Scientist(0), &fog_layers());
        assert!(s0.dimmed_agents.is_empty());
        assert_eq!(s0.agent_alpha(1), 1.0);
        // The team view and a view without fog dim no one.
        let team = fog_view_at(&r, 10.0, Focus::Team, &fog_layers());
        assert!(team.dimmed_agents.is_empty());
        let off = fog_view_at(&r, 10.0, Focus::Scientist(0), &Layers::default());
        assert_eq!(off.agent_alpha(1), 1.0);
    }

    #[test]
    fn coverage_line_reads_team_and_seat_coverage() {
        let mut r = model();
        r.push_frame(frame(10, 90.0, 40.0));
        r.push_frame(frame(14, 0.0, 10.0));
        let team = fog_view_at(&r, 14.0, Focus::Team, &fog_layers());
        assert_eq!(
            coverage_line(&r, 14.0, &team).unwrap(),
            "seen: team 2/3 · Fourier 2/3 · Kepler 1/3"
        );
        let s0 = fog_view_at(&r, 14.0, Focus::Scientist(0), &fog_layers());
        let line = coverage_line(&r, 14.0, &s0).unwrap();
        assert!(line.starts_with("Fourier: 0 visible · 1 remembered · zones 2/3"));
        assert!(coverage_line(&r, 14.0, &FogView::default()).is_none());
    }

    #[test]
    fn ring_segments_close_the_circle() {
        let (a, _) = ring_segment(Vec2::new(5.0, 5.0), 10.0, 0, 4);
        let (_, b) = ring_segment(Vec2::new(5.0, 5.0), 10.0, 3, 4);
        assert!((a - Vec2::new(15.0, 5.0)).length() < 1e-4);
        assert!((b - a).length() < 1e-4);
    }
}
