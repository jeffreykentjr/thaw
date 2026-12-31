//! Sets each animal's own feet and head on the ground it is over.
//!
//! An animal's root lies along the plane through its feet (`iso_world`), and
//! its clips were made on a flat floor. On ground that bends under it one
//! foot would be in the snow and another over it, and a lowered head would go
//! into a bank. After the clip is written each leg is bent so its foot is as
//! far over the ground as the clip holds it over the floor, and the neck and
//! tail are raised by just what is under the surface. It reads only this
//! frame's local transforms, so the pose at a tick does not depend on what
//! was drawn before.

use std::collections::HashMap;

use bevy::math::Affine3A;
use bevy::mesh::skinning::{SkinnedMesh, SkinnedMeshInverseBindposes};
use bevy::prelude::*;

use super::bones::{rotation_of, turned, two_bone};
use crate::art::iso_world::IsoFaunaModel;
use crate::overlay_fog::FogView;
use crate::replay::ReplayRes;

/// The joints that raise the head, from the body outward.
const NECK: [&str; 4] = ["Fore", "Neck", "Head", "Probe"];
/// A head this far over the ground is nowhere near it, in world units.
const NEAR: f32 = 6.0;
/// The most one joint of the neck or tail turns, radians.
const RAISE: f32 = 0.8;
/// The most the body comes up for what is under its belly, in world units.
const LIFT: f32 = 3.0;

/// A joint and the outermost points of what it carries, in its own frame.
#[derive(Clone, Debug)]
struct Held {
    joint: Entity,
    points: Vec<Vec3>,
}

/// An animal's joints that meet the ground, on its model.
#[derive(Component, Clone, Debug)]
pub(crate) struct Paws {
    /// The body itself first, then what its height carries.
    body: Vec<Held>,
    /// Thigh, shin and the foot with its sole.
    legs: Vec<(Entity, Entity, Held)>,
    neck: Vec<Entity>,
    head: Vec<Held>,
    tail: Vec<Entity>,
    end: Vec<Held>,
}

/// The points of a cloud that reach farthest any way.
fn outermost(points: &[Vec3]) -> Vec<Vec3> {
    let mut out: Vec<Vec3> = Vec::new();
    for x in -1..=1 {
        for y in -1..=1 {
            for z in -1..=1 {
                let way = Vec3::new(x as f32, y as f32, z as f32);
                let Some(way) = way.try_normalize() else {
                    continue;
                };
                let far = points
                    .iter()
                    .copied()
                    .max_by(|a, b| a.dot(way).total_cmp(&b.dot(way)));
                out.extend(far.filter(|p| !out.contains(p)));
            }
        }
    }
    out
}

impl Paws {
    /// `clouds` holds every joint by name with the points it carries.
    fn new(clouds: &HashMap<String, (Entity, Vec<Vec3>)>) -> Option<Self> {
        let joint = |name: &str| clouds.get(name).map(|(e, _)| *e);
        let held = |names: &[&str]| -> Vec<Held> {
            names
                .iter()
                .filter_map(|n| clouds.get(*n))
                .filter(|(_, points)| !points.is_empty())
                .map(|(joint, points)| Held {
                    joint: *joint,
                    points: points.clone(),
                })
                .collect()
        };
        let legs: Vec<_> = ["RL", "FL", "ML", "RR", "FR", "MR"]
            .iter()
            .filter_map(|side| {
                let foot = held(&[&format!("Foot{side}")]).pop()?;
                Some((
                    joint(&format!("Upper{side}"))?,
                    joint(&format!("Lower{side}"))?,
                    foot,
                ))
            })
            .collect();
        (legs.len() >= 4).then(|| Paws {
            body: held(&[
                "Body", "Rear", "LowerRL", "LowerFL", "LowerML", "LowerRR", "LowerFR", "LowerMR",
            ]),
            legs,
            neck: NECK.iter().filter_map(|n| joint(n)).collect(),
            head: held(&["Fore", "Neck", "Head", "Jaw", "RakeL", "RakeR", "Probe"]),
            tail: joint("Tail").into_iter().collect(),
            end: held(&["Tail", "Fan"]),
        })
    }
}

/// Find each new animal's joints and measure what they carry on its meshes.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub(super) fn find_paws(
    mut commands: Commands,
    models: Query<(Entity, &IsoFaunaModel), Without<Paws>>,
    children: Query<&Children>,
    names: Query<&Name>,
    skins: Query<(&Mesh3d, &SkinnedMesh)>,
    meshes: Res<Assets<Mesh>>,
    binds: Res<Assets<SkinnedMeshInverseBindposes>>,
    mut measured: Local<HashMap<String, HashMap<String, Vec<Vec3>>>>,
) {
    for (model, animal) in &models {
        let mut joints: HashMap<String, Entity> = HashMap::new();
        for e in children.iter_descendants(model) {
            if let Ok(name) = names.get(e) {
                joints.entry(name.as_str().to_owned()).or_insert(e);
            }
        }
        if !joints.contains_key("Body") {
            continue;
        }
        if !measured.contains_key(animal.kind()) {
            let mut clouds: HashMap<String, Vec<Vec3>> = HashMap::new();
            for e in children.iter_descendants(model) {
                let Ok((mesh, skin)) = skins.get(e) else {
                    continue;
                };
                let (Some(mesh), Some(binds)) =
                    (meshes.get(&mesh.0), binds.get(&skin.inverse_bindposes))
                else {
                    continue;
                };
                for (slot, p) in carried(mesh) {
                    if let (Some(bind), Some(name)) = (
                        binds.get(slot),
                        skin.joints.get(slot).and_then(|j| names.get(*j).ok()),
                    ) {
                        clouds
                            .entry(name.as_str().to_owned())
                            .or_default()
                            .push(bind.transform_point3(p));
                    }
                }
            }
            if clouds.is_empty() {
                continue;
            }
            for points in clouds.values_mut() {
                *points = outermost(points);
            }
            measured.insert(animal.kind().to_owned(), clouds);
        }
        let clouds = &measured[animal.kind()];
        let clouds = joints
            .into_iter()
            .map(|(name, e)| {
                let points = clouds.get(&name).cloned().unwrap_or_default();
                (name, (e, points))
            })
            .collect();
        if let Some(paws) = Paws::new(&clouds) {
            commands.entity(model).insert(paws);
        }
    }
}

/// Each vertex with the joint slot that carries most of it.
fn carried(mesh: &Mesh) -> Vec<(usize, Vec3)> {
    use bevy::mesh::VertexAttributeValues::{Float32x4, Uint16x4};
    let attribute = |a| mesh.try_attribute(a).ok();
    let (Some(points), Some(Uint16x4(slots)), Some(Float32x4(weights))) = (
        attribute(Mesh::ATTRIBUTE_POSITION).and_then(|p| p.as_float3()),
        attribute(Mesh::ATTRIBUTE_JOINT_INDEX),
        attribute(Mesh::ATTRIBUTE_JOINT_WEIGHT),
    ) else {
        return Vec::new();
    };
    points
        .iter()
        .zip(slots.iter().zip(weights))
        .map(|(p, (slot, weight))| {
            let most = (0..4).max_by(|a, b| weight[*a].total_cmp(&weight[*b]));
            (slot[most.unwrap_or(0)] as usize, Vec3::from(*p))
        })
        .collect()
}

/// Put every drawn animal's feet, head and tail on its ground.
pub(super) fn place_paws(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    models: Query<(Entity, &IsoFaunaModel, &Paws, &InheritedVisibility)>,
    parents: Query<&ChildOf>,
    mut transforms: Query<&mut Transform>,
) {
    if models.is_empty() {
        return;
    }
    let known = crate::art::presentation::known_resource_regions(&replay, &fog);
    let ground = |p: Vec2| crate::art::iso_surface::visible_ground_height(p, &known, &replay);
    for (model, animal, paws, visible) in &models {
        if visible.get() && animal.kind() != "leviathan" {
            stand(model, paws, &parents, &mut transforms, &ground);
        }
    }
}

/// Where `entity` is in the world by this frame's local transforms.
fn world(
    entity: Entity,
    parents: &Query<&ChildOf>,
    transforms: &Query<&mut Transform>,
) -> Option<Affine3A> {
    let mut m = transforms.get(entity).ok()?.compute_affine();
    for ancestor in parents.iter_ancestors(entity) {
        m = transforms.get(ancestor).ok()?.compute_affine() * m;
    }
    Some(m)
}

/// The held point least far over the ground, and how far.
fn lowest(
    held: &[Held],
    parents: &Query<&ChildOf>,
    transforms: &Query<&mut Transform>,
    ground: &impl Fn(Vec2) -> f32,
) -> Option<(f32, Vec3)> {
    let points: Vec<Vec3> = held
        .iter()
        .filter_map(|h| Some((world(h.joint, parents, transforms)?, h)))
        .flat_map(|(m, h)| h.points.iter().map(move |p| m.transform_point3(*p)))
        .collect();
    let bottom = *points.iter().min_by(|a, b| a.y.total_cmp(&b.y))?;
    if bottom.y - ground(bottom.xz()) > NEAR {
        return None;
    }
    points
        .into_iter()
        .filter(|p| p.y < bottom.y + NEAR)
        .map(|p| (p.y - ground(p.xz()), p))
        .min_by(|a, b| a.0.total_cmp(&b.0))
}

fn stand(
    model: Entity,
    paws: &Paws,
    parents: &Query<&ChildOf>,
    transforms: &mut Query<&mut Transform>,
    ground: &impl Fn(Vec2) -> f32,
) {
    let Some(root) = world(model, parents, transforms) else {
        return;
    };
    let up = root.transform_vector3(Vec3::Y).normalize();
    let floor = Vec3::from(root.translation);
    // The feet hang from the body, so what the clip holds them at is read
    // before it moves.
    let lifts = lifts(paws, floor, up, parents, transforms);
    // The belly comes over whatever ridge is under it, and a crouching knee
    // over the bank beside it.
    let mut left = LIFT;
    for pass in 0..4 {
        plant(paws, &lifts, parents, transforms, ground);
        let Some((clear, _)) = lowest(&paws.body, parents, transforms, ground) else {
            break;
        };
        let rise = (-clear - 0.02).clamp(0.0, left);
        if rise == 0.0 || pass == 3 {
            break;
        }
        left -= rise;
        if let Some(joint) = paws.body.first().map(|h| h.joint)
            && let Some(frame) = parents
                .get(joint)
                .ok()
                .and_then(|p| world(p.parent(), parents, transforms))
            && let Ok(mut t) = transforms.get_mut(joint)
        {
            t.translation += frame.inverse().transform_vector3(Vec3::Y * rise);
        }
    }
    let across = root.transform_vector3(Vec3::X).normalize();
    raise(&paws.neck, &paws.head, across, parents, transforms, ground);
    raise(&paws.tail, &paws.end, across, parents, transforms, ground);
}

/// How far the clip holds each sole over the floor it was made on.
fn lifts(
    paws: &Paws,
    floor: Vec3,
    up: Vec3,
    parents: &Query<&ChildOf>,
    transforms: &Query<&mut Transform>,
) -> Vec<f32> {
    paws.legs
        .iter()
        .map(|(_, _, foot)| {
            let Some(m) = world(foot.joint, parents, transforms) else {
                return 0.0;
            };
            foot.points
                .iter()
                .map(|p| (m.transform_point3(*p) - floor).dot(up))
                .fold(f32::INFINITY, f32::min)
                .max(0.0)
        })
        .collect()
}

/// Bend each leg until its sole is `lifts` over the ground under it.
fn plant(
    paws: &Paws,
    lifts: &[f32],
    parents: &Query<&ChildOf>,
    transforms: &mut Query<&mut Transform>,
    ground: &impl Fn(Vec2) -> f32,
) {
    for ((thigh, shin, foot), lift) in paws.legs.iter().zip(lifts) {
        let at = |e: Entity, t: &Query<&mut Transform>| world(e, parents, t);
        let (Some(m_thigh), Some(m_shin), Some(m_foot)) = (
            at(*thigh, transforms),
            at(*shin, transforms),
            at(foot.joint, transforms),
        ) else {
            continue;
        };
        let clear = foot
            .points
            .iter()
            .map(|p| m_foot.transform_point3(*p))
            .map(|p| p.y - ground(p.xz()))
            .fold(f32::INFINITY, f32::min);
        let shift = lift - clear;
        if !shift.is_finite() || shift.abs() < 1e-4 {
            continue;
        }
        let ankle = Vec3::from(m_foot.translation);
        let (first, second) = two_bone(
            m_thigh.translation.into(),
            m_shin.translation.into(),
            ankle,
            ankle + Vec3::Y * shift,
        );
        if let Ok(mut t) = transforms.get_mut(*thigh) {
            t.rotation = turned(t.rotation, &m_thigh, first);
        }
        let after = Affine3A::from_rotation_translation(first * rotation_of(&m_shin), Vec3::ZERO);
        if let Ok(mut t) = transforms.get_mut(*shin) {
            t.rotation = turned(t.rotation, &after, second);
        }
        // The hoof keeps lying as it did.
        if let Some(now) = at(foot.joint, transforms)
            && let Ok(mut t) = transforms.get_mut(foot.joint)
        {
            let back = rotation_of(&m_foot) * rotation_of(&now).inverse();
            t.rotation = turned(t.rotation, &now, back);
        }
    }
}

/// Turn a chain of joints up about the animal's `across` until nothing it
/// holds is under the ground.
fn raise(
    chain: &[Entity],
    held: &[Held],
    across: Vec3,
    parents: &Query<&ChildOf>,
    transforms: &mut Query<&mut Transform>,
    ground: &impl Fn(Vec2) -> f32,
) {
    let mut turns = vec![0.0f32; chain.len()];
    for _ in 0..8 {
        let Some((clear, at)) = lowest(held, parents, transforms, ground) else {
            return;
        };
        if clear > -0.02 {
            return;
        }
        // How fast each joint raises the point, and an equal share of the
        // turn for those that can.
        let arms: Vec<f32> = chain
            .iter()
            .map(|e| {
                world(*e, parents, transforms)
                    .map_or(0.0, |m| across.cross(at - Vec3::from(m.translation)).y)
            })
            .collect();
        let total: f32 = arms.iter().map(|a| a.abs()).sum();
        if total < 0.5 {
            return;
        }
        let turn = -clear / total;
        for ((joint, arm), turned_by) in chain.iter().zip(&arms).zip(&mut turns) {
            let to = (*turned_by + turn * arm.signum()).clamp(-RAISE, RAISE);
            let by = Quat::from_axis_angle(across, to - *turned_by);
            *turned_by = to;
            if let Some(m) = world(*joint, parents, transforms)
                && let Ok(mut t) = transforms.get_mut(*joint)
            {
                t.rotation = turned(t.rotation, &m, by);
            }
        }
    }
}

#[cfg(all(test, not(target_arch = "wasm32")))]
#[path = "paws_tests.rs"]
mod tests;
