//! Procedural bone offsets for the action beats, bent on top of the
//! replay-timed clip pose: the arms press into processing and the right arm
//! thrusts a repel. Gathering and depositing have library clips (a kneel
//! and a set-down, `art::scientist_clips`); a gather only bends the back
//! further over the work.
//! The offsets run after the animation system has written the clip pose
//! each frame and are a function of the beat's progress, so they are stable
//! under pause and seek like the rest of the beat.

use bevy::math::Affine3A;
use bevy::prelude::*;

use crate::art::iso_world::IsoAgent;

use super::beats::BeatKind;
use super::clearance::{SuitBody, clear_suit};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Bone {
    Torso,
    UpperArmL,
    UpperArmR,
    LowerArmL,
    LowerArmR,
    WristL,
    WristR,
    UpperLegL,
    UpperLegR,
    LowerLegL,
    LowerLegR,
}

impl Bone {
    fn from_name(name: &str) -> Option<Self> {
        // glTF node names can carry an exporter prefix; match the tail.
        let tail = name.rsplit([':', '|']).next().unwrap_or(name);
        Some(match tail {
            "Torso" => Bone::Torso,
            "UpperArm.L" => Bone::UpperArmL,
            "UpperArm.R" => Bone::UpperArmR,
            "LowerArm.L" => Bone::LowerArmL,
            "LowerArm.R" => Bone::LowerArmR,
            "Wrist.L" => Bone::WristL,
            "Wrist.R" => Bone::WristR,
            "UpperLeg.L" => Bone::UpperLegL,
            "UpperLeg.R" => Bone::UpperLegR,
            "LowerLeg.L" => Bone::LowerLegL,
            "LowerLeg.R" => Bone::LowerLegR,
            _ => return None,
        })
    }
}

/// A rig bone of scientist `agent` that beats may bend.
#[derive(Component, Clone, Copy, Debug)]
pub struct BeatBone {
    agent: usize,
    bone: Bone,
}

#[cfg(test)]
impl BeatBone {
    pub(crate) fn for_test(agent: usize, bone: Bone) -> Self {
        BeatBone { agent, bone }
    }
}

/// World seconds over which a pose eases when an action starts, ends or is
/// cut short.
pub const EASE_SECONDS: f32 = 0.15;
/// The moments looked at over those seconds, now first.
pub const EASE_STEPS: usize = 8;

/// The beat a scientist's pose plays at each of the last moments, with its
/// progress. Their mean is drawn, so a gesture that is dropped or replaced
/// lets go smoothly, and the pose is still a function of the tick alone.
pub type Gestures = [Option<(BeatKind, f32)>; EASE_STEPS];

/// Each scientist's gestures this frame, written by `beats::play_beats`.
#[derive(Resource, Default)]
pub struct BeatPoses(pub Vec<Gestures>);

/// The bend of `bone` averaged over the last moments.
pub fn eased_bend(gestures: &Gestures, bone: Bone) -> f32 {
    let sum: f32 = gestures
        .iter()
        .flatten()
        .map(|&(kind, u)| bend(kind, bone, u))
        .sum();
    sum / EASE_STEPS as f32
}

/// Each scientist's work reach this frame, written by `beats::play_beats`
/// and solved onto the arms by `reach_arms`.
#[derive(Resource, Default)]
pub struct Reaches(pub Vec<Option<Reach>>);

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Reach {
    pub kind: BeatKind,
    /// The work point in world space.
    pub target: Vec3,
    /// How far the hands have gone from the clip pose to the work, 0 to 1
    /// (`motion_plan::reach_weight`).
    pub weight: f32,
    /// Which pack slot travels to the wrist, and how far it has gone.
    pub cargo: Option<(usize, f32)>,
    /// How far the right hand is raised over the work, suit meters.
    pub lift: f32,
}

/// A carried canister's mount on scientist `agent`'s chest, as
/// `mount_cargo_on_spine` placed it: the transform the deposit reach moves
/// it from and back to. The rack it sits in stays on the back.
#[derive(Component, Clone, Copy, Debug)]
pub struct CargoRest {
    pub agent: usize,
    pub slot: usize,
    pub rest: Transform,
}

/// The way from a cargo part's mount to the front of its crate, which rests
/// against the pack. A new piece grows out from there, rather than in the
/// air behind the pack.
#[derive(Component, Clone, Copy, Debug)]
pub struct CargoSeat(pub Vec3);

/// A bar of the rack the canisters sit in, on scientist `agent`'s chest.
#[derive(Component, Clone, Copy, Debug)]
pub struct RackRest {
    pub agent: usize,
    pub rest: Transform,
}

/// Where each posing scientist's beat lands this frame, with its kind and
/// the tick its action resolved, written by `beats::play_beats`. Only the
/// clip's motion log (`devtools`) reads it, to measure the hand against the work.
#[derive(Resource, Default)]
pub struct BeatTargets(pub Vec<Option<(BeatKind, u64, Vec3)>>);

/// Each resting scientist's breath this frame: the phase in seconds, how
/// far the breath has blended in since the suit came to rest, and whether
/// the suit is exhausted. Written by `idle_poses`.
#[derive(Resource, Default)]
pub struct IdlePoses(pub Vec<Option<Breath>>);

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Breath {
    pub phase: f32,
    pub weight: f32,
    pub exhausted: bool,
}

/// How long a breath takes to blend in once a suit comes to rest.
const BREATH_BLEND: f32 = 0.2;
/// How far back to look for when a suit came to rest, in frames.
const REST_LOOKBACK: usize = 240;

/// The breath of every scientist at rest, from the replay: the shared
/// scientist rig's idle clip barely moves (its largest swing is about 4
/// degrees), so a waiting suit read as a statue. The phase runs on the
/// replay clock and the blend from the first recorded frame of the rest,
/// so the pose at a tick does not depend on playback history.
pub(super) fn idle_poses(
    replay: Res<crate::replay::ReplayRes>,
    pb: Res<crate::playback::Playback>,
    clock: Res<super::FxClock>,
    mut idle: ResMut<IdlePoses>,
) {
    let count = replay.episode.agent_count;
    idle.0.clear();
    idle.0.resize(count, None);
    if replay.frames.is_empty() {
        return;
    }
    let tick = pb.tick.max(0.0) as u64;
    let a = replay.sample(pb.tick).a;
    let frames = &replay.frames[..=a];
    for (k, slot) in idle.0.iter_mut().enumerate() {
        let rest = |f: &crate::replay::Frame| {
            f.agents
                .get(k)
                .and_then(|s| crate::art::iso_world::resting(s, f.tick))
        };
        let Some(exhausted) = frames[a]
            .agents
            .get(k)
            .and_then(|s| crate::art::iso_world::resting(s, tick))
        else {
            continue;
        };
        let since = frames
            .iter()
            .rev()
            .take(REST_LOOKBACK)
            .take_while(|f| rest(f).is_some())
            .last()
            .map_or(tick, |f| f.tick);
        let rested = (pb.tick - since as f32) / clock.rate;
        *slot = Some(Breath {
            phase: clock.t + k as f32 * 0.9,
            weight: (rested / BREATH_BLEND).clamp(0.0, 1.0),
            exhausted,
        });
    }
}

/// The breath's bend of `bone`, in radians about the suit's left-right
/// axis: a slow rise and fall of the chest with the arms swinging a little
/// behind it, slower and with a forward slump when exhausted.
pub fn breathe(breath: Breath, bone: Bone) -> f32 {
    let period = if breath.exhausted { 4.5 } else { 3.4 };
    let w = std::f32::consts::TAU * breath.phase / period;
    let angle = match bone {
        Bone::Torso => 0.05 * w.sin() + if breath.exhausted { 0.14 } else { 0.0 },
        Bone::UpperArmL => 0.08 * (w + 0.9).sin(),
        Bone::UpperArmR => 0.08 * (w + 1.3).sin(),
        _ => 0.0,
    };
    angle * breath.weight
}

/// Tag the bones of each suit once its scene has spawned.
#[allow(clippy::type_complexity)]
pub(super) fn tag_bones(
    mut commands: Commands,
    named: Query<(Entity, &Name), (Added<Name>, Without<BeatBone>)>,
    parents: Query<&ChildOf>,
    agents: Query<&IsoAgent>,
) {
    for (entity, name) in &named {
        let Some(bone) = Bone::from_name(name.as_str()) else {
            continue;
        };
        let owner = parents
            .iter_ancestors(entity)
            .find_map(|ancestor| agents.get(ancestor).ok());
        if let Some(agent) = owner {
            commands.entity(entity).insert(BeatBone {
                agent: agent.index(),
                bone,
            });
        }
    }
}

/// The bend envelope over a beat: builds through the anticipation, peaks
/// at the impact, holds, then settles to zero.
fn envelope(u: f32) -> f32 {
    let u = u.clamp(0.0, 1.0);
    if u < 0.32 {
        let a = u / 0.32;
        a * a * (3.0 - 2.0 * a)
    } else if u < 0.55 {
        1.0
    } else {
        let a = (u - 0.55) / 0.45;
        1.0 - a * a * (3.0 - 2.0 * a)
    }
}

/// The bend of `bone` for a beat of `kind` at progress `u`: a rotation in
/// radians about the suit's own left-right axis, positive tipping the top
/// of the bone forward. Before the impact the arms draw back; after it they
/// carry through.
pub fn bend(kind: BeatKind, bone: Bone, u: f32) -> f32 {
    let w = envelope(u);
    let strike = ((u - 0.22) / 0.12).clamp(0.0, 1.0);
    let through = -0.4 + 1.4 * strike * strike * (3.0 - 2.0 * strike);
    let angle = match (kind, bone) {
        // Gather and Deposit play the kneel and set-down clips. A gather also
        // bends the back over the work, which leaves the knee and feet down.
        (BeatKind::Gather, Bone::Torso) => 0.5,
        (BeatKind::Process, Bone::Torso) => 0.15,
        (BeatKind::Process, Bone::UpperArmL | Bone::UpperArmR) => -0.6,
        // A right-arm thrust at the animal.
        (BeatKind::Repel, Bone::Torso) => -0.12,
        (BeatKind::Repel, Bone::UpperArmR) => -1.4 * through,
        (BeatKind::Repel, Bone::LowerArmR) => -0.3,
        _ => 0.0,
    };
    angle * w
}

/// Bend the tagged bones after the clip pose is written. The clip rewrites
/// every animated bone each frame, so nothing accumulates. The bend axis is
/// the suit's own left-right axis (the root's local X), carried into each
/// bone's parent frame through this frame's clip rotations of the bones
/// between it and the suit root. Nothing reads a propagated transform from
/// an earlier frame, so the pose at a tick does not depend on how many
/// frames ran before it (a capture's warm-up, a pause).
#[allow(clippy::type_complexity)]
pub(super) fn pose_bones(
    poses: Res<BeatPoses>,
    idle: Res<IdlePoses>,
    roots: Query<(), With<IsoAgent>>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
    tagged: Query<(Entity, &BeatBone)>,
) {
    if poses.0.iter().flatten().all(Option::is_none) && idle.0.iter().all(Option::is_none) {
        return;
    }
    let bones: Vec<(Entity, BeatBone)> = tagged.iter().map(|(e, b)| (e, *b)).collect();
    let mut bends = Vec::with_capacity(bones.len());
    for (entity, bone) in &bones {
        let beat = poses
            .0
            .get(bone.agent)
            .map_or(0.0, |gestures| eased_bend(gestures, bone.bone));
        let breath = idle
            .0
            .get(bone.agent)
            .copied()
            .flatten()
            .map_or(0.0, |b| breathe(b, bone.bone));
        let angle = beat + breath;
        if angle == 0.0 {
            continue;
        }
        // The parent frame relative to the suit root, from the clip pose:
        // every rotation here is read before any bend is applied.
        let mut parent = Quat::IDENTITY;
        for ancestor in parents.iter_ancestors(*entity) {
            if roots.get(ancestor).is_ok() {
                break;
            }
            if let Ok(t) = transforms.get(ancestor) {
                parent = t.rotation * parent;
            }
        }
        let axis = (parent.inverse() * Vec3::X).normalize_or_zero();
        if axis != Vec3::ZERO {
            bends.push((*entity, Quat::from_axis_angle(axis, angle)));
        }
    }
    for (entity, turn) in bends {
        if let Ok(mut t) = transforms.get_mut(entity) {
            t.rotation = turn * t.rotation;
        }
    }
}

/// The rotations, in the suit root's frame, that bend a two-bone arm with
/// its shoulder at `s`, elbow at `e` and wrist at `w` so the wrist lands on
/// `t`: the first turns the upper arm about the shoulder, the second the
/// forearm about the new elbow. The elbow stays in the plane it bends in
/// now (straight down when the arm is straight). A target out of reach
/// gets the straight arm pointing at it; one too close, the folded arm.
pub fn two_bone(s: Vec3, e: Vec3, w: Vec3, t: Vec3) -> (Quat, Quat) {
    let (upper, fore) = (e - s, w - e);
    let (l1, l2) = (upper.length(), fore.length());
    if l1 < 1e-5 || l2 < 1e-5 {
        return (Quat::IDENTITY, Quat::IDENTITY);
    }
    let to = t - s;
    let dir = to.try_normalize().unwrap_or(upper / l1);
    let d = to
        .length()
        .clamp((l1 - l2).abs() + 1e-4, (l1 + l2) * 0.9995);
    let along = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d);
    let out = (l1 * l1 - along * along).max(0.0).sqrt();
    let bend = upper - dir * upper.dot(dir);
    let pole = bend
        .try_normalize()
        .or_else(|| (Vec3::NEG_Y - dir * dir.y).try_normalize())
        .unwrap_or_else(|| dir.any_orthonormal_vector());
    let elbow = s + dir * along + pole * out;
    let first = Quat::from_rotation_arc(upper / l1, (elbow - s) / l1);
    let wrist = s + first * (w - s);
    let second = match (
        (wrist - elbow).try_normalize(),
        (s + dir * d - elbow).try_normalize(),
    ) {
        (Some(from), Some(to)) => Quat::from_rotation_arc(from, to),
        _ => Quat::IDENTITY,
    };
    (first, second)
}

/// A bone's transform in its suit root's frame, from this frame's local
/// transforms only (never a propagated one), and that root.
pub(super) fn in_root(
    entity: Entity,
    parents: &Query<&ChildOf>,
    transforms: &Query<&mut Transform>,
    roots: &Query<(), With<IsoAgent>>,
) -> Option<(Entity, Affine3A)> {
    let mut m = transforms.get(entity).ok()?.compute_affine();
    for ancestor in parents.iter_ancestors(entity) {
        if roots.get(ancestor).is_ok() {
            return Some((ancestor, m));
        }
        m = transforms.get(ancestor).ok()?.compute_affine() * m;
    }
    None
}

pub(super) fn rotation_of(m: &Affine3A) -> Quat {
    m.to_scale_rotation_translation().1
}

/// Turn the bone whose frame in the root is `m` by `turn` (a rotation in
/// the root's frame about the bone's own origin): its new local rotation.
pub(super) fn turned(local: Quat, m: &Affine3A, turn: Quat) -> Quat {
    let parent = rotation_of(m) * local.inverse();
    (parent.inverse() * turn * parent * local).normalize()
}

/// Bend each reaching scientist's arms onto its work after the clip and
/// the beat bends are posed: an analytic two-bone solve per arm on the
/// upper arm and forearm, with the wrist as the end. The hands go from the
/// clip's wrist toward the work by the reach weight, so the reach eases in
/// and out with the beat and the clip pose is untouched outside it. A
/// gather and a deposit use both hands a shoulder apart, a process the
/// right. A deposit carries the cargo from the chest to the right wrist.
/// Like `pose_bones`, it reads only this frame's local transforms.
#[allow(clippy::type_complexity)]
pub(super) fn reach_arms(
    reaches: Res<Reaches>,
    roots: Query<(), With<IsoAgent>>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
    tagged: Query<(Entity, &BeatBone)>,
    cargo: Query<(Entity, &CargoRest)>,
    bodies: Query<&SuitBody>,
) {
    if reaches.0.iter().all(Option::is_none) {
        return;
    }
    let bone = |agent: usize, which: Bone| {
        tagged
            .iter()
            .find(|(_, b)| b.agent == agent && b.bone == which)
            .map(|(e, _)| e)
    };
    for (agent, reach) in reaches.0.iter().enumerate() {
        let Some(reach) = reach.filter(|r| r.weight > 0.0) else {
            continue;
        };
        let arms = [
            (Bone::UpperArmR, Bone::LowerArmR, Bone::WristR),
            (Bone::UpperArmL, Bone::LowerArmL, Bone::WristL),
        ];
        let mut chains = Vec::new();
        for (upper, lower, wrist) in arms {
            let (Some(upper), Some(lower), Some(wrist)) =
                (bone(agent, upper), bone(agent, lower), bone(agent, wrist))
            else {
                continue;
            };
            chains.push([upper, lower, wrist]);
        }
        if chains.is_empty() {
            continue;
        }
        let Some((root, _)) = in_root(chains[0][0], &parents, &transforms, &roots) else {
            continue;
        };
        let Ok(root_world) = transforms.get(root).map(|t| t.compute_affine()) else {
            continue;
        };
        let mut target = root_world.inverse().transform_point3(reach.target);
        // The suit faces +Z. A work point behind it (a deposit away from
        // the station) is reached in front instead.
        if target.z < 0.2 {
            target.z = 0.2 + target.z.abs() * 0.25;
        }
        let shoulders: Vec<Vec3> = chains
            .iter()
            .filter_map(|c| in_root(c[0], &parents, &transforms, &roots))
            .map(|(_, m)| m.translation.into())
            .collect();
        let middle = shoulders.iter().copied().sum::<Vec3>() / shoulders.len() as f32;
        let both = !matches!(reach.kind, BeatKind::Process);
        let body = bodies.get(root).ok();
        let mut right_wrist = None;
        for (i, chain) in chains.iter().enumerate() {
            if i > 0 && !both {
                break;
            }
            let Some(frames) = chain
                .iter()
                .map(|&e| in_root(e, &parents, &transforms, &roots).map(|(_, m)| m))
                .collect::<Option<Vec<_>>>()
            else {
                continue;
            };
            let [s, e, w] = [0, 1, 2].map(|j| Vec3::from(frames[j].translation));
            // Each hand a little to its own side of the work point.
            let side = (s - middle) * Vec3::new(0.6, 0.0, 0.6);
            let raised = if i == 0 {
                Vec3::new(0.0, reach.lift, -reach.lift * 0.4)
            } else {
                Vec3::ZERO
            };
            let hold = target + raised + if both { side } else { Vec3::ZERO };
            // The glove goes to the work, and the wrist stops short of it.
            let hold = body.map_or(hold, |body| {
                let grip = body.grip().min((hold - s).length() * 0.5);
                hold - (hold - s).normalize_or_zero() * grip
            });
            let goal = w.lerp(hold, reach.weight);
            let (first, second) = two_bone(s, e, w, goal);
            let upper_local = transforms
                .get(chain[0])
                .map(|t| t.rotation)
                .unwrap_or_default();
            let lower_local = transforms
                .get(chain[1])
                .map(|t| t.rotation)
                .unwrap_or_default();
            // The forearm's frame after the upper arm has turned.
            let lower_after = Affine3A::from_rotation_translation(
                first * rotation_of(&frames[1]),
                frames[1].translation.into(),
            );
            if let Ok(mut t) = transforms.get_mut(chain[0]) {
                t.rotation = turned(upper_local, &frames[0], first);
            }
            if let Ok(mut t) = transforms.get_mut(chain[1]) {
                t.rotation = turned(lower_local, &lower_after, second);
            }
            if i == 0 {
                right_wrist = in_root(chain[2], &parents, &transforms, &roots)
                    .map(|(_, m)| Vec3::from(m.translation));
            }
        }
        if let Some(body) = body {
            clear_suit(body, &parents, &mut transforms, &roots);
        }
        // The carried cargo goes round the suit's side to the right hand, in
        // the chest's frame; it is handed over at the impact.
        let (Some(hand), Some((slot, weight))) = (right_wrist, reach.cargo) else {
            continue;
        };
        let parts: Vec<(Entity, Transform)> = cargo
            .iter()
            .filter(|(_, mount)| mount.agent == agent && mount.slot == slot)
            .map(|(e, mount)| (e, mount.rest))
            .collect();
        if parts.is_empty() {
            continue;
        }
        let Some(chest) = parents
            .get(parts[0].0)
            .ok()
            .and_then(|p| in_root(p.parent(), &parents, &transforms, &roots))
            .map(|(_, m)| m)
        else {
            continue;
        };
        let centroid = parts
            .iter()
            .map(|(_, rest)| chest.transform_point3(rest.translation))
            .sum::<Vec3>()
            / parts.len() as f32;
        let place = body
            .and_then(|body| body.carry(centroid, weight, &parents, &transforms, &roots))
            .unwrap_or(centroid.lerp(hand, weight));
        let shift = chest.inverse().transform_vector3(place - centroid);
        for (entity, rest) in parts {
            if let Ok(mut t) = transforms.get_mut(entity) {
                t.translation = rest.translation + shift;
            }
        }
    }
}

/// Grow each new piece of cargo into its place on the pack
/// (`motion_plan::loaded`), and widen the rack with the first it holds. The
/// rack widens inside the pack and comes out once it is as wide as the lid.
pub(super) fn load_cargo(
    replay: Res<crate::replay::ReplayRes>,
    pb: Res<crate::playback::Playback>,
    mut cargo: Query<(&CargoRest, Option<&CargoSeat>, &mut Transform), Without<RackRest>>,
    mut racks: Query<(&RackRest, &mut Transform), Without<CargoRest>>,
) {
    use crate::art::motion_plan::{loaded, shown_cargo};
    // Never zero, which has no inverse.
    let least = 1e-3;
    let packs: Vec<([f32; 4], f32)> = (0..replay.episode.agent_count)
        .map(|agent| {
            let tick =
                crate::art::presence::shown(&replay, agent, pb.tick).map_or(pb.tick, |s| s.tick);
            let load = loaded(&replay, agent, tick).map(|size| size.max(least));
            let held = shown_cargo(&replay, agent, tick).map_or(0, |c| c.len().min(4));
            let rack = load[..held].iter().copied().reduce(f32::max);
            (load, rack.unwrap_or(1.0))
        })
        .collect();
    for (mount, seat, mut t) in &mut cargo {
        let size = packs.get(mount.agent).map_or(1.0, |p| p.0[mount.slot]);
        if t.scale != mount.rest.scale * size {
            t.scale = mount.rest.scale * size;
        }
        if size < 1.0 {
            t.translation += seat.map_or(Vec3::ZERO, |seat| seat.0 * (1.0 - size));
        }
    }
    for (rack, mut t) in &mut racks {
        let width = packs.get(rack.agent).map_or(1.0, |p| p.1);
        let place = rack_at(&rack.rest, width);
        if *t != place {
            *t = place;
        }
    }
}

/// Where a rack bar is while its load has grown to `width`, 0 to 1.
pub(super) fn rack_at(rest: &Transform, width: f32) -> Transform {
    let inside = 1.0 - ((width - 0.7) / 0.3).clamp(0.0, 1.0);
    // To the height of the chest joint, where the pack and chest are thickest.
    let up = rest.rotation * Vec3::Y;
    let level = -up * up.dot(rest.translation);
    let into = level + rest.rotation * Vec3::Z * rest.scale.z * RACK_IN;
    Transform {
        translation: rest.translation + into * inside,
        rotation: rest.rotation,
        scale: rest.scale * Vec3::new(width, 1.0, 1.0),
    }
}

/// How far forward into the suit an empty rack waits, in depths of its bars.
const RACK_IN: f32 = 1.35;

/// Put every cargo part back on its chest mount, turned as mounted, before
/// the reach moves any or the sway tips it: each frame starts from rest.
pub(super) fn rest_cargo(mut cargo: Query<(&CargoRest, &mut Transform)>) {
    for (mount, mut t) in &mut cargo {
        if t.translation != mount.rest.translation || t.rotation != mount.rest.rotation {
            t.translation = mount.rest.translation;
            t.rotation = mount.rest.rotation;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_strike_swings_through_without_a_jump() {
        let ticks = BeatKind::Repel.seconds() * crate::fx::DEFAULT_TICK_RATE;
        let at = |tick: f32| bend(BeatKind::Repel, Bone::UpperArmR, tick / ticks);
        for tick in 0..ticks as usize {
            let step = (at(tick as f32 + 1.0) - at(tick as f32)).abs();
            assert!(step < 0.5, "the arm jumps {step} at tick {tick}");
        }
    }

    #[test]
    fn bones_rest_outside_the_beat() {
        for kind in [
            BeatKind::Gather,
            BeatKind::Deposit,
            BeatKind::Process,
            BeatKind::Repel,
        ] {
            for bone in [Bone::Torso, Bone::UpperArmR, Bone::LowerLegL] {
                assert!(bend(kind, bone, 0.0).abs() < 1e-5);
                assert!(bend(kind, bone, 1.0).abs() < 1e-5);
            }
        }
        assert!(bend(BeatKind::Process, Bone::Torso, 0.4) > 0.1);
        // The legs stay on the clip pose, so the feet stay on the ground.
        assert_eq!(bend(BeatKind::Process, Bone::LowerLegL, 0.4), 0.0);
    }

    /// The kneel and set-down clips carry gathering and depositing: those
    /// beats leave the limbs alone, and only a gather bends the back.
    #[test]
    fn clip_covered_beats_bend_only_the_gathering_back() {
        for i in 0..=20 {
            let u = i as f32 / 20.0;
            for kind in [BeatKind::Gather, BeatKind::Deposit] {
                for bone in [
                    Bone::UpperArmL,
                    Bone::UpperArmR,
                    Bone::LowerArmR,
                    Bone::UpperLegL,
                    Bone::UpperLegR,
                    Bone::LowerLegL,
                    Bone::LowerLegR,
                ] {
                    assert_eq!(bend(kind, bone, u), 0.0);
                }
            }
            assert_eq!(bend(BeatKind::Deposit, Bone::Torso, u), 0.0);
        }
        assert!(bend(BeatKind::Gather, Bone::Torso, 0.4) > 0.3);
    }

    #[test]
    fn bone_names_match_with_or_without_a_prefix() {
        assert_eq!(Bone::from_name("Torso"), Some(Bone::Torso));
        assert_eq!(
            Bone::from_name("CharacterArmature|UpperArm.R"),
            Some(Bone::UpperArmR)
        );
        assert_eq!(Bone::from_name("Head"), None);
    }
}

#[cfg(test)]
mod reach {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;

    #[test]
    fn the_two_bone_solve_puts_the_wrist_on_a_target_in_reach() {
        let (s, e, w) = (
            Vec3::ZERO,
            Vec3::new(0.0, -1.0, 0.1),
            Vec3::new(0.0, -2.0, 0.0),
        );
        for t in [
            Vec3::new(0.5, -1.0, 1.0),
            Vec3::new(0.0, 0.5, 1.2),
            Vec3::new(-1.2, -0.4, 0.3),
        ] {
            let (first, second) = two_bone(s, e, w, t);
            let elbow = s + first * (e - s);
            let wrist = elbow + second * (first * (w - e));
            assert!(wrist.distance(t) < 1e-3, "{t}: {wrist}");
            // The bones keep their lengths.
            assert!(((elbow - s).length() - 1.005).abs() < 1e-3);
        }
        // Out of reach, the straight arm points at the target.
        let far = Vec3::new(0.0, 0.0, 10.0);
        let (first, second) = two_bone(s, e, w, far);
        let elbow = s + first * (e - s);
        let wrist = elbow + second * (first * (w - e));
        assert!(wrist.normalize().dot(Vec3::Z) > 0.999);
    }

    /// A suit root facing +Z with a shoulder, forearm and wrist hanging
    /// down its right side, under a turned joint as in the real rig.
    fn arm(world: &mut World) -> [Entity; 4] {
        let root = world
            .spawn((
                crate::art::iso_world::IsoAgent::for_test(0),
                Transform::from_xyz(5.0, 0.0, 5.0).with_scale(Vec3::splat(2.0)),
            ))
            .id();
        let joint = world
            .spawn((
                Transform::from_xyz(0.0, 3.0, 0.0).with_rotation(Quat::from_rotation_y(0.7)),
                ChildOf(root),
            ))
            .id();
        let mut parent = joint;
        let mut out = [root; 4];
        for (i, (bone, at)) in [
            (Bone::UpperArmR, Vec3::new(-0.6, 0.0, 0.0)),
            (Bone::LowerArmR, Vec3::new(0.0, -1.0, 0.0)),
            (Bone::WristR, Vec3::new(0.0, -1.0, 0.0)),
        ]
        .into_iter()
        .enumerate()
        {
            parent = world
                .spawn((
                    Transform::from_translation(at).with_rotation(Quat::from_rotation_x(0.1)),
                    ChildOf(parent),
                    BeatBone { agent: 0, bone },
                ))
                .id();
            out[i + 1] = parent;
        }
        out
    }

    /// An entity's world position, composed up its parents.
    fn wrist_world(world: &mut World, mut e: Entity) -> Vec3 {
        let mut m = world.get::<Transform>(e).unwrap().compute_affine();
        while let Some(parent) = world.get::<ChildOf>(e) {
            e = parent.parent();
            m = world.get::<Transform>(e).unwrap().compute_affine() * m;
        }
        m.translation.into()
    }

    #[test]
    fn only_the_delivered_container_moves_to_the_wrist() {
        let mut world = World::new();
        world.insert_resource(Reaches(vec![Some(Reach {
            kind: BeatKind::Deposit,
            target: Vec3::new(6.0, 4.0, 8.0),
            weight: 1.0,
            cargo: Some((1, 1.0)),
            lift: 0.0,
        })]));
        let [root, _, _, wrist] = arm(&mut world);
        let chest = world
            .spawn((Transform::from_xyz(0., 2., 0.), ChildOf(root)))
            .id();
        let tubs = [0, 1, 2].map(|slot| {
            let rest = Transform::from_xyz(slot as f32 - 1., 1., -1.);
            world
                .spawn((
                    CargoRest {
                        agent: 0,
                        slot,
                        rest,
                    },
                    rest,
                    ChildOf(chest),
                ))
                .id()
        });
        let before = tubs.map(|entity| wrist_world(&mut world, entity));
        world.run_system_once(reach_arms).unwrap();
        let after = tubs.map(|entity| wrist_world(&mut world, entity));
        assert_eq!([before[0], before[2]], [after[0], after[2]]);
        assert!(after[1].distance(wrist_world(&mut world, wrist)) < 1e-4);
        world.run_system_once(rest_cargo).unwrap();
        assert_eq!(tubs.map(|entity| wrist_world(&mut world, entity)), before);
    }

    /// A new piece grows on its own mount, and the rack with the first one,
    /// whatever was drawn before.
    #[test]
    fn a_new_piece_grows_in_its_place_on_the_pack() {
        use crate::replay::{AgentFrame, Frame, Replay, ReplayRes};
        let mut replay = Replay::default();
        replay.episode.tick_rate = Some(60.0);
        replay.episode.agent_count = 1;
        for tick in 0..=200u64 {
            let mut carrying = vec!["ore x1".to_string(), "ore x1".to_string()];
            carrying.truncate((tick / 50).min(2) as usize);
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    carrying,
                    ..default()
                }],
                ..default()
            });
        }
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(crate::playback::Playback {
            tick: 0.0,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        let rest = Transform::from_xyz(0.3, 1., -1.).with_scale(Vec3::splat(0.5));
        let tubs = [0, 1].map(|slot| {
            let mount = CargoRest {
                agent: 0,
                slot,
                rest,
            };
            world.spawn((mount, rest)).id()
        });
        let rack = world.spawn((RackRest { agent: 0, rest }, rest)).id();
        let mut look = |tick: f32| {
            world.resource_mut::<crate::playback::Playback>().tick = tick;
            world.run_system_once(load_cargo).unwrap();
            let at = |e: Entity| *world.get::<Transform>(e).unwrap();
            assert!(tubs.iter().all(|&e| at(e).translation == rest.translation));
            [at(tubs[0]), at(tubs[1]), at(rack)].map(|t| t.scale.x)
        };
        let first = look(50.0);
        assert!(first[0] < 0.01 && first[2] < 0.01, "{first:?}");
        let mid = look(57.0);
        assert!(mid[0] > 0.1 && mid[0] < 0.4 && mid[2] == mid[0], "{mid:?}");
        assert_eq!(look(90.0), [0.5; 3]);
        let second = look(100.0);
        assert!(second[0] == 0.5 && second[1] < 0.01 && second[2] == 0.5);
        assert_eq!(look(190.0), [0.5; 3]);
        assert_eq!(look(57.0), mid, "the same from either side");
    }

    #[test]
    fn a_full_reach_puts_the_wrist_on_the_work_and_none_leaves_the_clip() {
        let target = Vec3::new(6.0, 4.0, 8.0);
        let run = |weight: f32| {
            let mut world = World::new();
            world.insert_resource(Reaches(vec![Some(Reach {
                kind: BeatKind::Process,
                target,
                weight,
                cargo: None,
                lift: 0.0,
            })]));
            let [_, upper, lower, wrist] = arm(&mut world);
            world.run_system_once(reach_arms).unwrap();
            let rotations = [upper, lower].map(|e| world.get::<Transform>(e).unwrap().rotation);
            (wrist_world(&mut world, wrist), rotations)
        };
        let (reached, _) = run(1.0);
        assert!(reached.distance(target) < 1e-2, "{reached}");
        let (clip, rest) = run(0.0);
        assert_eq!(rest, [Quat::from_rotation_x(0.1); 2]);
        // Halfway, the hand is halfway from the clip's wrist to the work.
        let (half, _) = run(0.5);
        assert!(half.distance(clip.lerp(target, 0.5)) < 1e-2, "{half}");
        // The same reach gives the same pose every time.
        assert_eq!(run(0.7), run(0.7));
    }
}

#[cfg(test)]
mod frame_independence {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;

    /// A suit root, a static joint, the torso and an arm under it, with the
    /// clip pose written as `clip` each frame.
    fn rig(world: &mut World, clip: Quat) -> [Entity; 2] {
        let root = world
            .spawn((
                crate::art::iso_world::IsoAgent::for_test(0),
                Transform::default(),
            ))
            .id();
        let joint = world
            .spawn((
                Transform::from_rotation(Quat::from_rotation_y(0.7)),
                ChildOf(root),
            ))
            .id();
        let torso = world
            .spawn((
                Transform::from_rotation(clip),
                ChildOf(joint),
                BeatBone {
                    agent: 0,
                    bone: Bone::Torso,
                },
            ))
            .id();
        let arm = world
            .spawn((
                Transform::from_rotation(clip),
                ChildOf(torso),
                BeatBone {
                    agent: 0,
                    bone: Bone::UpperArmR,
                },
            ))
            .id();
        [torso, arm]
    }

    #[test]
    fn a_bent_pose_does_not_depend_on_earlier_frames() {
        let clip = Quat::from_rotation_z(0.3);
        let run = |frames: usize| {
            let mut world = World::new();
            world.insert_resource(BeatPoses(vec![[Some((BeatKind::Repel, 0.45)); EASE_STEPS]]));
            world.insert_resource(IdlePoses::default());
            let bones = rig(&mut world, clip);
            for _ in 0..frames {
                // The animation system rewrites the clip pose every frame.
                for e in bones {
                    world.get_mut::<Transform>(e).unwrap().rotation = clip;
                }
                world.run_system_once(pose_bones).unwrap();
                world
                    .run_system_once(bevy::transform::systems::propagate_parent_transforms)
                    .ok();
            }
            bones.map(|e| world.get::<Transform>(e).unwrap().rotation)
        };
        let once = run(1);
        assert_ne!(once[0], clip, "the beat bends the torso");
        assert_eq!(run(7), once);
        assert_eq!(run(60), once);
    }
}

/// A resting suit breathes on the replay clock, blending in from the first
/// recorded frame of its rest.
#[cfg(test)]
mod breath {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;
    use crate::playback::Playback;
    use crate::replay::{AgentFrame, Frame, Replay, ReplayRes};

    fn poses_at(tick: f32) -> Option<Breath> {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        // Walking until tick 160, then at rest.
        for (t, action) in [
            (100u64, "move"),
            (130, "move"),
            (160, ""),
            (220, ""),
            (400, ""),
        ] {
            replay.frames.push(Frame {
                tick: t,
                agents: vec![AgentFrame {
                    x: Some(t as f32 * 0.1),
                    y: Some(0.0),
                    action: action.into(),
                    target: (action == "move").then(|| "zone 1".into()),
                    ..default()
                }],
                ..default()
            });
        }
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(super::super::FxClock {
            t: tick / crate::fx::DEFAULT_TICK_RATE,
            ..default()
        });
        world.insert_resource(IdlePoses::default());
        world.run_system_once(idle_poses).unwrap();
        world.resource::<IdlePoses>().0[0]
    }

    #[test]
    fn a_walking_suit_does_not_breathe() {
        assert_eq!(poses_at(140.0), None);
    }

    #[test]
    fn the_breath_blends_in_from_the_start_of_the_rest() {
        let blend = BREATH_BLEND * crate::fx::DEFAULT_TICK_RATE;
        let early = poses_at(160.0 + 0.25 * blend).unwrap();
        assert!((early.weight - 0.25).abs() < 1e-3);
        // A later frame of the same rest still counts from its first frame.
        assert_eq!(poses_at(260.0).unwrap().weight, 1.0);
        assert!(!early.exhausted);
    }

    #[test]
    fn the_breath_is_small_and_rests_at_zero_weight() {
        for i in 0..40 {
            let b = Breath {
                phase: i as f32 * 0.17,
                weight: 1.0,
                exhausted: false,
            };
            for bone in [Bone::Torso, Bone::UpperArmL, Bone::UpperArmR] {
                assert!(breathe(b, bone).abs() <= 0.08 + 1e-6);
                assert_eq!(breathe(Breath { weight: 0.0, ..b }, bone), 0.0);
            }
            assert_eq!(breathe(b, Bone::LowerLegL), 0.0);
        }
    }
}
