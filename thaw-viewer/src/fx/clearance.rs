//! Keeps a suit's own arms, load and boots clear of the rest of it.
//!
//! The clips come from bare, slighter bodies and blend with each other, with
//! the work reach and with the breath, so an arm can end up in the belt, the
//! helmet or the other arm, and a shin can miss its boot. After the pose is
//! written these systems look at where the suit's own parts are and move the
//! arms out by just what they overlap, and put each ankle back on its boot.
//! They read only this frame's local transforms, like `bones`, so the pose at
//! a tick does not depend on what was drawn before.

use bevy::gltf::{Gltf, GltfSkin};
use bevy::math::Affine3A;
use bevy::mesh::skinning::SkinnedMeshInverseBindposes;
use bevy::prelude::*;

use super::bones::{in_root, rotation_of, turned, two_bone};
use crate::art::iso_world::{IsoAgent, IsoAgentPart, SCIENTIST_SHELL_SCALE, ShellRig};

/// The joints this reads or turns. `R` is the suit's right, at -X.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
#[repr(usize)]
enum Joint {
    Hips,
    Chest,
    Head,
    UpperArmR,
    LowerArmR,
    WristR,
    UpperArmL,
    LowerArmL,
    WristL,
    UpperLegR,
    LowerLegR,
    FootR,
    UpperLegL,
    LowerLegL,
    FootL,
}

const JOINTS: [(Joint, &str); 15] = [
    (Joint::Hips, "Hips"),
    (Joint::Chest, "Chest"),
    (Joint::Head, "Head"),
    (Joint::UpperArmR, "UpperArm.R"),
    (Joint::LowerArmR, "LowerArm.R"),
    (Joint::WristR, "Wrist.R"),
    (Joint::UpperArmL, "UpperArm.L"),
    (Joint::LowerArmL, "LowerArm.L"),
    (Joint::WristL, "Wrist.L"),
    (Joint::UpperLegR, "UpperLeg.R"),
    (Joint::LowerLegR, "LowerLeg.R"),
    (Joint::FootR, "Foot.R"),
    (Joint::UpperLegL, "UpperLeg.L"),
    (Joint::LowerLegL, "LowerLeg.L"),
    (Joint::FootL, "Foot.L"),
];

const ARMS: [[Joint; 3]; 2] = [
    [Joint::UpperArmR, Joint::LowerArmR, Joint::WristR],
    [Joint::UpperArmL, Joint::LowerArmL, Joint::WristL],
];
const LEGS: [[Joint; 3]; 2] = [
    [Joint::UpperLegR, Joint::LowerLegR, Joint::FootR],
    [Joint::UpperLegL, Joint::LowerLegL, Joint::FootL],
];

/// A solid part of the suit, in the meters of the bind pose (Y up, facing
/// +Z), carried by a joint. Measured on the shipped meshes; the tests hold
/// them against the drawn triangles.
#[derive(Clone, Copy, Debug)]
struct Part {
    joint: Joint,
    form: Form,
    /// The mesh whose suit has it, when only one role does.
    only: Option<&'static str>,
}

#[derive(Clone, Copy, Debug)]
enum Form {
    Ball(Vec3, f32),
    /// A box with rounded edges: middle, half size, edge radius.
    Block(Vec3, Vec3, f32),
    /// From one point to another, this thick.
    Rod(Vec3, Vec3, f32),
}

const LAMP: &str = "S0 survey head";
const SHIELD: &str = "S2 biolab shoulder shield";

const PARTS: [Part; 13] = [
    // The helmet with its ear seals and visor.
    Part {
        joint: Joint::Head,
        form: Form::Ball(Vec3::new(0.0, 1.676, 0.025), 0.203),
        only: None,
    },
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(0.0, 1.30, 0.045),
            Vec3::new(0.185, 0.17, 0.145),
            0.06,
        ),
        only: None,
    },
    // The control unit on the left of the chest.
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(0.085, 1.27, 0.19),
            Vec3::new(0.075, 0.095, 0.062),
            0.02,
        ),
        only: None,
    },
    // The belt and its pouches.
    Part {
        joint: Joint::Hips,
        form: Form::Block(
            Vec3::new(0.0, 1.005, 0.05),
            Vec3::new(0.232, 0.095, 0.155),
            0.06,
        ),
        only: None,
    },
    Part {
        joint: Joint::UpperLegR,
        form: Form::Rod(
            Vec3::new(-0.165, 0.84, 0.05),
            Vec3::new(-0.185, 0.60, 0.05),
            0.115,
        ),
        only: None,
    },
    Part {
        joint: Joint::UpperLegL,
        form: Form::Rod(
            Vec3::new(0.165, 0.84, 0.05),
            Vec3::new(0.185, 0.60, 0.05),
            0.115,
        ),
        only: None,
    },
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(-0.413, 1.745, -0.13),
            Vec3::new(0.139, 0.075, 0.110),
            0.03,
        ),
        only: Some(LAMP),
    },
    // The generated pack; the role's own case behind it is out of reach.
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(0.0, 1.38, -0.18),
            Vec3::new(0.205, 0.25, 0.075),
            0.03,
        ),
        only: None,
    },
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(0.32, 1.48, -0.015),
            Vec3::new(0.125, 0.075, 0.13),
            0.03,
        ),
        only: Some(SHIELD),
    },
    // The biologist's sealed vessels, left and right.
    Part {
        joint: Joint::Chest,
        form: Form::Rod(
            Vec3::new(0.36, 1.26, -0.26),
            Vec3::new(0.36, 1.48, -0.26),
            0.135,
        ),
        only: Some(SHIELD),
    },
    Part {
        joint: Joint::Chest,
        form: Form::Rod(
            Vec3::new(-0.36, 1.35, -0.26),
            Vec3::new(-0.36, 1.58, -0.26),
            0.115,
        ),
        only: Some(SHIELD),
    },
    // The boots they stand in, with room for the bulge of a bent elbow.
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(0.36, 1.18, -0.26),
            Vec3::new(0.168, 0.060, 0.170),
            0.02,
        ),
        only: Some(SHIELD),
    },
    Part {
        joint: Joint::Chest,
        form: Form::Block(
            Vec3::new(-0.36, 1.28, -0.26),
            Vec3::new(0.128, 0.045, 0.13),
            0.02,
        ),
        only: Some(SHIELD),
    },
];

impl Form {
    /// How far `p` is outside, negative inside, and the way out from there.
    fn clearance(&self, p: Vec3) -> (f32, Vec3) {
        match *self {
            Form::Ball(middle, radius) => {
                let out = p - middle;
                (out.length() - radius, out.normalize_or(Vec3::Z))
            }
            Form::Rod(a, b, radius) => {
                let along = ((p - a).dot(b - a) / (b - a).length_squared()).clamp(0.0, 1.0);
                let out = p - a.lerp(b, along);
                (out.length() - radius, out.normalize_or(Vec3::Z))
            }
            Form::Block(middle, half, edge) => {
                let q = p - middle;
                let core = half - Vec3::splat(edge);
                let over = q.abs() - core;
                let beyond = over.max(Vec3::ZERO);
                if beyond != Vec3::ZERO {
                    let out = beyond * q.signum();
                    return (out.length() - edge, out.normalize());
                }
                // Inside the core: a smooth way out that favors the nearest
                // sides, so an arm that crosses a corner does not jump.
                let near = (over * 40.0).exp();
                let out = (near * q.signum()).normalize_or(Vec3::Z);
                (over.max_element() - edge, out)
            }
        }
    }
}

/// Where along an arm it is measured, as elbow 0 to wrist 1 and on past the
/// wrist into the hand, with its thickness there.
const SLEEVE: [(f32, f32); 6] = [
    (0.0, 0.070),
    (0.25, 0.080),
    (0.50, 0.080),
    (0.75, 0.072),
    (1.0, 0.055),
    (1.32, 0.055),
];
/// The palm, fingertips and thumb from the wrist in the bind pose, right arm.
const PALM: Vec3 = Vec3::new(-0.045, -0.085, 0.035);
const FINGERS: Vec3 = Vec3::new(-0.030, -0.170, 0.048);
const THUMB: Vec3 = Vec3::new(0.017, -0.122, 0.092);
const WRIST_R: Vec3 = Vec3::new(-0.437, 0.972, 0.098);
/// The right wrist's instrument stands this much proud of the sleeve.
const READER: f32 = 0.026;
/// Room left between an arm and what it was moved off.
const GAP: f32 = 0.006;
const PASSES: usize = 12;
/// The boot's neck in the bind pose, where the shin goes into it, right leg.
const ANKLE_R: Vec3 = Vec3::new(-0.235, 0.155, -0.015);

fn mirrored(p: Vec3, side: usize) -> Vec3 {
    if side == 0 {
        p
    } else {
        p * Vec3::new(-1.0, 1.0, 1.0)
    }
}

/// A suit's joints and their bind pose, on its root. Placed once its scene is
/// in the world.
#[derive(Component, Clone)]
pub(crate) struct SuitBody {
    joints: [(Entity, Affine3A); JOINTS.len()],
    /// Which of `PARTS` this suit has.
    parts: [bool; PARTS.len()],
    /// The front of the work bay it stands at, as a point on it and the way
    /// out of it, in the root's frame (`face_panels`).
    panel: Option<(Vec3, Vec3)>,
}

/// Tell each suit what its arms could go into in front of it: the front of
/// the work bay it is at, or a bank it runs up.
pub(super) fn face_panels(
    mut bodies: Query<(&Transform, &mut SuitBody)>,
    replay: Option<Res<crate::replay::ReplayRes>>,
    fog: Option<Res<crate::overlay_fog::FogView>>,
) {
    /// How near its place a suit is at work there, world units.
    const NEAR: f32 = 8.0;
    let (Some(replay), Some(fog)) = (replay, fog) else {
        return;
    };
    let layout = crate::art::station_layout::inputs(&replay)
        .filter(|layout| crate::art::regions::region_known(&fog, layout.zone));
    let known = crate::art::presentation::known_resource_regions(&replay, &fog);
    let ground = |p| crate::art::iso_surface::visible_ground_height(p, &known, &replay);
    for (root, mut body) in &mut bodies {
        let at = root.translation;
        let bay = layout.as_ref().and_then(|layout| {
            let near =
                |bay: &&crate::art::station_layout::Bay| bay.approach.distance(at.xz()) < NEAR;
            let bay = layout.bays.iter().find(near)?;
            Some((bay.contact, bay.outward.extend(0.0).xzy()))
        });
        let front = bay.or_else(|| bank(at, (root.rotation * Vec3::Z).xz(), &ground));
        let panel = front.map(|(point, out)| {
            let back = root.compute_affine().inverse();
            let out = back.transform_vector3(out).normalize();
            (back.transform_point3(point), out)
        });
        if body.panel != panel {
            body.panel = panel;
        }
    }
}

/// The highest ground an arm's length from a suit at `at`, ahead of it or to
/// either side as it faces `way`, and the way out of it, where it stands as
/// high as a swinging hand hangs.
fn bank(at: Vec3, way: Vec2, ground: &impl Fn(Vec2) -> f32) -> Option<(Vec3, Vec3)> {
    const ARM: f32 = 6.6;
    const HAND: f32 = 4.0;
    let way = way.normalize_or_zero() * ARM;
    // Straight ahead first, so that it wins on level or even ground.
    let (p, height) = [0.0, 20.0, -20.0, 40.0, -40.0, 60.0, -60.0f32]
        .map(|turn| at.xz() + Vec2::from_angle(turn.to_radians()).rotate(way))
        .map(|p| (p, ground(p)))
        .into_iter()
        .reduce(|a, b| if b.1 > a.1 { b } else { a })?;
    (height - at.y > HAND).then(|| {
        let rise = |step: Vec2| (ground(p + step) - ground(p - step)) * 0.5;
        let out = Vec3::new(-rise(Vec2::X), 1.0, -rise(Vec2::Y));
        (Vec3::new(p.x, height, p.y), out.normalize())
    })
}

/// Find each new suit's joints.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub(crate) fn find_bodies(
    mut commands: Commands,
    gltfs: Res<Assets<Gltf>>,
    skins: Res<Assets<GltfSkin>>,
    binds: Res<Assets<SkinnedMeshInverseBindposes>>,
    shells: Query<(Entity, &ShellRig, &ChildOf), With<IsoAgentPart>>,
    fitted: Query<(), With<SuitBody>>,
    children: Query<&Children>,
    names: Query<&Name>,
) {
    for (shell, rig, root) in &shells {
        if fitted.contains(root.parent()) {
            continue;
        }
        let Some(gltf) = gltfs.get(rig.gltf()) else {
            continue;
        };
        let found = JOINTS.map(|(_, name)| {
            let entity = children
                .iter_descendants(shell)
                .find(|e| names.get(*e).is_ok_and(|n| n.as_str() == name))?;
            let node = gltf.named_nodes.get(name)?;
            let bind = gltf.skins.iter().find_map(|skin| {
                let skin = skins.get(skin)?;
                let slot = skin.joints.iter().position(|j| j.id() == node.id())?;
                binds.get(&skin.inverse_bind_matrices)?.get(slot).copied()
            })?;
            Some((entity, Affine3A::from_mat4(bind)))
        });
        if found.iter().any(Option::is_none) {
            continue;
        }
        commands.entity(root.parent()).insert(SuitBody {
            joints: found.map(|j| j.unwrap()),
            parts: PARTS.map(|p| p.only.is_none_or(|n| gltf.named_nodes.contains_key(n))),
            panel: None,
        });
    }
}

/// Where each joint carries its part of the bind pose this frame, in the
/// root's frame.
struct Pose<'a> {
    body: &'a SuitBody,
    frames: [Affine3A; JOINTS.len()],
}

impl Pose<'_> {
    /// Where the joint itself is.
    fn at(&self, joint: Joint) -> Vec3 {
        self.frames[joint as usize].translation.into()
    }

    /// The bind pose carried by `joint`.
    fn carried(&self, joint: Joint) -> Affine3A {
        self.frames[joint as usize] * self.body.joints[joint as usize].1
    }
}

fn read<'a>(
    body: &'a SuitBody,
    parents: &Query<&ChildOf>,
    transforms: &Query<&mut Transform>,
    roots: &Query<(), With<IsoAgent>>,
) -> Option<Pose<'a>> {
    let mut frames = [Affine3A::IDENTITY; JOINTS.len()];
    for (frame, (entity, _)) in frames.iter_mut().zip(&body.joints) {
        *frame = in_root(*entity, parents, transforms, roots)?.1;
    }
    Some(Pose { body, frames })
}

/// One arm as it is moved: where its shoulder stays and its elbow, wrist and
/// hand go.
#[derive(Clone, Copy, Debug)]
struct Arm {
    shoulder: Vec3,
    elbow: Vec3,
    wrist: Vec3,
    /// The palm, fingertips and thumb from the wrist, with the forearm turned
    /// onto +Y, so that they follow it.
    hand: [Vec3; 3],
    upper: f32,
    fore: f32,
    side: usize,
}

impl Arm {
    fn read(pose: &Pose, side: usize) -> Self {
        let [shoulder, elbow, wrist] = ARMS[side].map(|j| pose.at(j));
        let carried = pose.carried(ARMS[side][2]);
        let back = Quat::from_rotation_arc((wrist - elbow).normalize(), Vec3::Y);
        let hand = [PALM, FINGERS, THUMB]
            .map(|p| back * (carried.transform_point3(mirrored(WRIST_R + p, side)) - wrist));
        Self {
            shoulder,
            elbow,
            wrist,
            hand,
            upper: elbow.distance(shoulder),
            fore: wrist.distance(elbow),
            side,
        }
    }

    /// The points that are measured: how far along, where, how thick (suit
    /// meters times `scale`).
    fn points(&self, scale: f32) -> [(f32, Vec3, f32); SLEEVE.len() + 2] {
        let turn = Quat::from_rotation_arc(Vec3::Y, (self.wrist - self.elbow).normalize());
        std::array::from_fn(|i| {
            if let Some(&(along, thick)) = SLEEVE.get(i) {
                let place = if along > 1.0 {
                    self.wrist + turn * self.hand[0]
                } else {
                    self.elbow.lerp(self.wrist, along)
                };
                let proud = if self.side == 0 && (0.0..0.8).contains(&along) {
                    READER
                } else {
                    0.0
                };
                (along, place, (thick + proud) * scale)
            } else if i == SLEEVE.len() {
                (1.6, self.wrist + turn * self.hand[1], 0.035 * scale)
            } else {
                (1.45, self.wrist + turn * self.hand[2], 0.030 * scale)
            }
        })
    }

    /// Shift the arm at `along` by `push`, then let its bones keep their
    /// lengths.
    fn push(&mut self, along: f32, push: Vec3) {
        // The elbow gives way less than the hand: it hangs from the shoulder.
        let near = (1.0 - along).max(0.15);
        let far = along.clamp(0.15, 1.0);
        // The point itself moves by the whole of `push`.
        let share = near * (1.0 - along).max(0.0) + far * along.min(1.0);
        self.elbow += push * near / share;
        self.wrist += push * far / share;
        self.settle();
    }

    fn settle(&mut self) {
        let out = (self.elbow - self.shoulder).normalize_or(Vec3::NEG_Y);
        self.elbow = self.shoulder + out * self.upper;
        let out = (self.wrist - self.elbow).normalize_or(Vec3::NEG_Y);
        self.wrist = self.elbow + out * self.fore;
    }
}

/// The nearest points of two segments, as how far along each.
fn nearest(a: [Vec3; 2], b: [Vec3; 2]) -> (f32, f32) {
    let (u, v, w) = (a[1] - a[0], b[1] - b[0], a[0] - b[0]);
    let (uu, uv, vv) = (u.length_squared(), u.dot(v), v.length_squared());
    let (uw, vw) = (u.dot(w), v.dot(w));
    let flat = uu * vv - uv * uv;
    let mut s = if flat > 1e-9 {
        ((uv * vw - vv * uw) / flat).clamp(0.0, 1.0)
    } else {
        0.5
    };
    let t = ((uv * s + vw) / vv.max(1e-9)).clamp(0.0, 1.0);
    s = ((uv * t - uw) / uu.max(1e-9)).clamp(0.0, 1.0);
    (s, t)
}

/// Move the arms off the body and off each other.
fn clear(pose: &Pose, arms: &mut [Arm; 2]) {
    let parts: Vec<(Affine3A, Affine3A, Form)> = PARTS
        .iter()
        .zip(&pose.body.parts)
        .filter(|(_, has)| **has)
        .map(|(part, _)| {
            let carried = pose.carried(part.joint);
            (carried, carried.inverse(), part.form)
        })
        .collect();
    let scale = parts[0].0.matrix3.x_axis.length();
    for _ in 0..PASSES {
        let mut still = true;
        for arm in arms.iter_mut() {
            for i in 0..SLEEVE.len() + 2 {
                let mut push = Vec3::ZERO;
                let (along, place, thick) = arm.points(scale)[i];
                for (out, back, form) in &parts {
                    let (gap, way) = form.clearance(back.transform_point3(place));
                    let short = thick + GAP * scale - gap * scale;
                    if short > 0.0 {
                        let step = out.transform_vector3(way).normalize() * short;
                        // Two parts that push the same way push once.
                        let had = push.dot(step.normalize()).max(0.0);
                        push += step.normalize() * (short - had).max(0.0);
                    }
                }
                if let Some((front, out)) = pose.body.panel {
                    let short = thick + GAP * scale - (place - front).dot(out);
                    push += out * (short - push.dot(out).max(0.0)).max(0.0);
                }
                if push.length_squared() > (1e-4 * scale).powi(2) {
                    still = false;
                    arm.push(along, push);
                }
            }
        }
        // The forearms, each with its hand.
        let ends = arms.map(|arm| [arm.elbow, arm.points(scale)[SLEEVE.len()].1]);
        let (s, t) = nearest(ends[0], ends[1]);
        let between = ends[0][0].lerp(ends[0][1], s) - ends[1][0].lerp(ends[1][1], t);
        let reach = arms.map(|a| (a.points(scale)[SLEEVE.len()].1 - a.elbow).length() / a.fore);
        let thick = |along: f32, reader: f32| {
            if along * reach[0] < 0.85 {
                0.074 + reader
            } else {
                0.046
            }
        };
        let short = (thick(s, READER) + thick(t, 0.0) + GAP) * scale - between.length();
        if short > 0.0 {
            still = false;
            let way = between.normalize_or(Vec3::NEG_X);
            arms[0].push(s * reach[0], way * short * 0.5);
            arms[1].push(t * reach[1], -way * short * 0.5);
        }
        if still {
            break;
        }
    }
}

/// Turn the arm's bones onto where `arm` now has them.
fn write(body: &SuitBody, was: &Pose, arm: &Arm, transforms: &mut Query<&mut Transform>) {
    let [shoulder, elbow, wrist] = ARMS[arm.side].map(|j| was.at(j));
    if elbow.distance_squared(arm.elbow) + wrist.distance_squared(arm.wrist) < 1e-10 {
        return;
    }
    let first = Quat::from_rotation_arc(
        (elbow - shoulder).normalize(),
        (arm.elbow - arm.shoulder).normalize(),
    );
    let second = Quat::from_rotation_arc(
        (first * (wrist - elbow)).normalize(),
        (arm.wrist - arm.elbow).normalize(),
    );
    turn_pair(body, was, ARMS[arm.side], first, second, transforms);
}

/// Turn the first joint of a limb by `first` and the next by `second` after it,
/// both in the root's frame.
fn turn_pair(
    body: &SuitBody,
    was: &Pose,
    limb: [Joint; 3],
    first: Quat,
    second: Quat,
    transforms: &mut Query<&mut Transform>,
) {
    let [a, b] = [limb[0], limb[1]].map(|j| (body.joints[j as usize].0, was.frames[j as usize]));
    if let Ok(mut t) = transforms.get_mut(a.0) {
        t.rotation = turned(t.rotation, &a.1, first);
    }
    let after = Affine3A::from_rotation_translation(first * rotation_of(&b.1), Vec3::ZERO);
    if let Ok(mut t) = transforms.get_mut(b.0) {
        t.rotation = turned(t.rotation, &after, second);
    }
}

/// Move both of a suit's arms clear of the suit and of each other.
pub(super) fn clear_suit(
    body: &SuitBody,
    parents: &Query<&ChildOf>,
    transforms: &mut Query<&mut Transform>,
    roots: &Query<(), With<IsoAgent>>,
) {
    let Some(pose) = read(body, parents, transforms, roots) else {
        return;
    };
    let mut arms = [0, 1].map(|side| Arm::read(&pose, side));
    clear(&pose, &mut arms);
    for arm in &arms {
        write(body, &pose, arm, transforms);
    }
}

impl SuitBody {
    /// How far past the wrist joint the hand grips, in the root's units.
    pub(super) fn grip(&self) -> f32 {
        0.115 * SCIENTIST_SHELL_SCALE
    }

    /// Where a piece of the load is, `u` of the way from its place on the
    /// pack to the right hand.
    pub(super) fn carry(
        &self,
        from: Vec3,
        u: f32,
        parents: &Query<&ChildOf>,
        transforms: &Query<&mut Transform>,
        roots: &Query<(), With<IsoAgent>>,
    ) -> Option<Vec3> {
        let pose = read(self, parents, transforms, roots)?;
        let wrist = pose.at(Joint::WristR);
        let hand = pose
            .carried(Joint::WristR)
            .transform_point3(WRIST_R + FINGERS);
        let held = wrist + (hand - wrist).normalize_or_zero() * HELD * SCIENTIST_SHELL_SCALE;
        let (hips, chest) = (pose.at(Joint::Hips), pose.at(Joint::Chest));
        let shielded = PARTS
            .iter()
            .zip(self.parts)
            .any(|(part, has)| has && part.only == Some(SHIELD));
        let clear = if shielded { SHIELD_CLEAR } else { LOAD_CLEAR } * SCIENTIST_SHELL_SCALE;
        let at = around(from, held, chest, chest - hips, clear, u);
        // At a bay the crate stops at the panel.
        Some(self.panel.map_or(at, |(front, out)| {
            at + out * (CRATE_HALF - (at - front).dot(out)).max(0.0)
        }))
    }
}

/// From the wrist to the middle of a piece held in the glove, suit meters.
const HELD: f32 = 0.21;
/// From the middle of a crate to its sides, turned a little, on the root.
const CRATE_HALF: f32 = 0.18;
/// How wide of the suit's middle a piece passes on its way, suit meters.
const LOAD_CLEAR: f32 = 0.56;
/// The same past the shield on the biologist's shoulder.
const SHIELD_CLEAR: f32 = 0.68;
/// How much wider it passes behind the suit.
const BEHIND: f32 = 0.10;

/// Move every suit's arms clear of itself, after the reach.
pub(super) fn clear_arms(
    bodies: Query<&SuitBody>,
    roots: Query<(), With<IsoAgent>>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
) {
    for body in &bodies {
        clear_suit(body, &parents, &mut transforms, &roots);
    }
}

/// A kneeling suit can rest on the rolled edge above the toe. These points
/// on the right cuff follow the shin as well as the foot, so the sole alone
/// cannot tell where they land. Bind pose positions and shin weights.
const CUFF: [(Vec3, f32); 3] = [
    (Vec3::new(-0.2720, 0.1831, 0.0869), 0.8954),
    (Vec3::new(-0.2631, 0.1855, 0.0908), 0.9225),
    (Vec3::new(-0.2602, 0.1959, 0.0835), 0.9991),
];

fn cuff_lift(samples: &[(Vec3, Vec3, f32); 3], turn: Quat, ground: &impl Fn(Vec3) -> f32) -> f32 {
    samples
        .iter()
        .map(|&(shin, foot, weight)| {
            let at = foot.lerp(turn * shin, weight);
            ground(at)
        })
        .fold(0.0, f32::max)
}

/// Put each shin's lower end in its boot. The boots hang from the rig's root
/// and the shins from its hips, and a blend of two clips parts them.
pub(super) fn join_boots(
    bodies: Query<(Entity, &SuitBody)>,
    roots: Query<(), With<IsoAgent>>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
    replay: Option<Res<crate::replay::ReplayRes>>,
    fog: Option<Res<crate::overlay_fog::FogView>>,
) {
    // Isolated suit previews have no map. They still need joined ankles.
    let terrain = replay.as_deref().zip(fog.as_deref()).map(|(replay, fog)| {
        (
            replay,
            crate::art::presentation::known_resource_regions(replay, fog),
        )
    });
    for (root, body) in &bodies {
        let Some(pose) = read(body, &parents, &transforms, &roots) else {
            continue;
        };
        let Ok(root) = transforms.get(root).map(Transform::compute_affine) else {
            continue;
        };
        for (side, leg) in LEGS.into_iter().enumerate() {
            let ankle = mirrored(ANKLE_R, side);
            let lower = pose.carried(leg[1]);
            let shoe = pose.carried(leg[2]);
            let shin = lower.transform_point3(ankle);
            let boot = shoe.transform_point3(ankle);
            let hip = pose.at(leg[0]);
            let knee = pose.at(leg[1]);
            let mut goal = boot;
            let (mut first, mut second) = two_bone(hip, knee, shin, goal);
            // With the shin close to horizontal, test the rim in its final
            // orientation. Keep the other leg and the planted knee in place.
            if let Some((replay, known)) = &terrain
                && (second * first * (shin - knee)).y > -0.25 * SCIENTIST_SHELL_SCALE
            {
                let samples = CUFF.map(|(p, weight)| {
                    let p = mirrored(p, side);
                    (
                        lower.transform_point3(p) - shin,
                        shoe.transform_point3(p) - boot,
                        weight,
                    )
                });
                for _ in 0..3 {
                    let up = cuff_lift(&samples, second * first, &|offset| {
                        let at = root.transform_point3(goal + offset);
                        crate::art::iso_surface::visible_ground_height(at.xz(), known, replay)
                            - at.y
                    });
                    if up < 0.001 {
                        break;
                    }
                    goal += root.inverse().transform_vector3(Vec3::Y * up);
                    (first, second) = two_bone(hip, knee, shin, goal);
                }
                if goal != boot {
                    let foot = body.joints[leg[2] as usize].0;
                    let Ok(parent) = parents.get(foot) else {
                        continue;
                    };
                    let Some((_, frame)) = in_root(parent.parent(), &parents, &transforms, &roots)
                    else {
                        continue;
                    };
                    if let Ok(mut t) = transforms.get_mut(foot) {
                        t.translation += frame.inverse().transform_vector3(goal - boot);
                    }
                }
            }
            if shin.distance_squared(goal) >= 1e-8 {
                turn_pair(body, &pose, leg, first, second, &mut transforms);
            }
        }
    }
}

/// The way a piece of the load takes from the pack to the hand, `u` of the way
/// along: around the suit's right side, not through it. `spine` is a point on
/// the suit's middle and `up` the way it stands, all in the root's frame.
fn around(from: Vec3, to: Vec3, spine: Vec3, up: Vec3, clear: f32, u: f32) -> Vec3 {
    use std::f32::consts::{PI, TAU};
    let up = up.normalize_or(Vec3::Y);
    let front = (Vec3::Z - up * up.z).normalize_or(Vec3::Z);
    let right = front.cross(up);
    let polar = |p: Vec3| {
        let q = p - spine;
        // Zero ahead, growing to the right and on around the back.
        let turn = q.dot(right).atan2(q.dot(front));
        let turn = if turn < -PI * 0.4 { turn + TAU } else { turn };
        (turn, q.dot(right).hypot(q.dot(front)), q.dot(up))
    };
    let ((a0, r0, h0), (a1, r1, h1)) = (polar(from), polar(to));
    let mix = |a: f32, b: f32, u: f32| a + (b - a) * u;
    let ease = |t: f32| t * t * (3.0 - 2.0 * t);
    // It backs off the pack before it turns, and is down at the hand's height
    // before it comes in under the forearm.
    let turn = mix(a0, a1, ease(((u - 0.12) / 0.88).clamp(0.0, 1.0)));
    let height = mix(h0, h1, ease((u * 1.6).min(1.0)));
    // It swings out early and comes back to the hand late, wider behind, where
    // its corners would catch what is on the pack.
    let behind = ease(((turn - PI * 0.5) / (PI * 0.25)).clamp(0.0, 1.0));
    let clear = clear + BEHIND * SCIENTIST_SHELL_SCALE * behind;
    let out = ease((u.min(1.0 - u) * 6.0).clamp(0.0, 1.0));
    let radius = mix(r0, r1, u);
    let radius = mix(radius, clear.max(radius), out);
    spine + (front * turn.cos() + right * turn.sin()) * radius + up * height
}

#[cfg(all(test, not(target_arch = "wasm32")))]
#[path = "clearance_tests.rs"]
pub(super) mod tests;
