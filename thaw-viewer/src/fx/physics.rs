//! Presentation physics: secondary motion the sim does not model, drawn in
//! the viewer only. Rubble and dust when an observed quake hits, the sway
//! of cargo on a carrying scientist, and a creature's recoil and stumble
//! when a repel lands on it.
//!
//! Every pose is a pure function of the replay tick. A rubble chunk is a
//! small rigid body stepped at a fixed `DT` of world time from its release,
//! re-run from the release every frame (a few hundred steps of a handful
//! of numbers), so a pause holds it and a seek, backward or forward, lands
//! on the same pose as playing there. Cargo sway is a damped pendulum driven
//! by the carrier's drawn acceleration over the last `SWAY_WINDOW` seconds,
//! integrated the same way. The recoil is closed form. A physics engine
//! (Avian) keeps state from step to step, so scrubbing back would need a
//! re-simulation from each event every frame; these few bodies do not need
//! one (`docs/play/presentation_physics.md`).
//!
//! Nothing here is seen that the view did not see: a quake needs one of its
//! zones in view, a recoil a creature this view shows, and sway a carrier
//! whose motion the view draws (a seat's teammate snapped to a zone center
//! does not sway).

use bevy::light::NotShadowReceiver;
use bevy::prelude::*;

use crate::art::iso_surface::visible_ground_height;
use crate::art::iso_world::{IsoFauna, IsoFaunaModel};
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{EventFrame, Replay, ReplayRes};

use super::particles::{FxBuffer, Particle, hash3};
use super::{atlas, tick_rate};

/// The fixed step of every integrated body, world seconds.
pub const DT: f32 = 1.0 / 120.0;
/// Gravity, viewer units a second squared (a scientist is 18.6 units, about
/// 1.86 m, so 10 units a meter).
const GRAVITY: f32 = 98.0;

/// Rubble chunks one quake throws in each zone it hits in view.
pub const CHUNKS_PER_ZONE: u32 = 18;
/// Chunk entities in the pool; quakes past it throw no more.
pub const RUBBLE_POOL: usize = 54;
/// Seconds over which a quake releases its chunks.
const RELEASE_SPREAD: f32 = 0.7;
/// Seconds a chunk lies after its release before it starts to sink, and
/// the seconds it takes to sink out of sight.
const REST: f32 = 9.0;
const SINK: f32 = 1.5;
/// A quake's chunks are all gone this long after it.
pub const RUBBLE_LIFE: f32 = RELEASE_SPREAD + REST + SINK;
/// Seconds a dust puff lasts after a chunk's first impact.
const DUST_LIFE: f32 = 1.1;

/// One rubble chunk at a moment: where its center is, how it is turned,
/// its size, its seed, where it broke out of the ground and where it first
/// hit it again, each with how many seconds ago.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ChunkPose {
    pub at: Vec3,
    pub turn: Quat,
    pub size: Vec3,
    pub seed: u32,
    pub out: (Vec3, f32),
    pub hit: Option<(Vec3, f32)>,
}

/// The fixed state of a chunk: everything `chunk_pose` draws from `seed`.
struct ChunkStart {
    origin: Vec2,
    velocity: Vec3,
    axis: Vec3,
    spin: f32,
    size: Vec3,
    delay: f32,
}

fn chunk_start(seed: u32, center: Vec2) -> ChunkStart {
    let h = |k: u32| hash3(seed, k, 0x51ed);
    let angle = h(1) * std::f32::consts::TAU;
    let out = Vec2::from_angle(angle);
    // Within about two scientists of the zone's middle, thrown up out of the
    // ground to at most a scientist's height and a little outward; a chunk is
    // 0.1 to 0.25 of a scientist across.
    let r = 8.0 + 36.0 * h(2).sqrt();
    let speed = 2.0 + 7.0 * h(3);
    let size = 1.8 + 2.8 * h(4);
    ChunkStart {
        origin: center + out * r,
        velocity: Vec3::new(
            out.x * speed,
            (2.0 * GRAVITY * (6.0 + 10.0 * h(5))).sqrt(),
            out.y * speed,
        ),
        axis: Vec3::new(h(7) - 0.5, h(8) - 0.5, h(9) - 0.5).normalize_or(Vec3::X),
        spin: 3.0 + 9.0 * h(10),
        size: Vec3::new(
            size,
            size * (0.55 + 0.35 * h(11)),
            size * (0.7 + 0.5 * h(12)),
        ),
        delay: RELEASE_SPREAD * h(13),
    }
}

impl ChunkStart {
    /// Seconds from its release until it is back at the height it left.
    fn airtime(&self) -> f32 {
        2.0 * self.velocity.y / GRAVITY
    }

    /// Where it comes down (it slides a few units after).
    fn landing(&self) -> Vec2 {
        self.origin + self.velocity.xz() * self.airtime()
    }
}

/// The body state between steps.
#[derive(Clone, Copy)]
struct Body {
    p: Vec3,
    v: Vec3,
    angle: f32,
    spin: f32,
    first_hit: Option<(Vec3, f32)>,
}

impl Body {
    /// One fixed step over ground at `ground` for a chunk `half` tall: fall,
    /// bounce with most of the speed lost, then slide to rest.
    fn step(&mut self, ground: f32, half: f32, now: f32) {
        self.v.y -= GRAVITY * DT;
        self.p += self.v * DT;
        self.angle += self.spin * DT;
        let floor = ground + half;
        if self.p.y <= floor && self.v.y <= 0.0 {
            self.p.y = floor;
            if self.first_hit.is_none() {
                self.first_hit = Some((self.p, now));
            }
            if self.v.y < -9.0 {
                self.v.y *= -0.32;
                self.v.x *= 0.55;
                self.v.z *= 0.55;
                self.spin *= 0.5;
            } else {
                // On the ground: friction stops it within a few tenths.
                self.v.y = 0.0;
                let keep = (-9.0 * DT).exp();
                self.v.x *= keep;
                self.v.z *= keep;
                self.spin *= (-12.0 * DT).exp();
            }
        }
    }
}

/// Chunk `seed` of a quake centered at `center` (map units), `t` seconds
/// after the quake, thrown from under ground at height `from` and landing on
/// ground at height `ground`: None before its release and after it has sunk. Integrated from its release at
/// the fixed `DT` every call, and interpolated between the two steps around
/// `t`, so the pose is the same however `t` was reached.
pub fn chunk_pose(seed: u32, center: Vec2, from: f32, ground: f32, t: f32) -> Option<ChunkPose> {
    let start = chunk_start(seed, center);
    let since = t - start.delay;
    if !(0.0..REST + SINK).contains(&since) {
        return None;
    }
    let half = start.size.y * 0.5;
    // Just out of sight, however it is turned.
    let buried = start.size.max_element() * 0.5;
    let airtime = start.airtime();
    let under = |now: f32| from + (ground - from) * (now / airtime).min(1.0);
    let mut body = Body {
        p: Vec3::new(start.origin.x, from - buried, start.origin.y),
        v: start.velocity,
        angle: 0.0,
        spin: start.spin,
        first_hit: None,
    };
    let steps = (since / DT).floor() as u32;
    // Past rest, nothing moves: stop stepping once it has settled.
    let mut settled = None;
    for i in 0..steps {
        let now = (i + 1) as f32 * DT;
        body.step(under(now), half, now);
        if now >= airtime
            && body.first_hit.is_some()
            && body.v.length_squared() < 0.01
            && body.spin.abs() < 0.01
            && body.p.y <= ground + half + 1e-3
        {
            settled = Some(body);
            break;
        }
    }
    let (p, angle) = match settled {
        Some(b) => (b.p, b.angle),
        None => {
            let mut next = body;
            let now = (steps + 1) as f32 * DT;
            next.step(under(now), half, now);
            let u = since / DT - steps as f32;
            (
                body.p.lerp(next.p, u),
                body.angle + (next.angle - body.angle) * u,
            )
        }
    };
    let sink = ((since - REST) / SINK).clamp(0.0, 1.0);
    Some(ChunkPose {
        at: p - Vec3::Y * sink * start.size.y * 1.1,
        turn: Quat::from_axis_angle(start.axis, angle),
        size: start.size,
        seed,
        out: (Vec3::new(start.origin.x, from, start.origin.y), since),
        hit: settled
            .unwrap_or(body)
            .first_hit
            .map(|(at, when)| (at, since - when)),
    })
}

/// Whether an event is a quake: a disaster that damages structures.
pub fn is_quake(event: &EventFrame) -> bool {
    event.kind.as_deref() == Some("disaster")
        && (event.effect.as_deref() == Some("structure_damage")
            || (event.effect.is_none() && event.text.contains("structure_damage")))
}

/// A quake this view saw strike a zone: when, where and which.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Quake {
    pub tick: u64,
    pub zone: u32,
    pub center: Vec2,
}

/// The quakes whose rubble is still out at `tick`, each in a zone this view
/// had in view when the quake struck (`fog_at` gives the view's fog at a
/// tick): a view that walks in afterwards never saw it. Read from the
/// replay's frames, which in a seat hold only the events the seat observed.
/// Each (tick, zone) once, oldest first.
pub fn quakes(replay: &Replay, fog_at: &dyn Fn(f32) -> FogView, tick: f32) -> Vec<Quake> {
    let mut out: Vec<Quake> = Vec::new();
    if replay.frames.is_empty() || tick < 0.0 {
        return out;
    }
    let rate = tick_rate(&replay.episode);
    let span = (RUBBLE_LIFE * rate) as u64;
    let now = tick as u64;
    let last = replay.sample(tick).a;
    for frame in replay.frames[..=last].iter().rev() {
        if frame.tick + span < now {
            break;
        }
        for event in frame.events.iter().filter(|e| is_quake(e)) {
            let at = event.tick.unwrap_or(frame.tick);
            if at > now || now - at >= span {
                continue;
            }
            let fog = fog_at(at as f32);
            for &zone in &event.zones {
                if !super::ambient::in_view(&fog, zone)
                    || out.iter().any(|q| q.tick == at && q.zone == zone)
                {
                    continue;
                }
                if let Some(z) = replay.map.zones.iter().find(|z| z.id == zone) {
                    out.push(Quake {
                        tick: at,
                        zone,
                        center: Vec2::new(z.x, z.y),
                    });
                }
            }
        }
    }
    out.sort_by_key(|q| (q.tick, q.zone));
    out
}

/// Every chunk out at `tick`, for the pool in order: from the quakes this
/// view saw strike (`fog_at`), over the ground it knows now (`fog`).
pub fn rubble(
    replay: &ReplayRes,
    fog: &FogView,
    fog_at: &dyn Fn(f32) -> FogView,
    tick: f32,
) -> Vec<ChunkPose> {
    let rate = tick_rate(&replay.episode);
    let quakes = quakes(replay, fog_at, tick);
    if quakes.is_empty() {
        return Vec::new();
    }
    let known = super::ambient::known_regions(replay, fog);
    let mut out = Vec::new();
    for quake in quakes {
        let t = (tick - quake.tick as f32) / rate;
        for i in 0..CHUNKS_PER_ZONE {
            let seed = (quake.tick as u32).wrapping_mul(31) ^ quake.zone.wrapping_mul(977) ^ i;
            let start = chunk_start(seed, quake.center);
            let from = visible_ground_height(start.origin, &known, replay);
            let ground = visible_ground_height(start.landing(), &known, replay);
            if let Some(pose) = chunk_pose(seed, quake.center, from, ground, t) {
                out.push(pose);
            }
        }
    }
    out.truncate(RUBBLE_POOL);
    out
}

/// A pooled rubble chunk.
#[derive(Component)]
pub(super) struct Rubble(usize);

pub(super) fn spawn_rubble(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    // A broken stone: an icosahedron, scaled unevenly per chunk. Rock's
    // albedo and roughness from the art bible (rock.lit).
    let mesh = meshes.add(Sphere::new(0.5).mesh().ico(0).expect("ico 0"));
    let material = materials.add(StandardMaterial {
        base_color: Color::linear_rgb(0.20, 0.16, 0.11),
        perceptual_roughness: 0.85,
        ..default()
    });
    for i in 0..RUBBLE_POOL {
        commands.spawn((
            DespawnOnExit(crate::live::ViewState::Ready),
            Rubble(i),
            Mesh3d(mesh.clone()),
            MeshMaterial3d(material.clone()),
            Transform::default(),
            Visibility::Hidden,
            // Small and moving: its shadow on itself only flickers.
            NotShadowReceiver,
        ));
    }
}

/// The view's fog at a past tick `t`, derived the way the view derives it
/// at the playhead: a seat's own frames, else the focus and layers, else
/// (no fog in this view) the fog it has now.
fn fog_then(
    replay: &Replay,
    fog: &FogView,
    seat: Option<&crate::seat::SeatFrames>,
    focus: Option<&crate::focus::Focus>,
    layers: Option<&crate::focus::Layers>,
    t: f32,
) -> FogView {
    match (seat, focus, layers) {
        (Some(frames), _, _) => frames.fog_view(t, fog.focus.unwrap_or(0)),
        (None, Some(focus), Some(layers)) => {
            crate::overlay_fog::fog_view_at(replay, t, *focus, layers)
        }
        _ => fog.clone(),
    }
}

/// Place the rubble for this tick, and a dust puff where each chunk first
/// hits the ground.
#[allow(clippy::too_many_arguments)]
pub(super) fn quake_rubble(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    focus: Option<Res<crate::focus::Focus>>,
    layers: Option<Res<crate::focus::Layers>>,
    seat: Option<Res<crate::seat::SeatFrames>>,
    mut buffer: ResMut<FxBuffer>,
    mut pool: Query<(&Rubble, &mut Transform, &mut Visibility)>,
) {
    let fog_at = |t: f32| {
        fog_then(
            &replay,
            &fog,
            seat.as_deref(),
            focus.as_deref(),
            layers.as_deref(),
            t,
        )
    };
    let chunks = rubble(&replay, &fog, &fog_at, pb.tick);
    for (slot, mut t, mut vis) in &mut pool {
        match chunks.get(slot.0) {
            Some(c) => {
                *t = Transform {
                    translation: c.at,
                    rotation: c.turn,
                    scale: c.size,
                };
                vis.set_if_neq(Visibility::Inherited);
            }
            None => {
                vis.set_if_neq(Visibility::Hidden);
            }
        }
    }
    // One puff where each chunk breaks out and one where it first lands.
    let dust = LinearRgba::rgb(0.62, 0.55, 0.45);
    let puffs = chunks.iter().flat_map(|c| {
        [(c, 3, Some(c.out)), (c, 0, c.hit)]
            .into_iter()
            .filter_map(|(c, first, puff)| puff.map(|(at, age)| (c, first, at, age)))
    });
    for (c, first, at, age) in puffs {
        if !(0.0..DUST_LIFE).contains(&age) {
            continue;
        }
        let u = age / DUST_LIFE;
        for k in first..first + 3u32 {
            let seed = c.seed.wrapping_mul(7).wrapping_add(k);
            let drift = Vec3::new(hash3(seed, 1, 1) - 0.5, 0.0, hash3(seed, 2, 2) - 0.5) * 10.0 * u;
            buffer.particles.push(
                Particle::new(
                    at + drift + Vec3::Y * (2.0 + 6.0 * u),
                    c.size.x * (1.6 + 2.4 * u),
                    dust.with_alpha(0.55 * (1.0 - u) * (1.0 - u)),
                    atlas::dust(u),
                )
                .spin(hash3(seed, 3, 3) * 6.0 + u),
            );
        }
    }
}

/// Seconds of the carrier's motion its cargo remembers, and the step.
pub const SWAY_WINDOW: f32 = 2.0;
const SWAY_DT: f32 = 1.0 / 60.0;
/// The pack's own swing: about 1.3 Hz, lightly damped.
const SWAY_HZ: f32 = 1.3;
const SWAY_DAMPING: f32 = 0.22;
/// The straps hold most of the swing: the share of a hanging load's.
const SWAY_FREEDOM: f32 = 0.04;
/// Recorded paths start and stop at full speed in one frame; the pack
/// feels the motion averaged over twice this many seconds, as legs would
/// take up a start.
const SWAY_EASE: f32 = 0.25;
/// The most it tips, radians (about 9 degrees).
const SWAY_MAX: f32 = 0.15;

/// The cargo's tip at world time `t`, radians, as rotations in the suit's
/// frame: x about its +X axis (positive swings the load back, as when the
/// carrier speeds up forward), y about its +Z (facing) axis. A damped
/// pendulum driven by the carrier's acceleration, from the map positions
/// `at(seconds)`, its facing `forward` and its +X axis `side` on the map. It
/// starts at rest `SWAY_WINDOW` seconds before `t` and steps at a fixed
/// `SWAY_DT`, so it is a function of `t` alone.
pub fn sway(at: impl Fn(f32) -> Option<Vec2>, forward: Vec2, side: Vec2, t: f32) -> Vec2 {
    let forward = forward.normalize_or(Vec2::Y);
    let side = side.normalize_or(Vec2::X);
    let n = (SWAY_WINDOW / SWAY_DT) as usize;
    let ease = (SWAY_EASE / SWAY_DT) as usize;
    let start = t - SWAY_WINDOW;
    // A trailing average: each point is the mean of the path over the
    // `2 * ease` steps up to it, so nothing after `t` is read.
    let Some(raw) = (0..=n + 1 + 2 * ease)
        .map(|i| at(start + (i as f32 - 1.0 - 2.0 * ease as f32) * SWAY_DT))
        .collect::<Option<Vec<_>>>()
    else {
        return Vec2::ZERO;
    };
    let width = (2 * ease + 1) as f32;
    let points: Vec<Vec2> = (0..=n + 1)
        .map(|i| raw[i..=i + 2 * ease].iter().sum::<Vec2>() / width)
        .collect();
    let w = std::f32::consts::TAU * SWAY_HZ;
    let mut angle = Vec2::ZERO;
    let mut rate = Vec2::ZERO;
    for i in 1..=n {
        let a = (points[i + 1] - 2.0 * points[i] + points[i - 1]) / (SWAY_DT * SWAY_DT);
        // The load lags its carrier: speeding up forward swings it back,
        // speeding up to one side swings it to the other.
        let drive = Vec2::new(a.dot(forward), -a.dot(side)) * SWAY_FREEDOM / GRAVITY;
        let accel = w * w * (drive - angle) - 2.0 * SWAY_DAMPING * w * rate;
        rate += accel * SWAY_DT;
        angle += rate * SWAY_DT;
    }
    angle.clamp(Vec2::splat(-SWAY_MAX), Vec2::splat(SWAY_MAX))
}

/// The turn a load takes for its sway, in the suit's frame. It hangs against
/// the pack, so it can tip away from the suit and roll, and not go into it.
fn tipped(sway: Vec2) -> Quat {
    Quat::from_rotation_x(sway.x.max(0.0)) * Quat::from_rotation_z(sway.y)
}

/// Tip each carrier's cargo by its sway, about the top of the load, after
/// the reach has placed it. The rack it sits on goes with it. A pose from
/// this frame's tick only.
#[allow(clippy::too_many_arguments)]
pub(super) fn cargo_sway(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    reaches: Res<super::bones::Reaches>,
    roots: Query<(), With<crate::art::iso_world::IsoAgent>>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
    cargo: Query<(Entity, &super::bones::CargoRest)>,
    racks: Query<(Entity, &super::bones::RackRest)>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let rate = tick_rate(&replay.episode);
    let agents: Vec<usize> = {
        let mut a: Vec<usize> = cargo.iter().map(|(_, c)| c.agent).collect();
        a.sort_unstable();
        a.dedup();
        a
    };
    for agent in agents {
        // A seat's teammate stands at a zone's center and jumps between
        // them: no motion to read, so no sway.
        let Some(seen) = frame.agents.get(agent) else {
            continue;
        };
        if seen.snap || seen.x.is_none() || fog.dimmed_agents.contains(&agent) {
            continue;
        }
        let parts: Vec<(Entity, Transform)> = cargo
            .iter()
            .filter(|(_, c)| c.agent == agent)
            .map(|(e, c)| (e, c.rest))
            .collect();
        let Some(chest_entity) = parents.get(parts[0].0).ok().map(|p| p.parent()) else {
            continue;
        };
        let Some((root, chest)) =
            super::bones::in_root(chest_entity, &parents, &transforms, &roots)
        else {
            continue;
        };
        let Ok(turned) = transforms.get(root).map(|t| t.rotation) else {
            continue;
        };
        let (heading, side) = (turned * Vec3::Z, turned * Vec3::X);
        // The recorded path, not the drawn one (that costs a hundred times
        // more and differs only near the station). A view that may not read
        // past the playhead holds each frame's position until the next.
        let ahead = crate::art::motion_plan::may_look_ahead(&fog);
        let at = |s: f32| {
            let tick = s * rate;
            if ahead {
                replay.agent_position(agent, tick)
            } else {
                let a = replay.try_frame(tick)?.agents.get(agent)?;
                Some(Vec2::new(a.x?, a.y?))
            }
        };
        let reach = reaches
            .0
            .get(agent)
            .copied()
            .flatten()
            .map_or(0.0, |r| r.weight);
        let tip = sway(
            at,
            Vec2::new(heading.x, heading.z),
            Vec2::new(side.x, side.z),
            pb.tick / rate,
        ) * (1.0 - reach);
        if tip == Vec2::ZERO {
            continue;
        }
        let turn = tipped(tip);
        let in_root: Vec<(Entity, Vec3, Quat)> = parts
            .iter()
            .filter_map(|(e, rest)| {
                let t = transforms.get(*e).ok()?;
                Some((*e, chest.transform_point3(t.translation), rest.rotation))
            })
            .collect();
        if in_root.is_empty() {
            continue;
        }
        let centroid = in_root.iter().map(|p| p.1).sum::<Vec3>() / in_root.len() as f32;
        let top = in_root.iter().map(|p| p.1.y).fold(f32::MIN, f32::max);
        let pivot = Vec3::new(centroid.x, top, centroid.z);
        let chest_turn = super::bones::rotation_of(&chest);
        let local_turn = chest_turn.inverse() * turn * chest_turn;
        let back = chest.inverse();
        for (entity, q, rest) in in_root {
            if let Ok(mut t) = transforms.get_mut(entity) {
                t.translation = back.transform_point3(pivot + turn * (q - pivot));
                t.rotation = local_turn * rest;
            }
        }
        for (entity, _) in racks.iter().filter(|(_, r)| r.agent == agent) {
            if let Ok(mut t) = transforms.get_mut(entity) {
                let q = chest.transform_point3(t.translation);
                t.translation = back.transform_point3(pivot + turn * (q - pivot));
                t.rotation = local_turn * t.rotation;
            }
        }
    }
}

/// Seconds a recoil lasts.
pub const RECOIL_SECONDS: f32 = 1.2;

/// The recoil `t` seconds after a hit of `strength` (1 for the repel that
/// drives a leviathan off): how far the body is shoved away from the hit,
/// in units of its size, and its stumble as a roll and a nose-up pitch,
/// radians. A shove that peaks after 0.14 s and a wobble that dies out.
pub fn recoil(t: f32, strength: f32) -> (f32, f32, f32) {
    if !(0.0..RECOIL_SECONDS).contains(&t) {
        return (0.0, 0.0, 0.0);
    }
    let s = t / 0.14;
    let shove = s * (1.0 - s).exp();
    let fade = (-t / 0.35).exp();
    let roll = 0.16 * fade * (std::f32::consts::TAU * 2.5 * t).sin();
    (
        0.6 * strength * shove,
        roll * strength,
        0.12 * strength * shove,
    )
}

/// A repel landing on a creature: when, how hard, and from where.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Hit {
    pub tick: u64,
    pub strength: f32,
    pub from: Vec2,
}

/// The repels that landed on creature `id` (at `at` on the map) within the
/// last `RECOIL_SECONDS` before `tick`, from the frames this view holds: a
/// scientist's successful repel next to it, a leviathan's repel count
/// rising, and the repel that drives a leviathan off. Only scientists the
/// view could see at the hit (`fog_at` gives the view's fog at a tick)
/// count, as repellers and as the side the shove comes from; a hit with no
/// visible scientist to come from is not drawn.
pub fn hits(
    replay: &Replay,
    fog_at: &dyn Fn(f32) -> FogView,
    id: u32,
    at: Vec2,
    tick: f32,
) -> Vec<Hit> {
    let mut out = Vec::new();
    if replay.frames.is_empty() || tick < 0.0 {
        return out;
    }
    let rate = tick_rate(&replay.episode);
    let span = (RECOIL_SECONDS * rate) as u64 + 1;
    let now = tick as u64;
    let last = replay.sample(tick).a;
    let recent = |t: u64| t <= now && now - t < span;
    let seen = |k: usize, t: u64| !fog_at(t as f32).dimmed_agents.contains(&k);
    let nearest = |frame: &crate::replay::Frame, t: u64| {
        let fog = fog_at(t as f32);
        frame
            .agents
            .iter()
            .enumerate()
            .filter(|(k, _)| !fog.dimmed_agents.contains(k))
            .filter_map(|(_, a)| Some(Vec2::new(a.x?, a.y?)))
            .min_by(|a, b| a.distance(at).total_cmp(&b.distance(at)))
    };
    for i in (1..=last).rev() {
        let (before, frame) = (&replay.frames[i - 1], &replay.frames[i]);
        if frame.tick + span < now {
            break;
        }
        for (k, agent) in frame.agents.iter().enumerate() {
            let (Some(x), Some(y), Some(when)) = (agent.x, agent.y, agent.last_tick) else {
                continue;
            };
            let from = Vec2::new(x, y);
            if agent.last.as_deref() == Some("repel")
                && agent.last_result.as_deref() == Some("success")
                && before.agents.get(k).and_then(|a| a.last_tick) != Some(when)
                && recent(when)
                && from.distance(at) < 80.0
                && !out.iter().any(|h: &Hit| h.tick == when && h.from == from)
                && seen(k, when)
            {
                out.push(Hit {
                    tick: when,
                    strength: 0.6,
                    from,
                });
            }
        }
        let points = |f: &crate::replay::Frame| {
            f.fauna
                .iter()
                .find(|f| f.id == id)
                .and_then(|f| f.repel_points)
        };
        if let (Some(old), Some(new)) = (points(before), points(frame))
            && new > old
            && recent(frame.tick)
            && let Some(from) = nearest(frame, frame.tick)
            // Frames are visited newest first. A later arrival must not
            // erase an earlier shove already visible during the response.
            && !out.iter().any(|h: &Hit| h.tick <= frame.tick && frame.tick - h.tick < 3)
        {
            out.push(Hit {
                tick: frame.tick,
                strength: 0.6,
                from,
            });
        }
        for event in &frame.events {
            let when = event.tick.unwrap_or(frame.tick);
            if event.kind.as_deref() == Some("leviathan_repelled")
                && event.fauna.as_ref().and_then(|f| f.fauna_id) == Some(id)
                && recent(when)
                && let Some(from) = nearest(before, when)
            {
                out.push(Hit {
                    tick: when,
                    strength: 1.0,
                    from,
                });
            }
        }
    }
    out.sort_by_key(|h| h.tick);
    out
}

/// Shove each creature that a repel just hit away from the scientist who
/// hit it, and stumble its body. Runs after the world has placed them this
/// frame and adds to that placement; a hidden creature is left alone.
#[allow(clippy::too_many_arguments)]
pub(super) fn fauna_recoil(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    history: Res<crate::art::beasts::FaunaHistory>,
    seat: Option<Res<crate::seat::SeatFrames>>,
    focus: Option<Res<crate::focus::Focus>>,
    layers: Option<Res<crate::focus::Layers>>,
    mut roots: Query<(&IsoFauna, &mut Transform, &Visibility), Without<IsoFaunaModel>>,
    mut models: Query<(&ChildOf, &mut Transform, &Visibility), With<IsoFaunaModel>>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let rate = tick_rate(&replay.episode);
    let ghosts = crate::art::iso_world::exit_ghosts(
        &history,
        &replay,
        &fog,
        pb.tick,
        crate::fauna::FAUNA_POOL,
        seat.is_some(),
    );
    let mut pushed = Vec::new();
    for (slot, mut t, vis) in &mut roots {
        if *vis == Visibility::Hidden {
            continue;
        }
        let fauna = frame.fauna.get(slot.index()).or_else(|| {
            ghosts
                .iter()
                .find(|g| g.slot == slot.index())
                .map(|g| &g.fauna)
        });
        let Some(f) = fauna.filter(|f| !fog.fauna_hidden(f.id)) else {
            continue;
        };
        let at = Vec2::new(f.x, f.y);
        let size = if f.kind == "leviathan" {
            12.0 * crate::art::iso_world::LEVIATHAN_SIZE
        } else {
            12.0
        };
        let mut shove = Vec3::ZERO;
        let (mut roll, mut pitch) = (0.0, 0.0);
        let fog_at = |t: f32| {
            fog_then(
                &replay,
                &fog,
                seat.as_deref(),
                focus.as_deref(),
                layers.as_deref(),
                t,
            )
        };
        for hit in hits(&replay, &fog_at, f.id, at, pb.tick) {
            let (d, r, p) = recoil((pb.tick - hit.tick as f32) / rate, hit.strength);
            let away = (at - hit.from).normalize_or(Vec2::X);
            shove += Vec3::new(away.x, 0.0, away.y) * d * size;
            roll += r;
            pitch += p;
        }
        if shove == Vec3::ZERO && roll == 0.0 {
            continue;
        }
        t.translation += shove;
        pushed.push((slot.index(), roll, pitch));
    }
    for (parent, mut t, vis) in &mut models {
        if *vis == Visibility::Hidden {
            continue;
        }
        let Ok((slot, _, _)) = roots.get(parent.parent()) else {
            continue;
        };
        if let Some((_, roll, pitch)) = pushed.iter().find(|p| p.0 == slot.index()) {
            t.rotation = t.rotation * Quat::from_rotation_z(*roll) * Quat::from_rotation_x(-pitch);
        }
    }
}

#[cfg(test)]
mod tests {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;
    use crate::overlay_fog::FogState;
    use crate::replay::{AgentFrame, FaunaFrame, Frame, Zone};

    fn quake_replay() -> ReplayRes {
        ReplayRes(
            crate::adapter::replay_from_recording(include_bytes!(
                "../../tests/art_fixtures/art_quake.thawrec"
            ))
            .unwrap(),
        )
    }

    #[test]
    fn a_chunk_falls_bounces_and_settles_on_the_ground() {
        let ground = 5.0;
        let seed = 7;
        let start = chunk_start(seed, Vec2::ZERO);
        let first = chunk_pose(seed, Vec2::ZERO, ground, ground, start.delay + DT).unwrap();
        assert!(first.hit.is_none());
        assert!(chunk_pose(seed, Vec2::ZERO, ground, ground, start.delay - 0.01).is_none());
        let rest = chunk_pose(seed, Vec2::ZERO, ground, ground, start.delay + 5.0).unwrap();
        let later = chunk_pose(seed, Vec2::ZERO, ground, ground, start.delay + 8.0).unwrap();
        assert_eq!(rest.at, later.at, "at rest it does not creep");
        assert!((rest.at.y - (ground + start.size.y * 0.5)).abs() < 1e-3);
        let (hit_at, age) = rest.hit.unwrap();
        assert!((age - 5.0).abs() < 2.0 && (hit_at.y - rest.at.y).abs() < 1e-3);
        assert!(
            rest.at.xz().distance(Vec2::ZERO) < 140.0,
            "lands near the zone"
        );
        // It sinks out of sight at the end of its life.
        assert!(chunk_pose(seed, Vec2::ZERO, ground, ground, start.delay + REST + SINK).is_none());
        let sinking = chunk_pose(
            seed,
            Vec2::ZERO,
            ground,
            ground,
            start.delay + REST + SINK * 0.9,
        );
        assert!(sinking.unwrap().at.y < rest.at.y - start.size.y * 0.5);
    }

    /// A rock that showed up in the air hung there at the top of its throw.
    #[test]
    fn a_chunk_breaks_out_of_the_ground_and_rises() {
        for seed in 0..200 {
            let start = chunk_start(seed, Vec2::ZERO);
            let at = |t: f32| chunk_pose(seed, Vec2::ZERO, 5.0, 5.0, start.delay + t).unwrap();
            let first = at(0.0);
            let reach = first.size.max_element() * 0.5;
            assert!(first.at.y + reach <= 5.0 + 1e-3, "{seed} starts in the air");
            assert!(at(0.05).at.y > first.at.y, "{seed} does not rise");
            let top = (0..200).map(|i| at(i as f32 * DT).at.y).fold(0.0, f32::max);
            assert!((8.0..25.0).contains(&top), "{seed} is thrown to {top}");
        }
    }

    #[test]
    fn a_chunk_thrown_across_a_slope_lands_on_the_far_ground() {
        for seed in 0..200 {
            let start = chunk_start(seed, Vec2::ZERO);
            for (from, ground) in [(0.0, 4.0), (4.0, 0.0)] {
                let at = |t: f32| chunk_pose(seed, Vec2::ZERO, from, ground, start.delay + t);
                let mut last = at(0.0).unwrap().at;
                for i in 1..1000 {
                    let now = at(i as f32 * 0.005).unwrap().at;
                    assert!(
                        now.distance(last) < 0.5,
                        "{seed} jumps from {last} to {now}"
                    );
                    last = now;
                }
                assert!(
                    (last.y - ground - start.size.y * 0.5).abs() < 1e-3,
                    "{seed}"
                );
            }
        }
    }

    #[test]
    fn a_chunk_moves_smoothly_between_steps() {
        let mut last: Option<Vec3> = None;
        for i in 0..2400 {
            let t = 0.7 + i as f32 / 1000.0;
            if let Some(p) = chunk_pose(3, Vec2::ZERO, 0.0, 0.0, t) {
                if let Some(q) = last {
                    // Under the speed of a falling chunk times the gap.
                    assert!(p.at.distance(q) < 0.1, "jump at {t}: {q} to {}", p.at);
                }
                last = Some(p.at);
            }
        }
    }

    #[test]
    fn rubble_needs_the_quake_zone_in_view_when_it_struck() {
        let replay = quake_replay();
        let quake = replay
            .frames
            .iter()
            .flat_map(|f| f.events.iter().map(move |e| (f.tick, e)))
            .find(|(_, e)| is_quake(e))
            .map(|(tick, e)| (e.tick.unwrap_or(tick), e.zones.clone()))
            .expect("the fixture has a quake");
        let struck = quake.0 as f32;
        let after = struck + 60.0;
        let open = FogView::default();
        let always = |_: f32| FogView::default();
        assert!(
            rubble(&replay, &open, &always, struck - 1.0).is_empty(),
            "not yet"
        );
        let all = rubble(&replay, &open, &always, after);
        assert_eq!(all.len(), CHUNKS_PER_ZONE as usize * quake.1.len());
        // A fog where the quake's first zone is in view from tick `from` on.
        let seen_from = |from: f32| {
            let zones = quake.1.clone();
            let ids: Vec<u32> = replay.map.zones.iter().map(|z| z.id).collect();
            move |t: f32| {
                let mut fog = FogView {
                    on: true,
                    focus: Some(0),
                    ..Default::default()
                };
                for id in &ids {
                    fog.zones.insert(*id, FogState::Remembered);
                }
                if t >= from {
                    fog.zones.insert(zones[0], FogState::InView);
                }
                fog
            }
        };
        let walked_in = seen_from(struck + 30.0);
        assert!(
            rubble(&replay, &walked_in(after), &walked_in, after).is_empty(),
            "in view only after the quake: never seen"
        );
        let watched = seen_from(struck - 100.0);
        assert_eq!(
            rubble(&replay, &watched(after), &watched, after).len(),
            CHUNKS_PER_ZONE as usize,
            "seen striking: its rubble stays, in view now or not"
        );
        let left = |t: f32| {
            if t <= struck {
                watched(t)
            } else {
                walked_in(struck)
            }
        };
        assert_eq!(
            rubble(&replay, &left(after), &left, after).len(),
            CHUNKS_PER_ZONE as usize
        );
    }

    /// The systems hold no state: a seek away and back, forward or
    /// backward, places the rubble and its dust exactly as a fresh view.
    #[test]
    fn a_seek_lands_on_the_same_rubble() {
        let replay = quake_replay();
        let quake = replay
            .frames
            .iter()
            .flat_map(|f| f.events.iter().map(move |e| (f.tick, e)))
            .find(|(_, e)| is_quake(e))
            .map(|(tick, e)| e.tick.unwrap_or(tick))
            .unwrap() as f32;
        let mut world = World::new();
        world.insert_resource(replay);
        world.insert_resource(Playback {
            tick: quake + 90.0,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(FxBuffer::default());
        for i in 0..RUBBLE_POOL {
            world.spawn((Rubble(i), Transform::default(), Visibility::Hidden));
        }
        let look = |world: &mut World, tick: f32| {
            world.resource_mut::<Playback>().tick = tick;
            world.resource_mut::<FxBuffer>().particles.clear();
            world.run_system_once(quake_rubble).unwrap();
            let mut out: Vec<u32> = world
                .query::<(&Rubble, &Transform, &Visibility)>()
                .iter(world)
                .flat_map(|(r, t, v)| {
                    let shown = (*v != Visibility::Hidden) as u32;
                    let mut row = vec![r.0 as u32, shown];
                    row.extend(t.to_matrix().to_cols_array().map(f32::to_bits));
                    row
                })
                .collect();
            for p in &world.resource::<FxBuffer>().particles {
                out.extend([p.pos.x, p.pos.y, p.pos.z, p.size.x, p.color.alpha].map(f32::to_bits));
            }
            out
        };
        let fresh = look(&mut world, quake + 90.0);
        assert!(
            world.resource::<FxBuffer>().particles.len() > 3,
            "dust where chunks landed"
        );
        look(&mut world, quake + 400.0);
        look(&mut world, quake + 3.0);
        assert_eq!(
            look(&mut world, quake + 90.0),
            fresh,
            "back from both sides"
        );
    }

    #[test]
    fn cargo_sways_back_when_the_carrier_sets_off_and_settles() {
        // At rest until t = 1, then walking north at 90 units a second (the
        // recorded scientists' pace).
        let walk = |s: f32| Some(Vec2::new(0.0, 90.0 * (s - 1.0).max(0.0)));
        let still = sway(walk, Vec2::Y, Vec2::X, 0.9);
        assert_eq!(still, Vec2::ZERO);
        let setting_off = sway(walk, Vec2::Y, Vec2::X, 1.3);
        assert!(setting_off.x > 0.01, "tips back: {setting_off}");
        assert!(setting_off.y.abs() < 1e-4, "no roll walking straight");
        let cruising = sway(walk, Vec2::Y, Vec2::X, 3.5);
        assert!(cruising.length() < setting_off.length() * 0.3, "{cruising}");
        // Speeding off to its +X side swings it the other way, never past
        // the limit.
        let turn = |s: f32| Some(Vec2::new(300.0 * (s - 1.0).max(0.0).powi(2), 0.0));
        let out = sway(turn, Vec2::Y, Vec2::X, 1.6);
        assert!(out.y < 0.0 && out.y >= -SWAY_MAX, "{out}");
        // No positions, no sway.
        assert_eq!(sway(|_| None, Vec2::Y, Vec2::X, 2.0), Vec2::ZERO);
    }

    /// Slowing down used to swing the tubs' feet forward, through the pack.
    #[test]
    fn a_swaying_load_stays_out_of_the_pack() {
        use crate::art::iso_world::cargo_slot;
        let slots = [0, 1, 2, 3].map(|slot| cargo_slot(1, slot));
        let middle = slots.iter().sum::<Vec3>() / 4.0;
        let top = slots.iter().map(|p| p.y).fold(f32::MIN, f32::max);
        let pivot = Vec3::new(middle.x, top, middle.z);
        for pitch in [-SWAY_MAX, -0.05, 0.0, 0.05, SWAY_MAX] {
            for roll in [-SWAY_MAX, 0.0, SWAY_MAX] {
                let turn = tipped(Vec2::new(pitch, roll));
                for slot in slots {
                    for x in [-0.15, 0.15] {
                        let foot = slot + Vec3::new(x, -0.175, 0.1025);
                        let at = pivot + turn * (foot - pivot);
                        assert!(at.z < foot.z + 0.016, "{pitch} {roll}: {foot} to {at}");
                    }
                }
            }
        }
        assert!(tipped(Vec2::X * 0.1).angle_between(Quat::IDENTITY) > 0.09);
    }

    #[test]
    fn a_recoil_peaks_early_and_dies_out() {
        assert_eq!(recoil(-0.1, 1.0), (0.0, 0.0, 0.0));
        assert_eq!(recoil(RECOIL_SECONDS, 1.0), (0.0, 0.0, 0.0));
        let peak = recoil(0.14, 1.0).0;
        assert!(peak > recoil(0.05, 1.0).0 && peak > recoil(0.4, 1.0).0);
        assert!(recoil(1.1, 1.0).0 < 0.02 * peak && recoil(1.1, 1.0).1.abs() < 0.01);
        assert!(recoil(0.14, 0.6).0 < peak);
    }

    #[test]
    fn a_repel_hits_only_a_creature_near_the_scientist() {
        let mut replay = Replay::default();
        replay.map.zones.push(Zone {
            id: 0,
            name: "z".into(),
            x: 0.0,
            y: 0.0,
            is_outpost: true,
            terrain: None,
        });
        let scientist = AgentFrame {
            x: Some(0.0),
            y: Some(0.0),
            ..default()
        };
        let stalker = |x: f32| FaunaFrame {
            id: 5,
            kind: "stalker".into(),
            x,
            y: 0.0,
            ..default()
        };
        let mut repelled = scientist.clone();
        repelled.last = Some("repel".into());
        repelled.last_result = Some("success".into());
        repelled.last_tick = Some(100);
        replay.frames = vec![
            Frame {
                tick: 99,
                agents: vec![scientist],
                fauna: vec![stalker(30.0)],
                ..default()
            },
            Frame {
                tick: 100,
                agents: vec![repelled],
                fauna: vec![stalker(30.0)],
                ..default()
            },
        ];
        let open = FogView::default();
        let near = hits(&replay, &|_| open.clone(), 5, Vec2::new(30.0, 0.0), 110.0);
        assert_eq!(near.len(), 1);
        assert_eq!((near[0].tick, near[0].from), (100, Vec2::ZERO));
        let at = Vec2::new(30.0, 0.0);
        let far = Vec2::new(300.0, 0.0);
        assert!(
            hits(&replay, &|_| open.clone(), 5, far, 110.0).is_empty(),
            "too far"
        );
        assert!(
            hits(&replay, &|_| open.clone(), 5, at, 99.0).is_empty(),
            "not yet"
        );
        assert!(
            hits(&replay, &|_| open.clone(), 5, at, 200.0).is_empty(),
            "over"
        );
        // A focused view that cannot see the scientist sees no repel, and
        // takes no direction from where that scientist stands.
        let mut hidden = FogView {
            on: true,
            focus: Some(1),
            ..Default::default()
        };
        hidden.dimmed_agents.insert(0);
        assert!(
            hits(&replay, &|_| hidden.clone(), 5, at, 110.0).is_empty(),
            "hidden repeller"
        );
        replay.frames[1].fauna[0].kind = "leviathan".into();
        replay.frames[0].fauna[0].repel_points = Some(0);
        replay.frames[1].fauna[0].repel_points = Some(1);
        replay.frames[1].agents[0].last = None;
        assert_eq!(
            hits(&replay, &|_| open.clone(), 5, at, 110.0).len(),
            1,
            "a count rise"
        );
        assert!(
            hits(&replay, &|_| hidden.clone(), 5, at, 110.0).is_empty(),
            "from nowhere seen"
        );
        let mut second = replay.frames[1].clone();
        second.tick = 102;
        second.fauna[0].repel_points = Some(2);
        replay.frames.push(second);
        let paired = hits(&replay, &|_| open.clone(), 5, at, 110.0);
        assert_eq!(
            paired.iter().map(|h| h.tick).collect::<Vec<_>>(),
            [100, 102]
        );
        replay.frames.pop();
        // Hidden at the hit and seen a moment later: still not drawn. The
        // fog that counts is the one at the hit's tick.
        replay.frames[1].agents[0].last = Some("repel".into());
        replay.frames[1].fauna[0].repel_points = Some(0);
        let came_into_view = |t: f32| {
            if t <= 100.0 {
                hidden.clone()
            } else {
                open.clone()
            }
        };
        assert!(
            hits(&replay, &came_into_view, 5, at, 110.0).is_empty(),
            "seen too late"
        );
        let left_view = |t: f32| {
            if t <= 100.0 {
                open.clone()
            } else {
                hidden.clone()
            }
        };
        assert_eq!(
            hits(&replay, &left_view, 5, at, 110.0).len(),
            1,
            "seen at the hit"
        );
    }

    /// A replay where scientist 0 stands still, walks north from tick 120
    /// to 200 at the recorded pace, and stands again.
    fn walk_replay() -> ReplayRes {
        let mut replay = Replay::default();
        for tick in (0..=400u64).step_by(2) {
            let y = 1.5 * (tick.clamp(120, 200) - 120) as f32;
            replay.frames.push(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(y),
                    ..default()
                }],
                ..default()
            });
        }
        ReplayRes(replay)
    }

    /// Cargo sway reads only the tick: a still carrier after a swaying one
    /// is upright, and a seek back lands on the same tilt.
    #[test]
    fn a_seek_lands_on_the_same_cargo_sway() {
        use crate::art::iso_world::IsoAgent;
        use crate::fx::bones::{CargoRest, Reaches, rest_cargo};

        let mut world = World::new();
        world.insert_resource(walk_replay());
        world.insert_resource(Playback {
            tick: 0.0,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(Reaches::default());
        let root = world
            .spawn((IsoAgent::for_test(0), Transform::default()))
            .id();
        let chest = world
            .spawn((Transform::from_xyz(0.0, 10.0, 0.0), ChildOf(root)))
            .id();
        for x in [-1.0, 1.0] {
            let part = Transform::from_xyz(x, 1.0, -2.0);
            world.spawn((
                CargoRest {
                    agent: 0,
                    slot: 0,
                    rest: part,
                },
                part,
                ChildOf(chest),
            ));
        }
        let look = |world: &mut World, tick: f32| {
            world.resource_mut::<Playback>().tick = tick;
            world.run_system_once(rest_cargo).unwrap();
            world.run_system_once(cargo_sway).unwrap();
            world
                .query::<(&CargoRest, &Transform)>()
                .iter(world)
                .flat_map(|(_, t)| t.to_matrix().to_cols_array().map(f32::to_bits))
                .collect::<Vec<u32>>()
        };
        let still = look(&mut world, 390.0);
        let moving = look(&mut world, 135.0);
        assert_ne!(moving, still, "it sways while setting off");
        assert_eq!(look(&mut world, 390.0), still, "upright again");
        let upright: Vec<u32> = world
            .query::<&CargoRest>()
            .iter(&world)
            .flat_map(|c| c.rest.to_matrix().to_cols_array().map(f32::to_bits))
            .collect();
        assert_eq!(still, upright, "a still carrier's cargo sits at rest");
        look(&mut world, 60.0);
        assert_eq!(look(&mut world, 135.0), moving, "back to the same tilt");
    }

    /// The recoil adds to the placement the world writes each frame; with
    /// that placement put back, a seek lands on the same pose as a fresh
    /// view.
    #[test]
    fn a_seek_lands_on_the_same_recoil() {
        let mut replay = Replay::default();
        let stalker = FaunaFrame {
            id: 5,
            kind: "stalker".into(),
            x: 30.0,
            y: 0.0,
            ..default()
        };
        for tick in (90..=300u64).step_by(2) {
            let repelled = tick >= 100;
            replay.frames.push(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    last: repelled.then(|| "repel".into()),
                    last_result: repelled.then(|| "success".into()),
                    last_tick: repelled.then_some(100),
                    ..default()
                }],
                fauna: vec![stalker.clone()],
                ..default()
            });
        }
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick: 0.0,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(crate::art::beasts::FaunaHistory::default());
        let placed = Vec3::new(30.0, 0.0, 0.0);
        let root = world
            .spawn((
                IsoFauna::for_test(0),
                Transform::from_translation(placed),
                Visibility::Inherited,
            ))
            .id();
        world.spawn((
            IsoFaunaModel::for_test("stalker"),
            Transform::default(),
            Visibility::Inherited,
            ChildOf(root),
        ));
        let look = |world: &mut World, tick: f32| {
            // What update_world writes each frame before the recoil.
            for mut t in world
                .query_filtered::<&mut Transform, With<IsoFauna>>()
                .iter_mut(world)
            {
                t.translation = placed;
            }
            for mut t in world
                .query_filtered::<&mut Transform, With<IsoFaunaModel>>()
                .iter_mut(world)
            {
                t.rotation = Quat::IDENTITY;
            }
            world.resource_mut::<Playback>().tick = tick;
            world.run_system_once(fauna_recoil).unwrap();
            world
                .query::<&Transform>()
                .iter(world)
                .flat_map(|t| t.to_matrix().to_cols_array().map(f32::to_bits))
                .collect::<Vec<u32>>()
        };
        let hit = look(&mut world, 108.0);
        let calm = look(&mut world, 250.0);
        assert_ne!(hit, calm, "a repel shoves it");
        let root_at = world.get::<Transform>(root).unwrap().translation;
        assert_eq!(root_at, placed, "the shove is over by 250");
        look(&mut world, 104.0);
        assert_eq!(look(&mut world, 108.0), hit, "back to the same shove");
        // Shoved away from the scientist at the origin.
        look(&mut world, 108.0);
        assert!(world.get::<Transform>(root).unwrap().translation.x > placed.x);
    }
}
