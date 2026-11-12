//! Material evidence frozen from an own action receipt and public observations.

use std::collections::BTreeMap;

use bevy::prelude::{Vec2, Vec3};

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum ContactMaterial {
    #[default]
    Generic,
    Crystal,
    Ore,
    Biological,
}

impl ContactMaterial {
    pub fn from_resource(resource: &str) -> Self {
        match resource {
            "cryo_crystal" => Self::Crystal,
            "geothermal_ore" => Self::Ore,
            "xenoflora_sample" => Self::Biological,
            _ => Self::Generic,
        }
    }

    fn resource(self) -> Option<&'static str> {
        match self {
            Self::Crystal => Some("cryo_crystal"),
            Self::Ore => Some("geothermal_ore"),
            Self::Biological => Some("xenoflora_sample"),
            Self::Generic => None,
        }
    }

    /// Slot order and stack splits are irrelevant. Only a positive gain of
    /// this raw material, with no other count changes, supports specificity.
    pub fn with_gain(self, before: Option<&[String]>, after: &[String]) -> Self {
        fn counts(items: &[String]) -> Option<BTreeMap<&str, u64>> {
            let mut counts = BTreeMap::new();
            for item in items {
                let (name, count) = item.rsplit_once(" x")?;
                let count = count.parse::<u64>().ok()?;
                let total = counts.entry(name).or_insert(0_u64);
                *total = total.checked_add(count)?;
            }
            Some(counts)
        }
        let Some((resource, before, after)) = self
            .resource()
            .zip(before)
            .and_then(|(resource, before)| Some((resource, counts(before)?, counts(after)?)))
        else {
            return Self::Generic;
        };
        if after.get(resource).copied().unwrap_or(0) <= before.get(resource).copied().unwrap_or(0)
            || before
                .iter()
                .chain(after.iter())
                .any(|(name, _)| *name != resource && before.get(name) != after.get(name))
        {
            Self::Generic
        } else {
            self
        }
    }
}

/// The executed node and descriptor this observation actually provides.
/// Missing evidence remains missing even when a later view learns the node.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct GatherReceipt {
    pub node: Option<u64>,
    pub material: ContactMaterial,
    pub at: Option<Vec2>,
    pub surface: Option<GatherSurface>,
}

/// Public layout and drawn-ground points resolved at the observation prefix.
/// Camera and result consumers must not resolve this node on a later map.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct GatherSurface {
    pub at: Vec2,
    pub world: Vec3,
    pub eye: Vec3,
    /// The camera stance acquired from the same observed layout and heading.
    /// Later discoveries cannot choose a different stance for this receipt.
    pub approach: Option<GatherApproach>,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct GatherApproach {
    pub at: Vec2,
    pub drop: f32,
}

/// Current physical permission from one filtered observation. This changes
/// independently of a receipt's frozen identity, material and work points.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct GatherSupport {
    nodes: Vec<u64>,
}

impl GatherSupport {
    pub(crate) fn from_view(
        map: &crate::replay::MapData,
        frame: &crate::replay::Frame,
        fog: &crate::overlay_fog::FogView,
    ) -> Self {
        let mut nodes: Vec<_> = map
            .resources
            .iter()
            .filter(|node| {
                !fog.on
                    || fog
                        .node(node.id)
                        .is_some_and(|n| n.state == crate::overlay_fog::FogState::InView)
            })
            .filter(|node| {
                !(crate::art::presentation::replaces_resource(&node.resource_type)
                    || node.resource_type == "xenoflora_sample")
                    || crate::art::presentation::resource_stocked(frame, node.id)
            })
            .map(|node| node.id)
            .collect();
        nodes.sort_unstable();
        nodes.dedup();
        Self { nodes }
    }

    pub(crate) fn permits(&self, node: Option<u64>) -> bool {
        node.is_some_and(|id| self.nodes.binary_search(&id).is_ok())
    }
}
