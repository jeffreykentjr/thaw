//! Dresses many maps with the game's own spawn systems and measures what they
//! would draw: every rock, crystal and root in the ground, and no piece grown
//! through the station, a vent, a work site or a different kind of scenery.
//!
//! The maps are every mission and challenge map and worlds from the creator
//! generator (`tools/viewer/scenery_maps.py`). The triangles are the model
//! files' and the built meshes', in world space.

use std::collections::{BTreeMap, HashMap};

use bevy::mesh::VertexAttributeValues;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;
use serde_json::Value;

use crate::devtools::bodies::{Shape, overlap};
use crate::replay::{MapData, Replay};

use super::seating::Model;

/// Vertices nearer than this are one.
const WELD: f32 = 0.03;
/// A rim may show this much light under it: 3 cm at the game's scale.
const LIGHT: f32 = 0.3;
/// Pieces may touch this deep.
const TOUCH: f32 = 0.6;

const MODELS: [(Model, &str, &str); 11] = [
    (Model::Scree, "SCREE", "thaw_scree_cluster.glb#Scene0"),
    (Model::MossRocks, "MOSS_ROCKS", "thaw_moss_rocks.glb#Scene0"),
    (Model::Ore, "ORE", "thaw_geothermal_site.glb#Scene0"),
    (
        Model::Crystals,
        "CRYSTALS",
        "thaw_crystal_cluster.glb#Scene0",
    ),
    (Model::Shelf, "SHELF", "thaw_crystal_cluster.glb#Scene1"),
    (Model::Cryo, "CRYO", "thaw_cryo_outcrop.glb#Scene0"),
    (Model::Colony, "COLONY", "thaw_moss_colony.glb#Scene0"),
    (Model::Adult, "ADULT", "thaw_trellis_moss_adult.glb#Scene0"),
    (
        Model::Juvenile,
        "JUVENILE",
        "thaw_trellis_moss_juvenile.glb#Scene0",
    ),
    (Model::Spent, "SPENT", "thaw_trellis_moss_spent.glb#Scene0"),
    (Model::Frond, "FROND", "thaw_trellis_moss_frond.glb#Scene0"),
];

/// The triangles of one scene of a model file, in the scene's space.
fn model(scene: &str) -> Vec<[Vec3; 3]> {
    let (file, index) = scene.split_once("#Scene").unwrap();
    let path = format!("{}/assets/mesh/{file}", env!("CARGO_MANIFEST_DIR"));
    let bytes = std::fs::read(&path).unwrap_or_else(|e| panic!("{path}: {e}"));
    let word = |at: usize| u32::from_le_bytes(bytes[at..at + 4].try_into().unwrap()) as usize;
    let json: Value = serde_json::from_slice(&bytes[20..20 + word(12)]).unwrap();
    let data = &bytes[28 + word(12)..];
    let number = |v: &Value, fallback: usize| v.as_u64().map_or(fallback, |n| n as usize);
    let read = |accessor: &Value| -> (usize, usize, usize, usize) {
        let accessor = &json["accessors"][number(accessor, 0)];
        let view = &json["bufferViews"][number(&accessor["bufferView"], 0)];
        let kind = number(&accessor["componentType"], 0);
        let start = number(&view["byteOffset"], 0) + number(&accessor["byteOffset"], 0);
        (
            start,
            number(&view["byteStride"], 0),
            number(&accessor["count"], 0),
            kind,
        )
    };
    let mut out = Vec::new();
    let mut open: Vec<(usize, Mat4)> = json["scenes"][index.parse::<usize>().unwrap()]["nodes"]
        .as_array()
        .unwrap()
        .iter()
        .map(|n| (number(n, 0), Mat4::IDENTITY))
        .collect();
    while let Some((node, parent)) = open.pop() {
        let node = &json["nodes"][node];
        let list = |key: &str, fallback: &[f32]| -> Vec<f32> {
            node[key].as_array().map_or(fallback.to_vec(), |v| {
                v.iter().map(|n| n.as_f64().unwrap() as f32).collect()
            })
        };
        let matrix = list("matrix", &[]);
        let own = if matrix.is_empty() {
            Mat4::from_scale_rotation_translation(
                Vec3::from_slice(&list("scale", &[1.0; 3])),
                Quat::from_slice(&list("rotation", &[0.0, 0.0, 0.0, 1.0])),
                Vec3::from_slice(&list("translation", &[0.0; 3])),
            )
        } else {
            Mat4::from_cols_slice(&matrix)
        };
        let place = parent * own;
        for child in node["children"].as_array().into_iter().flatten() {
            open.push((number(child, 0), place));
        }
        let Some(mesh) = node["mesh"].as_u64() else {
            continue;
        };
        for part in json["meshes"][mesh as usize]["primitives"]
            .as_array()
            .unwrap()
        {
            let (start, stride, count, _) = read(&part["attributes"]["POSITION"]);
            let stride = if stride == 0 { 12 } else { stride };
            let points: Vec<Vec3> = (0..count)
                .map(|i| {
                    let at = start + i * stride;
                    let f = |k: usize| {
                        f32::from_le_bytes(data[at + k * 4..at + k * 4 + 4].try_into().unwrap())
                    };
                    place.transform_point3(Vec3::new(f(0), f(1), f(2)))
                })
                .collect();
            let (start, _, count, kind) = read(&part["indices"]);
            let corners: Vec<usize> = (0..count)
                .map(|i| match kind {
                    5125 => word_at(data, start + i * 4),
                    5123 => usize::from(u16::from_le_bytes(
                        data[start + i * 2..start + i * 2 + 2].try_into().unwrap(),
                    )),
                    _ => usize::from(data[start + i]),
                })
                .collect();
            out.extend(
                corners
                    .as_chunks::<3>()
                    .0
                    .iter()
                    .map(|t| t.map(|i| points[i])),
            );
        }
    }
    out
}

fn word_at(data: &[u8], at: usize) -> usize {
    u32::from_le_bytes(data[at..at + 4].try_into().unwrap()) as usize
}

/// One connected shell and the points of its lower rim: its open bottom edge,
/// or the underside of a closed one. A scan's is the lowest eighth.
struct Shell {
    rim: Vec<Vec3>,
    low: f32,
    faces: usize,
}

fn shells(triangles: &[[Vec3; 3]], scanned: bool) -> Vec<Shell> {
    let mut ids: HashMap<IVec3, usize> = HashMap::new();
    let mut points = Vec::new();
    let faces: Vec<[usize; 3]> = triangles
        .iter()
        .map(|t| {
            t.map(|p| {
                *ids.entry((p / WELD).round().as_ivec3()).or_insert_with(|| {
                    points.push(p);
                    points.len() - 1
                })
            })
        })
        .filter(|[a, b, c]| a != b && b != c && a != c)
        .collect();
    let mut parent: Vec<usize> = (0..points.len()).collect();
    fn find(parent: &mut [usize], mut i: usize) -> usize {
        while parent[i] != i {
            parent[i] = parent[parent[i]];
            i = parent[i];
        }
        i
    }
    let mut edges: HashMap<(usize, usize), u32> = HashMap::new();
    for [a, b, c] in &faces {
        for (u, v) in [(*a, *b), (*b, *c), (*c, *a)] {
            *edges.entry((u.min(v), u.max(v))).or_default() += 1;
            let (u, v) = (find(&mut parent, u), find(&mut parent, v));
            parent[u] = v;
        }
    }
    let mut open = vec![false; points.len()];
    for (&(a, b), &count) in &edges {
        if count == 1 {
            open[a] = true;
            open[b] = true;
        }
    }
    let mut under = vec![false; points.len()];
    for face in &faces {
        let [a, b, c] = face.map(|i| points[i]);
        if (b - a).cross(c - a).normalize_or_zero().y < -0.7 {
            face.iter().for_each(|&i| under[i] = true);
        }
    }
    let mut groups: BTreeMap<usize, (Vec<usize>, usize)> = BTreeMap::new();
    for i in 0..points.len() {
        let root = find(&mut parent, i);
        groups.entry(root).or_default().0.push(i);
    }
    for [a, ..] in &faces {
        let root = find(&mut parent, *a);
        groups.get_mut(&root).unwrap().1 += 1;
    }
    groups
        .into_values()
        .filter(|(_, faces)| *faces >= 4)
        .map(|(all, faces)| {
            let low = all.iter().map(|&i| points[i].y).fold(f32::MAX, f32::min);
            let high = all.iter().map(|&i| points[i].y).fold(f32::MIN, f32::max);
            let up_to = |share: f32| low + (high - low) * share;
            let mut rim: Vec<Vec3> = Vec::new();
            if !scanned {
                rim.extend(
                    all.iter()
                        .filter(|&&i| open[i] && points[i].y <= up_to(0.5))
                        .map(|&i| points[i]),
                );
            }
            if rim.is_empty() && !scanned {
                rim.extend(all.iter().filter(|&&i| under[i]).map(|&i| points[i]));
            }
            if rim.is_empty() {
                rim.extend(
                    all.iter()
                        .filter(|&&i| points[i].y <= up_to(0.125))
                        .map(|&i| points[i]),
                );
            }
            Shell { rim, low, faces }
        })
        .collect()
}

/// The scans are closed but for hairline cracks between their faces.
fn scanned(scene: &str) -> bool {
    ["scree", "moss_rocks", "geothermal"]
        .iter()
        .any(|name| scene.contains(name))
}

/// The shells of a model that stand on the ground. The rest grow from these.
fn standing(scene: &str) -> Vec<Shell> {
    let mut all = shells(&model(scene), scanned(scene));
    all.retain(|shell| shell.low < 0.0);
    all
}

/// The highest rim points of a model, one for each part of its footprint.
fn feet(scene: &str) -> Vec<Vec3> {
    let mut best: BTreeMap<(i32, i32), Vec3> = BTreeMap::new();
    let rims: Vec<Vec3> = standing(scene).into_iter().flat_map(|s| s.rim).collect();
    let reach = rims.iter().map(|p| p.xz().length()).fold(0.1, f32::max);
    for p in rims {
        let cell = (p.xz() / (reach / 12.0).min(2.0)).round().as_ivec2();
        let top = best.entry((cell.x, cell.y)).or_insert(p);
        if p.y > top.y {
            *top = p;
        }
    }
    best.into_values().collect()
}

#[test]
fn the_feet_are_the_models_own() {
    let mut table = String::from(
        "//! The highest points of each model's lower rims. `scenery_check` prints this\n\
         //! file when a model changes.\n",
    );
    let mut stale = Vec::new();
    for (kind, name, scene) in MODELS {
        let feet = feet(scene);
        table += &format!("\npub(super) const {name}: &[[f32; 3]] = &[\n");
        for p in &feet {
            table += &format!("    [{:.2}, {:.2}, {:.2}],\n", p.x, p.y, p.z);
        }
        table += "];\n";
        let same = feet.len() == kind.feet().len()
            && feet
                .iter()
                .zip(kind.feet())
                .all(|(a, b)| a.distance(Vec3::from_array(*b)) < 0.02);
        if !same {
            stale.push(name);
        }
    }
    assert!(
        stale.is_empty(),
        "{stale:?} changed. seating_feet.rs is now:\n{table}"
    );
}

struct Thing {
    kind: String,
    shape: Shape,
}

/// What a kind of scenery may run into without looking wrong.
fn kin(kind: &str) -> &str {
    for (part, family) in [
        ("crystal", "crystal"),
        ("cryo", "face"),
        ("ice", "crystal"),
        ("trellis", "plant"),
        ("moss_rocks", "rock"),
        ("moss_colony", "growth"),
        ("roots", "plant"),
        ("scree", "scree"),
        ("geothermal", "ore"),
        ("transect", "equipment"),
        ("station", "station"),
        ("steam", "steam"),
    ] {
        if kind.contains(part) {
            return family;
        }
    }
    "other"
}

fn shape(triangles: &[[Vec3; 3]]) -> Shape {
    let points: Vec<Vec3> = triangles.iter().flatten().copied().collect();
    let faces = (0..points.len() as u32 / 3).map(|i| [i * 3, i * 3 + 1, i * 3 + 2]);
    let faces = faces.collect();
    Shape::new(points, faces)
}

/// The faults on one map, each as a line to read.
fn faults(name: &str, map: MapData) -> Vec<String> {
    use super::iso_dressing::{DressingZone, tests::dressed_app};
    let sample = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
    let replay = Replay {
        episode: sample.episode.clone(),
        map,
        ..default()
    };
    let mut app = dressed_app(replay, false, false);
    app.add_systems(
        OnEnter(crate::live::ViewState::Ready),
        super::iso_resource_site::spawn_sites.after(super::iso_geothermal_site::spawn_sites),
    );
    app.world_mut()
        .resource_mut::<NextState<crate::live::ViewState>>()
        .set(crate::live::ViewState::Ready);
    app.update();
    let world = app.world_mut();
    let mut drawn: Vec<(String, Transform, Option<Handle<Mesh>>)> = Vec::new();
    let mut query = world.query::<(
        &Transform,
        Option<&WorldAssetRoot>,
        Option<&Mesh3d>,
        Option<&DressingZone>,
        Option<&super::iso_world::PublicRegionScenery>,
        Option<&super::ground_swatch::GroundSwatch>,
    )>();
    let replay = world.resource::<crate::replay::ReplayRes>();
    let regions = super::regions::regions(replay);
    let biome = |zone: u32| regions.iter().find(|r| r.zone == zone).map(|r| r.biome);
    for (at, scene, mesh, dressing, public, swatch) in query.iter(world) {
        if let Some(scene) = scene {
            let path = world
                .resource::<AssetServer>()
                .get_path(scene.0.id())
                .unwrap();
            let file = path.path().file_name().unwrap().to_string_lossy();
            drawn.push((format!("{file}#{}", path.label().unwrap()), *at, None));
        } else if let Some(mesh) = mesh {
            let kind = match (dressing, public) {
                (Some(zone), _) if swatch.is_none() => match biome(zone.zone()) {
                    Some(super::regions::Biome::MossHollow) => "roots",
                    Some(super::regions::Biome::CrystalField) => "crystal shards",
                    _ => "ice",
                },
                (_, Some(_)) if super::basin::matches(&replay.map) => "far shore rock",
                _ => continue,
            };
            drawn.push((kind.into(), *at, Some(mesh.0.clone())));
        }
    }
    let shore = super::basin::matches(&replay.map);
    let ground = |p: Vec2| {
        let bed = super::iso_surface::visible_ground_height(p, &regions, replay);
        if shore && super::basin::on_water(p) {
            bed.max(super::basin::WATER)
        } else {
            bed
        }
    };
    let mut files: HashMap<String, (Vec<[Vec3; 3]>, Vec<Shell>)> = HashMap::new();
    let mut out = Vec::new();
    let mut things = Vec::new();
    for (kind, at, mesh) in drawn {
        // The other scene of an outcrop is the same rock with its face gone.
        if kind.contains("cryo_outcrop.glb#Scene1") {
            continue;
        }
        let built;
        let (triangles, standing) = if let Some(mesh) = mesh {
            let mesh = world.resource::<Assets<Mesh>>().get(&mesh).unwrap();
            let Some(VertexAttributeValues::Float32x3(p)) =
                mesh.attribute(Mesh::ATTRIBUTE_POSITION)
            else {
                panic!("{kind} has no positions");
            };
            let point = |i: usize| Vec3::from_array(p[i]);
            let triangles: Vec<[Vec3; 3]> = match mesh.indices() {
                Some(list) => {
                    let list: Vec<usize> = list.iter().collect();
                    list.as_chunks::<3>()
                        .0
                        .iter()
                        .map(|t| t.map(point))
                        .collect()
                }
                None => (0..p.len() / 3)
                    .map(|i| [i * 3, i * 3 + 1, i * 3 + 2].map(point))
                    .collect(),
            };
            let standing = shells(&triangles, false);
            built = (triangles, standing);
            (&built.0, &built.1)
        } else {
            let entry = files
                .entry(kind.clone())
                .or_insert_with(|| (model(&kind), standing_or_all(&kind)));
            (&entry.0, &entry.1)
        };
        let sizes: &[f32] = match kin(&kind) {
            "crystal" | "face" if kind.contains(".glb") => &[1.0, 0.65],
            "plant" | "growth" if kind.contains(".glb") => &[1.0, 0.3],
            _ => &[1.0],
        };
        // Roots arch between their ends, with leaves on them.
        let light = if kind == "roots" { 1.6 } else { LIGHT };
        if !matches!(kin(&kind), "equipment" | "station") {
            for size in sizes {
                let set = at.with_scale(at.scale * *size);
                let mut worst = (light, Vec3::ZERO, 0);
                let mut count = 0;
                for shell in standing {
                    // A leaf lies on its root by one end.
                    let leaf = kind == "roots" && shell.faces <= 24;
                    let gap = shell
                        .rim
                        .iter()
                        .map(|p| {
                            let p = set.transform_point(*p);
                            (p.y - ground(p.xz()), p, shell.faces)
                        })
                        .max_by(|a, b| {
                            let order = a.0.total_cmp(&b.0);
                            if leaf { order.reverse() } else { order }
                        })
                        .unwrap();
                    count += usize::from(gap.0 > light);
                    if gap.0 > worst.0 {
                        worst = gap;
                    }
                }
                if count > 0 {
                    out.push(format!(
                        "{name}: {kind} at size {size} hangs {:.2} over the ground at {:.0?} \
                         ({count} pieces, this one of {} faces)",
                        worst.0, worst.1, worst.2
                    ));
                }
            }
        }
        let world_space: Vec<[Vec3; 3]> = triangles
            .iter()
            .map(|t| t.map(|p| at.transform_point(p)))
            .collect();
        things.push(Thing {
            shape: shape(&world_space),
            kind,
        });
    }
    let camp = regions
        .iter()
        .find(|r| r.biome == super::regions::Biome::Camp)
        .unwrap();
    let mouths = replay
        .map
        .resources
        .iter()
        .filter(|n| n.resource_type == "geothermal_ore")
        .filter_map(|n| super::iso_geothermal_site::contact(replay, n));
    let sides = regions
        .iter()
        .filter(|r| r.biome == super::regions::Biome::VentField)
        .map(|r| crate::fx::ambient::fumarole(r, camp.center))
        .filter(|&p| !super::seating::on_site(replay, p, 3.0));
    for steam in mouths.chain(sides) {
        let foot = Vec3::new(steam.x, ground(steam), steam.y);
        let column = Mesh::from(Cylinder::new(1.5, 24.0))
            .transformed_by(Transform::from_translation(foot + Vec3::Y * 12.0));
        let points: Vec<Vec3> = column
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .and_then(VertexAttributeValues::as_float3)
            .unwrap()
            .iter()
            .map(|p| Vec3::from_array(*p))
            .collect();
        let corners: Vec<u32> = column.indices().unwrap().iter().map(|i| i as u32).collect();
        things.push(Thing {
            kind: "steam".into(),
            shape: Shape::new(points, corners.as_chunks::<3>().0.to_vec()),
        });
    }
    for (i, a) in things.iter().enumerate() {
        for b in &things[i + 1..] {
            let kinds = (kin(&a.kind), kin(&b.kind));
            // Steam rises out of the ore.
            if matches!(kinds, ("ore", "steam") | ("steam", "ore")) {
                continue;
            }
            if kinds.0 == kinds.1 && !matches!(kinds.0, "rock" | "scree")
                || kinds.0 == "other"
                || kinds.1 == "other"
            {
                continue;
            }
            if let Some(hit) = overlap(&a.shape, &b.shape)
                && hit.depth > TOUCH
            {
                out.push(format!(
                    "{name}: {} runs {:.2} into {} at {:.0?}",
                    a.kind, hit.depth, b.kind, hit.at
                ));
            }
        }
    }
    out
}

fn standing_or_all(kind: &str) -> Vec<Shell> {
    if MODELS.iter().any(|(_, _, scene)| *scene == kind) {
        standing(kind)
    } else {
        Vec::new()
    }
}

#[test]
fn scenery_stands_on_the_ground_and_apart() {
    #[derive(serde::Deserialize)]
    struct Named {
        name: String,
        map: MapData,
    }
    let text = include_str!("../../tests/art_fixtures/scenery_maps.json");
    let mut maps: Vec<Named> = serde_json::from_str(text).unwrap();
    maps.push(Named {
        name: "sample".into(),
        map: Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap().map,
    });
    let queue = std::sync::Mutex::new(maps);
    let found = std::sync::Mutex::new(Vec::new());
    std::thread::scope(|scope| {
        for _ in 0..4 {
            scope.spawn(|| {
                loop {
                    let Some(next) = queue.lock().unwrap().pop() else {
                        break;
                    };
                    let faults = faults(&next.name, next.map);
                    found.lock().unwrap().extend(faults);
                }
            });
        }
    });
    let mut found = found.into_inner().unwrap();
    found.sort();
    assert!(
        found.is_empty(),
        "{} faults:\n{}",
        found.len(),
        found.join("\n")
    );
}
