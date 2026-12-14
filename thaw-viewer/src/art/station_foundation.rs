//! Local soil support from loaded pad undersides. Installed triangles, rather
//! than an analytic height adjustment, supply the public ground sample.

use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::sync::Arc;

use bevy::math::DVec2;
use bevy::mesh::{Indices, VertexAttributeValues};
use bevy::prelude::*;

const FEATHER: f32 = 12.0;
const CELL: f32 = 8.0;
const MAX_TRIANGLES: usize = 32768;

#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Foundation {
    pub(crate) zone: u32,
    datum: f32,
    hulls: Vec<Vec<Vec2>>,
}

fn area(points: &[DVec2]) -> f64 {
    (0..points.len())
        .map(|i| points[i].perp_dot(points[(i + 1) % points.len()]))
        .sum::<f64>()
        .abs()
        * 0.5
}

fn clip(subject: &[DVec2], hull: &[DVec2]) -> Vec<DVec2> {
    let mut polygon = subject.to_vec();
    for i in 0..hull.len() {
        let a = hull[i];
        let edge = hull[(i + 1) % hull.len()] - a;
        let old = std::mem::take(&mut polygon);
        if old.is_empty() {
            break;
        }
        for j in 0..old.len() {
            let p = old[j];
            let q = old[(j + 1) % old.len()];
            let dp = edge.perp_dot(p - a);
            let dq = edge.perp_dot(q - a);
            if dp >= -1e-9 {
                polygon.push(p);
            }
            if (dp >= 0.0) != (dq >= 0.0) {
                polygon.push(p.lerp(q, dp / (dp - dq)));
            }
        }
    }
    polygon
}

fn ccw(mut tri: [DVec2; 3]) -> [DVec2; 3] {
    if (tri[1] - tri[0]).perp_dot(tri[2] - tri[0]) < 0.0 {
        tri.swap(1, 2);
    }
    tri
}

impl Foundation {
    /// The datum is the retained actual scene-root translation. Elevated
    /// shelves and upward standing surfaces never authorize soil support.
    pub(crate) fn derive<S: AsRef<str>>(
        zone: u32,
        datum: f32,
        parts: impl IntoIterator<Item = (S, Entity, [Vec3; 3])>,
    ) -> Result<Self, &'static str> {
        if !datum.is_finite() {
            return Err("nonfinite station root datum");
        }
        let mut bottoms: BTreeMap<Entity, Vec<[Vec3; 3]>> = BTreeMap::new();
        let mut modules = BTreeSet::new();
        let mut grounded = BTreeSet::new();
        for (module, owner, tri) in parts {
            modules.insert(module.as_ref().to_owned());
            if tri.iter().any(|v| !v.is_finite()) {
                return Err("nonfinite loaded station triangle");
            }
            let normal = (tri[1] - tri[0]).cross(tri[2] - tri[0]);
            if normal.try_normalize().is_some_and(|n| n.y < -0.999)
                && tri.iter().all(|v| (v.y - datum).abs() <= 0.001)
            {
                bottoms.entry(owner).or_default().push(tri);
                grounded.insert(module.as_ref().to_owned());
            }
        }
        if modules != grounded || bottoms.is_empty() || bottoms.len() > 32 {
            return Err("no bounded root-level pad undersides");
        }
        let mut hulls = Vec::new();
        for triangles in bottoms.into_values() {
            if triangles.len() > 256 {
                return Err("pad underside exceeds bounded geometry budget");
            }
            let hull = super::station_layout::convex_outline(
                triangles.iter().flatten().map(|v| v.xz()).collect(),
            );
            let outline: Vec<_> = hull.iter().map(|v| v.as_dvec2()).collect();
            let target = area(&outline);
            if hull.len() < 3 || hull.len() > 64 || target < 0.01 || target > 10000.0 {
                return Err("invalid pad underside hull");
            }
            let projected: Vec<_> = triangles
                .iter()
                .map(|t| ccw(t.map(|v| v.xz().as_dvec2())))
                .collect();
            let covered: f64 = projected.iter().map(|t| area(t)).sum();
            if (covered - target).abs() > target * 1e-6 {
                return Err("pad bottom does not cover its convex outline");
            }
            for (i, tri) in projected.iter().enumerate() {
                if projected[..i]
                    .iter()
                    .any(|other| area(&clip(tri, other)) > 1e-6)
                {
                    return Err("overlapping pad bottom triangles");
                }
            }
            hulls.push(hull);
        }
        hulls.sort_by(|a, b| a[0].x.total_cmp(&b[0].x).then(a[0].y.total_cmp(&b[0].y)));
        Ok(Self { zone, datum, hulls })
    }

    fn distance(&self, p: Vec2) -> (f32, Vec2) {
        self.hulls
            .iter()
            .map(|hull| {
                let inside = (0..hull.len())
                    .all(|i| (hull[(i + 1) % hull.len()] - hull[i]).perp_dot(p - hull[i]) >= 0.0);
                let nearest = (0..hull.len())
                    .map(|i| {
                        let a = hull[i];
                        let edge = hull[(i + 1) % hull.len()] - a;
                        a + edge * ((p - a).dot(edge) / edge.length_squared()).clamp(0.0, 1.0)
                    })
                    .min_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p)))
                    .unwrap();
                let offset = p - nearest;
                let sign = if inside { -1.0 } else { 1.0 };
                (sign * offset.length(), sign * offset.normalize_or_zero())
            })
            .min_by(|a, b| a.0.total_cmp(&b.0))
            .unwrap()
    }

    pub(crate) fn grade(&self, point: Vec3, normal: Vec3, reach: f32) -> (Vec3, Vec3) {
        let (distance, direction) = self.distance(point.xz());
        if distance >= reach + FEATHER {
            return (point, normal);
        }
        if distance <= reach {
            return (Vec3::new(point.x, self.datum, point.z), Vec3::Y);
        }
        let t = (distance - reach) / FEATHER;
        let weight = 1.0 - t * t * (3.0 - 2.0 * t);
        let slope = if normal.y.abs() > 1e-6 {
            -normal.xz() / normal.y
        } else {
            Vec2::ZERO
        };
        let gradient = slope * (1.0 - weight)
            + (self.datum - point.y) * (-6.0 * t * (1.0 - t) / FEATHER) * direction;
        (
            Vec3::new(point.x, point.y + weight * (self.datum - point.y), point.z),
            Vec3::new(-gradient.x, 1.0, -gradient.y).normalize(),
        )
    }

    pub(crate) fn overlaps(&self, tri: [Vec3; 3], margin: f32) -> bool {
        let lo = tri
            .iter()
            .map(|v| v.xz())
            .fold(Vec2::splat(f32::MAX), Vec2::min);
        let hi = tri
            .iter()
            .map(|v| v.xz())
            .fold(Vec2::splat(f32::MIN), Vec2::max);
        self.hulls.iter().any(|h| {
            let hlo =
                h.iter().copied().fold(Vec2::splat(f32::MAX), Vec2::min) - Vec2::splat(margin);
            let hhi =
                h.iter().copied().fold(Vec2::splat(f32::MIN), Vec2::max) + Vec2::splat(margin);
            lo.cmple(hhi).all() && hi.cmpge(hlo).all()
        })
    }

    /// Full positive-area footprint coverage in actual indexed primary
    /// triangles. Refuse duplicate coverage, gaps, coarse/unbounded cells.
    pub(crate) fn reach(&self, mesh: &Mesh) -> Result<f32, &'static str> {
        let triangles = mesh
            .triangles()
            .map_err(|_| "primary terrain has no triangles")?;
        let hulls: Vec<Vec<DVec2>> = self
            .hulls
            .iter()
            .map(|h| h.iter().map(|v| v.as_dvec2()).collect())
            .collect();
        let mut covered = vec![0.0; hulls.len()];
        let mut pieces: Vec<Vec<Vec<DVec2>>> = vec![Vec::new(); hulls.len()];
        let mut bins: Vec<HashMap<(i32, i32), Vec<usize>>> = vec![HashMap::new(); hulls.len()];
        let mut reach = 0.0_f32;
        for triangle in triangles {
            let tri = triangle.vertices;
            if !self.overlaps(tri, 0.0) {
                continue;
            }
            let projected = ccw(tri.map(|v| v.xz().as_dvec2()));
            for (i, hull) in hulls.iter().enumerate() {
                let polygon = clip(&projected, hull);
                let overlap = area(&polygon);
                if overlap > 1e-8 {
                    let lo = cell(
                        tri.iter()
                            .map(|v| v.xz())
                            .fold(Vec2::splat(f32::MAX), Vec2::min),
                    );
                    let hi = cell(
                        tri.iter()
                            .map(|v| v.xz())
                            .fold(Vec2::splat(f32::MIN), Vec2::max),
                    );
                    if hi.0 - lo.0 > 2 || hi.1 - lo.1 > 2 || pieces[i].len() >= MAX_TRIANGLES {
                        return Err("primary coverage exceeds bounded cells");
                    }
                    for x in lo.0..=hi.0 {
                        for y in lo.1..=hi.1 {
                            if bins[i].get(&(x, y)).is_some_and(|ids| {
                                ids.iter()
                                    .any(|id| area(&clip(&polygon, &pieces[i][*id])) > 1e-6)
                            }) {
                                return Err("overlapping primary support triangles");
                            }
                        }
                    }
                    let id = pieces[i].len();
                    for x in lo.0..=hi.0 {
                        for y in lo.1..=hi.1 {
                            bins[i].entry((x, y)).or_default().push(id);
                        }
                    }
                    pieces[i].push(polygon);
                    covered[i] += overlap;
                    for j in 0..3 {
                        reach = reach.max(tri[j].xz().distance(tri[(j + 1) % 3].xz()));
                    }
                }
            }
        }
        if reach <= 0.0
            || reach > 8.0
            || covered
                .iter()
                .zip(hulls.iter())
                .any(|(c, h)| (c - area(h)).abs() > area(h) * 1e-6)
        {
            return Err(
                "primary terrain does not completely cover station pads at bounded resolution",
            );
        }
        Ok(reach + 0.001)
    }
}

#[derive(Clone, Debug)]
pub(crate) struct Installed {
    pub(crate) foundation: Arc<Foundation>,
    triangles: Vec<[Vec3; 3]>,
    cells: HashMap<(i32, i32), Vec<usize>>,
}

fn cell(p: Vec2) -> (i32, i32) {
    ((p.x / CELL).floor() as i32, (p.y / CELL).floor() as i32)
}

impl Installed {
    /// Read only the actual final drawable attributes and topology. Include
    /// every triangle with an affected corner, including feather boundaries.
    pub(crate) fn from_mesh(
        foundation: Arc<Foundation>,
        reach: f32,
        mesh: &Mesh,
    ) -> Result<Self, &'static str> {
        let Some(VertexAttributeValues::Float32x3(positions)) =
            mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            return Err("missing primary positions");
        };
        let Some(Indices::U32(indices)) = mesh.indices() else {
            return Err("missing primary indices");
        };
        let mut result = Self {
            foundation,
            triangles: Vec::new(),
            cells: HashMap::new(),
        };
        for ids in indices.as_chunks::<3>().0 {
            let tri = [ids[0], ids[1], ids[2]].map(|i| Vec3::from_array(positions[i as usize]));
            if !tri
                .iter()
                .any(|v| result.foundation.distance(v.xz()).0 < reach + FEATHER)
            {
                continue;
            }
            if result.triangles.len() >= MAX_TRIANGLES || tri.iter().any(|v| !v.is_finite()) {
                return Err("affected terrain exceeds finite triangle budget");
            }
            let lo = cell(
                tri.iter()
                    .map(|v| v.xz())
                    .fold(Vec2::splat(f32::MAX), Vec2::min),
            );
            let hi = cell(
                tri.iter()
                    .map(|v| v.xz())
                    .fold(Vec2::splat(f32::MIN), Vec2::max),
            );
            if hi.0 - lo.0 > 2 || hi.1 - lo.1 > 2 {
                return Err("affected terrain has unbounded cells");
            }
            let id = result.triangles.len();
            for x in lo.0..=hi.0 {
                for z in lo.1..=hi.1 {
                    result.cells.entry((x, z)).or_default().push(id);
                }
            }
            result.triangles.push(tri);
        }
        if result.triangles.is_empty() {
            return Err("no actual affected primary triangles");
        }
        Ok(result)
    }

    pub(crate) fn sample(&self, point: Vec2) -> Option<f32> {
        self.cells.get(&cell(point))?.iter().find_map(|i| {
            let [a, b, c] = self.triangles[*i];
            let ab = b.xz() - a.xz();
            let ac = c.xz() - a.xz();
            let ap = point - a.xz();
            let determinant = ab.perp_dot(ac);
            if determinant.abs() < 1e-8 {
                return None;
            }
            let wb = ap.perp_dot(ac) / determinant;
            let wc = ab.perp_dot(ap) / determinant;
            let wa = 1.0 - wb - wc;
            (wa >= -1e-6 && wb >= -1e-6 && wc >= -1e-6).then_some(wa * a.y + wb * b.y + wc * c.y)
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::asset::RenderAssetUsages;
    use bevy::ecs::system::RunSystemOnce;
    use bevy::mesh::PrimitiveTopology;

    fn loaded_app() -> App {
        let replay = crate::adapter::replay_from_recording(include_bytes!(
            "../../tests/station_fixtures/ice_station_intervals.thawrec"
        ))
        .unwrap();
        loaded_app_with(replay, true)
    }

    fn loaded_app_with(replay: crate::replay::Replay, support: bool) -> App {
        loaded_app_with_aprons(replay, support, false)
    }

    fn loaded_app_with_aprons(replay: crate::replay::Replay, support: bool, aprons: bool) -> App {
        let mut app = if aprons {
            super::super::station_layout::tests::stable_apron_runtime_candidate_app_with_replay(
                crate::replay::ReplayRes(replay),
            )
        } else {
            super::super::station_layout::tests::rear_runtime_candidate_app_with_replay(
                crate::replay::ReplayRes(replay),
            )
        };
        super::super::station_layout::tests::wait(&mut app);
        if support {
            super::super::station_layout::tests::enable_foundation(&mut app);
        }
        app.init_asset::<AnimationGraph>()
            .init_asset::<super::super::iso_thermal_material::ThermalTerrainMaterial>()
            .init_resource::<super::super::iso_horizon::RingCache>()
            .init_resource::<crate::focus::Focus>()
            .init_resource::<super::super::beasts::FaunaHistory>()
            .init_resource::<super::super::fauna_footprint::Footprints>()
            .insert_resource(crate::look::parse(crate::look::EMBEDDED, "full").unwrap())
            .insert_resource(crate::playback::Playback {
                tick: 270.0,
                playing: false,
                speed_idx: 0,
                following: false,
            });
        app.world_mut()
            .run_system_once(super::super::installed_terrain::register)
            .unwrap();
        app.world_mut()
            .run_system_once(super::super::iso_world::spawn_world)
            .unwrap();
        app
    }

    #[test]
    fn actual_apron_undersides_flatten_primary_and_revoke_with_camp_permission() {
        let replay = crate::adapter::replay_from_recording(include_bytes!(
            "../../tests/station_fixtures/ice_station_intervals.thawrec"
        ))
        .unwrap();
        let mut app = loaded_app_with_aprons(replay, true, true);
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let replay = app.world().resource::<crate::replay::ReplayRes>();
        let layout = super::super::station_layout::inputs(replay).unwrap();
        let installed = super::super::installed_terrain::inputs(replay).unwrap();
        let foundation = installed.foundation.as_ref().unwrap();
        let datum = foundation.foundation.datum;
        assert_eq!(foundation.foundation.hulls.len(), 15);
        let known = super::super::regions::regions(replay);
        for bay in &layout.bays {
            for offset in [Vec2::ZERO, Vec2::new(-5.0, -5.0), Vec2::new(5.0, 5.0)] {
                let point = bay.approach + offset;
                assert!((foundation.sample(point).unwrap() - datum).abs() < 1e-4);
                assert!(
                    (super::super::iso_surface::visible_ground_height(point, &known, replay)
                        - datum
                        - 0.02)
                        .abs()
                        < 1e-4
                );
            }
        }
        let old = current_mesh(&app).0;
        app.world_mut()
            .resource_mut::<crate::overlay_fog::FogView>()
            .zones
            .insert(layout.zone, crate::overlay_fog::FogState::Never);
        app.world_mut()
            .resource_mut::<crate::overlay_fog::FogView>()
            .on = true;
        app.world_mut()
            .run_system_once(super::super::station_layout::update_layout)
            .unwrap();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert_ne!(current_mesh(&app).0.id(), old.id());
        assert!(
            super::super::installed_terrain::inputs(
                app.world().resource::<crate::replay::ReplayRes>()
            )
            .unwrap()
            .foundation
            .is_none()
        );
        let original = neutral_mesh_for(&app);
        for attribute in [Mesh::ATTRIBUTE_POSITION, Mesh::ATTRIBUTE_NORMAL] {
            assert_eq!(
                attribute_bits(current_mesh(&app).1, attribute),
                attribute_bits(&original, attribute)
            );
        }
    }

    #[test]
    fn missing_apron_underside_cannot_supply_new_primary_plateau() {
        let replay = crate::adapter::replay_from_recording(include_bytes!(
            "../../tests/station_fixtures/ice_station_intervals.thawrec"
        ))
        .unwrap();
        let mut app = loaded_app_with_aprons(replay, false, true);
        let layout = super::super::station_layout::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        let floor = app
            .world()
            .get::<GlobalTransform>(layout.root)
            .unwrap()
            .translation()
            .y;
        let bay = layout.bays[0];
        let (owner, _) = layout
            .draw_meshes
            .iter()
            .find(|(owner, _)| {
                app.world()
                    .get::<Name>(*owner)
                    .is_some_and(|n| n.as_str().starts_with("service_bay_0_flush_apron"))
            })
            .unwrap();
        let handle = app.world().get::<Mesh3d>(*owner).unwrap().0.clone();
        {
            let mut meshes = app.world_mut().resource_mut::<Assets<Mesh>>();
            let mut mesh = meshes.get_mut(&handle).unwrap();
            let Some(VertexAttributeValues::Float32x3(positions)) =
                mesh.attribute(Mesh::ATTRIBUTE_POSITION)
            else {
                panic!("actual apron positions missing");
            };
            let indices: Vec<_> = mesh
                .indices()
                .unwrap()
                .iter()
                .collect::<Vec<_>>()
                .as_chunks::<3>()
                .0
                .iter()
                .filter(|tri| !tri.iter().all(|i| positions[*i][1].abs() < 1e-6))
                .flatten()
                .map(|i| *i as u32)
                .collect();
            mesh.insert_indices(Indices::U32(indices));
        }
        for _ in 0..8 {
            app.update();
        }
        super::super::station_layout::tests::wait(&mut app);
        super::super::station_layout::tests::enable_foundation(&mut app);
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let installed = super::super::installed_terrain::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        let foundation = installed.foundation.as_ref().unwrap();
        // Original module support remains valid. The decorative top must
        // not be mistaken for a new flat primary-soil support outline.
        assert_eq!(foundation.foundation.hulls.len(), 14);
        assert!((foundation.sample(bay.approach).unwrap() - floor).abs() > 0.01);
    }

    fn current_mesh(app: &App) -> (Handle<Mesh>, &Mesh) {
        let handle = app
            .world()
            .resource::<super::super::iso_world::IsoTerrain>()
            .surface();
        (
            handle.clone(),
            app.world().resource::<Assets<Mesh>>().get(&handle).unwrap(),
        )
    }

    fn neutral_mesh_for(app: &App) -> Mesh {
        let replay = app.world().resource::<crate::replay::ReplayRes>();
        let map = Arc::new(replay.map.clone());
        let regions = super::super::regions::regions(replay);
        let view = super::super::iso_world::terrain_view(
            replay,
            app.world().resource::<crate::playback::Playback>(),
            app.world().resource::<crate::overlay_fog::FogView>(),
            None,
        );
        let mut baseline = super::super::terrain_prepare::BaselineBuilder::new(map.clone());
        while !baseline.step() {}
        let mut builder = super::super::terrain_prepare::KnownBuilder::new(
            Arc::new(baseline.finish()),
            map,
            &regions,
            view.regions,
            view.fields,
        );
        while !builder.step() {}
        builder.finish().build.mesh
    }

    fn attribute_bits(mesh: &Mesh, attribute: bevy::mesh::MeshVertexAttribute) -> Vec<[u32; 3]> {
        let Some(VertexAttributeValues::Float32x3(values)) = mesh.attribute(attribute) else {
            panic!()
        };
        values.iter().map(|v| v.map(f32::to_bits)).collect()
    }

    #[test]
    fn loaded_primary_install_and_never_revoke_share_actual_mesh_and_sampler() {
        let mut app = loaded_app();
        let layout = super::super::station_layout::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        let initial = current_mesh(&app).0.clone();
        let initial_mesh = neutral_mesh_for(&app);
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let (graded_handle, graded_mesh) = current_mesh(&app);
        assert_ne!(
            graded_handle, initial,
            "private heights must have a new immutable asset identity"
        );
        let graded = super::super::installed_terrain::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        let installed = graded.foundation.unwrap();
        assert_eq!(layout.foundation.as_ref(), Some(&installed.foundation));
        let reach = installed.foundation.reach(graded_mesh).unwrap();
        let Some(VertexAttributeValues::Float32x3(before)) =
            initial_mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!()
        };
        let Some(VertexAttributeValues::Float32x3(after)) =
            graded_mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!()
        };
        let mut changed = 0;
        let Some(VertexAttributeValues::Float32x3(before_normals)) =
            initial_mesh.attribute(Mesh::ATTRIBUTE_NORMAL)
        else {
            panic!()
        };
        let Some(VertexAttributeValues::Float32x3(after_normals)) =
            graded_mesh.attribute(Mesh::ATTRIBUTE_NORMAL)
        else {
            panic!()
        };
        let known =
            super::super::regions::regions(app.world().resource::<crate::replay::ReplayRes>());
        for triangle in graded_mesh.triangles().unwrap() {
            let projected = ccw(triangle.vertices.map(|v| v.xz().as_dvec2()));
            if installed.foundation.hulls.iter().any(|hull| {
                area(&clip(
                    &projected,
                    &hull.iter().map(|v| v.as_dvec2()).collect::<Vec<_>>(),
                )) > 1e-8
            }) {
                assert!(
                    triangle
                        .vertices
                        .iter()
                        .all(|v| v.y.to_bits() == installed.foundation.datum.to_bits()),
                    "every positive-area under-pad triangle is flat at the retained root datum"
                );
            }
            let center = triangle.vertices.into_iter().sum::<Vec3>() / 3.0;
            if let Some(height) = installed.sample(center.xz()) {
                assert!(
                    (height - center.y).abs() < 0.0002,
                    "actual final corner interpolation"
                );
                let public = super::super::iso_surface::visible_ground_height(
                    center.xz(),
                    &known,
                    app.world().resource::<crate::replay::ReplayRes>(),
                );
                // Standing on an actual raised pad remains separate from soil.
                assert!((public - layout.standing_height(center.xz(), height)).abs() < 0.0002);
            }
        }
        for (i, (a, b)) in before.iter().zip(after).enumerate() {
            if installed.foundation.distance(Vec2::new(a[0], a[2])).0 >= reach + FEATHER {
                assert_eq!(
                    a.map(f32::to_bits),
                    b.map(f32::to_bits),
                    "exterior vertices are bit exact"
                );
                assert_eq!(
                    before_normals[i].map(f32::to_bits),
                    after_normals[i].map(f32::to_bits),
                    "exterior normals are exact"
                );
            } else if a != b {
                changed += 1;
            }
        }
        assert!(changed > 100);
        println!(
            "loaded rear-pad ice support: datum={}, hulls={}, area={}, changed_vertices={}, installed_triangles={}",
            installed.foundation.datum,
            installed.foundation.hulls.len(),
            installed
                .foundation
                .hulls
                .iter()
                .map(|h| area(&h.iter().map(|v| v.as_dvec2()).collect::<Vec<_>>()))
                .sum::<f64>(),
            changed,
            installed.triangles.len()
        );
        let old_handle = graded_handle.clone();
        let old_mesh = graded_mesh.clone();
        {
            let zones: Vec<_> = app
                .world()
                .resource::<crate::replay::ReplayRes>()
                .map
                .zones
                .iter()
                .map(|z| z.id)
                .collect();
            let mut fog = app
                .world_mut()
                .resource_mut::<crate::overlay_fog::FogView>();
            fog.on = true;
            for zone in zones {
                fog.zones.insert(
                    zone,
                    if zone == layout.zone {
                        crate::overlay_fog::FogState::Never
                    } else {
                        crate::overlay_fog::FogState::InView
                    },
                );
            }
        }
        app.world_mut()
            .run_system_once(super::super::station_layout::update_layout)
            .unwrap();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let expected_neutral = neutral_mesh_for(&app);
        let (neutral_handle, neutral_mesh) = current_mesh(&app);
        assert_ne!(neutral_handle, old_handle);
        assert_eq!(
            *app.world().get::<Visibility>(layout.root).unwrap(),
            Visibility::Hidden
        );
        assert!(
            super::super::installed_terrain::inputs(
                app.world().resource::<crate::replay::ReplayRes>()
            )
            .unwrap()
            .foundation
            .is_none()
        );
        assert_eq!(
            super::super::geometry::mesh_bytes(
                app.world()
                    .resource::<Assets<Mesh>>()
                    .get(&old_handle)
                    .unwrap()
            ),
            super::super::geometry::mesh_bytes(&old_mesh),
            "old uploaded asset content is immutable"
        );
        for attribute in [Mesh::ATTRIBUTE_POSITION, Mesh::ATTRIBUTE_NORMAL] {
            assert_eq!(
                attribute_bits(neutral_mesh, attribute),
                attribute_bits(&expected_neutral, attribute),
                "revocation restores bit-exact permitted neutral attributes"
            );
        }
    }

    #[test]
    fn opt_out_is_exact_and_secondary_support_refuses_without_false_sampling() {
        let replay = crate::adapter::replay_from_recording(include_bytes!(
            "../../tests/station_fixtures/ice_station_intervals.thawrec"
        ))
        .unwrap();
        let mut app = loaded_app_with(replay, false);
        let original = current_mesh(&app).0;
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let expected = neutral_mesh_for(&app);
        let (handle, mesh) = current_mesh(&app);
        assert_eq!(
            handle, original,
            "opt-out preserves the original mesh identity"
        );
        for attribute in [Mesh::ATTRIBUTE_POSITION, Mesh::ATTRIBUTE_NORMAL] {
            assert_eq!(
                attribute_bits(mesh, attribute),
                attribute_bits(&expected, attribute)
            );
        }
        assert!(
            super::super::installed_terrain::inputs(
                app.world().resource::<crate::replay::ReplayRes>()
            )
            .unwrap()
            .foundation
            .is_none()
        );
        drop(app);
        let replay = crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        assert!(super::super::iso_surface::legacy_shelf(&replay.map));
        let mut app = loaded_app_with(replay, true);
        let layout = super::super::station_layout::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        assert!(
            layout
                .foundation
                .as_ref()
                .unwrap()
                .reach(current_mesh(&app).1)
                .is_ok()
        );
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert_eq!(
            *app.world().get::<Visibility>(layout.root).unwrap(),
            Visibility::Hidden
        );
        assert!(
            super::super::installed_terrain::inputs(
                app.world().resource::<crate::replay::ReplayRes>()
            )
            .unwrap()
            .foundation
            .is_none()
        );
        let expected = neutral_mesh_for(&app);
        for attribute in [Mesh::ATTRIBUTE_POSITION, Mesh::ATTRIBUTE_NORMAL] {
            assert_eq!(
                attribute_bits(current_mesh(&app).1, attribute),
                attribute_bits(&expected, attribute)
            );
        }
    }

    #[test]
    fn missing_mesh_revocation_hides_actual_owner_and_clears_sampler_then_recovers() {
        let mut app = loaded_app();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let layout = super::super::station_layout::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        let handle = current_mesh(&app).0;
        let removed = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(&handle)
            .unwrap();
        {
            let mut fog = app
                .world_mut()
                .resource_mut::<crate::overlay_fog::FogView>();
            fog.on = true;
            fog.zones
                .insert(layout.zone, crate::overlay_fog::FogState::Never);
        }
        app.world_mut()
            .run_system_once(super::super::station_layout::update_layout)
            .unwrap();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert!(
            super::super::installed_terrain::inputs(
                app.world().resource::<crate::replay::ReplayRes>()
            )
            .is_none()
        );
        let world = app.world_mut();
        let (owner, visibility) = world
            .query_filtered::<(Entity, &Visibility), With<super::super::iso_world::PrimaryTerrain>>(
            )
            .single(world)
            .unwrap();
        assert_eq!(*visibility, Visibility::Hidden);
        world
            .resource_mut::<Assets<Mesh>>()
            .insert(handle.id(), removed)
            .unwrap();
        world
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        assert_eq!(
            *world.get::<Visibility>(owner).unwrap(),
            Visibility::Inherited
        );
        assert!(
            super::super::installed_terrain::inputs(world.resource::<crate::replay::ReplayRes>())
                .unwrap()
                .foundation
                .is_none()
        );
        assert_ne!(current_mesh(&app).0, handle);
    }

    #[test]
    fn pending_live_map_cannot_relabel_installed_foundation_or_prefix_samples() {
        let mut app = loaded_app();
        app.world_mut()
            .run_system_once(super::super::iso_world::update_world)
            .unwrap();
        let source = super::super::installed_terrain::inputs(
            app.world().resource::<crate::replay::ReplayRes>(),
        )
        .unwrap();
        let foundation = source.foundation.clone().unwrap();
        let point = foundation.triangles[0].into_iter().sum::<Vec3>() / 3.0;
        let before = super::super::iso_surface::visible_ground_height(
            point.xz(),
            &source.known,
            app.world().resource::<crate::replay::ReplayRes>(),
        );
        {
            let mut replay = app.world_mut().resource_mut::<crate::replay::ReplayRes>();
            replay.generation += 1;
            replay.map.resources.clear();
            for zone in &mut replay.map.zones {
                zone.x += 300.0;
                zone.y -= 200.0;
            }
        }
        let mut prefix = app.world().resource::<crate::replay::ReplayRes>().0.clone();
        super::super::installed_terrain::carry_into_prefix(
            app.world().resource::<crate::replay::ReplayRes>(),
            &mut prefix,
        );
        let prefix = crate::replay::ReplayRes(prefix);
        let retained = super::super::installed_terrain::inputs(&prefix).unwrap();
        assert_eq!(retained.map, source.map);
        assert!(Arc::ptr_eq(
            retained.foundation.as_ref().unwrap(),
            &foundation
        ));
        // The live layout is now incompatible, so remove its raised-standing
        // contribution from the control as well as the retained prefix.
        let expected = foundation.sample(point.xz()).unwrap();
        assert!(before >= expected - 0.0002);
        assert_eq!(
            super::super::iso_surface::visible_ground_height(point.xz(), &source.known, &prefix)
                .to_bits(),
            expected.to_bits()
        );
        assert_eq!(
            super::super::iso_surface::visible_ground_height(
                point.xz(),
                &source.known,
                app.world().resource::<crate::replay::ReplayRes>()
            )
            .to_bits(),
            expected.to_bits()
        );
    }

    fn bottom(y: f32) -> [(&'static str, Entity, [Vec3; 3]); 2] {
        let [a, b, c, d] = [
            Vec3::new(-2.0, y, -2.0),
            Vec3::new(2.0, y, -2.0),
            Vec3::new(2.0, y, 2.0),
            Vec3::new(-2.0, y, 2.0),
        ];
        [
            ("pad", Entity::PLACEHOLDER, [a, b, c]),
            ("pad", Entity::PLACEHOLDER, [a, c, d]),
        ]
    }

    fn grid() -> Mesh {
        let mut positions = Vec::new();
        let mut indices = Vec::new();
        for z in -24..=24 {
            for x in -24..=24 {
                let p = Vec2::new(x as f32, z as f32);
                positions.push([p.x, 3.0 + 0.07 * p.x + 0.03 * p.y, p.y]);
            }
        }
        for z in 0..48_u32 {
            for x in 0..48_u32 {
                let a = z * 49 + x;
                indices.extend([a, a + 1, a + 50, a, a + 50, a + 49]);
            }
        }
        let normals = vec![Vec3::new(-0.07, 1.0, -0.03).normalize().to_array(); positions.len()];
        Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
        .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
        .with_inserted_indices(Indices::U32(indices))
    }

    #[test]
    fn underside_eligibility_refuses_elevated_holey_duplicate_and_nonfinite_geometry() {
        assert!(Foundation::derive(1, 1.0, bottom(1.0)).is_ok());
        assert!(Foundation::derive(1, 0.0, bottom(1.0)).is_err());
        assert!(
            Foundation::derive(1, 1.0, [bottom(1.0)[0]]).is_ok(),
            "an actual triangular pad is eligible"
        );
        let mut duplicate = bottom(1.0).to_vec();
        duplicate.push(duplicate[0]);
        assert!(Foundation::derive(1, 1.0, duplicate).is_err());
        let mut malformed = bottom(1.0);
        malformed[0].2[0].x = f32::NAN;
        assert!(Foundation::derive(1, 1.0, malformed).is_err());
        assert!(Foundation::derive(1, f32::NAN, bottom(1.0)).is_err());
        let mut upward = bottom(1.0);
        for (_, _, tri) in &mut upward {
            tri.swap(1, 2);
        }
        assert!(Foundation::derive(1, 1.0, upward).is_err());
        let mut partly_grounded = bottom(1.0).to_vec();
        let mut elevated = bottom(3.0)[0];
        elevated.0 = "elevated_module";
        partly_grounded.push(elevated);
        assert!(
            Foundation::derive(1, 1.0, partly_grounded).is_err(),
            "every loaded module requires an eligible underside"
        );
    }

    #[test]
    fn primary_coverage_rejects_holes_and_overlaps_even_when_total_area_matches() {
        let f = Foundation::derive(1, 1.0, bottom(1.0)).unwrap();
        let mesh = grid();
        assert!(f.reach(&mesh).is_ok());
        let mut hole = mesh.clone();
        let Some(Indices::U32(ids)) = hole.indices_mut() else {
            panic!()
        };
        // Remove one under-pad triangle and duplicate another: the summed
        // area alone still matches, but support is not complete.
        let index = (22 * 48 + 22) * 6;
        let replacement = ids[index + 6..index + 9].to_vec();
        ids[index..index + 3].copy_from_slice(&replacement);
        assert!(f.reach(&hole).is_err());
        let mut outside = bottom(1.0);
        for (_, _, t) in &mut outside {
            for v in t {
                v.x += 100.0;
            }
        }
        assert!(
            Foundation::derive(1, 1.0, outside)
                .unwrap()
                .reach(&mesh)
                .is_err()
        );
    }

    #[test]
    fn final_corner_sampling_preserves_exterior_and_shared_triangle_edges() {
        let f = Arc::new(Foundation::derive(1, 1.0, bottom(1.0)).unwrap());
        let mut mesh = grid();
        let reach = f.reach(&mesh).unwrap();
        let Some(VertexAttributeValues::Float32x3(original)) =
            mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!()
        };
        let original = original.clone();
        let n = Vec3::new(-0.07, 1.0, -0.03).normalize();
        let graded: Vec<_> = original
            .iter()
            .map(|p| f.grade(Vec3::from_array(*p), n, reach))
            .collect();
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_POSITION,
            graded.iter().map(|(p, _)| p.to_array()).collect::<Vec<_>>(),
        );
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_NORMAL,
            graded.iter().map(|(_, n)| n.to_array()).collect::<Vec<_>>(),
        );
        let installed = Installed::from_mesh(f.clone(), reach, &mesh).unwrap();
        for (old, (p, normal)) in original.iter().zip(&graded) {
            if f.distance(p.xz()).0 >= reach + FEATHER {
                assert_eq!(p.to_array().map(f32::to_bits), old.map(f32::to_bits));
                assert_eq!(
                    normal.to_array().map(f32::to_bits),
                    n.to_array().map(f32::to_bits)
                );
            }
            if f.distance(p.xz()).0 <= reach {
                assert_eq!(p.y, 1.0);
                assert_eq!(*normal, Vec3::Y);
            }
        }
        for x in -20..20 {
            for z in -20..20 {
                let p = Vec2::new(x as f32 + 0.5, z as f32 + 0.5);
                if let Some(height) = installed.sample(p) {
                    let sample =
                        |q: Vec2| installed.sample(q).unwrap_or(3.0 + 0.07 * q.x + 0.03 * q.y);
                    let a = sample(p + Vec2::new(1e-4, -1e-4));
                    let b = sample(p + Vec2::new(-1e-4, 1e-4));
                    assert!((height - a).abs() < 0.001 && (height - b).abs() < 0.001);
                }
            }
        }
        assert_eq!(installed.sample(Vec2::ZERO), Some(1.0));
        assert!(installed.sample(Vec2::splat(23.0)).is_none());
        assert!(f.overlaps([Vec3::ZERO, Vec3::X, Vec3::Z], reach + FEATHER));
        assert!(!f.overlaps(
            [Vec3::splat(100.0), Vec3::splat(101.0), Vec3::splat(102.0)],
            reach + FEATHER
        ));
    }
}
