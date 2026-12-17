//! Resource plague effect, including the P2 B1a scheduled collapse.

use bevy_ecs::prelude::*;
use thaw_protocol::{Position2D, ResourceType};

use crate::ecs::bundles::ResourceNodeBundle;
use crate::ecs::components::*;
use crate::ecs::resources::{GameParamsRes, NextEntityId};

pub const PLAGUE_XENOFLORA_REGEN_RATE: f32 = 0.1 / 60.0;

/// The Bevy parameters passed into the plague effect by the shared disaster
/// scheduler.
pub type PlagueParams<'w> = Res<'w, GameParamsRes>;
pub type PlagueNextId<'w> = ResMut<'w, NextEntityId>;
macro_rules! plague_node_query {
    () => {
        Query<
            (
                &ResourceNodeId,
                &CurrentZone,
                &ResourceNodeType,
                &mut ResourceQuantity,
                &mut Accessible,
            ),
            With<ResourceNodeId>,
        >
    };
}

/// Apply the already-triggered plague. The caller owns scheduling, tracker
/// updates and publication of the event. A fixed-tick B1a plague draws no RNG.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn apply(
    commands: &mut Commands,
    params: &PlagueParams,
    next_id: &mut PlagueNextId,
    zone_positions: &[(u32, Position2D)],
    resource_nodes: &mut plague_node_query!(),
    resource_type: &str,
    affected_zones: &[u32],
    convert_to_xenoflora: bool,
) -> bool {
    let target_type = match resource_type {
        "geothermal_ore" => ResourceType::GeothermalOre,
        "cryo_crystal" => ResourceType::CryoCrystal,
        "xenoflora_sample" => ResourceType::XenofloraSample,
        _ => return false,
    };

    for (_node_id, node_zone, node_type, mut quantity, mut accessible) in resource_nodes.iter_mut()
    {
        if affected_zones.contains(&node_zone.0.0) && node_type.0 == target_type {
            quantity.current = 0.0;
            quantity.regen_rate = 0.0;
            quantity.recovery_pulse = None;
            quantity.seasonal_regrowth = None;
            accessible.0 = false;
        }
    }

    if convert_to_xenoflora {
        for zone_id in affected_zones {
            let zone_pos = zone_positions
                .iter()
                .find(|(id, _)| id == zone_id)
                .map(|(_, pos)| *pos);
            if let Some(zpos) = zone_pos {
                let nid = next_id.allocate();
                commands.spawn(ResourceNodeBundle {
                    node_id: ResourceNodeId(nid),
                    position: Position(zpos),
                    current_zone: CurrentZone(ZoneId(*zone_id)),
                    resource_type: ResourceNodeType(ResourceType::XenofloraSample),
                    quantity: ResourceQuantity {
                        current: 20.0,
                        max: 20.0,
                        regen_rate: PLAGUE_XENOFLORA_REGEN_RATE * params.0.tick_compression,
                        recovery_pulse: None,
                        seasonal_regrowth: None,
                        weather_regrowth_multiplier: None,
                    },
                    quality: ResourceQuality(0.5),
                    accessible: Accessible(true),
                    requires_thaw: RequiresThawLevel(0.0),
                    degrade_at: DegradeAtThawLevel(None),
                    harvest_noise: NodeHarvestNoise(2.0),
                });
            }
        }
    }

    true
}
