//! The shipped suits, posed by the shipped clips and these systems, measured
//! on their own drawn triangles.

use std::collections::HashMap;

use bevy::ecs::system::RunSystemOnce;

use super::super::beats::BeatKind;
use super::super::bones::{BeatBone, Bone, Reach, Reaches, rack_at, reach_arms};
use super::*;
use crate::art::iso_world::{cargo_slot, rack_bars};

const SUITS: [&str; 4] = ["surveyor", "engineer", "biologist", "cartographer"];
const ARM: [&str; 7] = [
    "LowerArm", "Wrist", "Thumb", "Index", "Middle", "Ring", "Pinky",
];

/// A channel's joint, what it moves, its times and its values.
pub(in crate::fx) struct Channel {
    joint: String,
    path: String,
    times: Vec<f32>,
    values: Vec<Vec4>,
}

pub(in crate::fx) struct Clip {
    pub(in crate::fx) name: String,
    pub(in crate::fx) length: f32,
    channels: Vec<Channel>,
}

impl Clip {
    pub(in crate::fx) fn sample(&self, time: f32) -> HashMap<(&str, &str), Vec4> {
        self.channels
            .iter()
            .map(|c| {
                let next = c.times.partition_point(|t| *t <= time);
                let (a, b) = (next.max(1) - 1, next.min(c.times.len() - 1));
                let span = c.times[b] - c.times[a];
                let u = if span > 0.0 {
                    (time - c.times[a]) / span
                } else {
                    0.0
                };
                let value = if c.path == "rotation" {
                    Quat::from_vec4(c.values[a])
                        .slerp(Quat::from_vec4(c.values[b]), u)
                        .into()
                } else {
                    c.values[a].lerp(c.values[b], u)
                };
                ((c.joint.as_str(), c.path.as_str()), value)
            })
            .collect()
    }
}

/// One drawn mesh: its places in the bind pose, faces and joint weights.
struct Shell {
    name: String,
    places: Vec<Vec3>,
    faces: Vec<[usize; 3]>,
    weights: Vec<[(usize, f32); 4]>,
}

pub(in crate::fx) struct Glb {
    pub(in crate::fx) doc: serde_json::Value,
    blob: Vec<u8>,
}

impl Glb {
    pub(in crate::fx) fn open(name: &str) -> Self {
        let folder = concat!(env!("CARGO_MANIFEST_DIR"), "/assets/mesh/");
        let bytes = std::fs::read(format!("{folder}thaw_{name}.glb")).unwrap();
        let size = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
        Glb {
            doc: serde_json::from_slice(&bytes[20..20 + size]).unwrap(),
            blob: bytes[28 + size..].to_vec(),
        }
    }

    /// An accessor's numbers, a row for each element.
    pub(in crate::fx) fn read(&self, accessor: &serde_json::Value) -> Vec<Vec<f32>> {
        let a = &self.doc["accessors"][accessor.as_u64().unwrap() as usize];
        let view = &self.doc["bufferViews"][a["bufferView"].as_u64().unwrap() as usize];
        let number = |v: &serde_json::Value| v.as_u64().unwrap_or(0) as usize;
        let wide = match a["type"].as_str().unwrap() {
            "SCALAR" => 1,
            "VEC2" => 2,
            "VEC3" => 3,
            "VEC4" => 4,
            _ => 16,
        };
        let size = match a["componentType"].as_u64().unwrap() {
            5121 => 1,
            5123 => 2,
            _ => 4,
        };
        let start = number(&view["byteOffset"]) + number(&a["byteOffset"]);
        let stride = number(&view["byteStride"]).max(size * wide);
        (0..number(&a["count"]))
            .map(|i| {
                (0..wide)
                    .map(|k| {
                        let at = start + i * stride + k * size;
                        let b = &self.blob[at..at + size];
                        match a["componentType"].as_u64().unwrap() {
                            5121 => b[0] as f32,
                            5123 => u16::from_le_bytes([b[0], b[1]]) as f32,
                            5125 => u32::from_le_bytes(b.try_into().unwrap()) as f32,
                            _ => f32::from_le_bytes(b.try_into().unwrap()),
                        }
                    })
                    .collect()
            })
            .collect()
    }

    /// Every node as an entity under `root`, posed as the file has it.
    pub(in crate::fx) fn spawn(&self, world: &mut World, root: Entity) -> Vec<Entity> {
        let nodes = self.doc["nodes"].as_array().unwrap();
        let floats = |v: &serde_json::Value, rest: &[f32]| -> Vec<f32> {
            v.as_array().map_or(rest.to_vec(), |v| {
                v.iter().map(|x| x.as_f64().unwrap() as f32).collect()
            })
        };
        let local = |n: &serde_json::Value| Transform {
            translation: Vec3::from_slice(&floats(&n["translation"], &[0.0; 3])),
            rotation: Quat::from_slice(&floats(&n["rotation"], &[0.0, 0.0, 0.0, 1.0])),
            scale: Vec3::from_slice(&floats(&n["scale"], &[1.0; 3])),
        };
        let made: Vec<Entity> = nodes
            .iter()
            .map(|n| world.spawn((local(n), ChildOf(root))).id())
            .collect();
        for (n, &entity) in nodes.iter().zip(&made) {
            for child in n["children"].as_array().into_iter().flatten() {
                let child = made[child.as_u64().unwrap() as usize];
                world.entity_mut(child).insert(ChildOf(entity));
            }
        }
        made
    }

    pub(in crate::fx) fn clips(&self) -> Vec<Clip> {
        let list = self.doc["animations"].as_array().unwrap();
        list.iter()
            .map(|a| {
                let channels: Vec<Channel> = a["channels"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .map(|c| {
                        let sampler = &a["samplers"][c["sampler"].as_u64().unwrap() as usize];
                        let node = c["target"]["node"].as_u64().unwrap() as usize;
                        let row = |r: Vec<f32>| {
                            Vec4::new(r[0], r[1], r[2], r.get(3).copied().unwrap_or(0.0))
                        };
                        Channel {
                            joint: self.doc["nodes"][node]["name"].as_str().unwrap().into(),
                            path: c["target"]["path"].as_str().unwrap().into(),
                            times: self.read(&sampler["input"]).concat(),
                            values: self.read(&sampler["output"]).into_iter().map(row).collect(),
                        }
                    })
                    .collect();
                let name = a["name"].as_str().unwrap();
                Clip {
                    name: name.rsplit('|').next().unwrap().into(),
                    length: channels
                        .iter()
                        .filter_map(|c| c.times.last().copied())
                        .fold(0.0, f32::max),
                    channels,
                }
            })
            .collect()
    }
}

/// A suit in a world of its own, with every joint an entity as in the game.
struct Suit {
    world: World,
    rest: HashMap<String, (Entity, Transform)>,
    joints: Vec<(Entity, Affine3A)>,
    names: Vec<String>,
    shells: Vec<Shell>,
    clips: Vec<Clip>,
}

impl Suit {
    fn load(role: &str) -> Self {
        let glb = Glb::open(&format!("scientist_{role}"));
        let nodes = glb.doc["nodes"].as_array().unwrap();
        let mut world = World::new();
        let root = world
            .spawn((IsoAgent::for_test(0), Transform::default()))
            .id();
        let shell = world
            .spawn((
                Transform::from_scale(Vec3::splat(SCIENTIST_SHELL_SCALE)),
                ChildOf(root),
            ))
            .id();
        let made = glb.spawn(&mut world, shell);
        let title = |i: usize| nodes[i]["name"].as_str().unwrap().to_string();
        let rest = (0..nodes.len())
            .map(|i| (title(i), (made[i], *world.get(made[i]).unwrap())))
            .collect::<HashMap<_, _>>();
        let skin = &glb.doc["skins"][0];
        let list: Vec<usize> = skin["joints"]
            .as_array()
            .unwrap()
            .iter()
            .map(|j| j.as_u64().unwrap() as usize)
            .collect();
        let binds: Vec<Affine3A> = glb
            .read(&skin["inverseBindMatrices"])
            .iter()
            .map(|m| Affine3A::from_mat4(Mat4::from_cols_slice(m)))
            .collect();
        let joints: Vec<(Entity, Affine3A)> = list
            .iter()
            .zip(&binds)
            .map(|(&i, &bind)| (made[i], bind))
            .collect();
        let names: Vec<String> = list.iter().map(|&i| title(i)).collect();
        let body = SuitBody {
            joints: JOINTS.map(|(_, name)| joints[names.iter().position(|n| n == name).unwrap()]),
            parts: PARTS.map(|p| {
                p.only
                    .is_none_or(|n| nodes.iter().any(|node| node["name"] == n))
            }),
            panel: None,
        };
        world.entity_mut(root).insert(body);
        for (joint, bone) in [
            (Joint::UpperArmR, Bone::UpperArmR),
            (Joint::LowerArmR, Bone::LowerArmR),
            (Joint::WristR, Bone::WristR),
            (Joint::UpperArmL, Bone::UpperArmL),
            (Joint::LowerArmL, Bone::LowerArmL),
            (Joint::WristL, Bone::WristL),
        ] {
            let name = JOINTS[joint as usize].1;
            let at = joints[names.iter().position(|n| n == name).unwrap()].0;
            world.entity_mut(at).insert(BeatBone::for_test(0, bone));
        }
        let mut shells = Vec::new();
        for node in nodes.iter().filter(|n| n["mesh"].is_u64()) {
            let mesh = &glb.doc["meshes"][node["mesh"].as_u64().unwrap() as usize];
            for part in mesh["primitives"].as_array().unwrap() {
                let field = |name: &str| glb.read(&part["attributes"][name]);
                shells.push(Shell {
                    name: node["name"].as_str().unwrap().into(),
                    places: field("POSITION")
                        .iter()
                        .map(|p| Vec3::from_slice(p))
                        .collect(),
                    faces: glb
                        .read(&part["indices"])
                        .concat()
                        .chunks(3)
                        .map(|f| [f[0] as usize, f[1] as usize, f[2] as usize])
                        .collect(),
                    weights: field("JOINTS_0")
                        .iter()
                        .zip(field("WEIGHTS_0"))
                        .map(|(j, w)| std::array::from_fn(|k| (j[k] as usize, w[k])))
                        .collect(),
                });
            }
        }
        let mut clips = glb.clips();
        clips.extend(Glb::open("scientist_clips").clips());
        Suit {
            world,
            rest,
            joints,
            names,
            shells,
            clips,
        }
    }

    /// Write the clip pose, or the even blend of two, as the animation does.
    fn play(&mut self, (clip, time, other): Moment) {
        let a = self.clips[clip].sample(time);
        let b = other.map(|(c, t)| self.clips[c].sample(t));
        for (name, (entity, rest)) in &self.rest {
            let mut t = *rest;
            let value = |path: &str| {
                let key = (name.as_str(), path);
                let (x, y) = (a.get(&key).copied(), b.as_ref().and_then(|b| b.get(&key)));
                match (x, y.copied()) {
                    (Some(x), Some(y)) if path == "rotation" => Some(Vec4::from(
                        Quat::from_vec4(x).slerp(Quat::from_vec4(y), 0.5),
                    )),
                    (Some(x), Some(y)) => Some(x.lerp(y, 0.5)),
                    (x, y) => x.or(y),
                }
            };
            if let Some(v) = value("translation") {
                t.translation = v.truncate();
            }
            if let Some(v) = value("rotation") {
                t.rotation = Quat::from_vec4(v).normalize();
            }
            if let Some(v) = value("scale") {
                t.scale = v.truncate();
            }
            *self.world.get_mut::<Transform>(*entity).unwrap() = t;
        }
    }

    fn clip(&self, name: &str) -> usize {
        self.clips.iter().position(|c| c.name == name).unwrap()
    }

    /// Where `joint` carries the bind pose, on the root.
    fn carried(&mut self, joint: Joint) -> Affine3A {
        self.world
            .run_system_once(
                move |bodies: Query<&SuitBody>,
                      parents: Query<&ChildOf>,
                      transforms: Query<&mut Transform>,
                      roots: Query<(), With<IsoAgent>>| {
                    let body = bodies.single().unwrap();
                    read(body, &parents, &transforms, &roots)
                        .unwrap()
                        .carried(joint)
                },
            )
            .unwrap()
    }

    /// Reach for `target` on the root with both hands, this far.
    fn reach(&mut self, target: Vec3, weight: f32) {
        self.world.insert_resource(Reaches(vec![Some(Reach {
            kind: BeatKind::Deposit,
            target,
            weight,
            cargo: None,
            lift: 0.0,
        })]));
        self.world.run_system_once(reach_arms).unwrap();
    }

    fn settle(&mut self) {
        self.world.run_system_once(clear_arms).unwrap();
        self.world.run_system_once(join_boots).unwrap();
    }

    /// Every shell's vertices as drawn, in suit meters on the root.
    fn drawn(&self) -> Vec<Vec<Vec3>> {
        let place = |mut e: Entity| {
            let mut m = self.world.get::<Transform>(e).unwrap().compute_affine();
            while let Some(parent) = self.world.get::<ChildOf>(e) {
                e = parent.parent();
                m = self.world.get::<Transform>(e).unwrap().compute_affine() * m;
            }
            m
        };
        let palette: Vec<Affine3A> = self
            .joints
            .iter()
            .map(|(e, bind)| place(*e) * *bind)
            .collect();
        self.shells
            .iter()
            .map(|shell| {
                shell
                    .places
                    .iter()
                    .zip(&shell.weights)
                    .map(|(p, w)| {
                        w.iter()
                            .map(|(j, w)| palette[*j].transform_point3(*p) * *w)
                            .sum::<Vec3>()
                            / SCIENTIST_SHELL_SCALE
                    })
                    .collect()
            })
            .collect()
    }

    /// How much of vertex `v` of `shell` the joints of one side's `parts` carry.
    fn share(&self, shell: &Shell, v: usize, parts: &[&str], side: &str) -> f32 {
        shell.weights[v]
            .iter()
            .filter(|(j, _)| {
                let name = &self.names[*j];
                name.ends_with(side) && parts.iter().any(|p| name.starts_with(p))
            })
            .map(|(_, w)| w)
            .sum()
    }
}

/// How many times the surface `faces` goes round `p`: about 1 inside, 0
/// outside, whatever cracks the surface has.
fn winding(p: Vec3, faces: &[[Vec3; 3]]) -> f32 {
    faces
        .iter()
        .map(|f| {
            let [a, b, c] = f.map(|v| v - p);
            let (x, y, z) = (a.length(), b.length(), c.length());
            let volume = a.dot(b.cross(c));
            volume.atan2(x * y * z + a.dot(b) * z + b.dot(c) * x + c.dot(a) * y)
        })
        .sum::<f32>()
        / std::f32::consts::TAU
}

fn distance(p: Vec3, [a, b, c]: [Vec3; 3]) -> f32 {
    let n = (b - a).cross(c - a);
    let inside = [(a, b), (b, c), (c, a)]
        .iter()
        .all(|(s, e)| (*e - *s).cross(p - *s).dot(n) >= 0.0);
    if inside && n.length_squared() > 1e-16 {
        return (p - a).dot(n.normalize()).abs();
    }
    [(a, b), (b, c), (c, a)]
        .iter()
        .map(|(s, e)| {
            let along =
                ((p - *s).dot(*e - *s) / (*e - *s).length_squared().max(1e-12)).clamp(0.0, 1.0);
            p.distance(s.lerp(*e, along))
        })
        .fold(f32::MAX, f32::min)
}

/// Whether `p` is in the solid `faces` or in the hollow they close off. The
/// suit is a shell with an inner wall, so its middle is outside the shell
/// itself; what is in there has the suit on every side, but for an armhole.
fn inside(p: Vec3, faces: &[[Vec3; 3]]) -> bool {
    if winding(p, faces) > 0.6 {
        return true;
    }
    let mut open = 0;
    for x in -1..=1 {
        for y in -1..=1 {
            for z in -1..=1 {
                // The six sides and the eight corners.
                if (x + y + z) % 2 == 0 {
                    continue;
                }
                let way = Vec3::new(x as f32 + 0.013, y as f32 - 0.017, z as f32 + 0.011);
                let met = faces.iter().any(|[a, b, c]| {
                    let (e, f) = (*b - *a, *c - *a);
                    let h = way.cross(f);
                    let det = e.dot(h);
                    let s = p - *a;
                    let u = s.dot(h) / det;
                    let q = s.cross(e);
                    let v = way.dot(q) / det;
                    u >= 0.0 && v >= 0.0 && u + v <= 1.0 && f.dot(q) / det > 0.0
                });
                open += usize::from(!met);
                if open > 1 {
                    return false;
                }
            }
        }
    }
    true
}

/// How deep the deepest of `points` is in the solid `faces`.
fn depth(points: &[Vec3], faces: &[[Vec3; 3]]) -> f32 {
    let boxes: Vec<(Vec3, Vec3)> = faces
        .iter()
        .map(|[a, b, c]| (a.min(*b).min(*c), a.max(*b).max(*c)))
        .collect();
    // A point inside has some of the surface over it, under it and on each
    // side. Few do, and only those are worth the full sum.
    let shut_in = |p: Vec3| {
        let mut seen = [false; 6];
        for (low, high) in &boxes {
            let over = [
                low.x <= p.x && p.x <= high.x,
                low.y <= p.y && p.y <= high.y,
                low.z <= p.z && p.z <= high.z,
            ];
            for axis in 0..3 {
                if over[(axis + 1) % 3] && over[(axis + 2) % 3] {
                    seen[axis * 2] |= high[axis] >= p[axis];
                    seen[axis * 2 + 1] |= low[axis] <= p[axis];
                }
            }
        }
        seen.iter().all(|s| *s)
    };
    points
        .iter()
        .filter(|p| shut_in(**p) && inside(**p, faces))
        .map(|p| {
            faces
                .iter()
                .map(|f| distance(*p, *f))
                .fold(f32::MAX, f32::min)
        })
        .fold(0.0, f32::max)
}

/// The deepest one forearm and hand goes into the body, and into the other arm.
fn arm_depths(suit: &Suit, side: &str) -> [f32; 2] {
    let other = if side == ".R" { ".L" } else { ".R" };
    let drawn = suit.drawn();
    let whole: Vec<&str> = ARM.iter().copied().chain(["UpperArm"]).collect();
    let (mut mine, mut body, mut across) = (Vec::new(), Vec::new(), Vec::new());
    for (shell, places) in suit.shells.iter().zip(&drawn) {
        for v in (0..places.len()).step_by(11) {
            if suit.share(shell, v, &ARM, side) > 0.9 {
                mine.push(places[v]);
            }
        }
        for face in &shell.faces {
            let corners = face.map(|v| places[v]);
            if face.iter().all(|&v| {
                suit.share(shell, v, &whole, ".R") + suit.share(shell, v, &whole, ".L") < 0.03
            }) {
                body.push(corners);
            } else if face
                .iter()
                .all(|&v| suit.share(shell, v, &whole, other) > 0.97)
            {
                across.push(corners);
            }
        }
    }
    assert!(mine.len() > 100 && body.len() > 10_000);
    [depth(&mine, &body), depth(&mine, &across)]
}

/// A pose as the game can show it: a clip at a moment, blended with another.
type Moment = (usize, f32, Option<(usize, f32)>);

/// Every clip at moments through it, and each blended with the idle stance.
fn moments(suit: &Suit, count: usize) -> Vec<Moment> {
    let idle = suit.clip("Idle_Neutral");
    (0..suit.clips.len())
        // Nothing in the game plays it.
        .filter(|&c| suit.clips[c].name != "Push")
        .flat_map(|c| {
            let length = suit.clips[c].length;
            (0..count).flat_map(move |i| {
                let time = length * (i as f32 + 0.5) / count as f32;
                [(c, time, None), (c, time, Some((idle, 0.0)))]
            })
        })
        .collect()
}

/// Run `look` on every suit in every moment, a suit to a thread, and return
/// the largest result with where it was.
fn worst(count: usize, look: fn(&mut Suit, Moment) -> f32) -> (f32, String) {
    std::thread::scope(|scope| {
        let jobs: Vec<_> = SUITS
            .into_iter()
            .flat_map(|role| (0..4).map(move |part| (role, part)))
            .map(|(role, part)| {
                scope.spawn(move || {
                    let mut suit = Suit::load(role);
                    let mut worst = (0.0, String::new());
                    for moment in moments(&suit, count).into_iter().skip(part).step_by(4) {
                        let much = look(&mut suit, moment);
                        if much > worst.0 {
                            let name = &suit.clips[moment.0].name;
                            let blend = if moment.2.is_some() { " with idle" } else { "" };
                            worst = (much, format!("{role} {name}{blend} at {:.2}", moment.1));
                        }
                    }
                    worst
                })
            })
            .collect();
        jobs.into_iter()
            .map(|j| j.join().unwrap())
            .fold((0.0, String::new()), |a, b| if b.0 > a.0 { b } else { a })
    })
}

#[test]
fn no_forearm_or_glove_goes_into_the_suit_or_the_other_arm() {
    let deepest = |suit: &Suit| {
        [".R", ".L"]
            .into_iter()
            .flat_map(|side| arm_depths(suit, side))
            .fold(0.0, f32::max)
    };
    let mut suit = Suit::load("surveyor");
    let look = suit.clip("Idle_Look");
    suit.play((look, 0.5, None));
    assert!(
        deepest(&suit) > 0.02,
        "the clip alone puts the arm in the belt"
    );
    let (much, place) = worst(5, |suit, moment| {
        suit.play(moment);
        suit.settle();
        [".R", ".L"]
            .into_iter()
            .flat_map(|side| arm_depths(suit, side))
            .fold(0.0, f32::max)
    });
    println!("arms: {much:.3} {place}");
    assert!(much < 0.01, "{much:.3} m deep: {place}");
}

#[test]
fn no_part_of_the_suit_is_pulled_into_a_sheet() {
    let (much, place) = worst(5, |suit, moment| {
        suit.play(moment);
        suit.settle();
        let drawn = suit.drawn();
        suit.shells
            .iter()
            .zip(&drawn)
            .flat_map(|(shell, places)| {
                shell.faces.iter().flat_map(|&[a, b, c]| {
                    [(a, b), (b, c), (c, a)].map(|(s, e)| {
                        places[s].distance(places[e]) - shell.places[s].distance(shell.places[e])
                    })
                })
            })
            .fold(0.0, f32::max)
    });
    println!("stretch: {much:.3} {place}");
    assert!(much < 0.2, "an edge {much:.3} m longer than made: {place}");
}

#[test]
fn the_helmet_leans_back_clear_of_the_pack() {
    let (much, place) = worst(8, |suit, moment| {
        suit.play(moment);
        let drawn = suit.drawn();
        let (mut pack, mut helmet) = (Vec::new(), Vec::new());
        for (shell, places) in suit.shells.iter().zip(&drawn) {
            if shell.name == "pressure helmet" {
                helmet.extend(shell.faces.iter().map(|f| f.map(|v| places[v])));
            }
            for (v, place) in shell.places.iter().enumerate() {
                let chest = shell.weights[v]
                    .iter()
                    .any(|(j, w)| *w > 0.99 && suit.names[*j] == "Chest");
                if chest && place.z < -0.12 {
                    pack.push(places[v]);
                }
            }
        }
        assert!(pack.len() > 300 && helmet.len() > 100);
        depth(&pack, &helmet)
    });
    println!("pack: {much:.3} {place}");
    assert!(much < 0.02, "{much:.3} m deep: {place}");
}

#[test]
fn a_rack_narrower_than_the_pack_is_inside_it() {
    let mut suit = Suit::load("surveyor");
    let walk = suit.clip("Walk");
    suit.play((walk, 0.3, None));
    // The bars hang on the chest bone, as `mount_cargo_on_spine` puts them.
    let slot = suit.names.iter().position(|n| n == "Chest").unwrap();
    let bind = suit.joints[slot].1;
    let chest = suit.carried(Joint::Chest) * bind.inverse();
    let drawn = suit.drawn();
    let faces: Vec<[Vec3; 3]> = suit
        .shells
        .iter()
        .zip(&drawn)
        .flat_map(|(shell, places)| shell.faces.iter().map(|f| f.map(|v| places[v])))
        .collect();
    // The share of a bar's corners and edges that show outside the suit.
    let showing = |bar: Transform| {
        let points = (0..27).map(|i| {
            let at = Vec3::new((i % 3) as f32, (i / 3 % 3) as f32, (i / 9) as f32) * 0.5 - 0.5;
            chest.transform_point3(bar.transform_point(at)) / SCIENTIST_SHELL_SCALE
        });
        points.filter(|p| !inside(*p, &faces)).count() as f32 / 27.0
    };
    for (middle, size) in rack_bars() {
        let on_root = Transform::from_translation(middle / SCIENTIST_SHELL_SCALE)
            .with_scale(size / SCIENTIST_SHELL_SCALE);
        let rest = Transform::from_matrix(Mat4::from(bind * on_root.compute_affine()));
        let narrow = rest.with_scale(rest.scale * Vec3::new(0.1, 1.0, 1.0));
        assert!(showing(narrow) > 0.3, "left in place it sticks out");
        for width in [0.05, 0.3, 0.6] {
            let shown = showing(rack_at(&rest, width));
            assert_eq!(shown, 0.0, "{middle} at {width}");
        }
        assert_eq!(rack_at(&rest, 1.0), rest);
    }
}

#[test]
fn a_boot_stays_on_its_shin() {
    // How far apart the shin and the boot carry the same boot neck.
    let (much, place) = worst(8, |suit, moment| {
        suit.play(moment);
        suit.settle();
        LEGS.into_iter()
            .enumerate()
            .map(|(side, [_, shin, boot])| {
                let ankle = mirrored(ANKLE_R, side);
                let [a, b] = [shin, boot].map(|j| suit.carried(j).transform_point3(ankle));
                a.distance(b) / SCIENTIST_SHELL_SCALE
            })
            .fold(0.0, f32::max)
    });
    println!("ankle: {much:.3} {place}");
    assert!(much < 0.03, "{much:.3} m apart: {place}");
}

#[test]
fn a_load_goes_round_the_body_to_the_hand() {
    for role in SUITS {
        let mut suit = Suit::load(role);
        let work = suit.clip("Interact");
        let (mut round, mut through) = (0.0_f32, 0.0_f32);
        for slot in 0..4 {
            for step in 0..=20 {
                let u = step as f32 / 20.0;
                suit.play((work, 0.5, None));
                let chest = suit.carried(Joint::Chest);
                let from = (chest * Affine3A::from_scale(Vec3::splat(1.0 / 1.4)))
                    .transform_point3(cargo_slot(0, slot));
                suit.reach(Vec3::new(0.0, 1.3, 0.9), u);
                suit.settle();
                let mut state = bevy::ecs::system::SystemState::<(
                    Query<&SuitBody>,
                    Query<&ChildOf>,
                    Query<&mut Transform>,
                    Query<(), With<IsoAgent>>,
                )>::new(&mut suit.world);
                let (bodies, parents, transforms, roots) = state.get_mut(&mut suit.world).unwrap();
                let body = bodies.single().unwrap();
                let at = body.carry(from, u, &parents, &transforms, &roots).unwrap();
                let hand = read(body, &parents, &transforms, &roots)
                    .unwrap()
                    .at(Joint::WristR);
                let drawn = suit.drawn();
                // The body and helmet as drawn, without the role's own case.
                let mut faces = Vec::new();
                for (shell, places) in suit.shells.iter().zip(&drawn) {
                    if shell.name.starts_with("S0") || shell.name.starts_with("survey ") {
                        continue;
                    }
                    faces.extend(
                        shell
                            .faces
                            .iter()
                            .filter(|f| {
                                f.iter().all(|&v| {
                                    let arm: Vec<&str> =
                                        ARM.iter().copied().chain(["UpperArm"]).collect();
                                    suit.share(shell, v, &arm, ".R") < 0.03
                                })
                            })
                            .map(|f| f.map(|v| places[v])),
                    );
                }
                // The tub is 0.3 across on the root.
                let tub = |middle: Vec3| -> Vec<Vec3> {
                    let mut out = vec![middle / 1.4];
                    for i in 0..8 {
                        let turn = i as f32 * std::f32::consts::TAU / 8.0;
                        for y in [-0.17, -0.05, 0.09] {
                            out.push(
                                (middle + Vec3::new(turn.cos() * 0.15, y, turn.sin() * 0.15)) / 1.4,
                            );
                        }
                    }
                    out
                };
                round = round.max(depth(&tub(at), &faces));
                through = through.max(depth(&tub(from.lerp(hand, u)), &faces));
            }
        }
        println!("load: {role} round {round:.3} straight {through:.3}");
        assert!(
            through > 0.02,
            "a straight line goes through the body: {through:.3}"
        );
        assert!(round < 0.02, "{role}: {round:.3} m into the body");
    }
}

#[test]
fn a_load_leaves_the_pack_without_going_into_it() {
    // The crate's front lip rests in the case, so what counts is how much
    // deeper it goes on its way to the hand.
    for (agent, role) in SUITS.into_iter().enumerate() {
        let mut suit = Suit::load(role);
        let work = suit.clip("Interact");
        for slot in 0..4 {
            let mut rest = 0.0_f32;
            for step in 0..=24 {
                let u = step as f32 / 30.0;
                suit.play((work, 0.5, None));
                let chest = suit.carried(Joint::Chest);
                let from = (chest * Affine3A::from_scale(Vec3::splat(1.0 / 1.4)))
                    .transform_point3(cargo_slot(agent, slot));
                suit.reach(Vec3::new(0.0, 1.3, 0.9), u);
                suit.settle();
                let mut state = bevy::ecs::system::SystemState::<(
                    Query<&SuitBody>,
                    Query<&ChildOf>,
                    Query<&mut Transform>,
                    Query<(), With<IsoAgent>>,
                )>::new(&mut suit.world);
                let (bodies, parents, transforms, roots) = state.get_mut(&mut suit.world).unwrap();
                let body = bodies.single().unwrap();
                let at = body.carry(from, u, &parents, &transforms, &roots).unwrap();
                let turn = Quat::from_mat3a(&chest.matrix3);
                let mut tub = Vec::new();
                for x in -3_i32..=3 {
                    for y in [-0.17, -0.11, -0.05, 0.02, 0.09] {
                        for z in -3_i32..=3 {
                            if x.abs() == 3 || z.abs() == 3 {
                                let p = Vec3::new(x as f32, 0.0, z as f32) * 0.05;
                                tub.push((at + turn * (p + Vec3::Y * y)) / 1.4);
                            }
                        }
                    }
                }
                let drawn = suit.drawn();
                let mut most = (0.0, "");
                for (shell, places) in suit.shells.iter().zip(&drawn) {
                    let faces: Vec<_> = shell.faces.iter().map(|f| f.map(|v| places[v])).collect();
                    let d = depth(&tub, &faces);
                    if d > most.0 {
                        most = (d, &shell.name);
                    }
                }
                if step == 0 {
                    rest = most.0;
                }
                assert!(
                    most.0 < 0.025_f32.max(rest + 0.005),
                    "{role}'s crate {slot} goes {:.3} m into {} at {u:.2}",
                    most.0,
                    most.1
                );
            }
        }
    }
}

#[test]
fn a_hand_and_its_crate_stop_at_the_panel() {
    /// Suit meters: how near the front of the bay is, and the most anything
    /// goes past it.
    const FRONT: f32 = 0.45;
    const MOST: f32 = 0.03;
    for (agent, role) in SUITS.into_iter().enumerate() {
        let mut suit = Suit::load(role);
        let work = suit.clip("Interact");
        for panel in [false, true] {
            let mut past = [f32::MIN; 2];
            for (u, height) in [(0.3, 1.0), (0.5, 1.3), (0.7, 1.5)] {
                suit.play((work, u, None));
                let chest = suit.carried(Joint::Chest);
                let from = (chest * Affine3A::from_scale(Vec3::splat(1.0 / 1.4)))
                    .transform_point3(cargo_slot(agent, 0));
                let mut state =
                    bevy::ecs::system::SystemState::<Query<&mut SuitBody>>::new(&mut suit.world);
                state
                    .get_mut(&mut suit.world)
                    .unwrap()
                    .single_mut()
                    .unwrap()
                    .panel = panel.then_some((Vec3::Z * FRONT * 1.4, Vec3::NEG_Z));
                suit.reach(Vec3::new(0.0, height, 0.8), 1.0);
                suit.settle();
                let mut state = bevy::ecs::system::SystemState::<(
                    Query<&SuitBody>,
                    Query<&ChildOf>,
                    Query<&mut Transform>,
                    Query<(), With<IsoAgent>>,
                )>::new(&mut suit.world);
                let (bodies, parents, transforms, roots) = state.get_mut(&mut suit.world).unwrap();
                let body = bodies.single().unwrap();
                let at = body
                    .carry(from, 1.0, &parents, &transforms, &roots)
                    .unwrap();
                let hand = suit
                    .drawn()
                    .iter()
                    .flatten()
                    .map(|p| p.z)
                    .fold(f32::MIN, f32::max);
                past[0] = past[0].max(hand - FRONT);
                past[1] = past[1].max((at.z + 0.15) / 1.4 - FRONT);
            }
            println!(
                "panel: {role} {panel} hand {:.3} crate {:.3}",
                past[0], past[1]
            );
            assert_eq!(past.iter().all(|p| *p < MOST), panel, "{role}: {past:?}");
        }
    }
}

#[test]
fn a_steep_bank_ahead_is_kept_out_of_the_hands() {
    // Up at 45 degrees along X from the foot of it at 2.
    let ground = |p: Vec2| (p.x - 2.0).max(0.0);
    let (point, out) = bank(Vec3::ZERO, Vec2::X, &ground).unwrap();
    assert!((point.y - 4.6).abs() < 1e-4 && point.y == point.x - 2.0);
    assert!(out.distance(Vec3::new(-1.0, 1.0, 0.0).normalize()) < 1e-4);
    assert_eq!(bank(Vec3::ZERO, Vec2::Y, &ground), None);
    assert_eq!(bank(Vec3::ZERO, Vec2::NEG_X, &ground), None);
}

#[test]
fn a_bank_higher_to_one_side_is_kept_out_of_that_hand() {
    // A run along X whose bluff rises off to the side, along (0.5, -0.86).
    let up = Vec2::new(0.5, -0.86).normalize();
    let ground = |p: Vec2| (p.dot(up) - 1.5).max(0.0) * 1.85;
    let (point, out) = bank(Vec3::ZERO, Vec2::X, &ground).unwrap();
    // Where the drawn glove went in: beside the suit, at its waist.
    let glove = Vec3::new(3.2, 7.7, -5.4);
    assert!(ground(glove.xz()) - glove.y > 0.5);
    assert!((glove - point).dot(out) < -0.3, "{point} {out}");
    // What rises behind it is no matter to the hands in front.
    assert_eq!(bank(Vec3::ZERO, -up, &ground), None);
}

#[test]
fn the_cuff_bears_the_weight_when_the_shin_turns_down() {
    // The trailing right boot on the slope in One More Reading. These are
    // the offsets of the same rim vertex carried by the two joints.
    let shin = Vec3::new(0.37831, -1.09682, -0.05554);
    let foot = Vec3::new(-0.83579, -0.58435, -0.55613);
    let dy = 0.476;
    let samples = [(shin, foot, CUFF[1].1); 3];
    let lift = cuff_lift(&samples, Quat::IDENTITY, &|p| -dy - p.y);
    assert!((lift - 0.581).abs() < 0.002);
    let clear = cuff_lift(&samples, Quat::IDENTITY, &|p| -dy - p.y - lift);
    assert!(clear < 0.001);
    assert_eq!(
        cuff_lift(
            &samples,
            Quat::from_rotation_z(std::f32::consts::PI),
            &|p| -dy - p.y
        ),
        0.0
    );
}
