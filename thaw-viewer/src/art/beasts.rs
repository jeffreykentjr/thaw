//! Fauna in the art theme (ART-5; `p3_design.md` section 12, which governs
//! where it differs from `art_design.md` section 1.8, per review R15).
//!
//! Each fauna is drawn from the atlas by the sim's own names,
//! `fauna/<fauna_type>/<behavior_state>`, falling back to the kind's
//! walking frame (`fauna/<kind>/patrolling`) and then to the classic shape
//! (`fauna.rs`) for a kind with no art. Shape tells the kinds apart: a round
//! teal grazer, a long dark stalker with a red rim, a violet leviathan
//! coiled round the zone it holds. Around them, from the frame and its
//! events:
//! - a leviathan's departure countdown, a ring of dots round its shadow that
//!   goes dark as `departs_in_ticks` runs down;
//! - its repel pips, one per scientist needed (`repel_threshold`), lit per
//!   counted completion (`repel_points`), with the window bar under them
//!   draining with `repel_window_remaining`; the pips turn WARN in the last
//!   quarter of the window, before one expires;
//! - a beam in the scientist's color from each scientist repelling to the
//!   leviathan in its zone;
//! - on `leviathan_repelled`, a burst and the leviathan rising and fading
//!   (driven off); on `leviathan_departed`, it sinks and fades (left on its
//!   own);
//! - a stalker's or grazer's `!` while alert or hunting, a line to its
//!   `apparent_target`, the pounce frame while attacking, and a dotted
//!   cooldown ring while `strike_ready` is false;
//! - on `fauna_struck`, a flash at the scientist and the energy lost rising
//!   as a number (the hunted marker on the scientist is in `actors.rs`);
//! - for spectators only, a countdown plate at a zone for a scheduled spawn
//!   due soon (the header's realized schedule; never in a focused view);
//! - in a focused fog view, a fauna out of view is not drawn, as before; one
//!   the scientist saw within the last `MEMORY_TICKS` stays as a faint ghost
//!   where it was last seen, in the state it was seen in.
//!
//! Every look is a function of the tick (poses, bobbing, bursts, fades), so
//! a screenshot is the same every run, and loops hold still above 480 ticks
//! a second.

use std::collections::BTreeMap;

use bevy::prelude::*;
use bevy::sprite::Anchor;

use crate::agents::spread;
use crate::camera::Grows;
use crate::derived;
use crate::focus::Layers;
use crate::live::ViewState;
use crate::map::label_font;
use crate::overlay_fog::FogView;
use crate::palette;
use crate::playback::{PULSE_MAX_SPEED, Playback};
use crate::replay::{FaunaFrame, Replay, ReplayRes};
use crate::view::{ScreenScaled, Segment, ViewScale};

use super::actors::verb;
use super::registry::Registry;

/// Small fauna drawn at once; leviathans have their own pool.
const SMALL_POOL: usize = 48;
const LEVIATHAN_POOL: usize = 4;
/// Strike flashes and leviathan exits drawn at once.
const EFFECT_POOL: usize = 12;
/// Schedule countdown plates drawn at once.
const SCHEDULE_POOL: usize = 6;
/// Sprite scales (sources are 64, 72 and 192 px): 32, 38 and 144 px.
const GRAZER_SCALE: f32 = 0.5;
const STALKER_SCALE: f32 = 0.53;
const LEVIATHAN_SCALE: f32 = 0.75;
/// The leviathan's shadow is centered 14 source px below the sprite's
/// center; the coil sits on the zone's center.
const COIL_DROP: f32 = 14.0;
/// The countdown ring: dots on an ellipse round the coil.
const COUNTDOWN_DOTS: usize = 24;
const COUNTDOWN_RX: f32 = 74.0;
const COUNTDOWN_RY: f32 = 43.0;
/// The head, where repel beams aim: in source pixels from the coil's
/// center (96, 110).
const HEAD: Vec2 = Vec2::new(67.0, 70.0);
/// Most repel pips drawn (the threshold, capped), under the coil.
const MAX_PIPS: usize = 4;
const PIP_Y: f32 = -52.0;
const BAR_W: f32 = 40.0;
/// Cooldown ring round a small fauna.
const COOLDOWN_DOTS: usize = 10;
const COOLDOWN_R: f32 = 19.0;
/// How long the effects last, in ticks.
const STRIKE_TICKS: u64 = 60;
const FLASH_TICKS: u64 = 16;
const EXIT_TICKS: u64 = 60;
/// A scheduled spawn gets a countdown plate this many ticks ahead.
const SCHEDULE_AHEAD: u64 = 600;
/// A fauna seen by the focused scientist stays as a ghost this long.
const MEMORY_TICKS: u64 = 600;
const GHOST_ALPHA: f32 = 0.3;

/// A leviathan leaving the map.
#[derive(Debug, Clone, PartialEq)]
pub struct Exit {
    pub tick: u64,
    /// The leviathan's fauna id, so its last recorded pose can be found.
    pub id: u32,
    pub pos: Vec2,
    /// Driven off by a repel (true) or left on its own.
    pub repelled: bool,
}

/// A strike on a scientist.
#[derive(Debug, Clone, PartialEq)]
pub struct Strike {
    pub tick: u64,
    pub agent: usize,
    pub energy_lost: f32,
}

/// What happened to the fauna, from the frames: each leviathan's departure
/// tick and stay (for the countdown), the leviathans that left, and the
/// strikes. Extended as frames arrive; a model reset starts over.
#[derive(Resource, Default)]
pub struct FaunaHistory {
    frames_seen: usize,
    generation: u64,
    /// Leviathan id to (first tick seen, the tick it departs unless
    /// repelled).
    pub stays: BTreeMap<u32, (u64, u64)>,
    pub exits: Vec<Exit>,
    pub strikes: Vec<Strike>,
}

impl FaunaHistory {
    pub fn update(&mut self, replay: &Replay) {
        if replay.generation != self.generation || replay.frames.len() < self.frames_seen {
            *self = FaunaHistory {
                generation: replay.generation,
                ..default()
            };
        }
        let start = self.frames_seen;
        for i in start..replay.frames.len() {
            let f = &replay.frames[i];
            for l in f.fauna.iter().filter(|l| l.kind == "leviathan") {
                if let Some(d) = l.departs_in {
                    self.stays.entry(l.id).or_insert((f.tick, f.tick + d));
                }
            }
            if i > 0 {
                for gone in replay.frames[i - 1]
                    .fauna
                    .iter()
                    .filter(|p| p.kind == "leviathan" && !f.fauna.iter().any(|n| n.id == p.id))
                {
                    self.exits.push(Exit {
                        tick: f.tick,
                        id: gone.id,
                        pos: Vec2::new(gone.x, gone.y),
                        repelled: f.events.iter().any(|event| {
                            repel_matches(event, gone, replay.frames[i - 1].tick, f.tick)
                        }),
                    });
                }
            }
            for e in &f.events {
                if e.kind.as_deref() != Some("fauna_struck") {
                    continue;
                }
                let Some(data) = &e.fauna else { continue };
                if let Some(agent) = data.agent {
                    self.strikes.push(Strike {
                        tick: e.tick.unwrap_or(f.tick),
                        agent: agent as usize,
                        energy_lost: data.energy_lost.unwrap_or(0.0),
                    });
                }
            }
        }
        self.frames_seen = replay.frames.len();
    }
}

/// Match an observed repel to a departure in this observation interval.
/// Older spectator records have only a zone; explicit IDs take precedence.
pub(crate) fn repel_matches(
    event: &crate::replay::EventFrame,
    fauna: &crate::replay::FaunaFrame,
    previous_tick: u64,
    current_tick: u64,
) -> bool {
    let tick = event.tick.unwrap_or(current_tick);
    event.kind.as_deref() == Some("leviathan_repelled")
        && tick > previous_tick
        && tick <= current_tick
        && match event.fauna.as_ref().and_then(|data| data.fauna_id) {
            Some(id) => id == fauna.id,
            None => fauna.zone.is_some_and(|zone| event.zones.contains(&zone)),
        }
}

/// The atlas key for a fauna: its own state's frame, else the kind's
/// walking frame, else None (the classic shape draws it).
pub fn fauna_key(registry: &Registry, kind: &str, state: &str) -> Option<String> {
    let own = format!("fauna/{kind}/{state}");
    if registry.has_quiet(&own) {
        return Some(own);
    }
    // States that share a frame: attacking falls back to hunting, alert
    // to patrolling.
    let near = match state {
        "attacking" => format!("fauna/{kind}/hunting"),
        _ => format!("fauna/{kind}/patrolling"),
    };
    if registry.has_quiet(&near) {
        return Some(near);
    }
    let walk = format!("fauna/{kind}/patrolling");
    registry.has(&walk).then_some(walk)
}

/// Whether the art theme draws this kind itself (the classic shape hides).
pub fn has_art(registry: &Registry, kind: &str) -> bool {
    registry.has_quiet(&format!("fauna/{kind}/patrolling"))
}

/// A fauna's alpha from its state: dormant and lurking faint, retreating
/// dimmed (art_design.md section 1.8).
pub fn state_alpha(state: &str) -> f32 {
    match state {
        "dormant" => 0.55,
        "lurking" => 0.6,
        "retreating" => 0.75,
        _ => 1.0,
    }
}

/// How many of the countdown's dots are lit: the share of the stay left.
pub fn countdown_lit(now: u64, first: u64, departs_at: u64) -> usize {
    let stay = departs_at.saturating_sub(first).max(1) as f32;
    let left = departs_at.saturating_sub(now) as f32;
    ((left / stay) * COUNTDOWN_DOTS as f32)
        .ceil()
        .clamp(0.0, COUNTDOWN_DOTS as f32) as usize
}

/// A number the strike leaves: "-25", or None when nothing was lost.
pub fn strike_text(energy_lost: f32) -> Option<String> {
    (energy_lost >= 0.05).then(|| format!("-{energy_lost:.0}"))
}

#[derive(Component)]
pub struct SmallSlot(usize);

#[derive(Component)]
pub struct LeviathanSlot(usize);

#[derive(Component, Clone, Copy, PartialEq, Eq)]
pub enum BeastPart {
    Body,
    Glyph,
    CooldownDot,
    CountdownDot(usize),
    Pip(usize),
    BarTrack,
    BarFill,
}

/// A repel beam from scientist `.0` to the leviathan in its zone.
#[derive(Component)]
pub struct RepelBeam(usize);

/// A hunting fauna's line to its target, one per small-fauna slot.
#[derive(Component)]
pub struct HuntLine(usize);

#[derive(Component)]
pub struct EffectSlot(usize);

#[derive(Component, Clone, Copy, PartialEq, Eq)]
pub enum EffectPart {
    Ring,
    Ghost,
    Number,
}

#[derive(Component)]
pub struct SchedulePlate(usize);

/// Shared materials, swapped by handle.
#[derive(Resource)]
pub struct BeastMaterials {
    lit: Handle<ColorMaterial>,
    dim: Handle<ColorMaterial>,
    pip_on: Handle<ColorMaterial>,
    pip_warn: Handle<ColorMaterial>,
    pip_off: Handle<ColorMaterial>,
    cool: [Handle<ColorMaterial>; 2],
}

pub fn spawn_beasts(
    mut commands: Commands,
    registry: Res<Registry>,
    replay: Res<ReplayRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let disc = meshes.add(Circle::new(1.0));
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    let ring = meshes.add(Annulus::new(0.8, 1.0));
    let violet = palette::fauna_color("leviathan");
    let mats = BeastMaterials {
        lit: materials.add(Color::srgb(0.92, 0.86, 1.0)),
        dim: materials.add(violet.with_alpha(0.25)),
        pip_on: materials.add(palette::TEXT),
        pip_warn: materials.add(palette::WARN),
        pip_off: materials.add(Color::srgba(0.03, 0.06, 0.1, 0.85)),
        cool: [
            materials.add(palette::fauna_color("stalker").with_alpha(0.6)),
            materials.add(palette::fauna_color("grazer").with_alpha(0.6)),
        ],
    };
    let track = materials.add(palette::TRACK);
    let fill = materials.add(violet);
    let first = registry.sprite("fauna/grazer/patrolling", GRAZER_SCALE, Color::WHITE);
    let glyph = registry.sprite("icon/alert", 0.3, palette::fauna_color("stalker"));
    // The mesh world draws fauna as models (`iso_world::sync_fauna_models`)
    // and has no repel beam, so the flat sprites and beams are spawned only
    // for the flat views. Hunt lines, effects and schedule plates are shared.
    let flat = !palette::isometric();
    for slot in 0..SMALL_POOL {
        if flat {
            commands
                .spawn((
                    scope.clone(),
                    SmallSlot(slot),
                    Transform::from_xyz(0.0, 0.0, 15.5),
                    Visibility::Hidden,
                    ScreenScaled,
                    Grows,
                ))
                .with_children(|p| {
                    if let Some(sp) = first.clone() {
                        p.spawn((BeastPart::Body, sp, Transform::from_xyz(0.0, 8.0, 0.1)));
                    }
                    if let Some(sp) = glyph.clone() {
                        p.spawn((
                            BeastPart::Glyph,
                            sp,
                            Transform::from_xyz(0.0, 30.0, 0.3),
                            Visibility::Hidden,
                        ));
                    }
                    for k in 0..COOLDOWN_DOTS {
                        let a = k as f32 / COOLDOWN_DOTS as f32 * std::f32::consts::TAU;
                        p.spawn((
                            BeastPart::CooldownDot,
                            Mesh2d(disc.clone()),
                            MeshMaterial2d(mats.cool[0].clone()),
                            Transform::from_xyz(
                                a.cos() * COOLDOWN_R,
                                a.sin() * COOLDOWN_R * 0.5,
                                0.0,
                            )
                            .with_scale(Vec3::splat(1.6)),
                            Visibility::Hidden,
                        ));
                    }
                });
        }
        commands.spawn((
            scope.clone(),
            HuntLine(slot),
            Mesh2d(quad.clone()),
            MeshMaterial2d(materials.add(palette::fauna_color("stalker").with_alpha(0.55))),
            Transform::default(),
            Segment {
                a: Vec2::ZERO,
                b: Vec2::X,
                width: 1.5,
                z: 14.0,
            },
            Visibility::Hidden,
        ));
    }
    let lev = registry.sprite("fauna/leviathan/patrolling", LEVIATHAN_SCALE, Color::WHITE);
    for slot in (0..LEVIATHAN_POOL).filter(|_| flat) {
        commands
            .spawn((
                scope.clone(),
                LeviathanSlot(slot),
                Transform::from_xyz(0.0, 0.0, 15.2),
                Visibility::Hidden,
                ScreenScaled,
                Grows,
            ))
            .with_children(|p| {
                if let Some(sp) = lev.clone() {
                    p.spawn((
                        BeastPart::Body,
                        sp,
                        Transform::from_xyz(0.0, COIL_DROP * LEVIATHAN_SCALE, -0.2),
                    ));
                }
                for k in 0..COUNTDOWN_DOTS {
                    // Clockwise from the top, so the lit arc shrinks like a
                    // clock hand sweeping.
                    let a = std::f32::consts::FRAC_PI_2
                        - k as f32 / COUNTDOWN_DOTS as f32 * std::f32::consts::TAU;
                    p.spawn((
                        BeastPart::CountdownDot(k),
                        Mesh2d(disc.clone()),
                        MeshMaterial2d(mats.lit.clone()),
                        Transform::from_xyz(a.cos() * COUNTDOWN_RX, a.sin() * COUNTDOWN_RY, 0.2)
                            .with_scale(Vec3::splat(2.0)),
                    ));
                }
                for k in 0..MAX_PIPS {
                    p.spawn((
                        BeastPart::Pip(k),
                        Mesh2d(disc.clone()),
                        MeshMaterial2d(mats.pip_off.clone()),
                        Transform::from_xyz(0.0, PIP_Y, 0.4).with_scale(Vec3::splat(4.5)),
                        Visibility::Hidden,
                    ));
                }
                p.spawn((
                    BeastPart::BarTrack,
                    Mesh2d(quad.clone()),
                    MeshMaterial2d(track.clone()),
                    Transform::from_xyz(0.0, PIP_Y - 9.0, 0.4)
                        .with_scale(Vec3::new(BAR_W, 3.0, 1.0)),
                    Visibility::Hidden,
                ));
                p.spawn((
                    BeastPart::BarFill,
                    Mesh2d(quad.clone()),
                    MeshMaterial2d(fill.clone()),
                    Transform::from_xyz(0.0, PIP_Y - 9.0, 0.45)
                        .with_scale(Vec3::new(BAR_W, 3.0, 1.0)),
                    Visibility::Hidden,
                ));
            });
    }
    for agent in (0..replay.episode.agent_count).filter(|_| flat) {
        commands.spawn((
            scope.clone(),
            RepelBeam(agent),
            Mesh2d(quad.clone()),
            MeshMaterial2d(materials.add(palette::agent_color(agent).with_alpha(0.8))),
            Transform::default(),
            Segment {
                a: Vec2::ZERO,
                b: Vec2::X,
                width: 3.0,
                // A z of its own per scientist: beams that cross draw in
                // a fixed order, not in spawn order.
                z: 15.8 + agent as f32 * 0.01,
            },
            Visibility::Hidden,
        ));
    }
    for slot in 0..EFFECT_POOL {
        commands
            .spawn((
                scope.clone(),
                EffectSlot(slot),
                Transform::from_xyz(0.0, 0.0, 16.0),
                Visibility::Hidden,
                ScreenScaled,
                Grows,
            ))
            .with_children(|p| {
                p.spawn((
                    EffectPart::Ring,
                    Mesh2d(ring.clone()),
                    MeshMaterial2d(materials.add(Color::WHITE)),
                    Transform::from_xyz(0.0, 0.0, 0.1),
                ));
                if let Some(sp) = lev.clone() {
                    p.spawn((
                        EffectPart::Ghost,
                        sp,
                        Transform::from_xyz(0.0, COIL_DROP * LEVIATHAN_SCALE, 0.0),
                    ));
                }
                p.spawn((
                    EffectPart::Number,
                    Text2d::new(""),
                    label_font(13.0),
                    TextColor(palette::fauna_color("stalker")),
                    TextBackgroundColor(palette::BACKGROUND.with_alpha(0.75)),
                    Anchor::CENTER_LEFT,
                    Transform::from_xyz(14.0, 6.0, 0.3),
                ));
            });
    }
    for slot in 0..SCHEDULE_POOL {
        commands.spawn((
            scope.clone(),
            SchedulePlate(slot),
            Transform::from_xyz(0.0, 0.0, 31.0),
            Visibility::Hidden,
            ScreenScaled,
            Grows,
            children![(
                Text2d::new(""),
                label_font(10.0),
                TextColor(palette::TEXT_MUTED),
                TextBackgroundColor(palette::PANEL),
                Anchor::TOP_CENTER,
                Transform::from_xyz(0.0, -40.0, 0.0),
            )],
        ));
    }
    commands.insert_resource(mats);
}

fn set_vis(vis: &mut Visibility, on: bool) {
    let target = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != target {
        *vis = target;
    }
}

fn set_color(sprite: &mut Sprite, c: Color) {
    if sprite.color != c {
        sprite.color = c;
    }
}

/// Where each fauna the focused scientist saw lately and cannot see now
/// was last seen: (the fauna as it was, the tick). Empty without a focused
/// fog view.
fn remembered(replay: &Replay, fog: &FogView, tick: f32) -> Vec<(FaunaFrame, u64)> {
    let Some(k) = fog.focus.filter(|_| fog.on) else {
        return Vec::new();
    };
    let now = tick.max(0.0) as u64;
    let end = replay.frames.partition_point(|f| f.tick as f32 <= tick);
    let mut out: BTreeMap<u32, (FaunaFrame, u64)> = BTreeMap::new();
    let hidden_now = |id: u32| fog.fauna_hidden(id);
    let current: Vec<u32> = replay
        .try_frame(tick)
        .map(|f| f.fauna.iter().map(|x| x.id).collect())
        .unwrap_or_default();
    for f in replay.frames[..end].iter().rev() {
        if now.saturating_sub(f.tick) > MEMORY_TICKS {
            break;
        }
        let Some(seen) = derived::visible(&replay.episode, &replay.map, f, k) else {
            continue;
        };
        for x in &f.fauna {
            let out_of_view = hidden_now(x.id) || !current.contains(&x.id);
            if out_of_view && seen.fauna.contains(&x.id) && !out.contains_key(&x.id) {
                out.insert(x.id, (x.clone(), f.tick));
            }
        }
    }
    out.into_values().collect()
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_beasts(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    view: Res<ViewScale>,
    grow: Res<crate::camera::Grow>,
    registry: Res<Registry>,
    mats: Res<BeastMaterials>,
    mut history: ResMut<FaunaHistory>,
    mut smalls: Query<
        (&SmallSlot, &mut Transform, &mut Visibility, &Children),
        (Without<LeviathanSlot>, Without<BeastPart>),
    >,
    mut levs: Query<
        (&LeviathanSlot, &mut Transform, &mut Visibility, &Children),
        (Without<SmallSlot>, Without<BeastPart>),
    >,
    mut parts: Query<
        (
            &BeastPart,
            &mut Visibility,
            &mut Transform,
            Option<&mut Sprite>,
            Option<&mut MeshMaterial2d<ColorMaterial>>,
        ),
        (Without<SmallSlot>, Without<LeviathanSlot>),
    >,
    mut hunts: Query<
        (&HuntLine, &mut Segment, &mut Visibility),
        (
            Without<BeastPart>,
            Without<SmallSlot>,
            Without<LeviathanSlot>,
        ),
    >,
    mut beams: Query<
        (&RepelBeam, &mut Segment, &mut Visibility),
        (
            Without<HuntLine>,
            Without<BeastPart>,
            Without<SmallSlot>,
            Without<LeviathanSlot>,
        ),
    >,
) {
    history.update(&replay);
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let tick = pb.tick.max(0.0) as u64;
    let still = pb.playing && pb.speed() > PULSE_MAX_SPEED;
    let count = replay.episode.agent_count;
    let all = replay.fauna_at(pb.tick);
    let before = replay.fauna_at((pb.tick - 6.0).max(0.0));
    // (fauna, where, alpha factor): the ones in view, then the ghosts.
    let mut shown: Vec<(FaunaFrame, Vec2, f32)> = all
        .iter()
        .filter(|(f, _)| !fog.fauna_hidden(f.id))
        .map(|(f, p)| ((*f).clone(), *p, 1.0))
        .collect();
    for (f, _) in remembered(&replay, &fog, pb.tick) {
        let p = Vec2::new(f.x, f.y);
        shown.push((f, p, GHOST_ALPHA));
    }
    let (levi, small): (Vec<_>, Vec<_>) = shown
        .into_iter()
        .filter(|(f, _, _)| has_art(&registry, &f.kind))
        .partition(|(f, _, _)| f.kind == "leviathan");
    let facing = |id: u32, now: Vec2| -> f32 {
        let dx = before
            .iter()
            .find(|(b, _)| b.id == id)
            .map_or(0.0, |(_, b)| now.x - b.x);
        if dx < -0.05 { -1.0 } else { 1.0 }
    };

    for (slot, mut t, mut vis, children) in &mut smalls {
        let Some((f, pos, fade)) = small.get(slot.0) else {
            set_vis(&mut vis, false);
            continue;
        };
        set_vis(&mut vis, true);
        t.translation.x = pos.x;
        t.translation.y = pos.y;
        let kind = f.kind.as_str();
        let scale = if kind == "stalker" {
            STALKER_SCALE
        } else {
            GRAZER_SCALE
        };
        let alpha = state_alpha(&f.state) * fade;
        let flip = facing(f.id, *pos);
        // A walking bob of one pixel, from the tick and the fauna's id.
        let bob = if still || f.state == "dormant" || f.state == "lurking" {
            0.0
        } else {
            ((tick / 8 + f.id as u64) % 2) as f32
        };
        let cool = f.strike_ready == Some(false) && *fade >= 1.0;
        let hot = matches!(f.state.as_str(), "alert" | "hunting") && *fade >= 1.0;
        for child in children.iter() {
            let Ok((part, mut pv, mut pt, sprite, mat)) = parts.get_mut(child) else {
                continue;
            };
            match part {
                BeastPart::Body => {
                    if let Some(mut sp) = sprite {
                        if let Some(key) = fauna_key(&registry, kind, &f.state)
                            && let (Some(index), Some(atlas)) =
                                (registry.index(&key), sp.texture_atlas.as_mut())
                            && atlas.index != index
                        {
                            atlas.index = index;
                            if let Some(size) = registry.size(&key) {
                                sp.custom_size = Some(size * scale);
                            }
                        }
                        set_color(&mut sp, Color::WHITE.with_alpha(alpha));
                    }
                    pt.translation.y = 8.0 + bob;
                    pt.scale.x = flip;
                }
                BeastPart::Glyph => {
                    set_vis(&mut pv, hot);
                    if let Some(mut sp) = sprite {
                        set_color(&mut sp, palette::fauna_color(kind));
                    }
                }
                BeastPart::CooldownDot => {
                    set_vis(&mut pv, cool);
                    if let Some(mut m) = mat {
                        let h = &mats.cool[usize::from(kind == "grazer")];
                        if m.0 != *h {
                            m.0 = h.clone();
                        }
                    }
                }
                _ => {}
            }
        }
    }

    for (line, mut seg, mut vis) in &mut hunts {
        let target = small.get(line.0).and_then(|(f, pos, fade)| {
            let hunting = matches!(f.state.as_str(), "hunting" | "attacking") && *fade >= 1.0;
            let t = f.target.filter(|_| hunting)? as usize;
            let at = replay.agent_position(t, pb.tick)? + spread(t, count) * view.0 * grow.0;
            Some((*pos, at))
        });
        set_vis(&mut vis, target.is_some());
        if let Some((a, b)) = target {
            seg.a = a;
            seg.b = b;
        }
    }

    let window = replay.episode.repel_window.unwrap_or(0).max(1) as f32;
    let threshold = (replay.episode.repel_threshold.unwrap_or(3) as usize).clamp(1, MAX_PIPS);
    for (slot, mut t, mut vis, children) in &mut levs {
        let Some((f, pos, fade)) = levi.get(slot.0) else {
            set_vis(&mut vis, false);
            continue;
        };
        set_vis(&mut vis, true);
        t.translation.x = pos.x;
        t.translation.y = pos.y;
        let ghost = *fade < 1.0;
        let lit = history
            .stays
            .get(&f.id)
            .map(|(first, at)| countdown_lit(tick, *first, *at));
        let points = f.repel_points.unwrap_or(0) as usize;
        let left = f.repel_left.map(|l| l as f32 / window);
        let warn = left.is_some_and(|l| l < 0.25);
        // A slow breath, from the tick.
        let breath = if still {
            1.0
        } else {
            1.0 + 0.025 * ((tick as f32 + f.id as f32 * 37.0) * 0.05).sin()
        };
        for child in children.iter() {
            let Ok((part, mut pv, mut pt, sprite, mat)) = parts.get_mut(child) else {
                continue;
            };
            match *part {
                BeastPart::Body => {
                    if let Some(mut sp) = sprite {
                        set_color(&mut sp, Color::WHITE.with_alpha(*fade));
                    }
                    pt.scale.y = breath;
                }
                BeastPart::CountdownDot(k) => {
                    set_vis(&mut pv, !ghost && lit.is_some());
                    if let Some(mut m) = mat {
                        let h = if k < lit.unwrap_or(0) {
                            &mats.lit
                        } else {
                            &mats.dim
                        };
                        if m.0 != *h {
                            m.0 = h.clone();
                        }
                    }
                }
                BeastPart::Pip(k) => {
                    set_vis(&mut pv, !ghost && k < threshold && f.repel_points.is_some());
                    let x = (k as f32 - (threshold as f32 - 1.0) / 2.0) * 12.0;
                    pt.translation.x = x;
                    if let Some(mut m) = mat {
                        let h = if k >= points {
                            &mats.pip_off
                        } else if warn {
                            &mats.pip_warn
                        } else {
                            &mats.pip_on
                        };
                        if m.0 != *h {
                            m.0 = h.clone();
                        }
                    }
                }
                BeastPart::BarTrack => set_vis(&mut pv, !ghost && left.is_some()),
                BeastPart::BarFill => {
                    set_vis(&mut pv, !ghost && left.is_some());
                    let l = left.unwrap_or(0.0).clamp(0.02, 1.0);
                    pt.scale.x = BAR_W * l;
                    pt.translation.x = -BAR_W / 2.0 * (1.0 - l);
                }
                _ => {}
            }
        }
    }

    for (beam, mut seg, mut vis) in &mut beams {
        let agent = frame.agents.get(beam.0);
        let target = agent
            .filter(|a| verb(a.display_action(tick)) == "repel")
            .and_then(|a| {
                let zone = a.zone?;
                all.iter()
                    .find(|(f, _)| f.kind == "leviathan" && f.zone == Some(zone))
                    .map(|(_, p)| *p + HEAD * LEVIATHAN_SCALE * view.0 * grow.0)
            })
            .and_then(|lev| {
                let me = replay.agent_position(beam.0, pb.tick)?
                    + spread(beam.0, count) * view.0 * grow.0;
                Some((me, lev))
            });
        set_vis(
            &mut vis,
            target.is_some() && !fog.dimmed_agents.contains(&beam.0),
        );
        if let Some((a, b)) = target {
            seg.a = a;
            seg.b = b;
            // A flicker from the tick, so the channel reads as live.
            seg.width = if still {
                3.0
            } else {
                2.5 + ((tick / 4) % 2) as f32
            };
        }
    }
}

/// One effect at the playhead: where, what, and how far along (0 to 1).
#[derive(Debug, Clone, PartialEq)]
pub enum Effect {
    Strike {
        pos: Vec2,
        t: f32,
        text: Option<String>,
        agent: usize,
    },
    Exit {
        pos: Vec2,
        t: f32,
        repelled: bool,
    },
}

/// The effects running at `tick`.
pub fn effects_at(history: &FaunaHistory, replay: &Replay, tick: f32) -> Vec<Effect> {
    let now = tick.max(0.0) as u64;
    let count = replay.episode.agent_count;
    let mut out = Vec::new();
    for e in &history.exits {
        if now >= e.tick && now - e.tick < EXIT_TICKS {
            out.push(Effect::Exit {
                pos: e.pos,
                t: (now - e.tick) as f32 / EXIT_TICKS as f32,
                repelled: e.repelled,
            });
        }
    }
    for s in &history.strikes {
        if now >= s.tick
            && now - s.tick < STRIKE_TICKS
            && s.agent < count.max(1)
            && let Some(pos) = replay.agent_position(s.agent, s.tick as f32)
        {
            out.push(Effect::Strike {
                pos,
                t: (now - s.tick) as f32 / STRIKE_TICKS as f32,
                text: strike_text(s.energy_lost),
                agent: s.agent,
            });
        }
    }
    out
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub fn update_effects(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    history: Res<FaunaHistory>,
    mut slots: Query<
        (&EffectSlot, &mut Transform, &mut Visibility, &Children),
        Without<EffectPart>,
    >,
    mut parts: Query<
        (
            &EffectPart,
            &mut Transform,
            &mut Visibility,
            Option<&mut Sprite>,
            Option<&MeshMaterial2d<ColorMaterial>>,
            Option<&mut Text2d>,
            Option<&mut TextColor>,
        ),
        Without<EffectSlot>,
    >,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    // A focused fog view shows only what its scientist knows: a strike on
    // itself (it feels the energy go), not the exits or other strikes.
    let focus = fog.focus.filter(|_| fog.on);
    let effects: Vec<Effect> = effects_at(&history, &replay, pb.tick)
        .into_iter()
        .filter(|e| match (focus, e) {
            (None, _) => true,
            (Some(k), Effect::Strike { agent, .. }) => *agent == k,
            (Some(_), Effect::Exit { .. }) => false,
        })
        .collect();
    for (slot, mut t, mut vis, children) in &mut slots {
        if palette::isometric() {
            set_vis(&mut vis, false);
            continue;
        }
        let Some(effect) = effects.get(slot.0) else {
            set_vis(&mut vis, false);
            continue;
        };
        set_vis(&mut vis, true);
        let (pos, t01) = match effect {
            Effect::Strike { pos, t, .. } | Effect::Exit { pos, t, .. } => (*pos, *t),
        };
        t.translation.x = pos.x;
        t.translation.y = pos.y;
        for child in children.iter() {
            let Ok((part, mut pt, mut pv, sprite, mat, text, color)) = parts.get_mut(child) else {
                continue;
            };
            match (part, effect) {
                (EffectPart::Ring, Effect::Strike { .. }) => {
                    // A quick white flash ring on the scientist.
                    let f = (t01 * STRIKE_TICKS as f32 / FLASH_TICKS as f32).min(1.0);
                    set_vis(&mut pv, f < 1.0);
                    pt.scale = Vec3::splat(8.0 + 22.0 * f);
                    if let Some(m) = mat
                        && let Some(mut m) = materials.get_mut(&m.0)
                    {
                        m.color = Color::WHITE.with_alpha(0.9 * (1.0 - f));
                    }
                }
                (EffectPart::Ring, Effect::Exit { repelled, .. }) => {
                    // Repelled: a burst ring. Departed: none.
                    set_vis(&mut pv, *repelled);
                    pt.scale = Vec3::new(20.0 + 90.0 * t01, (20.0 + 90.0 * t01) * 0.6, 1.0);
                    if let Some(m) = mat
                        && let Some(mut m) = materials.get_mut(&m.0)
                    {
                        m.color = palette::OK.with_alpha(0.85 * (1.0 - t01));
                    }
                }
                (EffectPart::Ghost, Effect::Strike { .. }) => set_vis(&mut pv, false),
                (EffectPart::Ghost, Effect::Exit { repelled, .. }) => {
                    set_vis(&mut pv, true);
                    // Driven off: it rears up and fades. Departed: it
                    // sinks into the ground and fades.
                    let lift = if *repelled { 30.0 * t01 } else { -8.0 * t01 };
                    pt.translation.y = COIL_DROP * LEVIATHAN_SCALE + lift;
                    pt.scale.y = if *repelled { 1.0 } else { 1.0 - 0.6 * t01 };
                    if let Some(mut sp) = sprite {
                        set_color(&mut sp, Color::WHITE.with_alpha(1.0 - t01));
                    }
                }
                (EffectPart::Number, Effect::Strike { text: Some(s), .. }) => {
                    set_vis(&mut pv, true);
                    pt.translation.y = 6.0 + 18.0 * t01;
                    if let Some(mut tx) = text
                        && tx.0 != *s
                    {
                        tx.0 = s.clone();
                    }
                    if let Some(mut c) = color {
                        c.0 = palette::fauna_color("stalker").with_alpha(1.0 - t01 * t01);
                    }
                }
                (EffectPart::Number, _) => set_vis(&mut pv, false),
            }
        }
    }
}

/// Countdown plates for scheduled spawns due within `SCHEDULE_AHEAD`
/// ticks: spectator truth, so never in a focused view.
pub fn update_schedule(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    mut plates: Query<(&SchedulePlate, &mut Transform, &mut Visibility, &Children)>,
    mut texts: Query<&mut Text2d>,
) {
    let now = pb.tick.max(0.0) as u64;
    let seat = fog.focus.is_some() && layers.fog;
    let due: Vec<_> = replay
        .episode
        .fauna_schedule
        .iter()
        .filter(|s| !seat && s.at_tick > now && s.at_tick - now <= SCHEDULE_AHEAD)
        .collect();
    for (plate, mut t, mut vis, children) in &mut plates {
        let Some(s) = due.get(plate.0) else {
            set_vis(&mut vis, false);
            continue;
        };
        let Some(z) = replay.map.zones.iter().find(|z| z.id == s.zone) else {
            set_vis(&mut vis, false);
            continue;
        };
        set_vis(&mut vis, true);
        t.translation.x = z.x;
        t.translation.y = z.y;
        let value = format!(" {} in {} ", s.kind, s.at_tick - now);
        for c in children.iter() {
            if let Ok(mut tx) = texts.get_mut(c)
                && tx.0 != value
            {
                tx.0 = value.clone();
            }
        }
    }
}

/// A leviathan hovers high over the ground. From the iso cameras its
/// shadow-map shadow sits close under it and reads as its shadow; from the
/// first-person eye the same low sun throws it across a whole mountainside
/// as a hard black shape that reads as a hole. In first person it casts
/// no shadow-map shadow, and its soft ground blob (`fx::decals`) stays.
#[allow(clippy::type_complexity)]
pub fn leviathan_shadows(
    mut commands: Commands,
    rig: Option<Res<crate::camera::CameraRig>>,
    models: Query<(Entity, &super::iso_world::IsoFaunaModel)>,
    children: Query<&Children>,
    meshes: Query<Has<bevy::light::NotShadowCaster>, With<Mesh3d>>,
) {
    let ego = rig.is_some_and(|r| r.mode.is_ego());
    for (root, model) in &models {
        if model.kind() != "leviathan" {
            continue;
        }
        for entity in std::iter::once(root).chain(children.iter_descendants(root)) {
            let Ok(off) = meshes.get(entity) else {
                continue;
            };
            if ego && !off {
                commands.entity(entity).insert(bevy::light::NotShadowCaster);
            } else if !ego && off {
                commands
                    .entity(entity)
                    .remove::<bevy::light::NotShadowCaster>();
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::adapter;
    use crate::replay::{EventFauna, EventFrame, Frame};

    #[test]
    fn the_countdown_goes_dark_as_the_stay_runs_down() {
        assert_eq!(countdown_lit(400, 400, 1300), COUNTDOWN_DOTS);
        assert_eq!(countdown_lit(850, 400, 1300), COUNTDOWN_DOTS / 2);
        assert_eq!(countdown_lit(1300, 400, 1300), 0);
        assert_eq!(countdown_lit(2000, 400, 1300), 0);
    }

    #[test]
    fn a_strike_shows_the_energy_lost_and_nothing_for_none() {
        assert_eq!(strike_text(25.0).as_deref(), Some("-25"));
        assert_eq!(strike_text(0.0), None);
    }

    #[test]
    fn faint_states_draw_faint() {
        assert!(state_alpha("lurking") < 1.0 && state_alpha("dormant") < 1.0);
        assert_eq!(state_alpha("hunting"), 1.0);
    }

    fn lev(id: u32, zone: u32, departs: u64) -> FaunaFrame {
        FaunaFrame {
            id,
            kind: "leviathan".into(),
            x: 0.0,
            y: 0.0,
            state: "patrolling".into(),
            zone: Some(zone),
            target: None,
            departs_in: Some(departs),
            repel_points: Some(0),
            repel_left: None,
            strike_ready: None,
        }
    }

    #[test]
    fn history_tells_repelled_from_departed_and_keeps_strikes() {
        let mut r = Replay::default();
        r.episode.agent_count = 1;
        r.push_frame(Frame {
            tick: 100,
            fauna: vec![lev(1, 0, 900), lev(2, 4, 300)],
            ..default()
        });
        r.push_frame(Frame {
            tick: 131,
            fauna: vec![lev(2, 4, 269)],
            events: vec![EventFrame {
                text: "leviathan_repelled".into(),
                kind: Some("leviathan_repelled".into()),
                tick: Some(131),
                zones: vec![0],
                fauna: None,
                effect: None,
            }],
            ..default()
        });
        r.push_frame(Frame {
            tick: 400,
            events: vec![EventFrame {
                text: "fauna_struck".into(),
                kind: Some("fauna_struck".into()),
                tick: Some(399),
                zones: vec![1],
                fauna: Some(EventFauna {
                    agent: Some(0),
                    energy_lost: Some(25.0),
                    ..default()
                }),
                effect: None,
            }],
            ..default()
        });
        let mut h = FaunaHistory::default();
        h.update(&r);
        assert_eq!(h.stays.get(&1), Some(&(100, 1000)));
        assert_eq!(h.exits.len(), 2);
        assert!(h.exits[0].repelled && h.exits[0].tick == 131);
        assert!(!h.exits[1].repelled && h.exits[1].tick == 400);
        assert_eq!(
            h.strikes,
            vec![Strike {
                tick: 399,
                agent: 0,
                energy_lost: 25.0
            }]
        );
    }

    #[test]
    fn the_fixture_repels_one_leviathan_and_sees_the_other_depart() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/tests/art_fixtures/art_repel.thawrec"
        );
        let replay = adapter::replay_from_recording(&std::fs::read(path).unwrap()).unwrap();
        assert!(!replay.episode.fauna_schedule.is_empty());
        let mut h = FaunaHistory::default();
        h.update(&replay);
        let repelled: Vec<bool> = h.exits.iter().map(|e| e.repelled).collect();
        assert_eq!(repelled, vec![true, false], "{:?}", h.exits);
        assert!(h.strikes.iter().any(|s| s.energy_lost > 20.0));
        // The frames carry the 0.8.0 fields the pips and the countdown need.
        assert!(replay.frames.iter().any(|f| {
            f.fauna
                .iter()
                .any(|x| x.repel_points == Some(1) && x.repel_left.is_some())
        }));
    }
}
