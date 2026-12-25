//! A site that a blight has killed keeps its growth standing, dead: the
//! crystal or fungus loses its color and its light over a short time. Only a
//! blight this view saw reported does this. A site that is simply empty
//! still shows its bare rock.

use std::any::Any;
use std::collections::HashMap;

use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use super::fieldworks::Fitting;
use super::iso_dressing::DressingZone;
use super::iso_geothermal_site::{GeothermalSite, WarmCrevice};
use super::iso_resource_site::CryoOutcrop;
use crate::playback::Playback;
use crate::replay::{DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// Ticks a site takes to die, and the steps it is drawn in.
const TICKS: f32 = 60.0;
const STEPS: f32 = 4.0;

/// When each zone's material was reported blighted.
#[derive(Clone, Default)]
struct Blights(HashMap<(u32, String), u64>);

impl DerivedTable for Blights {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
        for event in &frame.events {
            // The effect reads "plague:cryo_crystal", alone or in the text.
            let named = [event.effect.as_deref(), Some(event.text.as_str())]
                .into_iter()
                .flatten()
                .find_map(|text| text.split("plague:").nth(1))
                .and_then(|rest| rest.split_whitespace().next());
            let Some(kind) = named else { continue };
            for zone in &event.zones {
                self.0
                    .entry((*zone, kind.to_string()))
                    .or_insert(event.tick.unwrap_or(frame.tick).min(frame.tick));
            }
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        self.0.retain(|_, at| *at < tick);
    }

    fn clear(&mut self) {
        self.0.clear();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Blights>();
}

/// How far a blight has killed `kind` in `zone`, 0 to 1.
fn withered(replay: &Replay, zone: u32, kind: &str, tick: f32) -> f32 {
    replay
        .table::<Blights>()
        .and_then(|table| table.0.get(&(zone, kind.to_string())))
        .map_or(0.0, |at| ((tick - *at as f32) / TICKS).clamp(0.0, 1.0))
}

/// Whether a blight found this node still growing, so it stands dead rather
/// than bare. One already picked clean has nothing left to stand.
pub(super) fn struck(replay: &Replay, node: u64, tick: f32) -> bool {
    let blighted = replay.map.resources.iter().find(|n| n.id == node);
    let at = blighted.and_then(|n| {
        let table = replay.table::<Blights>()?;
        table.0.get(&(n.zone_id, n.resource_type.clone())).copied()
    });
    at.is_some_and(|at| {
        tick > at as f32
            && replay
                .try_frame(at.saturating_sub(1) as f32)
                .is_none_or(|frame| super::presentation::resource_stocked(frame, node))
    })
}

/// The share of a node's growth a blight has left alive.
pub(super) fn alive(replay: &Replay, node: u64, tick: f32) -> f32 {
    let node = replay.map.resources.iter().find(|n| n.id == node);
    1.0 - node.map_or(0.0, |n| withered(replay, n.zone_id, &n.resource_type, tick))
}

/// What a dead site's paint is multiplied by. Each takes its own hue out, so
/// blue crystal and orange fungus both end as dark ash.
fn ash(kind: &str) -> LinearRgba {
    match kind {
        "cryo_crystal" => LinearRgba::rgb(0.40, 0.23, 0.22),
        "xenoflora_sample" => LinearRgba::rgb(0.20, 0.27, 0.42),
        _ => LinearRgba::rgb(0.42, 0.38, 0.42),
    }
}

/// The material a site's mesh had while alive.
#[derive(Component)]
pub(super) struct Living(Handle<StandardMaterial>);

type Dead = HashMap<(AssetId<StandardMaterial>, &'static str, u8), Handle<StandardMaterial>>;

/// Drain the color of every site a blight has struck, and give it back on a
/// rewind.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn wither(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    mut dead: Local<Dead>,
    mut touched: Local<bool>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    outcrops: Query<(Entity, &CryoOutcrop)>,
    crevices: Query<(Entity, &WarmCrevice)>,
    fittings: Query<(Entity, &Fitting)>,
    vents: Query<(Entity, &GeothermalSite)>,
    dressing: Query<(Entity, &DressingZone), With<WorldAssetRoot>>,
    children: Query<&Children>,
    mut drawn: Query<(&mut MeshMaterial3d<StandardMaterial>, Option<&Living>)>,
) {
    if replay.table::<Blights>().is_none_or(|t| t.0.is_empty()) && !*touched {
        return;
    }
    let zone_of = |node: u64| {
        let found = replay.map.resources.iter().find(|n| n.id == node);
        found.map(|n| n.zone_id)
    };
    let sites = outcrops
        .iter()
        .filter_map(|(e, site)| Some((e, zone_of(site.node())?, "cryo_crystal")))
        .chain(
            crevices
                .iter()
                .filter_map(|(e, site)| Some((e, zone_of(site.0)?, "xenoflora_sample"))),
        )
        .chain(
            fittings
                .iter()
                .filter_map(|(e, part)| Some((e, zone_of(part.colony()?)?, "xenoflora_sample"))),
        )
        .chain(vents.iter().map(|(e, s)| (e, s.zone(), "geothermal_ore")))
        .chain(dressing.iter().map(|(e, s)| (e, s.zone(), "cryo_crystal")));
    *touched = false;
    for (entity, zone, kind) in sites {
        let step = (withered(&replay, zone, kind, playback.tick) * STEPS).ceil() as u8;
        for child in children.iter_descendants(entity) {
            let Ok((mut material, living)) = drawn.get_mut(child) else {
                continue;
            };
            let source = match living {
                Some(living) => living.0.clone(),
                None if step == 0 => continue,
                None => {
                    commands.entity(child).insert(Living(material.0.clone()));
                    material.0.clone()
                }
            };
            let wanted = if step == 0 {
                source
            } else {
                *touched = true;
                let key = (source.id(), kind, step);
                if let Some(handle) = dead.get(&key) {
                    handle.clone()
                } else {
                    let share = f32::from(step) / STEPS;
                    let Some(ashen) = materials.get(&source).map(|m| dying(m, kind, share)) else {
                        continue;
                    };
                    let handle = materials.add(ashen);
                    dead.insert(key, handle.clone());
                    handle
                }
            };
            if material.0 != wanted {
                material.0 = wanted;
            }
        }
    }
}

fn dying(alive: &StandardMaterial, kind: &str, share: f32) -> StandardMaterial {
    let base = alive.base_color.to_linear();
    let ash = ash(kind);
    let gone = LinearRgba::new(
        base.red * ash.red,
        base.green * ash.green,
        base.blue * ash.blue,
        base.alpha,
    );
    // The gills' orange is in their paint, which a tint cannot take out. The
    // second half of the change trades the paint for bare ash, cool enough to
    // gray the warm vertex color; the relief stays.
    let bare = kind == "xenoflora_sample" && share > 0.5;
    let mut color = if bare {
        LinearRgba::rgb(0.13, 0.14, 0.155).mix(&LinearRgba::rgb(0.075, 0.088, 0.105), share)
    } else {
        base.mix(&gone, share)
    };
    // The clear skin over a crystal goes with its life.
    if alive.alpha_mode == AlphaMode::Blend {
        color.alpha = base.alpha * (1.0 - share);
    }
    StandardMaterial {
        base_color: color.into(),
        base_color_texture: alive.base_color_texture.clone().filter(|_| !bare),
        emissive: alive.emissive * (1.0 - share),
        perceptual_roughness: alive.perceptual_roughness.max(share),
        reflectance: alive.reflectance * (1.0 - 0.8 * share),
        specular_transmission: alive.specular_transmission * (1.0 - share),
        ..alive.clone()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{EventFrame, ResourceNode};

    #[test]
    fn only_a_reported_blight_kills_its_own_material_and_a_rewind_restores_it() {
        let mut replay = Replay::default();
        for (id, kind) in [
            (1, "cryo_crystal"),
            (2, "geothermal_ore"),
            (3, "cryo_crystal"),
        ] {
            let node = format!(r#"{{"id":{id},"zone_id":5,"resource_type":"{kind}"}}"#);
            let node: ResourceNode = serde_json::from_str(&node).unwrap();
            replay.map.resources.push(node);
        }
        replay.register::<Blights>();
        for tick in [100, 200, 300] {
            let events = if tick == 200 {
                vec![EventFrame {
                    kind: Some("disaster".into()),
                    effect: Some("plague:cryo_crystal".into()),
                    tick: Some(200),
                    zones: vec![5],
                    ..EventFrame::from("disaster: plague:cryo_crystal")
                }]
            } else {
                vec![]
            };
            let stock = r#"[{"id":1,"q":9.0},{"id":2,"q":9.0},{"id":3,"q":0.0}]"#;
            replay.push_frame(Frame {
                tick,
                events,
                nodes: Some(serde_json::from_str(stock).unwrap()),
                ..default()
            });
        }
        let share = |tick| withered(&replay, 5, "cryo_crystal", tick);
        assert_eq!((share(200.0), share(230.0), share(400.0)), (0.0, 0.5, 1.0));
        assert!(struck(&replay, 1, 230.0) && !struck(&replay, 1, 150.0));
        assert!(!struck(&replay, 2, 400.0), "the ore beside it lives");
        assert!(!struck(&replay, 3, 400.0), "nothing grows back to die");
        assert_eq!(withered(&replay, 6, "cryo_crystal", 400.0), 0.0);
    }
}
