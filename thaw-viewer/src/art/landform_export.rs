//! Dev export for authoring landform patches (native only, built with
//! `--features dev-landform-export`).
//!
//! With `THAW_LANDFORM_EXPORT=DIR` the viewer writes, every 20 frames:
//! - `DIR/camera.json`: the iso camera's world transform, orthographic area
//!   and scale, the window size, and the scientists' ground positions, so a
//!   Blender scene renders from the exact game camera;
//! - `DIR/ground.json` with `DIR/base.f32` and `DIR/patch.f32`: the public
//!   ground before patches and the visible patches' delta on a regular grid,
//!   plus the public zones and routes, and `DIR/route.f32`, the distance to
//!   the curved public route centerline.
//!
//! The grid is `THAW_LANDFORM_EXPORT_BOUNDS=x0,y0,x1,y1,cell` in map
//! coordinates (default `40,-70,280,130,1`). Everything written is what this
//! view can already see; nothing is read back.

use std::path::PathBuf;

use bevy::prelude::*;
use serde_json::json;

use crate::camera::{CameraRig, IsoCamera};
use crate::overlay_fog::FogView;
use crate::replay::ReplayRes;

use super::{iso_corridor, iso_world, landform_patch, regions};

pub(crate) fn export_dir() -> Option<PathBuf> {
    std::env::var_os("THAW_LANDFORM_EXPORT").map(PathBuf::from)
}

fn bounds() -> (Vec2, Vec2, f32) {
    let parsed: Vec<f32> = std::env::var("THAW_LANDFORM_EXPORT_BOUNDS")
        .unwrap_or_default()
        .split(',')
        .filter_map(|v| v.trim().parse().ok())
        .collect();
    match parsed.as_slice() {
        [x0, y0, x1, y1, cell] if *cell > 0.0 => (Vec2::new(*x0, *y0), Vec2::new(*x1, *y1), *cell),
        _ => (Vec2::new(40.0, -70.0), Vec2::new(280.0, 130.0), 1.0),
    }
}

fn write_f32(path: PathBuf, values: &[f32]) {
    let bytes: Vec<u8> = values.iter().flat_map(|v| v.to_le_bytes()).collect();
    if let Err(e) = std::fs::write(&path, bytes) {
        warn!("landform export {}: {e}", path.display());
    }
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn export(
    mut frames: Local<u32>,
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    rig: Res<CameraRig>,
    window: Single<&Window>,
    camera: Single<(&GlobalTransform, &Projection), With<IsoCamera>>,
    agents: Query<(&GlobalTransform, &InheritedVisibility), With<iso_world::IsoAgent>>,
) {
    let Some(dir) = export_dir() else {
        return;
    };
    *frames += 1;
    if *frames % 20 != 1 {
        return;
    }
    if let Err(e) = std::fs::create_dir_all(&dir) {
        warn!("landform export {}: {e}", dir.display());
        return;
    }
    let (transform, projection) = camera.into_inner();
    let (area, scale) = match projection {
        Projection::Orthographic(ortho) => (ortho.area, ortho.scale),
        _ => (Rect::default(), 1.0),
    };
    let (_, rotation, translation) = transform.to_scale_rotation_translation();
    let scientists: Vec<_> = agents
        .iter()
        .filter(|(_, vis)| vis.get())
        .map(|(t, _)| t.translation().to_array())
        .collect();
    let camera_json = json!({
        "translation": translation.to_array(),
        "rotation_xyzw": rotation.to_array(),
        "ortho_area": [area.min.x, area.min.y, area.max.x, area.max.y],
        "ortho_scale": scale,
        "window": [window.resolution.width(), window.resolution.height()],
        "squash": rig.squash(),
        "center": rig.center.to_array(),
        "scientists": scientists,
    });
    let _ = std::fs::write(
        dir.join("camera.json"),
        serde_json::to_string_pretty(&camera_json).unwrap_or_default(),
    );

    let known: Vec<_> = regions::regions(&replay)
        .into_iter()
        .filter(|region| regions::region_known(&fog, region.zone))
        .collect();
    let active: Vec<_> = landform_patch::visible(&known, &replay.map).collect();
    let (min, max, cell) = bounds();
    let nx = ((max.x - min.x) / cell).floor() as usize + 1;
    let ny = ((max.y - min.y) / cell).floor() as usize + 1;
    let mut base = Vec::with_capacity(nx * ny);
    let mut patch = Vec::with_capacity(nx * ny);
    let mut route = Vec::with_capacity(nx * ny);
    for j in 0..ny {
        for i in 0..nx {
            let p = min + Vec2::new(i as f32, j as f32) * cell;
            base.push(iso_world::public_ground(p, &replay.map));
            patch.push(landform_patch::delta(p, &active));
            route.push(iso_corridor::distance(p, &replay.map).min(1.0e4));
        }
    }
    write_f32(dir.join("base.f32"), &base);
    write_f32(dir.join("patch.f32"), &patch);
    write_f32(dir.join("route.f32"), &route);
    let ground = json!({
        "min": min.to_array(),
        "cell": cell,
        "nx": nx,
        "ny": ny,
        "layout": "row major, x fastest, row j is map y min.y + j * cell; world (x, height, y)",
        "patches": active.iter().map(|p| p.meta.name.clone()).collect::<Vec<_>>(),
        "known_zones": known.iter().map(|r| r.zone).collect::<Vec<_>>(),
        "zones": replay.map.zones.iter().map(|z| json!({"id": z.id, "x": z.x, "y": z.y})).collect::<Vec<_>>(),
        "routes": replay.map.routes.iter().map(|r| json!({"a": r.a, "b": r.b})).collect::<Vec<_>>(),
    });
    let _ = std::fs::write(
        dir.join("ground.json"),
        serde_json::to_string_pretty(&ground).unwrap_or_default(),
    );
}

/// `THAW_LANDFORM_PROBE=x,y,r` (with the export on) prints the visible
/// entities whose world position is within `r` meters of map point (x, y):
/// entity, name, mesh or scene asset path, and the first named ancestor.
/// For tracing which system placed a stray piece of dressing.
#[allow(clippy::type_complexity)]
pub(crate) fn probe(
    mut done: Local<bool>,
    mut frames: Local<u32>,
    entities: Query<(
        Entity,
        &GlobalTransform,
        &InheritedVisibility,
        Option<&Name>,
        Option<&Mesh3d>,
        Option<&bevy::world_serialization::WorldAssetRoot>,
        Option<&ChildOf>,
    )>,
    names: Query<(
        Option<&Name>,
        Option<&ChildOf>,
        Option<&bevy::world_serialization::WorldAssetRoot>,
    )>,
) {
    let Ok(text) = std::env::var("THAW_LANDFORM_PROBE") else {
        return;
    };
    *frames += 1;
    if *done || *frames < 60 {
        return;
    }
    *done = true;
    let v: Vec<f32> = text
        .split(',')
        .filter_map(|s| s.trim().parse().ok())
        .collect();
    let [x, y, r] = v[..] else {
        return;
    };
    for (entity, transform, visible, name, mesh, scene, parent) in &entities {
        let at = transform.translation();
        if !visible.get() || Vec2::new(at.x - x, at.z - y).length() > r {
            continue;
        }
        let mut ancestor = String::new();
        let mut up = parent.map(ChildOf::parent);
        while let Some(id) = up {
            let Ok((name, next, root)) = names.get(id) else {
                break;
            };
            if let Some(root) = root {
                ancestor = format!("{:?}", root.0.path());
                break;
            }
            if let Some(name) = name {
                ancestor = name.to_string();
            }
            up = next.map(ChildOf::parent);
        }
        println!(
            "probe: {entity} at ({:.1}, {:.1}, {:.1}) name {:?} mesh {:?} scene {:?} root {ancestor}",
            at.x,
            at.y,
            at.z,
            name.map(|n| n.as_str()),
            mesh.map(|m| m.0.path()),
            scene.map(|s| s.0.path()),
        );
    }
}
