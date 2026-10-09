//! Refresh public resource discoveries without leaving the installed scene.
//!
//! A new session still exits Ready and clears its scene. Within a session,
//! only the resource table grows. Its dependent layers are replaced in map
//! order, one zone per frame; terrain, crew and controls remain installed.

use std::collections::BTreeSet;

use bevy::prelude::*;

use crate::replay::{MapData, ReplayRes, ResourceNode};

use super::regions::{self, Biome};

#[derive(Clone, Debug, PartialEq, Eq)]
struct NodeInput {
    id: u64,
    zone: u32,
    kind: String,
    numbers: [Option<u32>; 6],
}

impl From<&ResourceNode> for NodeInput {
    fn from(node: &ResourceNode) -> Self {
        Self {
            id: node.id,
            zone: node.zone_id,
            kind: node.resource_type.clone(),
            numbers: [
                node.quantity_max.map(f32::to_bits),
                Some(node.requires_thaw_level.to_bits()),
                node.x.map(f32::to_bits),
                node.y.map(f32::to_bits),
                node.regen_rate.map(f32::to_bits),
                node.quality.map(f32::to_bits),
            ],
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
struct PublicInputs {
    nodes: Vec<NodeInput>,
    regions: Vec<(u32, [u32; 3], Biome)>,
    thermal: [bool; 2],
}

impl PublicInputs {
    fn new(replay: &ReplayRes) -> Self {
        Self {
            nodes: replay.map.resources.iter().map(NodeInput::from).collect(),
            regions: regions::regions(replay)
                .iter()
                .map(|r| {
                    (
                        r.zone,
                        [
                            r.center.x.to_bits(),
                            r.center.y.to_bits(),
                            r.radius.to_bits(),
                        ],
                        r.biome,
                    )
                })
                .collect(),
            thermal: thermal_inputs(&replay.map),
        }
    }

    fn node_changes(&self, next: &Self) -> BTreeSet<u32> {
        self.nodes
            .iter()
            .filter(|old| !next.nodes.contains(old))
            .chain(next.nodes.iter().filter(|new| !self.nodes.contains(new)))
            .map(|node| node.zone)
            .collect()
    }
}

pub(crate) fn thermal_inputs(map: &MapData) -> [bool; 2] {
    [1, 2].map(|zone| {
        map.resources
            .iter()
            .any(|node| node.zone_id == zone && node.resource_type == "geothermal_ore")
    })
}

#[derive(Clone, Copy, Debug)]
struct ZoneRefresh {
    zone: u32,
    nodes: bool,
    detail: bool,
}

/// Pending work is a renderer fact derived only from the current public
/// replay. It does not change the simulation, fog or playhead.
#[derive(Resource, Default)]
pub(crate) struct DiscoveryRefresh {
    installed: Option<PublicInputs>,
    target: Option<PublicInputs>,
    generation: u64,
    zones: Vec<ZoneRefresh>,
    active: Option<ZoneRefresh>,
    thermal_pending: bool,
}

impl DiscoveryRefresh {
    pub(crate) fn pending(&self) -> bool {
        !self.zones.is_empty() || self.active.is_some() || self.thermal_pending
    }

    pub(crate) fn required_pending(&self, fog: &crate::overlay_fog::FogView) -> bool {
        self.thermal_pending
            || self
                .zones
                .iter()
                .chain(self.active.iter())
                .any(|work| regions::region_known(fog, work.zone))
    }

    pub(super) fn prepare_surface_layers(&mut self, replay: &ReplayRes) {
        self.target = Some(PublicInputs::new(replay));
        self.generation = replay.generation;
        self.thermal_pending = true;
        self.active = None;
        self.zones = replay
            .map
            .zones
            .iter()
            .map(|zone| ZoneRefresh {
                zone: zone.id,
                nodes: false,
                detail: true,
            })
            .collect();
    }

    pub(super) fn installed_surface(&mut self) {
        assert!(self.layers_finished());
        self.thermal_pending = false;
        if let Some(target) = self.target.take() {
            self.installed = Some(target);
        }
    }

    pub(super) fn layers_finished(&self) -> bool {
        self.zones.is_empty() && self.active.is_none()
    }

    pub(crate) fn nodes(&self, zone: u32) -> bool {
        self.active
            .is_some_and(|work| work.zone == zone && work.nodes)
    }

    pub(crate) fn detail(&self, zone: u32) -> bool {
        self.active
            .is_some_and(|work| work.zone == zone && work.detail)
    }

    fn observe(&mut self, replay: &ReplayRes) {
        if self.installed.is_none() || self.generation == replay.generation {
            return;
        }
        let target = PublicInputs::new(replay);
        let installed = self.installed.as_ref().unwrap();
        let nodes = installed.node_changes(&target);
        // Placement heights blend neighboring public biomes. The transect
        // and colony composition also read the ordered region context, so a
        // changed biome can invalidate more than its own zone's decoration.
        let detail = installed.thermal != target.thermal
            || installed.regions != target.regions
            || installed.nodes.iter().any(|node| {
                !target.nodes.contains(node)
                    && (node.numbers[2].is_some() || node.numbers[3].is_some())
            })
            || target.nodes.iter().any(|node| {
                !installed.nodes.contains(node)
                    && (node.numbers[2].is_some() || node.numbers[3].is_some())
            });
        self.thermal_pending = installed.thermal != target.thermal;
        self.zones = replay
            .map
            .zones
            .iter()
            .filter(|zone| detail || nodes.contains(&zone.id))
            .map(|zone| ZoneRefresh {
                zone: zone.id,
                nodes: nodes.contains(&zone.id),
                detail,
            })
            .collect();
        self.target = Some(target);
        self.generation = replay.generation;
    }
}

pub(crate) fn initial(mut refresh: ResMut<DiscoveryRefresh>, replay: Res<ReplayRes>) {
    *refresh = DiscoveryRefresh {
        installed: Some(PublicInputs::new(&replay)),
        generation: replay.generation,
        ..default()
    };
}

pub(crate) fn clear(mut refresh: ResMut<DiscoveryRefresh>) {
    *refresh = default();
}

pub(crate) fn begin(mut refresh: ResMut<DiscoveryRefresh>, replay: Res<ReplayRes>) {
    refresh.observe(&replay);
    refresh.active = refresh.zones.first().copied();
}

pub(crate) fn finish(
    mut refresh: ResMut<DiscoveryRefresh>,
    construction: Option<Res<super::surface_layers::Construction>>,
) {
    // Thermal authoring cannot retire old visible roots before the future
    // surface has supplied a hidden construction context.
    if refresh.thermal_pending && construction.is_none() {
        return;
    }

    if refresh.active.take().is_some() {
        refresh.zones.remove(0);
    }
    if !refresh.pending()
        && let Some(target) = refresh.target.take()
    {
        refresh.installed = Some(target);
    }
}

pub(crate) fn active(
    refresh: Res<DiscoveryRefresh>,
    construction: Option<Res<super::surface_layers::Construction>>,
) -> bool {
    refresh.active.is_some() && (!refresh.thermal_pending || construction.is_some())
}

pub(crate) fn refreshing(refresh: Option<&DiscoveryRefresh>) -> bool {
    refresh.is_some_and(|refresh| refresh.active.is_some())
}

pub(crate) fn node_zone(refresh: Option<&DiscoveryRefresh>, zone: u32) -> bool {
    !refreshing(refresh) || refresh.is_some_and(|refresh| refresh.nodes(zone))
}

pub(crate) fn detail_zone(refresh: Option<&DiscoveryRefresh>, zone: u32) -> bool {
    !refreshing(refresh) || refresh.is_some_and(|refresh| refresh.detail(zone))
}

pub(crate) fn site_zone(refresh: Option<&DiscoveryRefresh>, zone: u32) -> bool {
    !refreshing(refresh)
        || refresh.is_some_and(|refresh| refresh.nodes(zone) || refresh.detail(zone))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::overlay_fog::{FogState, FogView};

    #[test]
    fn hidden_optional_refresh_does_not_block_required_geometry() {
        let work = ZoneRefresh {
            zone: 7,
            nodes: true,
            detail: true,
        };
        let mut refresh = DiscoveryRefresh {
            zones: vec![work],
            ..default()
        };
        let mut fog = FogView {
            on: true,
            ..default()
        };
        fog.zones.insert(7, FogState::Never);
        assert!(refresh.pending());
        assert!(!refresh.required_pending(&fog));
        fog.zones.insert(7, FogState::Remembered);
        assert!(refresh.required_pending(&fog));
        refresh.zones.clear();
        refresh.active = Some(work);
        assert!(refresh.required_pending(&fog));
        refresh.active = None;
        assert!(!refresh.required_pending(&fog));
        refresh.thermal_pending = true;
        assert!(
            refresh.required_pending(&fog),
            "the installed primary surface needs its current public inputs"
        );
    }

    #[test]
    fn reset_cancels_old_layer_work_and_installed_inputs() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = App::new();
        let replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        app.insert_resource(replay)
            .init_resource::<DiscoveryRefresh>();
        app.world_mut().run_system_once(initial).unwrap();
        let installed = app
            .world()
            .resource::<DiscoveryRefresh>()
            .installed
            .clone()
            .unwrap();
        {
            let mut refresh = app.world_mut().resource_mut::<DiscoveryRefresh>();
            refresh.target = Some(installed);
            refresh.active = Some(ZoneRefresh {
                zone: 3,
                nodes: true,
                detail: true,
            });
            refresh.thermal_pending = true;
        }
        app.world_mut().run_system_once(clear).unwrap();
        let refresh = app.world().resource::<DiscoveryRefresh>();
        assert!(!refresh.pending());
        assert!(refresh.installed.is_none() && refresh.target.is_none());
        assert!(!refresh.nodes(3) && !refresh.detail(3));
        app.world_mut().run_system_once(initial).unwrap();
        assert!(
            app.world()
                .resource::<DiscoveryRefresh>()
                .installed
                .is_some()
        );
    }
}
