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
    let size = resource_size(replay, node, frame.tick);
    Some(Transform::from_xyz(p.x, ground(p) + 0.2, p.y).with_scale(Vec3::splat(scale * size)))
}

/// Seconds a plant takes to reach a new size.
const GROW_SECONDS: f32 = 0.5;

/// A plant's size at `tick`: the mean of what its readings over the last
/// moments call for. A noisy instrument reads a different quantity every tick,
/// and a harvest takes its share in one, so neither shows as a jump. Reads no
/// later frame.
fn resource_size(replay: &ReplayRes, node: &crate::replay::ResourceNode, tick: u64) -> f32 {
    let full = node.quantity_max.unwrap_or(1.0).max(1.0);
    let ticks = (GROW_SECONDS * crate::fx::tick_rate(&replay.episode)).max(1.0) as u64;
    let first = replay.frames.first().map_or(tick, |f| f.tick);
    let sizes: Vec<f32> = (tick.saturating_sub(ticks - 1).max(first)..=tick)
        .filter_map(|t| {
            let nodes = replay.try_frame(t as f32)?.nodes.as_deref()?;
            let quantity = nodes.iter().find(|n| n.id == node.id)?.q;
            Some(0.35 + (quantity / full).clamp(0.0, 1.0) * 0.65)
        })
        .collect();
    if sizes.is_empty() {
        return 0.35;
    }
    sizes.iter().sum::<f32>() / sizes.len() as f32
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

/// The harmless herd animal. A species no pack names takes this model: the
/// built-in "grazer" is the one that strikes, and an unknown animal must not
/// look like it.
const HERD: (&str, f32) = ("embedded://mesh/thaw_grazer.glb#Scene0", 0.8);

fn authored_scene(pack: Option<&Pack>, kind: &str) -> Option<(String, f32)> {
    if ["leviathan", "stalker", "grazer"].contains(&kind) {
        return None;
    }
    Some(
        pack.and_then(|p| p.fauna.get(kind))
            .map_or((HERD.0.into(), HERD.1), |a| (scene_path(a), a.scale)),
    )
}

/// The scene of a species outside the three built-in slots.
pub fn custom_fauna_scene(kind: &str) -> Option<(String, f32)> {
    authored_scene(PACK.get(), kind)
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
    /// The kind of a building still going up.
    raising: Option<String>,
}

impl Site {
    /// The site of a built-in building still going up, and its kind.
    pub(super) fn raising(&self) -> Option<(u64, &str)> {
        let kind = self.raising.as_deref()?;
        PACK.get()
            .is_none_or(|pack| !pack.structures.contains_key(kind))
            .then_some((self.id, kind))
    }

    /// Only complete, observed structures with built-in geometry have
    /// mechanical attachments. Custom packs supply their own state models.
    pub(super) fn mechanism<'a>(
        &self,
        frame: &'a crate::replay::Frame,
    ) -> Option<&'a crate::replay::StructureFrame> {
        if !self.structure || self.id >= BUILDING_ID {
            return None;
        }
        frame.structures.iter().find(|s| {
            self.id == u64::from(s.id)
                && PACK
                    .get()
                    .is_none_or(|pack| !pack.structures.contains_key(&s.kind))
        })
    }
}

/// Site ids of structures still being built: above any id the sim hands out.
const BUILDING_ID: u64 = 1 << 40;

/// One id for each builder and kind, since a site keeps the model it was
/// first drawn with.
fn building_id(agent: usize, kind: &str) -> u64 {
    use std::hash::{Hash, Hasher};
    let mut h = std::collections::hash_map::DefaultHasher::new();
    kind.hash(&mut h);
    BUILDING_ID | ((h.finish() & 0xff_ffff) << 16) | agent as u64
}

/// How far a damaged structure leans, radians at no health.
const MAX_LEAN: f32 = 0.5;

/// The lean of a structure at `hp`: none when whole, growing as it
/// breaks, toward a side fixed by its id.
pub(crate) fn damage_lean(id: u32, hp: f32) -> Quat {
    let damage = 1.0
        - if hp.is_finite() {
            hp.clamp(0.0, 1.0)
        } else {
            1.0
        };
    if damage < 0.02 {
        return Quat::IDENTITY;
    }
    let side = crate::fx::particles::hash(id.wrapping_mul(0x9e37_79b9)) * std::f32::consts::TAU;
    let lean = MAX_LEAN * damage;
    Quat::from_rotation_z(lean * side.cos()) * Quat::from_rotation_x(lean * side.sin())
}

/// How far a damaged structure has settled into the ground, world units.
pub(crate) fn damage_sink(hp: f32) -> f32 {
    let damage = 1.0
        - if hp.is_finite() {
            hp.clamp(0.0, 1.0)
        } else {
            1.0
        };
    0.9 * damage
}

/// The height share of a structure `progress` through its build.
pub(crate) fn rise_scale(progress: f32) -> f32 {
    0.15 + 0.85 * progress.clamp(0.0, 1.0)
}

/// A structure under construction or just finished, for its scaffold and
/// its rising model.
#[derive(Debug, Clone, PartialEq)]
pub(crate) struct BuildingSite {
    /// The builder, or the structure id for one just finished.
    pub agent: usize,
    pub kind: String,
    /// Whether this view was told the kind. If not, `kind` only sizes the
    /// scaffold, and no building is drawn inside it.
    pub known: bool,
    pub at: Vec2,
    /// 0 to 1 while building; 1 once the structure stands.
    pub progress: f32,
    /// Seconds-free settle phase after completion, 0 to 1, when the
    /// scaffold comes down. 0 while building.
    pub settle: f32,
}

/// Ticks the scaffold takes to come down after the structure stands.
pub const SETTLE_TICKS: f32 = 90.0;

/// Builders and structures share the simulated zone center. Leave the road
/// and the worker clear by placing the foundation on its outer shoulder.
/// This is purely a visual offset. Visibility always uses the original
/// point, and neither hidden routes nor resources can move the installation.
pub(crate) fn structure_position(replay: &crate::replay::Replay, at: Vec2, kind: &str) -> Vec2 {
    if !matches!(kind, "comm_relay" | "field_station")
        || PACK.get().is_some_and(|p| p.structures.contains_key(kind))
    {
        return at;
    }
    let Some(camp) = replay.map.zones.iter().find(|z| z.is_outpost) else {
        return at;
    };
    let outward = at - Vec2::new(camp.x, camp.y);
    if outward.length_squared() < 40.0 * 40.0
        || !replay
            .map
            .zones
            .iter()
            .any(|z| at.distance_squared(Vec2::new(z.x, z.y)) < 0.25)
    {
        return at;
    }
    let radius = structure_half_width(kind);
    let shoulder = Vec2::new(outward.y, -outward.x).normalize() * (7.5 + radius);
    let layout = super::station_layout::inputs(replay);
    // At the edge of camp that shoulder can meet the power hut. Swing
    // toward the road by the least angle needed to clear the building.
    for step in 0..=12 {
        let delta = Vec2::from_angle(0.34 + step as f32 * 0.07).rotate(shoulder);
        let local = outward + delta;
        let clear = layout.as_ref().map_or_else(
            || {
                crate::ego::STATION_SOLIDS.iter().all(|&(lo, hi)| {
                    let nearest = local.clamp(Vec2::from_array(lo), Vec2::from_array(hi));
                    local.distance(nearest) > radius + 1.5
                })
            },
            |station| station.clear_at(at + delta, radius + 1.5),
        );
        if clear {
            return at + delta;
        }
    }
    at + outward.normalize() * shoulder.length()
}

pub(crate) fn build_position(
    replay: &crate::replay::Replay,
    recorded: Option<Vec2>,
    here: Vec2,
    kind: &str,
) -> Vec2 {
    let at = structure_position(replay, recorded.unwrap_or(here), kind);
    if recorded.is_none() && at == here {
        return here + Vec2::new(6.0, 4.0);
    }
    at
}

/// One site per visible builder. A restricted view uses the worker's
/// position and never reads the stream's extra state.
pub(crate) fn building_sites(
    replay: &crate::replay::Replay,
    view: &crate::worldstate::View,
    fog: &FogView,
    seat: Option<usize>,
    tick: f32,
) -> Vec<BuildingSite> {
    let Some(frame) = replay.try_frame(tick) else {
        return Vec::new();
    };
    let open = view.open(tick);
    let mut out = Vec::new();
    for (k, agent) in frame.agents.iter().enumerate() {
        if super::actors::verb(&agent.action) != "build" {
            continue;
        }
        let here = replay.agent_position(k, tick);
        if !super::iso_effects::agent_visible(k, seat, fog, here) {
            continue;
        }
        let Some(here) = here else {
            continue;
        };
        let recorded = open
            .and_then(|extras| extras.agents.get(k))
            .and_then(|extra| extra.target);
        let kind = crate::adapter::snake_case(agent.target.as_deref().unwrap_or("field_station"));
        let at = build_position(replay, recorded, here, &kind);
        out.push(BuildingSite {
            agent: k,
            kind,
            known: agent.target.is_some(),
            at,
            progress: agent.progress.unwrap_or(0.5),
            settle: 0.0,
        });
    }
    // A structure this view saw go up keeps its scaffold for a moment
    // while it comes down. One that only came into sight was not built
    // then, and one built out of sight shows settled.
    if let Some(history) = replay.table::<crate::worldstate::History>() {
        for structure in &frame.structures {
            let at = Vec2::new(structure.x, structure.y);
            if !structure_shown(replay, fog, at) {
                continue;
            }
            let Some(since) = history.structure_built(structure.id) else {
                continue;
            };
            let age = tick - since as f32;
            if since as f32 > replay.first_tick()
                && (0.0..SETTLE_TICKS).contains(&age)
                && structure_shown(replay, &view.fog_at(since as f32), at)
            {
                out.push(BuildingSite {
                    agent: structure.id as usize,
                    kind: structure.kind.clone(),
                    known: true,
                    at: structure_position(replay, at, &structure.kind),
                    progress: 1.0,
                    settle: age / SETTLE_TICKS,
                });
            }
        }
    }
    out
}

/// The scaffold around a structure going up.
#[derive(Component)]
pub(crate) struct Scaffold;

#[derive(Resource)]
pub(crate) struct ScaffoldAssets {
    mesh: Handle<Mesh>,
    material: Handle<StandardMaterial>,
}

/// A unit scaffold: four poles, three tiers of ties and a brace per side,
/// one unit across and one unit tall, scaled to its structure.
fn scaffold_mesh() -> Mesh {
    use bevy::asset::RenderAssetUsages;
    use bevy::mesh::{Indices, PrimitiveTopology};
    let mut positions: Vec<[f32; 3]> = Vec::new();
    let mut normals: Vec<[f32; 3]> = Vec::new();
    let mut indices: Vec<u32> = Vec::new();
    let mut bar = |from: Vec3, to: Vec3, thick: f32| {
        let axis = to - from;
        let length = axis.length();
        let rotation = Quat::from_rotation_arc(Vec3::Y, axis / length.max(1e-6));
        let middle = (from + to) * 0.5;
        let half = Vec3::new(thick, length, thick) * 0.5;
        for (normal, u, v) in [
            (Vec3::X, Vec3::Y, Vec3::Z),
            (Vec3::NEG_X, Vec3::Z, Vec3::Y),
            (Vec3::Y, Vec3::Z, Vec3::X),
            (Vec3::NEG_Y, Vec3::X, Vec3::Z),
            (Vec3::Z, Vec3::X, Vec3::Y),
            (Vec3::NEG_Z, Vec3::Y, Vec3::X),
        ] {
            let base = positions.len() as u32;
            for (su, sv) in [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)] {
                let local = (normal + u * su + v * sv) * half;
                positions.push((middle + rotation * local).to_array());
                normals.push((rotation * normal).to_array());
            }
            indices.extend([base, base + 1, base + 2, base, base + 2, base + 3]);
        }
    };
    let corners = [
        Vec2::new(-0.5, -0.5),
        Vec2::new(0.5, -0.5),
        Vec2::new(0.5, 0.5),
        Vec2::new(-0.5, 0.5),
    ];
    for (i, c) in corners.iter().enumerate() {
        let next = corners[(i + 1) % 4];
        bar(Vec3::new(c.x, 0.0, c.y), Vec3::new(c.x, 1.0, c.y), 0.05);
        for tier in TIERS {
            bar(
                Vec3::new(c.x, tier, c.y),
                Vec3::new(next.x, tier, next.y),
                0.035,
            );
        }
        bar(
            Vec3::new(c.x, 0.0, c.y),
            Vec3::new(next.x, 0.33, next.y),
            0.025,
        );
        bar(
            Vec3::new(next.x, 0.33, next.y),
            Vec3::new(c.x, 0.66, c.y),
            0.025,
        );
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_indices(Indices::U32(indices));
    mesh
}

/// The scaffold's footprint and height for a structure kind, world units.
fn scaffold_size(kind: &str) -> Vec3 {
    let half = structure_half_width(kind);
    let height = if kind == "comm_relay" { 18.0 } else { 9.5 };
    Vec3::new(half * 2.6, height, half * 2.6)
}

/// The tiers of the scaffold's rails, as shares of its height.
const TIERS: [f32; 3] = [0.33, 0.66, 1.0];
/// About where a builder's hands work, world units over the ground.
const HAND_HEIGHT: f32 = 10.0;

/// Where a builder standing at `from` takes hold of the scaffold of a `kind`
/// going up at `at`: the nearest point of the rail nearest hand height, as
/// a map point and a height over the ground.
pub(crate) fn scaffold_hold(kind: &str, at: Vec2, from: Vec2) -> (Vec2, f32) {
    let size = scaffold_size(kind);
    let half = size.x * 0.5;
    let mut p = (from - at).clamp(Vec2::splat(-half), Vec2::splat(half));
    // From inside, the nearest side.
    if p == from - at {
        let side = if p.x.abs() > p.y.abs() {
            &mut p.x
        } else {
            &mut p.y
        };
        *side = half.copysign(*side);
    }
    let rail = TIERS
        .map(|tier| tier * size.y)
        .into_iter()
        .min_by(|a, b| (a - HAND_HEIGHT).abs().total_cmp(&(b - HAND_HEIGHT).abs()))
        .unwrap_or(HAND_HEIGHT);
    (at + p, rail)
}

/// `scaffold_hold` of the building scientist `k` is raising at `tick`, from
/// where its suit stands.
pub(crate) fn builders_hold(
    replay: &crate::replay::Replay,
    k: usize,
    tick: f32,
    from: Vec2,
) -> Option<(Vec2, f32)> {
    let agent = replay.try_frame(tick)?.agents.get(k)?;
    if super::actors::verb(&agent.action) != "build" {
        return None;
    }
    let here = replay.agent_position(k, tick)?;
    let kind = crate::adapter::snake_case(agent.target.as_deref().unwrap_or("field_station"));
    Some(scaffold_hold(
        &kind,
        build_position(replay, None, here, &kind),
        from,
    ))
}

/// Draw a scaffold around every structure being built or just finished:
/// full height while it goes up, sinking away once the structure stands.
#[allow(clippy::too_many_arguments)]
pub(crate) fn update_scaffolds(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<crate::seat::SeatRes>>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
    assets: Option<Res<ScaffoldAssets>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut scaffolds: Query<(Entity, &mut Transform, &mut Visibility), With<Scaffold>>,
) {
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let view = crate::worldstate::View::new(&replay, seat_frames.as_deref(), &fog);
    let sites = building_sites(&replay, &view, &fog, seat, playback.tick);
    let regions = known_resource_regions(&replay, &fog);
    let mut placed = sites.iter().map(|site| {
        let size = scaffold_size(&site.kind);
        let eased = site.settle * site.settle * (3.0 - 2.0 * site.settle);
        Transform::from_xyz(
            site.at.x,
            visible_ground_height(site.at, &regions, &replay) - size.y * eased,
            site.at.y,
        )
        .with_scale(size)
    });
    for (_, mut transform, mut visibility) in &mut scaffolds {
        match placed.next() {
            Some(want) => {
                if *transform != want {
                    *transform = want;
                }
                if *visibility != Visibility::Inherited {
                    *visibility = Visibility::Inherited;
                }
            }
            None => {
                if *visibility != Visibility::Hidden {
                    *visibility = Visibility::Hidden;
                }
            }
        }
    }
    let rest: Vec<Transform> = placed.collect();
    if rest.is_empty() {
        return;
    }
    let (mesh, material) = match assets {
        Some(assets) => (assets.mesh.clone(), assets.material.clone()),
        None => {
            let mesh = meshes.add(scaffold_mesh());
            // Painted construction steel in the brass tank's hue, so the
            // frame reads against snow and against dark rock.
            let material = materials.add(StandardMaterial {
                base_color: Color::linear_rgb(0.55, 0.38, 0.10),
                perceptual_roughness: 0.55,
                metallic: 0.3,
                ..default()
            });
            commands.insert_resource(ScaffoldAssets {
                mesh: mesh.clone(),
                material: material.clone(),
            });
            (mesh, material)
        }
    };
    for transform in rest {
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Scaffold,
            Mesh3d(mesh.clone()),
            MeshMaterial3d(material.clone()),
            transform,
            RenderLayers::layer(0),
        ));
    }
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

/// A controller sees the other scientists' current action, but that
/// compact report omits the target id. Only connect to an unnamed site
/// when exactly one visible installation occupies the worker's position.
pub(crate) fn repair_site<'a>(
    replay: &crate::replay::Replay,
    frame: &'a crate::replay::Frame,
    fog: &FogView,
    actor: &crate::replay::AgentFrame,
) -> Option<&'a crate::replay::StructureFrame> {
    if super::actors::verb(&actor.action) != "repair" {
        return None;
    }
    let mut visible = frame
        .structures
        .iter()
        .filter(|s| structure_shown(replay, fog, Vec2::new(s.x, s.y)));
    if let Some(target) = &actor.target {
        let id: u32 = target.strip_prefix("structure ")?.parse().ok()?;
        return visible.find(|s| s.id == id);
    }
    let at = Vec2::new(actor.x?, actor.y?);
    let mut candidates = visible.filter(|s| at.distance_squared(Vec2::new(s.x, s.y)) < 0.01);
    let one = candidates.next()?;
    candidates.next().is_none().then_some(one)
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
    base * appearance.map_or(default_scale(kind), |a| a.scale)
}

/// The scale of each structure and the matching machinery on its roof.
/// The relay and the field lab keep their existing ground clearances.
pub(crate) fn default_scale(kind: &str) -> f32 {
    if kind == "comm_relay" { 1.0 } else { 0.65 }
}

/// Damage as it shows on a structure's own surface, in three steps: 0 is
/// whole, 3 is nearly gone.
pub(crate) fn scorch_step(hp: f32) -> u8 {
    let damage = 1.0
        - if hp.is_finite() {
            hp.clamp(0.0, 1.0)
        } else {
            1.0
        };
    if damage < 0.04 {
        0
    } else {
        ((damage * 3.0).ceil() as u8).clamp(1, 3)
    }
}

/// A structure material at scorch `step`: soot over its paint, and its
/// lamps dimmed at the first step and dead from the second, so a damaged
/// relay is a dark, unlit mast and a repaired one is lit again.
pub(crate) fn scorched(material: &StandardMaterial, step: u8) -> StandardMaterial {
    let s = f32::from(step.min(3)) / 3.0;
    let base = material.base_color.to_linear();
    let soot = LinearRgba::rgb(0.035, 0.03, 0.028);
    let lamp = (1.0 - 1.5 * s).max(0.0);
    StandardMaterial {
        base_color: base
            .mix(&soot, 0.3 + 0.55 * s)
            .with_alpha(base.alpha)
            .into(),
        emissive: material.emissive * lamp,
        perceptual_roughness: material.perceptual_roughness.max(0.85),
        metallic: material.metallic * (1.0 - s),
        ..material.clone()
    }
}

/// The material a structure's mesh had before any scorch.
#[derive(Component)]
pub(crate) struct Unscorched(Handle<StandardMaterial>);

/// Scorched copies of structure materials, by source material and step.
#[derive(Resource, Default)]
pub(crate) struct ScorchCache(HashMap<(AssetId<StandardMaterial>, u8), Handle<StandardMaterial>>);

/// Soot a damaged built-in structure's own surface by its observed health
/// and put its paint back when it is repaired. Pack structures with their
/// own damaged scene are left to `structure_states`.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(crate) fn scorch_damaged(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    mut cache: Local<ScorchCache>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    sites: Query<(Entity, &Site), Without<StructureVariants>>,
    children: Query<&Children>,
    mut drawn: Query<(&mut MeshMaterial3d<StandardMaterial>, Option<&Unscorched>)>,
) {
    let Some(frame) = replay.try_frame(playback.tick) else {
        return;
    };
    for (entity, site) in &sites {
        if !site.structure || site.id >= BUILDING_ID {
            continue;
        }
        let step = frame
            .structures
            .iter()
            .find(|s| u64::from(s.id) == site.id)
            .map_or(0, |s| scorch_step(s.hp));
        for child in children.iter_descendants(entity) {
            let Ok((mut material, original)) = drawn.get_mut(child) else {
                continue;
            };
            let source = match original {
                Some(original) => original.0.clone(),
                None if step == 0 => continue,
                None => {
                    commands
                        .entity(child)
                        .insert(Unscorched(material.0.clone()));
                    material.0.clone()
                }
            };
            let wanted = if step == 0 {
                source
            } else if let Some(handle) = cache.0.get(&(source.id(), step)) {
                handle.clone()
            } else {
                let Some(scorched) = materials.get(&source).map(|m| scorched(m, step)) else {
                    continue;
                };
                let handle = materials.add(scorched);
                cache.0.insert((source.id(), step), handle.clone());
                handle
            };
            if material.0 != wanted {
                material.0 = wanted;
            }
        }
    }
}

/// Existing authored built-in sites are kept unless replaced by a pack. This draws resources
/// and actual observed construction, with stable IDs and no spectator reads.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_sites(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<crate::seat::SeatRes>>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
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
        let at = structure_position(
            &replay,
            Vec2::new(structure.x, structure.y),
            &structure.kind,
        );
        let appearance = PACK.get().and_then(|p| p.structures.get(&structure.kind));
        let scene = appearance
            .map(scene_path)
            .unwrap_or_else(|| super::fieldworks::base(&structure.kind));
        rows.insert(
            (true, u64::from(structure.id)),
            (
                Some(scene),
                Transform::from_xyz(
                    at.x,
                    visible_ground_height(at, &known, &replay) + 0.2 - damage_sink(structure.hp),
                    at.y,
                )
                .with_rotation(damage_lean(structure.id, structure.hp))
                .with_scale(Vec3::splat(
                    appearance.map_or(default_scale(&structure.kind), |a| a.scale),
                )),
                appearance
                    .filter(|a| a.states.is_some())
                    .map(|a| (a, structure.hp, structure.op)),
            ),
        );
    }
    // A structure going up: its own model rising inside the scaffold
    // (`update_scaffolds`), by the builder's observed progress.
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let view = crate::worldstate::View::new(&replay, seat_frames.as_deref(), &fog);
    let mut raising = HashMap::new();
    for site in building_sites(&replay, &view, &fog, seat, playback.tick) {
        // Only the temporary scaffold continues to settle once a structure
        // exists. A second finished shell would obscure damage and repair.
        if !site.known
            || site.settle > 0.0
            || site.progress >= 1.0
                && frame.structures.iter().any(|s| {
                    s.kind == site.kind
                        && site.at.distance_squared(structure_position(
                            &replay,
                            Vec2::new(s.x, s.y),
                            &s.kind,
                        )) < 0.001
                })
        {
            continue;
        }
        let appearance = PACK.get().and_then(|p| p.structures.get(&site.kind));
        let scene = appearance
            .map(scene_path)
            .unwrap_or_else(|| super::fieldworks::base(&site.kind));
        let scale = appearance.map_or(default_scale(&site.kind), |a| a.scale);
        let id = building_id(site.agent, &site.kind);
        raising.insert(id, site.kind.clone());
        rows.insert(
            (true, id),
            (
                Some(scene),
                Transform::from_xyz(
                    site.at.x,
                    visible_ground_height(site.at, &known, &replay) + 0.2,
                    site.at.y,
                )
                .with_scale(Vec3::new(
                    scale,
                    scale * rise_scale(site.progress),
                    scale,
                )),
                None,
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
            Site {
                id,
                structure,
                raising: raising.remove(&id),
            },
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

    /// The rail a builder holds is an arm away and at hand height.
    #[test]
    fn a_builder_can_reach_the_scaffold() {
        for kind in ["comm_relay", "field_station"] {
            let away = 7.5 + structure_half_width(kind);
            for i in 0..32 {
                let at = Vec2::from_angle(i as f32 * std::f32::consts::TAU / 32.0) * away;
                let (hold, height) = scaffold_hold(kind, at, Vec2::ZERO);
                assert!((9.0..12.5).contains(&height), "{kind} {height}");
                assert!(hold.length() < 6.5, "{kind} {i} {}", hold.length());
            }
        }
    }

    #[test]
    fn damage_shows_on_the_structure_and_repair_clears_it() {
        assert_eq!(scorch_step(1.0), 0);
        assert_eq!(scorch_step(0.9), 1);
        assert_eq!(scorch_step(0.4), 2);
        assert_eq!(scorch_step(0.1), 3);
        assert_eq!(scorch_step(f32::NAN), 0, "unknown health is not damage");
        let paint = StandardMaterial {
            base_color: Color::linear_rgb(0.6, 0.5, 0.4),
            emissive: LinearRgba::rgb(4.0, 2.0, 0.5),
            ..default()
        };
        let light = scorched(&paint, 1);
        let heavy = scorched(&paint, 3);
        let luma = |m: &StandardMaterial| m.base_color.to_linear().green;
        assert!(luma(&heavy) < luma(&light) && luma(&light) < 0.5);
        assert!(
            light.emissive.red > 0.0 && light.emissive.red < 4.0,
            "lamp dims"
        );
        assert_eq!(scorched(&paint, 2).emissive.red, 0.0, "lamp dead");
        // More damage leans further, and a whole structure stands straight.
        assert_eq!(damage_lean(7, 1.0), Quat::IDENTITY);
        let angle = |hp| damage_lean(7, hp).to_axis_angle().1;
        assert!(angle(0.4) > 0.25 && angle(0.1) > angle(0.4));
    }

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
                    raising: None,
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

    /// A noisy reading and a finished harvest both change a plant's size
    /// smoothly, and the size still follows the quantity.
    #[test]
    fn a_plant_changes_size_smoothly() {
        use crate::replay::{NodeFrame, Replay};
        let mut replay = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        let mut node = replay.map.resources[0].clone();
        node.quantity_max = Some(30.0);
        let still = replay.frames[0].clone();
        replay.frames.clear();
        for tick in 0..300u64 {
            // Readings between 22 and 30, then a harvest down to 6.
            let noise = (tick * 7919 % 9) as f32;
            let mut frame = still.clone();
            frame.tick = tick;
            frame.nodes = Some(vec![NodeFrame {
                id: node.id,
                q: if tick < 150 { 22.0 + noise } else { 6.0 },
                acc: true,
                by: None,
            }]);
            replay.push_frame(frame);
        }
        let replay = ReplayRes(replay);
        let size = |tick| resource_size(&replay, &node, tick);
        for tick in 40..299 {
            let step = (size(tick + 1) / size(tick) - 1.0).abs();
            assert!(step < 0.04, "changes {step} at {tick}");
        }
        for tick in 40..140 {
            assert!(
                (size(tick) - 0.913).abs() < 0.02,
                "{} at {tick}",
                size(tick)
            );
        }
        assert!((size(200) - 0.48).abs() < 1e-3);
    }

    #[test]
    fn observed_species_select_a_pack_model_or_a_visible_fallback() {
        let pack = parse(r#"{"version":1,"fauna":{"ore_mite":{"scene":"embedded://mesh/thaw_grazer.glb#Scene0","scale":0.6}}}"#).unwrap();
        let herd = Some((HERD.0.to_string(), HERD.1));
        assert_eq!(authored_scene(Some(&pack), "ore_mite").unwrap().1, 0.6);
        assert_eq!(authored_scene(Some(&pack), "patch_grazer"), herd);
        assert_eq!(authored_scene(None, "ore_mite"), herd);
        for kind in ["stalker", "leviathan", "grazer"] {
            assert_eq!(authored_scene(Some(&pack), kind), None);
        }
    }

    #[test]
    fn only_the_animal_that_strikes_wears_the_striking_model() {
        let pack = parse(include_str!("../../assets/presentation/default.json")).unwrap();
        for kind in [
            "trellis_grazer",
            "ore_mite",
            "forager",
            "seed_carrier",
            "unlisted",
        ] {
            let (scene, _) = authored_scene(Some(&pack), kind).unwrap();
            assert!(!scene.contains("striking"), "{kind} is harmless");
        }
        let mite = authored_scene(Some(&pack), "ore_mite").unwrap().0;
        assert!(mite.contains("thaw_ore_mite"));
        let carrier = authored_scene(Some(&pack), "seed_carrier").unwrap().0;
        assert!(carrier.contains("thaw_seed_carrier"));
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
