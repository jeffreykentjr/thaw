//! Where a scientist's boots are drawn: planted on the ground through a step
//! and carried through the air between steps.
//!
//! The clips move the feet round a body that stands still, so on their own
//! they agree with the ground only while the body travels in a straight line
//! at the clip's own speed over flat ground. This module keeps the feet's
//! place on the map instead:
//!
//! - `steps` runs the last moments of the drawn body path. A boot that comes
//!   down stays on that spot until its clip lifts it, or until the body has
//!   turned or moved too far from it, and then it takes a step. The run
//!   starts from the last time the suit stood still long enough to have both
//!   feet under it (`SETTLED`), so a pose is a function of the replay and the
//!   tick alone.
//! - `place_feet` puts each boot there after the clips have posed the suit:
//!   its sole on the drawn ground and along its slope, the pelvis low enough
//!   for both legs to reach, a kneeling knee on the ground, and each leg bent
//!   to meet its boot.

use std::collections::HashMap;

use bevy::math::Affine3A;
use bevy::prelude::*;

use crate::art::iso_world::{ClipMemo, IsoAgent, SCIENTIST_SHELL_SCALE, rig_layers};
use crate::art::regions::Region;
use crate::art::scientist_clips::{Clip, Layer, sample_time};
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};

use super::bones::{in_root, rotation_of, turned, two_bone};

/// A suit whose body and clips have not moved for this many seconds has
/// taken its last step and settled exactly onto its place.
const SETTLED: f32 = 0.6;
/// A suit on the move for longer than this has its steps run from an even
/// multiple of it instead: each stride forgets the one before.
const LONGEST: f32 = 4.0;
/// Steps are decided on a fixed grid of this many seconds.
const GRID: f32 = 1.0 / 120.0;
/// Seconds a boot takes to come free of its place once its clip lifts it.
const RELEASE: f32 = 0.06;
/// Seconds a step on the spot takes.
const STEP: f32 = 0.08;
/// How much of a step's own time ahead of the body it lands.
const LEAD: f32 = 0.8;
/// How high such a step lifts the boot. Lengths here are in suit meters,
/// which the suit's drawn scale turns into world units.
const STEP_LIFT: f32 = 0.09;
/// How much higher than in its clip a boot is carried: some clips skim the
/// ground with it, and the kneeling ones drag its toe.
const CARRY_LIFT: f32 = 0.035;
/// A standing boot steps once it is this far from its place under the body,
/// or turned this far from the body's facing.
const STRAY: f32 = 0.12;
const STRAY_TURN: f32 = 0.5;
/// Once the body is still, a boot further off than this makes one more step.
const LOOSE: f32 = 0.03;
const LOOSE_TURN: f32 = 0.08;
/// How long the body must be still before that step, in seconds.
const QUIET: f32 = 0.05;
/// The rest of the way a still boot settles at this speed, too slow to see.
const SETTLE_SPEED: f32 = 0.3;
/// A leg cannot trail its hip further than this.
const REACH: f32 = 0.58;
/// The seconds over which a boot's weight comes on or off the ground.
const WEIGHT: f32 = 0.02;

/// The middle of the ball of the foot in the left foot bone's frame: x to
/// the outside, y along the boot, z down through the sole.
const BALL: Vec3 = Vec3::new(0.14, 0.11, 0.023);
/// The points of a boot that can touch the ground: the sole's corners, the
/// toe cap and the instep.
const TOUCH: [Vec3; 12] = [
    Vec3::new(0.06, -0.05, 0.023),
    Vec3::new(0.22, -0.05, 0.023),
    Vec3::new(0.06, 0.17, 0.023),
    Vec3::new(0.22, 0.17, 0.023),
    Vec3::new(0.14, 0.19, 0.015),
    Vec3::new(0.14, 0.18, -0.02),
    Vec3::new(0.14, 0.08, -0.05),
    // Upper edge of the toe box, measured in the foot bone's frame.
    // On a bent knee the upper can bear the weight.
    Vec3::new(0.133, 0.154, -0.089),
    Vec3::new(0.163, 0.172, -0.080),
    Vec3::new(0.159, 0.181, -0.065),
    Vec3::new(0.186, 0.156, -0.086),
    Vec3::new(0.204, 0.136, -0.086),
];
/// The heel and toe of the sole, for its slope.
const HEEL: f32 = -0.05;
const TOE: f32 = 0.17;
/// The length of the shin, from the knee to the foot bone.
const SHIN: f32 = 0.511;
/// How high a kneeling knee's joint rides over the ground.
const KNEE: f32 = 0.055;
/// The furthest the pelvis comes down for a boot that is out of reach, for a
/// suit at its place and for one on the move, whose stance is over at once.
const DROP: f32 = 0.14;
const GAIT_DROP: f32 = 0.08;
/// The furthest a trailing boot rolls up onto its toe, radians.
const ROLL: f32 = 1.0;
/// The steepest ground a sole lies along, as a slope.
const STEEPEST: f32 = 0.6;

/// Where a clip wants one foot at one moment, relative to the body.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Want {
    /// The ball of the foot: x to the suit's left, y ahead.
    ball: Vec2,
    /// The boot's turn from the body's facing, radians.
    turn: f32,
    /// Where the clip itself has the ball, which for a run is further ahead
    /// as it lands (`RUN_SHORT`).
    clip: Vec2,
    /// How much of the pose holds this foot on the ground, 0 to 1.
    down: f32,
}

/// The drawn body at one moment, and where its clips want its feet.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Body {
    at: Vec2,
    /// The facing, as the turn about the vertical from +z.
    facing: f32,
    feet: [Want; 2],
    /// How much of the pose is a walk or a run, and how much a kneel.
    gait: f32,
    kneel: f32,
}

impl Body {
    /// Whether the body has not moved since `before`.
    fn rests_from(&self, before: &Body) -> bool {
        self.at.distance_squared(before.at) < 1e-6
            && wrap(self.facing - before.facing).abs() < 1e-4
            && (0..2).all(|f| {
                let (a, b) = (self.feet[f], before.feet[f]);
                a.ball.distance_squared(b.ball) < 1e-8 && (a.turn - b.turn).abs() < 1e-4
            })
    }

    /// A point relative to the body, on the map.
    fn on_map(&self, p: Vec2, scale: f32) -> Vec2 {
        let (sin, cos) = self.facing.sin_cos();
        self.at + (Vec2::new(cos, -sin) * p.x + Vec2::new(sin, cos) * p.y) * scale
    }
}

/// One boot in the run of steps.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Boot {
    /// On the ground at a place on the map, for this many seconds.
    Planted { at: Vec2, facing: f32, held: f32 },
    /// In the air: how far its last place was from where the clip wants it.
    Free {
        off: Vec2,
        turn: f32,
        for_: f32,
        step: bool,
    },
}

/// How to draw one boot.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Placed {
    /// The ball of the foot on the map.
    ball: Vec2,
    /// How much of the drawn pose's own offset from its table to keep.
    loose: f32,
    /// The turn about the vertical to add to the clip's boot.
    turn: f32,
    /// How much of the boot's weight is on the ground.
    weight: f32,
    /// Extra lift of a step, in suit meters.
    lift: f32,
}

fn smooth(x: f32) -> f32 {
    let x = x.clamp(0.0, 1.0);
    x * x * (3.0 - 2.0 * x)
}

/// An angle in -pi to pi.
fn wrap(a: f32) -> f32 {
    use std::f32::consts::{PI, TAU};
    (a + PI).rem_euclid(TAU) - PI
}

/// The boots after the drawn body went through `path`, whose moments are
/// `GRID` seconds apart but for the last, `last` seconds after the one
/// before. `scale` is world units to a suit meter.
fn steps(path: &[Body], last: f32, scale: f32) -> [Placed; 2] {
    let Some(first) = path.first() else {
        return [Placed {
            ball: Vec2::ZERO,
            loose: 1.0,
            turn: 0.0,
            weight: 0.0,
            lift: 0.0,
        }; 2];
    };
    let wanted = |b: &Body, f: usize| b.on_map(b.feet[f].ball, scale);
    let mut boots = [0, 1].map(|f| Boot::Planted {
        at: wanted(first, f),
        facing: first.facing + first.feet[f].turn,
        held: WEIGHT,
    });
    let mut still = 0.0;
    let mut leads = (Vec2::ZERO, 0.0);
    for i in 1..path.len() {
        let ends = i + 1 == path.len();
        let dt = if ends { last } else { GRID };
        let (before, body) = (&path[i - 1], &path[i]);
        let moved = (0..2)
            .map(|f| wanted(before, f).distance(wanted(body, f)))
            .fold(0.0, f32::max);
        still = if moved > 0.2 * scale * dt.max(1e-4) {
            0.0
        } else {
            still + dt
        };
        for boot in &mut boots {
            match boot {
                Boot::Planted { held, .. } => *held += dt,
                Boot::Free { for_, .. } => *for_ += dt,
            }
        }
        // Between two grid times nothing is decided, so the pose moves
        // smoothly from one to the next.
        if ends {
            break;
        }
        // A step lands where the body will be over it, not where it was.
        let lead = {
            let ahead = (STEP * LEAD / dt.max(1e-4)) * (1.0 - body.gait);
            let on = (body.at - before.at) * ahead;
            (
                on.clamp_length_max(2.0 * STRAY * scale),
                (wrap(body.facing - before.facing) * ahead).clamp(-STRAY_TURN, STRAY_TURN),
            )
        };
        leads = lead;
        // The boot further from its place goes first.
        let stray = |boot: &Boot, f: usize| match *boot {
            Boot::Planted { at, facing, .. } => (
                at.distance(wanted(body, f) + lead.0) / scale,
                wrap(facing - body.facing - body.feet[f].turn - lead.1).abs(),
            ),
            Boot::Free { .. } => (0.0, 0.0),
        };
        let score = |f: usize| {
            let (off, turn) = stray(&boots[f], f);
            off / STRAY + turn / STRAY_TURN
        };
        let order = if score(1) > score(0) { [1, 0] } else { [0, 1] };
        for f in order {
            let want = body.feet[f];
            let goal = wanted(body, f);
            let (off, turn) = stray(&boots[f], f);
            // One boot at a time, the one further from its place.
            let other_down = f == order[0]
                && matches!(boots[1 - f], Boot::Planted { held, .. } if held > WEIGHT);
            match &mut boots[f] {
                Boot::Planted { at, facing, .. } => {
                    let walking = body.gait > 0.5;
                    let trails = {
                        let hip = body.on_map(Vec2::new(want.ball.x, 0.12), scale);
                        at.distance(hip) / scale > REACH
                    };
                    let lifted = want.down < 0.5;
                    let steps = if walking {
                        trails || turn > 1.5 * STRAY_TURN
                    } else if body.kneel > 0.5 {
                        other_down && (off > 1.5 * STRAY || turn > STRAY_TURN)
                    } else {
                        let far = off > STRAY || turn > STRAY_TURN;
                        let loose = off > LOOSE || turn > LOOSE_TURN;
                        trails || other_down && (far || loose && still > QUIET)
                    };
                    if lifted || steps {
                        boots[f] = Boot::Free {
                            off: *at - goal,
                            turn: wrap(*facing - body.facing - want.turn),
                            for_: 0.0,
                            step: !lifted,
                        };
                    } else if !walking && still > QUIET {
                        let most = SETTLE_SPEED * GRID;
                        *at += (goal - *at).clamp_length_max(most * scale);
                        *facing -= wrap(*facing - body.facing - want.turn).clamp(-most, most);
                    }
                }
                Boot::Free { for_, step, .. } => {
                    let over = *for_ >= if *step { STEP } else { RELEASE };
                    if over && want.down >= 0.5 {
                        boots[f] = Boot::Planted {
                            at: goal + lead.0,
                            facing: body.facing + want.turn + lead.1,
                            held: 0.0,
                        };
                    }
                }
            }
        }
    }
    let body = &path[path.len() - 1];
    [0, 1].map(|f| match boots[f] {
        Boot::Planted { at, facing, held } => Placed {
            ball: at,
            loose: 0.0,
            turn: wrap(facing - body.facing - body.feet[f].turn),
            weight: smooth(held / WEIGHT),
            lift: CARRY_LIFT * (1.0 - smooth(held / WEIGHT)),
        },
        Boot::Free {
            off,
            turn,
            for_,
            step,
        } => {
            let u = for_ / if step { STEP } else { RELEASE };
            let gone = smooth(u);
            let (on, round) = leads;
            Placed {
                ball: wanted(body, f) + off * (1.0 - gone) + on * gone,
                loose: gone,
                turn: turn * (1.0 - gone) + round * gone,
                weight: 1.0 - smooth(for_ / WEIGHT),
                lift: if step {
                    STEP_LIFT * (std::f32::consts::PI * u.clamp(0.0, 1.0)).sin()
                } else {
                    CARRY_LIFT * smooth(for_ / WEIGHT)
                },
            }
        }
    })
}

/// Where `clip` wants the left and right foot at `phase` of its length, 0
/// to 1. Checked against the clips themselves in the tests.
fn track(clip: Clip, phase: f32) -> [Want; 2] {
    let want = |x: f32, y: f32, turn: f32, down: bool| Want {
        ball: Vec2::new(x, y),
        clip: Vec2::new(x, y),
        turn,
        down: f32::from(u8::from(down)),
    };
    let keyed = |keys: &[(f32, f32, f32)]| {
        let i = keys
            .partition_point(|k| k.0 <= phase)
            .clamp(1, keys.len() - 1);
        let (a, b) = (keys[i - 1], keys[i]);
        let u = ((phase - a.0) / (b.0 - a.0)).clamp(0.0, 1.0);
        Vec2::new(a.1 + (b.1 - a.1) * u, a.2 + (b.2 - a.2) * u)
    };
    match clip {
        Clip::Walk | Clip::CarryWalk | Clip::Run => {
            let run = clip == Clip::Run;
            let (sweep, down): (&[f32; 33], _) = if run {
                (&RUN_SWEEP, RUN_DOWN)
            } else {
                (&WALK_SWEEP, WALK_DOWN)
            };
            [0.0, 0.5].map(|half: f32| {
                let p = (phase + half).rem_euclid(1.0);
                let at = p * 32.0;
                let i = (at as usize).min(31);
                let y = sweep[i] + (sweep[i + 1] - sweep[i]) * (at - i as f32);
                let side = if half == 0.0 { 1.0 } else { -1.0 };
                let mut foot = want(side * 0.25, y, 0.0, (down.0..down.1).contains(&p));
                if run && p < down.1 {
                    foot.ball.y -= RUN_SHORT;
                } else if run {
                    foot.ball.y -= RUN_SHORT * smooth((p - 0.8) / 0.2);
                }
                foot
            })
        }
        Clip::Punch => [
            want(0.195, 0.340, -0.12, true),
            want(-0.287, -0.255, -1.03, true),
        ],
        Clip::PickUp => [
            want(0.343, 0.347, -0.10, true),
            want(-0.427, -0.231, KNEEL_TURN, true),
        ],
        Clip::KneelDown | Clip::KneelUp | Clip::KneelWork => {
            let (keys, down): (&[(f32, f32, f32)], _) = match clip {
                Clip::KneelDown => (&DOWN_RIGHT, !(0.1..0.62).contains(&phase)),
                Clip::KneelUp => (&UP_RIGHT, !(0.45..0.97).contains(&phase)),
                _ => (&WORK_RIGHT, true),
            };
            let right = keyed(keys);
            [
                want(0.343, 0.347, -0.10, true),
                want(right.x, right.y, KNEEL_TURN, down),
            ]
        }
        // The rest stand with their feet together.
        _ => [
            want(0.261, 0.172, 0.0, true),
            want(-0.261, 0.172, 0.0, true),
        ],
    }
}

/// The kneeling clips swing the right foot over onto its toes. Its turn is
/// taken as held through that, since the boot passes the vertical.
const KNEEL_TURN: f32 = -0.76;
/// The part of a cycle, from the left foot furthest forward, that the left
/// foot is on the ground.
const WALK_DOWN: (f32, f32) = (0.04, 0.47);
const RUN_DOWN: (f32, f32) = (0.045, 0.25);
/// The run clip reaches further ahead than a planted foot is passed over in
/// one stance at the stride the suit covers, so its boot lands this much
/// nearer the body.
const RUN_SHORT: f32 = 0.05;
/// How far ahead the ball of the left foot is through a walk and a run.
const WALK_SWEEP: [f32; 33] = [
    0.539, 0.521, 0.472, 0.421, 0.372, 0.322, 0.270, 0.216, 0.159, 0.099, 0.035, -0.032, -0.103,
    -0.214, -0.305, -0.362, -0.405, -0.429, -0.438, -0.434, -0.410, -0.355, -0.280, -0.195, -0.109,
    -0.018, 0.086, 0.199, 0.316, 0.434, 0.521, 0.536, 0.539,
];
const RUN_SWEEP: [f32; 33] = [
    0.710, 0.524, 0.340, 0.161, -0.016, -0.189, -0.366, -0.549, -0.656, -0.679, -0.682, -0.694,
    -0.718, -0.748, -0.777, -0.800, -0.810, -0.700, -0.505, -0.302, -0.100, 0.094, 0.265, 0.400,
    0.505, 0.594, 0.646, 0.676, 0.693, 0.703, 0.708, 0.710, 0.710,
];
// Measured toe position at rest in the kneeling pose.
const KNEEL_X: f32 = -318.0 / 1000.0;
/// The right foot's ball through the kneeling clips: phase, x and y.
const DOWN_RIGHT: [(f32, f32, f32); 8] = [
    (0.0, -0.427, -0.231),
    (0.125, -0.420, -0.240),
    (0.25, -0.387, -0.303),
    (0.375, -0.341, -0.448),
    (0.438, -0.332, -0.511),
    (0.5, -0.328, -0.554),
    (0.562, -0.326, -0.572),
    (1.0, KNEEL_X, -0.572),
];
const WORK_RIGHT: [(f32, f32, f32); 2] = [(0.0, KNEEL_X, -0.572), (1.0, KNEEL_X, -0.572)];
const UP_RIGHT: [(f32, f32, f32); 9] = [
    (0.0, KNEEL_X, -0.572),
    (0.45, -0.320, -0.572),
    (0.5, -0.322, -0.553),
    (0.571, -0.322, -0.491),
    (0.643, -0.331, -0.405),
    (0.714, -0.351, -0.326),
    (0.786, -0.373, -0.275),
    (0.857, -0.392, -0.246),
    (1.0, -0.415, -0.224),
];

/// What a blend of clips wants of the feet at one moment.
fn wanted(layers: &[Layer], phase: impl Fn(&Layer) -> f32) -> ([Want; 2], f32, f32) {
    let mut feet = [Want::default(); 2];
    let (mut gait, mut kneel) = (0.0, 0.0);
    for layer in layers {
        let w = layer.weight;
        for (sum, one) in feet.iter_mut().zip(track(layer.clip, phase(layer))) {
            sum.ball += one.ball * w;
            sum.clip += one.clip * w;
            sum.turn += one.turn * w;
            sum.down += one.down * w;
        }
        match layer.clip {
            Clip::Walk | Clip::CarryWalk | Clip::Run => gait += w,
            Clip::KneelDown | Clip::KneelUp | Clip::KneelWork => kneel += w,
            _ => {}
        }
    }
    (feet, gait, kneel)
}

/// The bodies already worked out, by scientist and grid step, and the clip
/// states behind them. Only a cache: it is emptied by whatever `BodyKey`
/// says could change them, and loses what a new frame could change.
#[derive(Default)]
pub struct Bodies {
    key: Option<BodyKey>,
    revision: u64,
    seen: usize,
    bodies: HashMap<(usize, i64), Option<Body>>,
    clips: ClipMemo,
}

#[derive(PartialEq)]
struct BodyKey {
    model: (u64, u64, Option<u64>),
    fog: u64,
    layout: u64,
}

impl Bodies {
    fn sync(&mut self, replay: &Replay, fog: &FogView, grid: f32) {
        let ahead = crate::art::motion_plan::may_look_ahead(fog);
        self.clips.sync_drawn(replay, fog);
        let key = BodyKey {
            model: (
                replay.generation,
                replay.rewinds,
                replay.frames.first().map(|f| f.tick),
            ),
            fog: crate::art::avoidance::fog_key(fog),
            layout: crate::art::station_layout::revision(replay),
        };
        if self.key.as_ref() != Some(&key) || replay.frames.len() < self.seen {
            self.key = Some(key);
            self.bodies.clear();
        } else if replay.revision != self.revision {
            let stable = crate::art::locomotion::stable_tick(replay, self.seen, ahead);
            self.bodies.retain(|(_, i), _| (*i as f32) * grid < stable);
        }
        if self.bodies.len() > 1 << 14 {
            self.bodies.clear();
        }
        self.revision = replay.revision;
        self.seen = replay.frames.len();
    }
}

/// What the drawn body reads besides the replay.
struct View<'a> {
    fog: &'a FogView,
    ego: crate::ego::EgoInputs<'a>,
    ahead: bool,
    durations: [f32; Clip::ALL.len()],
}

/// Scientist `agent`'s drawn body at `tick`.
fn body_at(
    replay: &Replay,
    view: &View,
    clips: &mut ClipMemo,
    agent: usize,
    tick: f32,
) -> Option<Body> {
    let at = replay.agent_position(agent, tick)?;
    let at = crate::agents::visual_position(replay, view.fog, agent, tick, at);
    let heading = crate::ego::body_heading(replay, view.ego, agent, tick, view.ahead);
    let layers = rig_layers(replay, tick, agent, view.ahead, clips);
    let seconds = tick / replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let (feet, gait, kneel) = wanted(&layers, |layer| {
        let duration = view.durations[layer.clip.index()];
        let time = sample_time(layer.phase, duration, seconds, agent, |_| {
            clips.cycle(replay, agent, tick)
        });
        time / duration
    });
    Some(Body {
        at,
        facing: heading.x.atan2(heading.y),
        feet,
        gait,
        kneel,
    })
}

/// The bones of one suit's stance.
#[derive(Component, Clone, Copy, Debug, PartialEq, Eq)]
pub enum Limb {
    Pelvis,
    Thigh(usize),
    Shin(usize),
    Foot(usize),
}

impl Limb {
    fn from_name(name: &str) -> Option<Self> {
        Some(match name.rsplit([':', '|']).next().unwrap_or(name) {
            "Body" => Limb::Pelvis,
            "UpperLeg.L" => Limb::Thigh(0),
            "UpperLeg.R" => Limb::Thigh(1),
            "LowerLeg.L" => Limb::Shin(0),
            "LowerLeg.R" => Limb::Shin(1),
            "Foot.L" => Limb::Foot(0),
            "Foot.R" => Limb::Foot(1),
            _ => return None,
        })
    }
}

/// A suit's stance, kept on its root once its scene has spawned: the shell
/// that leans with its work, the pelvis, and each leg's thigh, shin and foot.
#[derive(Component, Clone, Copy, Debug)]
pub struct Stance {
    shell: Entity,
    pelvis: Entity,
    legs: [[Entity; 3]; 2],
}

/// Tag each suit's legs, and gather them on its root.
#[allow(clippy::type_complexity)]
pub(super) fn find_legs(
    mut commands: Commands,
    named: Query<(Entity, &Name), Added<Name>>,
    limbs: Query<(Entity, &Limb)>,
    parents: Query<&ChildOf>,
    roots: Query<Entity, With<IsoAgent>>,
    stances: Query<(Entity, &Stance)>,
) {
    let mut tagged = false;
    for (entity, name) in &named {
        if let Some(limb) = Limb::from_name(name.as_str())
            && parents.iter_ancestors(entity).any(|a| roots.contains(a))
        {
            commands.entity(entity).insert(limb);
            tagged = true;
        }
    }
    for (root, stance) in &stances {
        if limbs.get(stance.pelvis).is_err() {
            commands.entity(root).remove::<Stance>();
        }
    }
    if tagged || limbs.is_empty() || roots.iter().len() == stances.iter().len() {
        return;
    }
    for root in &roots {
        if stances.contains(root) {
            continue;
        }
        let own = |want: Limb| {
            limbs
                .iter()
                .filter(|(_, l)| **l == want)
                .map(|(e, _)| e)
                .find(|e| parents.iter_ancestors(*e).any(|a| a == root))
        };
        let leg = |f| {
            Some([
                own(Limb::Thigh(f))?,
                own(Limb::Shin(f))?,
                own(Limb::Foot(f))?,
            ])
        };
        let (Some(pelvis), Some(left), Some(right)) = (own(Limb::Pelvis), leg(0), leg(1)) else {
            continue;
        };
        let Some(shell) = parents
            .iter_ancestors(pelvis)
            .find(|a| parents.get(*a).is_ok_and(|p| p.parent() == root))
        else {
            continue;
        };
        commands.entity(root).insert(Stance {
            shell,
            pelvis,
            legs: [left, right],
        });
    }
}

/// A boot's points and the ground under them, about the ball of the foot.
struct Sole {
    /// The boot's turn as drawn, along the ground's slope.
    turn: Quat,
    /// The ball of the foot in the world.
    ball: Vec3,
}

/// Lay a boot turned `turn` (in the world) on the ground with the ball of
/// its foot over `at` and its lowest point `clear` over the ground.
fn lay(
    turn: Quat,
    side: f32,
    at: Vec2,
    clear: f32,
    weight: f32,
    scale: f32,
    ground: &impl Fn(Vec2) -> f32,
) -> Sole {
    let mirror = Vec3::new(side, 1.0, 1.0);
    // The boot's length on the map, whichever way its toe points.
    let toe = turn * Vec3::Y;
    let across = turn * Vec3::X;
    let across = Vec2::new(across.x, across.z).normalize_or(Vec2::X);
    let along = Vec2::new(-across.y, across.x);
    let along = if along.dot(Vec2::new(toe.x, toe.z)) < 0.0 {
        -along
    } else {
        along
    };
    let (back, front) = ((HEEL - BALL.y) * scale, (TOE - BALL.y) * scale);
    let half = 0.08 * scale;
    let heights = [
        ground(at + along * back),
        ground(at + along * front),
        ground(at - across * half),
        ground(at + across * half),
    ];
    let pitch = ((heights[1] - heights[0]) / (front - back)).clamp(-STEEPEST, STEEPEST);
    let roll = ((heights[3] - heights[2]) / (2.0 * half)).clamp(-STEEPEST, STEEPEST);
    let up = Vec3::new(
        -(along.x * pitch + across.x * roll),
        1.0,
        -(along.y * pitch + across.y * roll),
    )
    .normalize();
    let slope = Quat::IDENTITY.slerp(Quat::from_rotation_arc(Vec3::Y, up), weight);
    let turn = slope * turn;
    let mut height = f32::NEG_INFINITY;
    for p in TOUCH {
        let r = turn * ((p - BALL) * mirror) * scale;
        height = height.max(ground(at + Vec2::new(r.x, r.z)) - r.y);
    }
    Sole {
        turn,
        ball: Vec3::new(at.x, height + clear, at.y),
    }
}

/// Set every drawn suit's boots down where its steps put them.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub(super) fn place_feet(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    anchors: Option<Res<super::station::StationAnchors>>,
    clips: Res<Assets<AnimationClip>>,
    rigs: Query<&crate::art::iso_world::RigAnimation>,
    suits: Query<(Entity, &IsoAgent, &Stance, &Visibility)>,
    roots: Query<(), With<IsoAgent>>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
    mut memo: Local<Bodies>,
) {
    let Some(rig) = rigs.iter().next() else {
        return;
    };
    let hz = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let grid = (GRID * hz).max(1e-3);
    let ahead = crate::art::motion_plan::may_look_ahead(&fog);
    let view = View {
        fog: &fog,
        ego: crate::ego::EgoInputs {
            fog: Some(&fog),
            anchors: anchors.as_deref(),
        },
        ahead,
        durations: Clip::ALL.map(|c| {
            clips
                .get(rig.clip(c))
                .map_or(1.0, |a| a.duration().max(0.01))
        }),
    };
    memo.sync(&replay, &fog, grid);
    let known: Vec<Region> = crate::art::presentation::known_resource_regions(&replay, &fog);
    let ground = |p: Vec2| crate::art::iso_surface::visible_ground_height(p, &known, &replay);
    for (root, agent, stance, visibility) in &suits {
        if *visibility == Visibility::Hidden {
            continue;
        }
        let k = agent.index();
        let Some(shown) = crate::art::presence::shown(&replay, k, pb.tick) else {
            continue;
        };
        let tick = shown.tick;
        let Ok(root_at) = transforms.get(root).copied() else {
            continue;
        };
        let scale = root_at.scale.x * SCIENTIST_SHELL_SCALE;
        let floor = (tick / grid).floor() as i64;
        let appeared = crate::art::presence::since(&replay, k, tick).min(tick);
        let block = (LONGEST / GRID) as i64;
        let first = ((appeared / grid).ceil() as i64).max((floor.div_euclid(block) - 1) * block);
        let mut path: Vec<Body> = Vec::with_capacity(256);
        let Bodies { bodies, clips, .. } = &mut *memo;
        let mut still = 0.0;
        for i in (first..=floor).rev() {
            let Some(body) = *bodies
                .entry((k, i))
                .or_insert_with(|| body_at(&replay, &view, clips, k, i as f32 * grid))
            else {
                break;
            };
            still = match path.last() {
                Some(newer) if newer.rests_from(&body) => still + GRID,
                _ => 0.0,
            };
            path.push(body);
            if still >= SETTLED {
                break;
            }
        }
        path.reverse();
        let last = (tick - floor as f32 * grid) / hz;
        let Some(now) = body_at(&replay, &view, clips, k, tick) else {
            continue;
        };
        path.push(now);
        let placed = steps(&path, last, scale);
        pose_legs(
            root,
            root_at.compute_affine(),
            stance,
            &now,
            &placed,
            scale,
            &roots,
            &parents,
            &mut transforms,
            &ground,
        );
    }
}

/// Move one suit's pelvis, legs and boots from their clip pose to `placed`.
#[allow(clippy::too_many_arguments)]
fn pose_legs(
    root: Entity,
    root_at: Affine3A,
    stance: &Stance,
    body: &Body,
    placed: &[Placed; 2],
    scale: f32,
    roots: &Query<(), With<IsoAgent>>,
    parents: &Query<&ChildOf>,
    transforms: &mut Query<&mut Transform>,
    ground: &impl Fn(Vec2) -> f32,
) {
    let world = |e: Entity, transforms: &Query<&mut Transform>| {
        in_root(e, parents, transforms, roots)
            .filter(|(r, _)| *r == root)
            .map(|(_, m)| root_at * m)
    };
    let Ok(lean) = transforms.get(stance.shell).map(|t| t.rotation) else {
        return;
    };
    let (_, facing, origin) = root_at.to_scale_rotation_translation();
    // The suit leans about its feet, which stay flat on the ground.
    let upright = facing * lean.inverse() * facing.inverse();
    let mut goals = [(Vec3::ZERO, Quat::IDENTITY); 2];
    for f in 0..2 {
        let Some(m) = world(stance.legs[f][2], transforms) else {
            return;
        };
        let side = if f == 0 { 1.0 } else { -1.0 };
        let mirror = Vec3::new(side, 1.0, 1.0);
        let turn = (upright * rotation_of(&m)).normalize();
        let foot = origin + upright * (Vec3::from(m.translation) - origin);
        let ball = foot + turn * (BALL * mirror) * scale;
        let posed = body.on_map(body.feet[f].clip, scale);
        let place = placed[f];
        let at = place.ball + (ball.xz() - posed) * place.loose;
        // How far the clip holds the boot over the flat ground it was made on.
        let low = TOUCH
            .iter()
            .map(|p| (foot + turn * (*p * mirror) * scale).y - origin.y)
            .fold(f32::INFINITY, f32::min)
            .max(0.0);
        let sole = lay(
            Quat::from_rotation_y(place.turn) * turn,
            side,
            at,
            low * (1.0 - place.weight) + place.lift * scale,
            place.weight.max(1.0 - smooth(low / (0.15 * scale))),
            scale,
            ground,
        );
        goals[f] = (sole.ball - sole.turn * (BALL * mirror) * scale, sole.turn);
    }
    let mut legs = [[Vec3::ZERO; 3]; 2];
    for f in 0..2 {
        let (Some(thigh), Some(shin)) = (
            world(stance.legs[f][0], transforms),
            world(stance.legs[f][1], transforms),
        ) else {
            return;
        };
        let knee = Vec3::from(shin.translation);
        legs[f] = [
            thigh.translation.into(),
            knee,
            knee + rotation_of(&shin) * Vec3::Y * SHIN * scale,
        ];
    }
    // The pelvis comes down until each boot with weight on it is in reach.
    // Past that much the boot rolls up onto its toe instead.
    let most = (DROP + (GAIT_DROP - DROP) * body.gait) * scale;
    let mut drop = 0.0f32;
    for f in 0..2 {
        let [hip, knee, ankle] = legs[f];
        let reach = (hip.distance(knee) + knee.distance(ankle)) * 0.998;
        let needs = |foot: Vec3| {
            let away = foot.xz().distance(hip.xz()).min(reach);
            (foot.y + (reach * reach - away * away).sqrt() - hip.y).min(0.0)
        };
        let side = if f == 0 { 1.0 } else { -1.0 };
        let (foot, turn) = goals[f];
        let ball = foot + turn * (BALL * Vec3::new(side, 1.0, 1.0)) * scale;
        let across = (turn * Vec3::X).normalize();
        let mirror = Vec3::new(side, 1.0, 1.0);
        // How far a boot turned so, with its ball here, clears the ground.
        let clears = |turn: Quat| {
            TOUCH
                .iter()
                .map(|p| ball + turn * ((*p - BALL) * mirror) * scale)
                .map(|p| p.y - ground(p.xz()))
                .fold(f32::INFINITY, f32::min)
        };
        let mut flat = None;
        for step in 0..=10 {
            // Rolling onto the toe lifts the ball rather than sink the toe.
            let (turn, up) = if step == 0 {
                (turn, 0.0)
            } else {
                let flat = *flat.get_or_insert_with(|| clears(turn));
                let turn = Quat::from_axis_angle(across, ROLL * step as f32 / 10.0) * turn;
                (turn, flat - clears(turn))
            };
            let foot = ball + Vec3::Y * up - turn * (BALL * mirror) * scale;
            goals[f] = (foot, turn);
            if needs(foot) >= -most {
                break;
            }
        }
        drop = drop.min(needs(goals[f].0).max(-most) * placed[f].weight);
    }
    // A knee that carries a kneeling suit rests on the ground under it.
    for f in 0..2 {
        let [hip, knee, ankle] = legs[f];
        let bent = |shift: f32| {
            let hip = hip + Vec3::Y * shift;
            let knee = knee + Vec3::Y * shift;
            let (first, _) = two_bone(hip, knee, ankle + Vec3::Y * shift, goals[f].0);
            hip + first * (knee - hip)
        };
        let clip = (knee.y - origin.y) / scale;
        let kneels = 1.0 - smooth((clip - 0.06) / 0.14);
        for _ in 0..3 {
            let at = bent(drop);
            let gap = at.y - ground(at.xz()) - KNEE * scale;
            drop -= if gap > 0.0 { gap * kneels } else { gap };
        }
    }
    if let Ok(parent) = parents.get(stance.pelvis)
        && let Some(frame) = world(parent.parent(), transforms)
        && let Ok(mut pelvis) = transforms.get_mut(stance.pelvis)
    {
        pelvis.translation += frame.inverse().transform_vector3(Vec3::Y * drop);
    }
    let back = root_at.inverse();
    for f in 0..2 {
        let [thigh, shin, foot] = stance.legs[f];
        let (goal, turn) = goals[f];
        let (Some((_, m_thigh)), Some((_, m_shin))) = (
            in_root(thigh, parents, transforms, roots),
            in_root(shin, parents, transforms, roots),
        ) else {
            continue;
        };
        let hip = Vec3::from(m_thigh.translation);
        let knee = Vec3::from(m_shin.translation);
        let ankle = knee + rotation_of(&m_shin) * Vec3::Y * SHIN * SCIENTIST_SHELL_SCALE;
        let to = back.transform_point3(goal);
        let (first, second) = two_bone(hip, knee, ankle, to);
        // The knee turns out part of the way with a boot planted askew.
        let askew = Quat::from_axis_angle(
            (hip - to).normalize_or(Vec3::Y),
            placed[f].turn.clamp(-1.0, 1.0) * 0.5,
        );
        let first = askew * first;
        let second = askew * second * askew.inverse();
        let reached = {
            let knee_now = hip + first * (knee - hip);
            knee_now + second * (first * (ankle - knee))
        };
        if let Ok(mut t) = transforms.get_mut(thigh) {
            t.rotation = turned(t.rotation, &m_thigh, first);
        }
        let after = Affine3A::from_rotation_translation(first * rotation_of(&m_shin), knee);
        if let Ok(mut t) = transforms.get_mut(shin) {
            t.rotation = turned(t.rotation, &after, second);
        }
        // The boot stays on the end of its leg.
        let Some(frame) = parents
            .get(foot)
            .ok()
            .and_then(|p| world(p.parent(), transforms))
        else {
            continue;
        };
        if let Ok(mut t) = transforms.get_mut(foot) {
            t.translation = frame
                .inverse()
                .transform_point3(root_at.transform_point3(reached));
            t.rotation = (rotation_of(&frame).inverse() * turn).normalize();
        }
    }
}

#[cfg(all(test, not(target_arch = "wasm32")))]
#[path = "footing_tests.rs"]
mod tests;
