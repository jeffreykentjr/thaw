//! Runtime appearance mappings. Simulation names remain untouched.
//! Packs select a reusable scene or a creator GLB in the pack's asset root.
//! Unknown observed resources remain visible as neutral sample markers.

use std::collections::{BTreeMap, HashMap};
use std::sync::OnceLock;

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;
use serde::Deserialize;

use super::{iso_surface::visible_ground_height, regions};
use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::ReplayRes;

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Appearance {
    pub scene: String,
    pub scale: f32,
    #[serde(default)]
    pub biome: Option<String>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Pack {
    pub version: u32,
    #[serde(default = "default_root")]
    pub root: String,
    #[serde(default)]
    pub resources: BTreeMap<String, Appearance>,
    #[serde(default)]
    pub fauna: BTreeMap<String, Appearance>,
    #[serde(default)]
    pub structures: BTreeMap<String, Appearance>,
}

fn default_root() -> String {
    "assets".into()
}
static PACK: OnceLock<Pack> = OnceLock::new();

pub fn parse(text: &str) -> Result<Pack, String> {
    let pack: Pack = serde_json::from_str(text).map_err(|e| e.to_string())?;
    if pack.version != 1 {
        return Err("presentation pack requires version 1".into());
    }
    if pack.root.is_empty()
        || pack.root.starts_with('/')
        || pack.root.contains("..")
        || pack.root.contains(['\\', ':'])
    {
        return Err("presentation root must be a relative directory".into());
    }
    for appearance in pack
        .resources
        .values()
        .chain(pack.fauna.values())
        .chain(pack.structures.values())
    {
        if !appearance.scale.is_finite() || !(0.001..=100.0).contains(&appearance.scale) {
            return Err("appearance scale must be between 0.001 and 100".into());
        }
        let scene = appearance
            .scene
            .strip_prefix("embedded://")
            .unwrap_or(&appearance.scene);
        if !scene.ends_with(".glb#Scene0")
            || scene.starts_with('/')
            || scene.contains("..")
            || scene.contains('\\')
        {
            return Err("scene must be a relative GLB path ending in #Scene0".into());
        }
        if appearance.biome.as_deref().is_some_and(|b| {
            !["geothermal_ore", "cryo_crystal", "xenoflora_sample", "ice"].contains(&b)
        }) {
            return Err("biome must name one of the existing terrain families".into());
        }
    }
    Ok(pack)
}

pub fn install(pack: Pack) {
    let _ = PACK.set(pack);
}
pub fn biome_kind(kind: &str) -> &str {
    PACK.get()
        .and_then(|p| p.resources.get(kind))
        .and_then(|a| a.biome.as_deref())
        .unwrap_or(kind)
}

pub fn replaces_resource(kind: &str) -> bool {
    PACK.get().is_some_and(|p| p.resources.contains_key(kind))
}

pub fn resource_position(
    replay: &crate::replay::Replay,
    node: &crate::replay::ResourceNode,
) -> Option<Vec2> {
    node.position()
        .or_else(|| {
            replay
                .map
                .zones
                .iter()
                .find(|z| z.id == node.zone_id)
                .map(|z| Vec2::new(z.x, z.y))
        })
        .map(|p| p + Vec2::new(12.0, 7.0))
}

pub fn fauna_scene(kind: &str, default: &str) -> (String, f32) {
    let entry = PACK.get().and_then(|p| p.fauna.get(kind));
    entry
        .map(|a| (scene_path(a), a.scale))
        .unwrap_or_else(|| (default.into(), 1.0))
}

fn model_kind<'a>(pack: Option<&Pack>, kind: &'a str) -> &'a str {
    if ["leviathan", "stalker", "grazer"].contains(&kind)
        || pack.is_some_and(|p| p.fauna.contains_key(kind))
    {
        kind
    } else {
        "grazer"
    }
}

/// Retain observed species identity while selecting a known drawable model.
pub fn fauna_kind(kind: &str) -> &str {
    model_kind(PACK.get(), kind)
}

pub fn custom_fauna_scene(kind: &str) -> Option<(String, f32)> {
    if ["leviathan", "stalker", "grazer"].contains(&kind) {
        return None;
    }
    let appearance = PACK.get()?.fauna.get(kind)?;
    Some((scene_path(appearance), appearance.scale))
}

fn scene_path(appearance: &Appearance) -> String {
    if appearance.scene.starts_with("embedded://") {
        appearance.scene.clone()
    } else {
        format!("pack://{}", appearance.scene)
    }
}

#[derive(Component)]
pub struct Site {
    id: u64,
    structure: bool,
    scale: f32,
}

/// Whether a built structure at `at` is drawn in this view: always without
/// fog, else only near a zone in view (the rule `update_sites` draws by).
pub(crate) fn structure_shown(replay: &crate::replay::Replay, fog: &FogView, at: Vec2) -> bool {
    !fog.on
        || replay.map.zones.iter().any(|z| {
            Vec2::new(z.x, z.y).distance(at) < 40.0
                && fog.zones.get(&z.id) == Some(&FogState::InView)
        })
}

/// The half width on the ground, world units, of a built structure of
/// `kind` as `update_sites` draws it: the model's own half extent (the
/// relay's pylon 4.3, the field station's hub 7.5, and a pack's model taken
/// as the hub's) times its scale.
pub(crate) fn structure_half_width(kind: &str) -> f32 {
    let appearance = PACK.get().and_then(|p| p.structures.get(kind));
    let base = match (appearance, kind) {
        (None, "comm_relay") => 4.3,
        _ => 7.5,
    };
    base * appearance.map_or(0.65, |a| a.scale)
}

/// Existing authored built-in sites are kept unless replaced by a pack. This draws resources
/// and actual observed construction, with stable IDs and no spectator reads.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_sites(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    server: Res<AssetServer>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut sites: Query<(Entity, &Site, &mut Visibility, &mut Transform)>,
) {
    let Some(frame) = replay.try_frame(playback.tick) else {
        return;
    };
    let regions = regions::regions(&replay);
    let mut rows = HashMap::new();
    for node in &replay.map.resources {
        if ["geothermal_ore", "cryo_crystal", "xenoflora_sample"]
            .contains(&node.resource_type.as_str())
            && !replaces_resource(&node.resource_type)
        {
            continue;
        }
        let visible = !fog.on
            || fog
                .node(node.id)
                .is_some_and(|n| n.state == FogState::InView);
        if !visible {
            continue;
        }
        let Some(zone) = replay.map.zones.iter().find(|z| z.id == node.zone_id) else {
            continue;
        };
        let appearance = PACK
            .get()
            .and_then(|p| p.resources.get(&node.resource_type));
        let position = resource_position(&replay, node).unwrap_or(Vec2::new(zone.x, zone.y));
        let quantity = frame
            .nodes
            .as_deref()
            .unwrap_or_default()
            .iter()
            .find(|n| n.id == node.id)
            .map_or(0.0, |n| n.q);
        let growth = (quantity / node.quantity_max.unwrap_or(1.0).max(1.0)).clamp(0.0, 1.0);
        rows.insert(
            (false, node.id),
            (
                position,
                appearance.map(scene_path),
                appearance.map_or(3.0, |a| a.scale),
                0.35 + growth * 0.65,
            ),
        );
    }
    for structure in &frame.structures {
        if !structure_shown(&replay, &fog, Vec2::new(structure.x, structure.y)) {
            continue;
        }
        let appearance = PACK.get().and_then(|p| p.structures.get(&structure.kind));
        let scene = appearance
            .map(scene_path)
            .unwrap_or_else(|| match structure.kind.as_str() {
                "comm_relay" => "embedded://mesh/thaw_transect_pylon.glb#Scene0".into(),
                _ => "embedded://mesh/thaw_transect_hub.glb#Scene0".into(),
            });
        rows.insert(
            (true, u64::from(structure.id)),
            (
                Vec2::new(structure.x, structure.y),
                Some(scene),
                appearance.map_or(0.65, |a| a.scale),
                1.0,
            ),
        );
    }
    for (_, site, mut visible, mut transform) in &mut sites {
        if let Some((_, _, _, growth)) = rows.remove(&(site.structure, site.id)) {
            *visible = Visibility::Inherited;
            transform.scale = Vec3::splat(site.scale * growth);
        } else {
            *visible = Visibility::Hidden;
        }
    }
    for ((structure, id), (position, scene, scale, growth)) in rows {
        let mut entity = commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Site {
                id,
                structure,
                scale,
            },
            RenderLayers::layer(0),
            Visibility::Inherited,
            Transform::from_xyz(
                position.x,
                visible_ground_height(position, &regions, &replay) + 0.2,
                position.y,
            )
            .with_scale(Vec3::splat(scale * growth)),
        ));
        if let Some(scene) = scene {
            entity.insert(WorldAssetRoot(server.load(scene)));
        } else {
            entity.insert((
                Mesh3d(meshes.add(Cuboid::new(1.0, 1.5, 1.0))),
                MeshMaterial3d(materials.add(StandardMaterial {
                    base_color: Color::srgb(0.68, 0.72, 0.70),
                    perceptual_roughness: 0.8,
                    ..default()
                })),
            ));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn observed_species_select_a_pack_model_or_a_visible_fallback() {
        let pack = parse(r#"{"version":1,"fauna":{"ore_mite":{"scene":"embedded://mesh/thaw_grazer.glb#Scene0","scale":0.6}}}"#).unwrap();
        assert_eq!(model_kind(Some(&pack), "ore_mite"), "ore_mite");
        assert_eq!(model_kind(Some(&pack), "patch_grazer"), "grazer");
        assert_eq!(model_kind(None, "ore_mite"), "grazer");
        for kind in ["stalker", "leviathan", "grazer"] {
            assert_eq!(model_kind(Some(&pack), kind), kind);
        }
        assert_eq!(pack.fauna["ore_mite"].scale, 0.6);
    }
    #[test]
    fn arbitrary_semantics_can_reuse_a_scene_without_changing_the_name() {
        let pack = parse(r#"{"version":1,"resources":{"moon_ice":{"scene":"embedded://mesh/thaw_cryo_outcrop.glb#Scene0","scale":0.5,"biome":"cryo_crystal"}}}"#).unwrap();
        assert!(pack.resources.contains_key("moon_ice"));
        assert_eq!(
            pack.resources["moon_ice"].biome.as_deref(),
            Some("cryo_crystal")
        );
    }
    #[test]
    fn bad_paths_versions_and_scales_fail_before_loading() {
        for scene in ["../evil.glb#Scene0", "/evil.glb#Scene0", "mesh/x.png"] {
            assert!(
                parse(&format!(
                    r#"{{"version":1,"resources":{{"x":{{"scene":"{scene}","scale":1}}}}}}"#
                ))
                .is_err()
            );
        }
        assert!(parse(r#"{"version":2}"#).is_err());
        for root in [
            "../assets",
            "/assets",
            "C:/assets",
            "https://example.com",
            "",
        ] {
            assert!(parse(&format!(r#"{{"version":1,"root":"{root}"}}"#)).is_err());
        }
        assert!(
            parse(r#"{"version":1,"resources":{"x":{"scene":"x.glb#Scene0","scale":0}}}"#).is_err()
        );
    }
}
