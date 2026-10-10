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

mod structure_states;
pub(crate) use structure_states::StructureVariants;
pub(crate) use structure_states::Variant as StructureVariant;
pub(crate) use structure_states::update as update_structure_states;

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct StructureStates {
    #[serde(default)]
    pub damaged: Option<String>,
    #[serde(default)]
    pub inactive: Option<String>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Appearance {
    pub scene: String,
    pub scale: f32,
    #[serde(default)]
    pub biome: Option<String>,
    /// Authored points on the exported scene surface, before appearance scale.
    #[serde(default)]
    pub contacts: Vec<[f32; 3]>,
    /// Optional complete structure scenes in the same authored frame and scale.
    #[serde(default)]
    pub states: Option<StructureStates>,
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
    #[serde(default)]
    pub station_service: Option<super::station_service::Appearance>,
    /// Optional complete station, in authored world units. Loaded surfaces
    /// and named service anchors determine its occupied court at runtime.
    #[serde(default)]
    pub station_layout: Option<super::station_layout::Appearance>,
    /// Optional original/licensed short contacts. Missing classes use Gather.
    #[serde(default)]
    pub contact_sounds: BTreeMap<String, String>,
    /// Optional physical action stems. New phases stay silent when absent.
    #[serde(default)]
    pub action_sounds: BTreeMap<String, String>,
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
    if let Some(service) = &pack.station_service {
        service.validate()?;
    }
    if let Some(layout) = &pack.station_layout {
        layout.validate()?;
        if pack.station_service.is_some() {
            return Err("station layout includes its own service hardware".into());
        }
    }
    for kind in pack.action_sounds.keys() {
        if ![
            "process_start",
            "process_work",
            "process_complete",
            "repel_charge",
            "repel",
            "leviathan_retreat",
        ]
        .contains(&kind.as_str())
        {
            return Err("unknown action sound phase".into());
        }
    }
    for (kind, file) in pack.contact_sounds.iter().chain(&pack.action_sounds) {
        if pack.contact_sounds.contains_key(kind)
            && !["crystal", "ore", "biological"].contains(&kind.as_str())
        {
            return Err("contact sounds require crystal, ore or biological".into());
        }
        if file.is_empty()
            || !file.ends_with(".ogg")
            || file.starts_with('/')
            || file.contains("..")
            || file.contains(['\\', ':', '#', '?', '%'])
            || file.chars().any(char::is_control)
        {
            return Err("contact sound must be a relative OGG path".into());
        }
    }
    if pack.root.is_empty()
        || pack.root.starts_with('/')
        || pack.root.contains("..")
        || pack.root.contains(['\\', ':'])
    {
        return Err("presentation root must be a relative directory".into());
    }
    // Optional raw fetches must preserve the same literal path in a browser.
    // Percent aliases and controls can be normalized before fetch reaches us.
    if (!pack.contact_sounds.is_empty()
        || !pack.action_sounds.is_empty()
        || pack.station_layout.is_some())
        && (pack.root.contains(['%', '#', '?']) || pack.root.chars().any(char::is_control))
    {
        return Err("contact sound root must be a literal relative directory".into());
    }
    if pack
        .fauna
        .values()
        .chain(pack.structures.values())
        .any(|a| !a.contacts.is_empty())
    {
        return Err("contact points currently apply to resource appearances".into());
    }
    if pack
        .resources
        .values()
        .chain(pack.fauna.values())
        .any(|a| a.states.is_some())
    {
        return Err("state scenes currently apply to structure appearances".into());
    }
    for appearance in pack
        .resources
        .values()
        .chain(pack.fauna.values())
        .chain(pack.structures.values())
    {
        if appearance
            .states
            .as_ref()
            .is_some_and(|s| s.damaged.is_none() && s.inactive.is_none())
        {
            return Err("structure states require at least one scene".into());
        }
        if !appearance.scale.is_finite() || !(0.001..=100.0).contains(&appearance.scale) {
            return Err("appearance scale must be between 0.001 and 100".into());
        }
        if appearance.contacts.len() > 64
            || appearance.contacts.iter().flatten().any(|v| !v.is_finite())
        {
            return Err("contacts require at most 64 finite scene points".into());
        }
        for scene in std::iter::once(&appearance.scene).chain(
            appearance
                .states
                .iter()
                .flat_map(|s| s.damaged.iter().chain(s.inactive.iter())),
        ) {
            let scene = scene.strip_prefix("embedded://").unwrap_or(scene);
            if !scene.ends_with(".glb#Scene0")
                || scene.starts_with('/')
                || scene.contains("..")
                || scene.contains('\\')
            {
                return Err("scene must be a relative GLB path ending in #Scene0".into());
            }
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
pub(crate) fn contact_sounds() -> impl Iterator<Item = (&'static str, &'static str)> {
    PACK.get().into_iter().flat_map(|p| {
        p.contact_sounds
            .iter()
            .map(|(k, v)| (k.as_str(), v.as_str()))
    })
}
pub(crate) fn action_sounds() -> impl Iterator<Item = (&'static str, &'static str)> {
    PACK.get().into_iter().flat_map(|p| {
        p.action_sounds
            .iter()
            .map(|(k, v)| (k.as_str(), v.as_str()))
    })
}
pub(crate) fn station_service() -> Option<&'static super::station_service::Appearance> {
    PACK.get()?.station_service.as_ref()
}
pub(crate) fn station_layout() -> Option<&'static super::station_layout::Appearance> {
    PACK.get()?.station_layout.as_ref()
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

pub(crate) fn nearest_contact(
    points: &[[f32; 3]],
    transform: Transform,
    from: Vec3,
) -> Option<Vec3> {
    points
        .iter()
        .map(|p| transform.transform_point(Vec3::from_array(*p)))
        .min_by(|a, b| {
            a.distance_squared(from)
                .total_cmp(&b.distance_squared(from))
        })
}

/// Missing quantity in an old recording keeps its fallback; observed empty
/// stock cannot retain a live replacement asset or a contact on that asset.
pub(crate) fn resource_stocked(frame: &crate::replay::Frame, id: u64) -> bool {
    frame
        .nodes
        .as_deref()
        .unwrap_or_default()
        .iter()
        .find(|node| node.id == id)
        .is_none_or(|node| node.q > 0.0)
}

/// A pack's resource contact uses the same placement and observed growth as its mesh.
/// Packs without contacts retain the existing generic work point.
pub(crate) fn resource_contact(
    replay: &ReplayRes,
    node: &crate::replay::ResourceNode,
    tick: f32,
    from: Vec3,
    ground: impl Fn(Vec2) -> f32,
) -> Option<Vec3> {
    let appearance = PACK.get()?.resources.get(&node.resource_type)?;
    let frame = replay.try_frame(tick)?;
    if !resource_stocked(frame, node.id) {
        return None;
    }
    let transform = resource_transform(replay, node, frame, appearance.scale, ground)?;
    nearest_contact(&appearance.contacts, transform, from)
}

/// Both the scene root and its exported contact points use this placement.
fn resource_transform(
    replay: &ReplayRes,
    node: &crate::replay::ResourceNode,
    frame: &crate::replay::Frame,
    scale: f32,
    ground: impl Fn(Vec2) -> f32,
) -> Option<Transform> {
    let p = resource_position(replay, node)?;
    let quantity = frame
        .nodes
        .as_deref()
        .unwrap_or_default()
        .iter()
        .find(|n| n.id == node.id)
        .map_or(0.0, |n| n.q);
    let growth = (quantity / node.quantity_max.unwrap_or(1.0).max(1.0)).clamp(0.0, 1.0);
    Some(
        Transform::from_xyz(p.x, ground(p) + 0.2, p.y)
            .with_scale(Vec3::splat(scale * (0.35 + growth * 0.65))),
    )
}

pub(crate) fn known_resource_regions(replay: &ReplayRes, fog: &FogView) -> Vec<regions::Region> {
    regions::regions(replay)
        .into_iter()
        .filter(|r| regions::region_known(fog, r.zone))
        .collect()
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
    asset_path(&appearance.scene)
}

fn asset_path(scene: &str) -> String {
    if scene.starts_with("embedded://") {
        scene.into()
    } else {
        format!("pack://{scene}")
    }
}

#[derive(Component)]
pub struct Site {
    id: u64,
    structure: bool,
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
    mut sites: Query<
        (
            Entity,
            &Site,
            &mut Visibility,
            &mut Transform,
            Option<&mut StructureVariants>,
        ),
        Without<structure_states::Variant>,
    >,
) {
    let Some(frame) = replay.try_frame(playback.tick) else {
        return;
    };
    let regions = regions::regions(&replay);
    let known = known_resource_regions(&replay, &fog);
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
        if !replay.map.zones.iter().any(|z| z.id == node.zone_id) {
            continue;
        }
        let appearance = PACK
            .get()
            .and_then(|p| p.resources.get(&node.resource_type));
        if appearance.is_some() && !resource_stocked(frame, node.id) {
            continue;
        }
        let Some(transform) = resource_transform(
            &replay,
            node,
            frame,
            appearance.map_or(3.0, |a| a.scale),
            |p| visible_ground_height(p, &known, &replay),
        ) else {
            continue;
        };
        rows.insert(
            (false, node.id),
            (appearance.map(scene_path), transform, None),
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
                Some(scene),
                Transform::from_xyz(
                    structure.x,
                    visible_ground_height(Vec2::new(structure.x, structure.y), &regions, &replay)
                        + 0.2,
                    structure.y,
                )
                .with_scale(Vec3::splat(appearance.map_or(0.65, |a| a.scale))),
                appearance
                    .filter(|a| a.states.is_some())
                    .map(|a| (a, structure.hp, structure.op)),
            ),
        );
    }
    for (_, site, mut visible, mut transform, variants) in &mut sites {
        if let Some((_, placement, states)) = rows.remove(&(site.structure, site.id)) {
            *visible = Visibility::Inherited;
            *transform = placement;
            if let (Some(mut variants), Some((appearance, hp, operational))) = (variants, states) {
                variants.request(appearance, hp, operational);
            }
        } else {
            *visible = Visibility::Hidden;
        }
    }
    for ((structure, id), (scene, transform, states)) in rows {
        let mut entity = commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Site { id, structure },
            RenderLayers::layer(0),
            Visibility::Inherited,
            transform,
        ));
        if let Some((appearance, hp, operational)) = states {
            let owner = entity.id();
            structure_states::spawn(&mut commands, &server, owner, appearance, hp, operational);
        } else if let Some(scene) = scene {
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
    fn resource_roots_and_contacts_follow_fog_and_rewind() {
        use crate::overlay_fog::NodeFog;
        use crate::replay::{NodeFrame, Replay};
        let mut replay = ReplayRes(Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let mut node = replay
            .map
            .resources
            .iter()
            .find(|n| n.id == 10)
            .unwrap()
            .clone();
        node.x = Some(83.0);
        node.y = Some(-6.0);
        // Exercise a generic marker without installing a process-global pack.
        node.resource_type = "placement_probe".into();
        *replay
            .map
            .resources
            .iter_mut()
            .find(|n| n.id == 10)
            .unwrap() = node.clone();
        replay.frames[0].structures.clear();
        replay.frames[0].nodes = Some(vec![NodeFrame {
            id: 10,
            q: 80.0,
            acc: true,
            by: None,
        }]);
        let mut fog = FogView {
            on: true,
            ..default()
        };
        fog.zones.insert(4, FogState::Never);
        fog.nodes.insert(
            10,
            NodeFog {
                state: FogState::InView,
                remembered: Some(80.0),
                seen: Some(1),
            },
        );
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, AssetPlugin::default()))
            .insert_resource(replay)
            .insert_resource(fog)
            .insert_resource(Playback {
                tick: 1.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .insert_resource(Assets::<Mesh>::default())
            .insert_resource(Assets::<StandardMaterial>::default())
            .add_systems(Update, update_sites);
        let entity = app
            .world_mut()
            .spawn((
                Site {
                    id: 10,
                    structure: false,
                },
                Visibility::Hidden,
                Transform::default(),
            ))
            .id();
        let mut origins = Vec::new();
        for state in [FogState::Never, FogState::InView, FogState::Never] {
            app.world_mut()
                .resource_mut::<FogView>()
                .zones
                .insert(4, state);
            app.update();
            let replay = app.world().resource::<ReplayRes>();
            let fog = app.world().resource::<FogView>();
            let p = resource_position(replay, &node).unwrap();
            let known = known_resource_regions(replay, fog);
            let expected = visible_ground_height(p, &known, replay) + 0.2;
            let drawn = *app.world().get::<Transform>(entity).unwrap();
            assert!((drawn.translation.y - expected).abs() < 1e-4);
            assert_eq!(
                *app.world().get::<Visibility>(entity).unwrap(),
                Visibility::Inherited
            );
            let authored =
                resource_transform(replay, &node, replay.try_frame(1.0).unwrap(), 0.5, |p| {
                    visible_ground_height(p, &known, replay)
                })
                .unwrap();
            let contact = nearest_contact(&[[0.0, 0.0, 0.0]], authored, Vec3::ZERO).unwrap();
            assert!(contact.distance(drawn.translation) < 1e-4);
            origins.push(drawn.translation);
        }
        assert!(
            origins[0].distance(origins[1]) > 30.0,
            "fixture must expose the terrain-mask mismatch"
        );
        assert_eq!(origins[0], origins[2]);
        app.world_mut()
            .resource_mut::<FogView>()
            .nodes
            .get_mut(&10)
            .unwrap()
            .state = FogState::Never;
        app.update();
        assert_eq!(
            *app.world().get::<Visibility>(entity).unwrap(),
            Visibility::Hidden
        );
    }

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
    fn old_packs_load_and_authored_contacts_follow_scene_scale_and_rotation() {
        let old = parse(
            r#"{"version":1,"resources":{"sample":{"scene":"sample.glb#Scene0","scale":0.5}}}"#,
        )
        .unwrap();
        assert!(old.resources["sample"].contacts.is_empty());
        let authored = parse(r#"{"version":1,"resources":{"sample":{"scene":"sample.glb#Scene0","scale":0.5,"contacts":[[2,1,0],[-2,1,0]]}}}"#).unwrap();
        let transform = Transform::from_xyz(10.0, 3.0, 5.0)
            .with_scale(Vec3::splat(0.5))
            .with_rotation(Quat::from_rotation_y(std::f32::consts::FRAC_PI_2));
        let point = nearest_contact(
            &authored.resources["sample"].contacts,
            transform,
            Vec3::new(10.0, 3.5, 3.0),
        )
        .unwrap();
        assert!(point.distance(Vec3::new(10.0, 3.5, 4.0)) < 1e-5);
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

    #[test]
    fn optional_action_sounds_keep_old_packs_and_confine_members() {
        assert!(parse(r#"{"version":1}"#).unwrap().action_sounds.is_empty());
        let pack = parse(r#"{"version":1,"action_sounds":{"process_start":"audio/start.ogg","process_work":"audio/work.ogg","process_complete":"audio/complete.ogg","repel":"audio/pulse.ogg","leviathan_retreat":"audio/retreat.ogg"}}"#).unwrap();
        assert_eq!(pack.action_sounds.len(), 5);
        for value in [
            serde_json::json!(null),
            serde_json::json!([]),
            serde_json::json!({"custom":"x.ogg"}),
            serde_json::json!({"repel":"../x.ogg"}),
            serde_json::json!({"repel":"/x.ogg"}),
            serde_json::json!({"repel":"x.wav"}),
            serde_json::json!({"repel":"x%20.ogg"}),
            serde_json::json!({"repel":8}),
        ] {
            assert!(
                parse(&serde_json::json!({"version":1,"action_sounds":value}).to_string()).is_err()
            );
        }
    }

    #[test]
    fn optional_contact_samples_keep_old_packs_and_reject_malformed_paths() {
        assert!(parse(r#"{"version":1}"#).unwrap().contact_sounds.is_empty());
        let pack = parse(r#"{"version":1,"contact_sounds":{"crystal":"audio/crystal.ogg","biological":"bio.ogg"}}"#).unwrap();
        assert_eq!(pack.contact_sounds.len(), 2);
        assert!(parse(r#"{"version":1,"contact_sounds":{"custom":"custom.ogg"}}"#).is_err());
        for root in [
            "%2e%2e",
            "sub%2froot",
            "assets?x",
            "assets#x",
            "as\tsets",
            "as\u{7f}sets",
        ] {
            let value =
                serde_json::json!({"version":1,"root":root,"contact_sounds":{"ore":"x.ogg"}});
            assert!(parse(&value.to_string()).is_err(), "{root}");
        }
        for path in [
            "../x.ogg",
            "/x.ogg",
            "https://x.ogg",
            "x.wav",
            "x.ogg#part",
            "x.ogg?key",
            "%2e%2e/contact.ogg",
            "sub%2fcontact.ogg",
            "x%25.ogg",
            "x\t.ogg",
            "x\n.ogg",
            "x\r.ogg",
            "x\u{7f}.ogg",
            "x\u{85}.ogg",
        ] {
            let value = serde_json::json!({"version":1,"contact_sounds":{"ore":path}});
            assert!(parse(&value.to_string()).is_err(), "{path}");
        }
    }
}
