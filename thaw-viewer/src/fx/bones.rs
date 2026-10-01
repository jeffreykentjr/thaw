//! Procedural bone offsets for the action beats. The shared scientist rig
//! has no gather, carry or repel clip, so each beat bends a few bones on
//! top of the replay-timed clip pose: the torso and knees fold into a
//! gather, the arms swing the cargo into a deposit, the right arm thrusts
//! a repel. The offsets run after the animation system has written the
//! clip pose each frame and are a function of the beat's progress, so they
//! are stable under pause and seek like the rest of the beat.

use bevy::prelude::*;

use crate::art::iso_world::IsoAgent;

use super::beats::BeatKind;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Bone {
    Torso,
    UpperArmL,
    UpperArmR,
    LowerArmR,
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
            "LowerArm.R" => Bone::LowerArmR,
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

/// The beat each scientist's pose is playing this frame, with its
/// progress, written by `beats::play_beats`.
#[derive(Resource, Default)]
pub struct BeatPoses(pub Vec<Option<(BeatKind, f32)>>);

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
    let through = if u < 0.32 { -0.4 } else { 1.0 };
    let angle = match (kind, bone) {
        // A bend at the waist and a two-handed reach toward the node. The
        // legs stay on the clip pose: the rig has no foot lock, so a bent
        // leg lifts its foot off the ground.
        (BeatKind::Gather, Bone::Torso) => 0.3,
        (BeatKind::Gather, Bone::UpperArmL | Bone::UpperArmR) => -0.9 * through,
        // Both arms swing the cargo forward into the depot.
        (BeatKind::Deposit, Bone::Torso) => 0.2,
        (BeatKind::Deposit, Bone::UpperArmL | Bone::UpperArmR) => -1.1 * through,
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
    if poses.0.iter().all(Option::is_none) && idle.0.iter().all(Option::is_none) {
        return;
    }
    let bones: Vec<(Entity, BeatBone)> = tagged.iter().map(|(e, b)| (e, *b)).collect();
    let mut bends = Vec::with_capacity(bones.len());
    for (entity, bone) in &bones {
        let beat = poses
            .0
            .get(bone.agent)
            .copied()
            .flatten()
            .map_or(0.0, |(kind, u)| bend(kind, bone.bone, u));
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

#[cfg(test)]
mod tests {
    use super::*;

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
        assert!(bend(BeatKind::Gather, Bone::Torso, 0.4) > 0.25);
        // The legs stay on the clip pose, so the feet stay on the ground.
        assert_eq!(bend(BeatKind::Gather, Bone::LowerLegL, 0.4), 0.0);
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
            world.insert_resource(BeatPoses(vec![Some((BeatKind::Repel, 0.45))]));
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
