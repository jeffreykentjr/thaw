//! Flood water: a flat, lit water surface over a flooded zone or route.
//!
//! The sheet lies at one water level over the basin's floor, so the
//! terrain itself cuts the shoreline: low ground goes under, ridges stay
//! dry. Zone regions are not all basins, so over ground that falls away
//! the sheet never stands more than `MAX_DEPTH` above it: there it runs
//! down the slope as a shallow sheet instead of hanging in the air. The
//! level rises from under the ground when the flood starts and sinks back
//! when it ends, as a function of the ticks since the recorded change
//! (`worldstate::History`), so a seek lands on the same water a straight
//! playthrough shows. The shader (`water.wesl`) tints by depth from
//! shallow green to the meltwater token (#137B6E), lays one soft foam line
//! where the sheet meets the ground, and moves a normal pattern on the replay
//! clock that the key light glints on.
//!
//! One uniform block and no texture, depth prepass or compute, so the
//! WebGL2 preset draws it. A focused fog view shows water only over a
//! zone it has in sight, as it does the zone's terrain state.

use bevy::asset::{RenderAssetUsages, uuid_handle};
use bevy::camera::visibility::RenderLayers;
use bevy::light::NotShadowCaster;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::pbr::{ExtendedMaterial, MaterialExtension};
use bevy::prelude::*;
use bevy::render::render_resource::{AsBindGroup, ShaderType};
use bevy::shader::{Shader, ShaderRef};

use crate::fx::FxClock;
use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::worldstate::{History, Since};

use super::iso_surface::visible_ground_height;
use super::regions::{self, Region};

const WATER_SHADER: Handle<Shader> = uuid_handle!("3b0c3f0e-8a55-4c57-9d0b-6f1f2a9c7d41");

/// Ticks the water takes to rise to its level and to sink away.
pub const RISE_TICKS: f32 = 150.0;
/// The sheet over a zone reaches this far past its region.
const ZONE_REACH: f32 = 1.3;
/// Half the width of the sheet along a flooded route, world units.
const ROUTE_HALF_WIDTH: f32 = 9.0;
/// The most water over any ground, world units.
const MAX_DEPTH: f32 = 1.1;
/// Grid spacing of the sheet, world units.
const CELL: f32 = 1.25;

#[derive(Clone, Copy, Debug, Default, Reflect, ShaderType)]
pub struct WaterParams {
    /// x: water level, y: replay seconds, z: wave strength, w: opacity.
    pub level_time: Vec4,
    pub shallow: Vec4,
    pub deep: Vec4,
    pub foam: Vec4,
}

#[derive(Asset, AsBindGroup, Reflect, Debug, Clone)]
pub struct WaterExtension {
    #[uniform(100)]
    pub params: WaterParams,
}

impl MaterialExtension for WaterExtension {
    fn fragment_shader() -> ShaderRef {
        WATER_SHADER.into()
    }
}

pub type WaterMaterial = ExtendedMaterial<StandardMaterial, WaterExtension>;

pub fn register(app: &mut App) {
    app.add_plugins(MaterialPlugin::<WaterMaterial>::default())
        .init_resource::<Sheets>();
    crate::asset_source::internal_shader(
        app,
        WATER_SHADER,
        "src/art/water.wesl",
        crate::asset_source::embed_str!("src/art/water.wesl"),
    );
}

/// Zones a water sheet stands over this frame. The older painted flood
/// surface (`iso_surface`) stays hidden there, so one water shows.
#[derive(Resource, Default)]
pub(crate) struct Sheets(pub Vec<u32>);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
enum Body {
    Zone(u32),
    Route(u32),
}

#[derive(Component)]
pub(crate) struct Water {
    body: Body,
    /// The model generation and known zones the sheet was meshed for.
    key: (u64, Vec<u32>),
    /// Level with the ground just dry, and at full flood.
    dry: f32,
    full: f32,
}

fn material() -> WaterMaterial {
    WaterMaterial {
        base: StandardMaterial {
            base_color: Color::WHITE,
            perceptual_roughness: 0.2,
            // A strong sky reflection washed the water grey, away from
            // the meltwater token.
            reflectance: 0.3,
            alpha_mode: AlphaMode::Blend,
            ..default()
        },
        extension: WaterExtension {
            params: WaterParams {
                level_time: Vec4::new(0.0, 0.0, 1.1, 1.0),
                // Meltwater (#137B6E, albedo 0.01 0.20 0.16) at depth, a
                // paler green over the shallows, one soft cool foam line.
                shallow: Vec4::new(0.06, 0.32, 0.27, 0.55),
                deep: Vec4::new(0.01, 0.17, 0.14, 0.96),
                foam: Vec4::new(0.78, 0.86, 0.9, 0.75),
            },
        },
    }
}

/// How far the flood has come up, 0 (dry) to 1, at `tick`, from when the
/// state last changed. A flood the recording opens with is simply there.
pub fn rise(state: Option<Since<bool>>, tick: f32) -> f32 {
    let Some(state) = state else {
        return 0.0;
    };
    let t = if state.changed {
        ((tick - state.tick as f32) / RISE_TICKS).clamp(0.0, 1.0)
    } else {
        1.0
    };
    let eased = t * t * (3.0 - 2.0 * t);
    if state.value { eased } else { 1.0 - eased }
}

/// A sheet's vertices: world position on the plane, the ground height
/// under it and the rim distance (1 at the sheet's edge).
struct Sheet {
    points: Vec<(Vec2, f32, f32)>,
    indices: Vec<u32>,
}

impl Sheet {
    /// A grid over `lo..hi`, keeping cells whose `rim` (from `shape`) is
    /// inside the sheet.
    fn grid(
        lo: Vec2,
        hi: Vec2,
        shape: impl Fn(Vec2) -> f32,
        ground: impl Fn(Vec2) -> f32,
    ) -> Sheet {
        let nx = (((hi.x - lo.x) / CELL).ceil() as usize).max(1);
        let ny = (((hi.y - lo.y) / CELL).ceil() as usize).max(1);
        let mut points = Vec::with_capacity((nx + 1) * (ny + 1));
        for j in 0..=ny {
            for i in 0..=nx {
                let p = lo + Vec2::new(i as f32, j as f32) * CELL;
                let rim = shape(p);
                let height = if rim <= 1.05 { ground(p) } else { 0.0 };
                points.push((p, height, rim));
            }
        }
        let mut indices = Vec::new();
        let at = |i: usize, j: usize| (j * (nx + 1) + i) as u32;
        for j in 0..ny {
            for i in 0..nx {
                let corners = [at(i, j), at(i + 1, j), at(i, j + 1), at(i + 1, j + 1)];
                if corners.iter().all(|c| points[*c as usize].2 <= 1.05) {
                    indices.extend([
                        corners[0], corners[2], corners[1], corners[1], corners[2], corners[3],
                    ]);
                }
            }
        }
        Sheet { points, indices }
    }

    /// The dry and full levels: just under the lowest ground, and over
    /// the lower three fifths of the ground inside `core` of the rim.
    fn levels(&self, core: f32) -> (f32, f32) {
        let mut heights: Vec<f32> = self
            .points
            .iter()
            .filter(|(_, _, rim)| *rim <= core)
            .map(|(_, h, _)| *h)
            .collect();
        if heights.is_empty() {
            return (0.0, 0.0);
        }
        heights.sort_by(f32::total_cmp);
        let dry = heights[0] - 0.4;
        let full = heights[(heights.len() - 1) * 3 / 5] + 0.45;
        (dry, full)
    }

    /// The surface height at a vertex over ground `height`, relative to
    /// the `full` level: level over the basin, draped over falling ground.
    fn surface(height: f32, full: f32) -> f32 {
        full.min(height + MAX_DEPTH) - full
    }

    /// How far a vertex is from pooled water (0) toward a thin sheet
    /// running over ground well below the level (1), which the shader
    /// draws as a wet sheen instead of a body of water.
    fn drape(height: f32, full: f32) -> f32 {
        ((full - height - MAX_DEPTH) / 2.0).clamp(0.0, 1.0)
    }

    /// The mesh for the `full` level; its entity sits at the current level.
    fn mesh(&self, full: f32) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_POSITION,
            self.points
                .iter()
                .map(|(p, h, _)| [p.x, Self::surface(*h, full), p.y])
                .collect::<Vec<_>>(),
        );
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_NORMAL,
            vec![[0.0, 1.0, 0.0]; self.points.len()],
        );
        mesh.insert_attribute(
            Mesh::ATTRIBUTE_COLOR,
            self.points
                .iter()
                .map(|(_, h, rim)| [*h, *rim, Self::drape(*h, full), 1.0])
                .collect::<Vec<_>>(),
        );
        mesh.insert_indices(Indices::U32(self.indices.clone()));
        mesh
    }
}

fn zone_sheet(region: &Region, known: &[Region], replay: &ReplayRes) -> Sheet {
    let reach = region.radius * ZONE_REACH;
    Sheet::grid(
        region.center - Vec2::splat(reach),
        region.center + Vec2::splat(reach),
        |p| p.distance(region.center) / reach,
        |p| visible_ground_height(p, known, replay),
    )
}

fn route_sheet(a: Vec2, b: Vec2, known: &[Region], replay: &ReplayRes) -> Sheet {
    let length = a.distance(b).max(1.0);
    let along = (b - a) / length;
    let across = Vec2::new(-along.y, along.x);
    let pad = Vec2::splat(ROUTE_HALF_WIDTH);
    Sheet::grid(
        a.min(b) - pad,
        a.max(b) + pad,
        |p| {
            let s = (p - a).dot(along) / length;
            let side = (p - a).dot(across).abs() / ROUTE_HALF_WIDTH;
            // The sheet tapers out before the zones at either end.
            let end = ((0.5 - s).abs() - 0.34).max(0.0) / 0.12;
            side.max(end)
        },
        |p| visible_ground_height(p, known, replay),
    )
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(crate) fn update_water(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
    clock: Res<FxClock>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<WaterMaterial>>,
    mut sheets: ResMut<Sheets>,
    mut bodies: Query<(
        Entity,
        &Water,
        &MeshMaterial3d<WaterMaterial>,
        &mut Transform,
        &mut Visibility,
    )>,
) {
    let Some(history) = replay.table::<History>() else {
        return;
    };
    let known: Vec<Region> = regions::regions(&replay)
        .into_iter()
        .filter(|r| regions::region_known(&fog, r.zone))
        .collect();
    let key = (
        replay.generation,
        known.iter().map(|r| r.zone).collect::<Vec<_>>(),
    );
    let in_view = |zone: u32| !fog.on || fog.zones.get(&zone) == Some(&FogState::InView);
    let view = crate::worldstate::View::new(&replay, seat_frames.as_deref(), &fog);
    // A change this view did not watch happen draws as settled: the water
    // is simply up, or simply gone, with no rise or ebb.
    let watched = |state: Option<Since<bool>>, seen: &dyn Fn(f32) -> bool| {
        state.map(|s| Since {
            changed: s.changed && seen(s.tick as f32),
            ..s
        })
    };
    // What should be wet right now, and how far up.
    let mut wanted: Vec<(Body, f32)> = Vec::new();
    for region in &known {
        let state = watched(history.zone_flood(region.zone, pb.tick), &|t| {
            view.change_seen(region.zone, t)
        });
        let level = rise(state, pb.tick);
        if level > 0.0 && in_view(region.zone) {
            wanted.push((Body::Zone(region.zone), level));
        }
    }
    let zone_at = |p: Vec2| {
        replay
            .map
            .zones
            .iter()
            .find(|z| Vec2::new(z.x, z.y).distance(p) < 1.0)
            .map(|z| z.id)
    };
    for route in &replay.map.routes {
        let Some(id) = route.id else {
            continue;
        };
        let ends = [route.a, route.b].map(|end| zone_at(Vec2::from(end)));
        let state = watched(history.route_flood(id, pb.tick), &|t| {
            ends.iter()
                .any(|end| end.is_none_or(|zone| view.change_seen(zone, t)))
        });
        let level = rise(state, pb.tick);
        let seen = ends.iter().any(|end| end.is_none_or(in_view));
        if level > 0.0 && seen {
            wanted.push((Body::Route(id), level));
        }
    }
    let over: Vec<u32> = wanted
        .iter()
        .filter_map(|(body, _)| match body {
            Body::Zone(zone) => Some(*zone),
            Body::Route(_) => None,
        })
        .collect();
    if sheets.0 != over {
        sheets.0 = over;
    }
    for (entity, water, material, mut transform, mut visibility) in &mut bodies {
        if water.key != key {
            commands.entity(entity).despawn();
            continue;
        }
        let Some(at) = wanted.iter().position(|(body, _)| *body == water.body) else {
            if *visibility != Visibility::Hidden {
                *visibility = Visibility::Hidden;
            }
            continue;
        };
        let (_, level) = wanted.swap_remove(at);
        let height = water.dry + (water.full - water.dry) * level;
        if *visibility != Visibility::Inherited {
            *visibility = Visibility::Inherited;
        }
        if transform.translation.y != height {
            transform.translation.y = height;
        }
        if let Some(mut material) = materials.get_mut(&material.0) {
            let params = &mut material.extension.params;
            params.level_time.x = height;
            params.level_time.y = clock.t;
            params.level_time.w = (level * 3.0).min(1.0);
        }
    }
    // Sheets not yet built for this model and view.
    for (body, level) in wanted {
        let sheet = match body {
            Body::Zone(zone) => {
                let Some(region) = known.iter().find(|r| r.zone == zone) else {
                    continue;
                };
                zone_sheet(region, &known, &replay)
            }
            Body::Route(id) => {
                let Some(route) = replay.map.routes.iter().find(|r| r.id == Some(id)) else {
                    continue;
                };
                route_sheet(Vec2::from(route.a), Vec2::from(route.b), &known, &replay)
            }
        };
        if sheet.indices.is_empty() {
            continue;
        }
        let (dry, full) = sheet.levels(match body {
            Body::Zone(_) => 0.62,
            Body::Route(_) => 0.5,
        });
        let height = dry + (full - dry) * level;
        let mut material = material();
        material.extension.params.level_time.x = height;
        material.extension.params.level_time.y = clock.t;
        material.extension.params.level_time.w = (level * 3.0).min(1.0);
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Water {
                body,
                key: key.clone(),
                dry,
                full,
            },
            Mesh3d(meshes.add(sheet.mesh(full))),
            MeshMaterial3d(materials.add(material)),
            Transform::from_xyz(0.0, height, 0.0),
            RenderLayers::layer(0),
            NotShadowCaster,
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn since(value: bool, tick: u64, changed: bool) -> Option<Since<bool>> {
        Some(Since {
            value,
            tick,
            changed,
        })
    }

    #[test]
    fn water_rises_and_recedes_with_the_state() {
        assert_eq!(rise(None, 10.0), 0.0);
        // A flood the recording opens with is already up.
        assert_eq!(rise(since(true, 0, false), 0.0), 1.0);
        assert_eq!(rise(since(false, 0, false), 50.0), 0.0);
        // Rising after the change, full after RISE_TICKS.
        assert_eq!(rise(since(true, 100, true), 100.0), 0.0);
        let half = rise(since(true, 100, true), 100.0 + RISE_TICKS / 2.0);
        assert!((half - 0.5).abs() < 1e-6);
        assert_eq!(rise(since(true, 100, true), 100.0 + RISE_TICKS), 1.0);
        // Receding once it ends, and a pure function of the tick.
        let ebb = rise(since(false, 500, true), 500.0 + RISE_TICKS / 4.0);
        assert!(0.5 < ebb && ebb < 1.0);
        assert_eq!(rise(since(false, 500, true), 500.0 + RISE_TICKS), 0.0);
        assert_eq!(ebb, rise(since(false, 500, true), 500.0 + RISE_TICKS / 4.0));
    }

    #[test]
    fn the_sheet_keeps_its_shape_and_finds_its_levels() {
        // A bowl: the ground rises with distance from the middle.
        let sheet = Sheet::grid(
            Vec2::splat(-20.0),
            Vec2::splat(20.0),
            |p| p.length() / 20.0,
            |p| p.length() * 0.2,
        );
        assert!(!sheet.indices.is_empty());
        assert_eq!(sheet.indices.len() % 3, 0);
        // No triangle reaches past the rim.
        for i in &sheet.indices {
            assert!(sheet.points[*i as usize].2 <= 1.05);
        }
        let (dry, full) = sheet.levels(0.62);
        assert!(dry < 0.0, "dry is under the lowest ground: {dry}");
        assert!(
            full > 1.5 && full < 3.5,
            "full covers the bowl's floor: {full}"
        );
        assert_eq!(Sheet::drape(full - 0.5, full), 0.0, "pooled over the floor");
        assert_eq!(Sheet::drape(full - 9.0, full), 1.0, "a sheen far below");
        let mesh = sheet.mesh(full);
        assert_eq!(mesh.count_vertices(), sheet.points.len());
        // Level over the low middle, never more than MAX_DEPTH over the
        // ground, and under the ground where it stands above the level.
        assert_eq!(Sheet::surface(0.0, full), (MAX_DEPTH - full).min(0.0));
        assert_eq!(Sheet::surface(full - 0.5, full), 0.0);
        assert_eq!(Sheet::surface(full + 3.0, full), 0.0);
        assert!(Sheet::surface(-10.0, full) < -8.0);
    }
}
