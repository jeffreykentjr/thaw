//! The shipped animals in their own clips on uneven ground, measured on
//! every vertex they are drawn with.

use bevy::ecs::system::RunSystemOnce;

use super::super::clearance::tests::{Clip, Glb};
use super::*;

const SCALE: f32 = 1.2;

struct Beast {
    world: World,
    model: Entity,
    rest: HashMap<String, (Entity, Transform)>,
    joints: Vec<(Entity, Affine3A)>,
    skin: Vec<(Vec3, [(usize, f32); 4])>,
    clips: Vec<Clip>,
}

impl Beast {
    /// The animal facing east at the middle of the map.
    fn load(name: &str) -> Self {
        let glb = Glb::open(name);
        let nodes = glb.doc["nodes"].as_array().unwrap();
        let mut world = World::new();
        let model = world
            .spawn(
                Transform::from_rotation(Quat::from_rotation_y(std::f32::consts::FRAC_PI_2))
                    .with_scale(Vec3::splat(SCALE)),
            )
            .id();
        let made = glb.spawn(&mut world, model);
        let title = |i: usize| nodes[i]["name"].as_str().unwrap().to_string();
        let skin = &glb.doc["skins"][0];
        let joints: Vec<(Entity, Affine3A)> = skin["joints"]
            .as_array()
            .unwrap()
            .iter()
            .zip(glb.read(&skin["inverseBindMatrices"]))
            .map(|(j, m)| {
                let bind = Affine3A::from_mat4(Mat4::from_cols_slice(&m));
                (made[j.as_u64().unwrap() as usize], bind)
            })
            .collect();
        let mut points = Vec::new();
        for mesh in glb.doc["meshes"].as_array().unwrap() {
            for part in mesh["primitives"].as_array().unwrap() {
                let field = |name: &str| glb.read(&part["attributes"][name]);
                let bones = field("JOINTS_0").into_iter().zip(field("WEIGHTS_0"));
                points.extend(field("POSITION").iter().zip(bones).map(|(p, (j, w))| {
                    (
                        Vec3::from_slice(p),
                        std::array::from_fn(|k| (j[k] as usize, w[k])),
                    )
                }));
            }
        }
        let mut clouds: HashMap<String, (Entity, Vec<Vec3>)> = (0..nodes.len())
            .map(|i| (title(i), (made[i], Vec::new())))
            .collect();
        let owners: HashMap<Entity, String> =
            clouds.iter().map(|(n, (e, _))| (*e, n.clone())).collect();
        for (p, weights) in &points {
            let most = weights.iter().max_by(|a, b| a.1.total_cmp(&b.1)).unwrap().0;
            let (joint, bind) = joints[most];
            let cloud = &mut clouds.get_mut(&owners[&joint]).unwrap().1;
            cloud.push(bind.transform_point3(*p));
        }
        for (_, points) in clouds.values_mut() {
            *points = outermost(points);
        }
        world
            .entity_mut(model)
            .insert(Paws::new(&clouds).expect(name));
        let rest = (0..nodes.len())
            .map(|i| (title(i), (made[i], *world.get(made[i]).unwrap())))
            .collect();
        Beast {
            world,
            model,
            rest,
            joints,
            skin: points,
            clips: glb.clips(),
        }
    }

    fn play(&mut self, clip: usize, share: f32) {
        let clip = &self.clips[clip];
        let pose = clip.sample(share * clip.length);
        for (name, (entity, rest)) in &self.rest {
            let mut t = *rest;
            if let Some(v) = pose.get(&(name.as_str(), "translation")) {
                t.translation = v.truncate();
            }
            if let Some(v) = pose.get(&(name.as_str(), "rotation")) {
                t.rotation = Quat::from_vec4(*v).normalize();
            }
            *self.world.get_mut::<Transform>(*entity).unwrap() = t;
        }
    }

    fn stand(&mut self, ground: fn(Vec2) -> f32) {
        self.world
            .run_system_once(
                move |models: Query<(Entity, &Paws)>,
                      parents: Query<&ChildOf>,
                      mut transforms: Query<&mut Transform>| {
                    let (model, paws) = models.single().unwrap();
                    stand(model, paws, &parents, &mut transforms, &ground);
                },
            )
            .unwrap();
    }

    /// How far each drawn vertex is over the ground, with its joint's name.
    fn over(&mut self, ground: fn(Vec2) -> f32) -> Vec<(String, f32)> {
        let list: Vec<Entity> = self.joints.iter().map(|j| j.0).collect();
        let at = self
            .world
            .run_system_once(
                move |parents: Query<&ChildOf>, transforms: Query<&mut Transform>| {
                    list.iter()
                        .map(|e| world(*e, &parents, &transforms).unwrap())
                        .collect::<Vec<_>>()
                },
            )
            .unwrap();
        let frames: Vec<Affine3A> = at
            .iter()
            .zip(&self.joints)
            .map(|(m, (_, bind))| *m * *bind)
            .collect();
        let names: HashMap<Entity, &String> = self.rest.iter().map(|(n, (e, _))| (*e, n)).collect();
        self.skin
            .iter()
            .map(|(p, weights)| {
                let at: Vec3 = weights
                    .iter()
                    .map(|(j, w)| frames[*j].transform_point3(*p) * *w)
                    .sum();
                let most = weights.iter().max_by(|a, b| a.1.total_cmp(&b.1)).unwrap().0;
                (names[&self.joints[most].0].clone(), at.y - ground(at.xz()))
            })
            .collect()
    }
}

/// Grounds the feet's plane cannot follow: a bank under the head, a
/// crossways ridge, a dip under one side, and level ground.
type Ground = fn(Vec2) -> f32;
const GROUNDS: [(&str, Ground); 4] = [
    ("level", |_| 0.0),
    ("bank", |p| ((p.x - 4.0) * 0.35).clamp(0.0, 3.0)),
    ("ridge", |p| 1.2 - (p.x.abs() * 0.3).min(1.2)),
    ("dip", |p| {
        (p.x * 0.35).sin() * 0.7 + (p.y * 0.5).sin() * 0.5
    }),
];

const BEASTS: [&str; 5] = [
    "grazer",
    "grazer_striking",
    "seed_carrier",
    "stalker",
    "ore_mite",
];

#[test]
fn no_animal_is_in_the_ground_it_stands_on() {
    let mut faults = Vec::new();
    for name in BEASTS {
        let mut beast = Beast::load(name);
        for clip in 0..beast.clips.len() {
            for (place, ground) in GROUNDS {
                let mut worst = (0.0f32, String::new(), 0.0);
                for k in 0..10 {
                    let share = k as f32 / 10.0;
                    beast.play(clip, share);
                    beast.stand(ground);
                    for (joint, over) in beast.over(ground) {
                        if over < worst.0 {
                            worst = (over, joint, share);
                        }
                    }
                }
                if worst.0 < -0.4 {
                    let clip = &beast.clips[clip].name;
                    faults.push(format!("{name} {clip} on the {place}: {worst:?}"));
                }
            }
        }
    }
    assert!(faults.is_empty(), "{}", faults.join("\n"));
}

#[test]
fn feet_the_clip_plants_stay_on_the_ground() {
    let mut faults = Vec::new();
    for name in BEASTS {
        let mut beast = Beast::load(name);
        let soles = |over: Vec<(String, f32)>| {
            let mut low: HashMap<String, f32> = HashMap::new();
            for (joint, over) in over.into_iter().filter(|(j, _)| j.starts_with("Foot")) {
                let low = low.entry(joint).or_insert(f32::INFINITY);
                *low = low.min(over);
            }
            low
        };
        for clip in 0..beast.clips.len() {
            for (place, ground) in GROUNDS {
                for k in 0..10 {
                    let share = k as f32 / 10.0;
                    beast.play(clip, share);
                    let held = soles(beast.over(|_| 0.0));
                    beast.stand(ground);
                    for (foot, over) in soles(beast.over(ground)) {
                        if (over - held[&foot]).abs() > 0.3 {
                            let clip = &beast.clips[clip].name;
                            faults.push(format!(
                                "{name} {clip} {share} on the {place}: {foot} {over} for {}",
                                held[&foot]
                            ));
                        }
                    }
                }
            }
        }
    }
    assert!(faults.is_empty(), "{}", faults.join("\n"));
}

#[test]
fn a_pose_that_clears_the_ground_is_left_alone() {
    for name in ["grazer", "stalker"] {
        let mut beast = Beast::load(name);
        beast.play(0, 0.3);
        let before = beast.over(|_| 0.0);
        beast.stand(|_| 0.0);
        for ((joint, a), (_, b)) in before.iter().zip(beast.over(|_| 0.0)) {
            assert!((a - b).abs() < 0.02, "{name} {joint}: {a} to {b}");
        }
        assert!(beast.world.get::<Paws>(beast.model).is_some());
    }
}
