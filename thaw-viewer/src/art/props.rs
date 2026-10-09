//! The station and the resource nodes in the art theme (art_design.md
//! sections 1.5 and 1.6).
//!
//! The station replaces the outpost icon: an amber building with three
//! module lights in the lane colors, bright as their buffers are full and
//! pulsing below 20 percent, dark with the power down or the station
//! destroyed; slot pips for the scientists processing there; cracks at 66
//! and 33 percent integrity. Power down also shrinks the station's light
//! pool on the ground (`ground.rs`).
//!
//! Each node gets a prop beside its chip, in the stage its quantity puts
//! it (full, partial, empty), encased in ice while thaw-gated, the ice
//! cracking away over 60 ticks when the node unlocks, and withering to ash
//! over 60 ticks after a plague (review R16: derived from the disaster event
//! and the node's zone and resource type). A finite node run dry (no regrowth)
//! turns ash grey. The chip keeps its bar and gains a lock or a cross.
//! Every look is a function of the tick, so a screenshot is stable.
//!
//! At full-map zoom the props are the nodes: without the analysis layer the
//! chip hides and the prop stands in its place at 62 px, so a node reads as
//! a vent, a crystal cluster or a clump of fronds rather than a badge. With
//! the analysis layer on (key A) the chip comes back and the prop shrinks
//! beside it, as in ART-3. Each zone other than the station gets a survey
//! beacon at its center, where its ring and id were.

use std::collections::BTreeMap;

use bevy::prelude::*;

use crate::focus::Layers;
use crate::map::{NodeChip, OutpostIcon, ZoneRoot};
use crate::overlay_fog::{FogState, FogView};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};

use super::registry::Registry;

/// Ticks the unlock crack and the plague wither take.
pub const TRANSITION_TICKS: u64 = 60;
/// Authored size of a Kenney kit sprite (its 128 px PNG is 2x).
const KIT_AUTHORED: f32 = 64.0;

/// One building of the station compound: a Kenney CC0 structure
/// (`art-src/kenney/`, recolored to the palette), where its base sits on
/// the pad in pixels from the zone's center, its width, the lane whose
/// module light it carries, and whether it shows cracks and slot pips.
pub struct Building {
    pub file: &'static str,
    pub x: f32,
    pub y: f32,
    pub width: f32,
    pub lane: Option<&'static str>,
    pub cracks: bool,
    pub slots: bool,
}

const fn building(
    file: &'static str,
    x: f32,
    y: f32,
    width: f32,
    lane: Option<&'static str>,
) -> Building {
    Building {
        file,
        x,
        y,
        width,
        lane,
        cracks: lane.is_some(),
        slots: false,
    }
}

/// The compound: the hab (processing slots) in the middle, the generator
/// (thermal), the battery bank (power) and the greenhouse (biofilter)
/// round it, a storage depot, a dish and a mast. Scientists at the station
/// stand in front of the hab.
pub const STATION_BUILDINGS: [Building; 7] = [
    building("scifiStructure_01", -60.0, 16.0, 26.0, None),
    building("scifiStructure_12", 58.0, 20.0, 22.0, None),
    building("scifiStructure_07", -34.0, 6.0, 40.0, Some("thermal")),
    Building {
        cracks: true,
        slots: true,
        ..building("scifiStructure_10", 0.0, 10.0, 48.0, None)
    },
    building("scifiStructure_11", 36.0, 6.0, 36.0, Some("power")),
    building("scifiStructure_05", 44.0, -30.0, 32.0, Some("biofilter")),
    building("scifiStructure_14", -42.0, -30.0, 26.0, None),
];
/// Prop size on screen (sources are 96 px): 62 px standing in for the chip,
/// 24 px beside the chip with the analysis layer on.
pub const PROP_SCALE: f32 = 0.65;
const PROP_SMALL: f32 = 0.25 / PROP_SCALE;
/// With the analysis layer on: the prop's distance beyond the chip.
const PROP_OUT: f32 = 21.0;
/// Without it: the prop's push outward from the chip and its lift, so its
/// base sits on the chip's spot.
const PROP_PUSH: f32 = 14.0;
const PROP_LIFT: f32 = 16.0;
/// The zone beacon: its source is 64 px.
const BEACON_SCALE: f32 = 0.5;
const BEACON_Y: f32 = 7.0;

/// A node's look at a tick.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct NodeLook {
    /// full, partial, empty or ashen.
    pub stage: &'static str,
    /// Ice over the prop, 0 to 1 (1 while gated, fading after the unlock).
    pub ice: f32,
    /// How far a plague has withered it, 0 to 1.
    pub wither: f32,
    /// Plagued (violet ash) rather than a finite node run dry (grey ash).
    pub plagued: bool,
    /// Quantity over its maximum, 0 to 1 (1 when the maximum is unknown).
    pub frac: f32,
}

/// Each node's look and fog alpha at the playhead, as `update_props` drew
/// it, for the region's satellites and the steam (`regions.rs`,
/// `weather.rs`). In a focused fog view it is what the scientist knows.
#[derive(Resource, Default)]
pub struct NodeLooks(pub BTreeMap<u64, (NodeLook, f32)>);

/// When things happened to each node: its unlock tick and its plague tick.
#[derive(Resource, Default)]
pub struct NodeHistory {
    frames_seen: usize,
    generation: u64,
    was_gated: BTreeMap<u64, bool>,
    pub unlocked: BTreeMap<u64, u64>,
    pub plagued: BTreeMap<u64, u64>,
}

impl NodeHistory {
    /// Extend with frames appended since the last call (a live stream
    /// appends; a model reset starts over).
    pub fn update(&mut self, replay: &Replay) {
        if replay.generation != self.generation || replay.frames.len() < self.frames_seen {
            *self = NodeHistory {
                generation: replay.generation,
                ..default()
            };
        }
        for f in &replay.frames[self.frames_seen..] {
            for e in &f.events {
                if e.kind.as_deref() != Some("disaster") {
                    continue;
                }
                let Some(kind) = e.text.split("plague:").nth(1) else {
                    continue;
                };
                let kind = kind.split_whitespace().next().unwrap_or("");
                let tick = e.tick.unwrap_or(f.tick);
                for n in &replay.map.resources {
                    if n.resource_type == kind && e.zones.contains(&n.zone_id) {
                        self.plagued.entry(n.id).or_insert(tick);
                    }
                }
            }
            if let Some(nodes) = &f.nodes {
                for n in nodes {
                    let gated = !n.acc;
                    let before = self.was_gated.insert(n.id, gated);
                    if before == Some(true)
                        && !gated
                        && !self.plagued.get(&n.id).is_some_and(|t| *t <= f.tick)
                    {
                        self.unlocked.entry(n.id).or_insert(f.tick);
                    }
                }
            }
        }
        self.frames_seen = replay.frames.len();
    }
}

/// The look of a node from its frame values and history (pure, for tests).
#[allow(clippy::too_many_arguments)]
pub fn node_look(
    quantity: f32,
    quantity_max: f32,
    accessible: bool,
    requires_thaw: f32,
    regen: Option<f32>,
    unlocked_at: Option<u64>,
    plagued_at: Option<u64>,
    tick: u64,
) -> NodeLook {
    if let Some(p) = plagued_at.filter(|p| *p <= tick) {
        // The prop keeps its last stage while it withers, then turns ash.
        let wither = ((tick - p) as f32 / TRANSITION_TICKS as f32).min(1.0);
        let before = node_look(
            quantity,
            quantity_max,
            accessible,
            requires_thaw,
            regen,
            unlocked_at,
            None,
            tick,
        );
        return NodeLook {
            stage: if wither >= 1.0 { "ashen" } else { before.stage },
            ice: 0.0,
            wither,
            plagued: true,
            frac: 0.0,
        };
    }
    let frac = if quantity_max > 0.0 {
        quantity / quantity_max
    } else {
        1.0
    };
    let dry = quantity <= 1e-3 && regen == Some(0.0);
    let stage = if dry {
        "ashen"
    } else if frac > 2.0 / 3.0 {
        "full"
    } else if frac > 1.0 / 3.0 {
        "partial"
    } else {
        "empty"
    };
    let ice = if !accessible && requires_thaw > 0.0 {
        1.0
    } else {
        match unlocked_at {
            Some(u) if tick >= u && tick - u < TRANSITION_TICKS => {
                1.0 - (tick - u) as f32 / TRANSITION_TICKS as f32
            }
            _ => 0.0,
        }
    };
    NodeLook {
        stage,
        ice,
        wither: 0.0,
        plagued: false,
        frac: if dry { 0.0 } else { frac.clamp(0.0, 1.0) },
    }
}

#[derive(Component)]
pub struct NodeProp {
    pub node: u64,
    /// Direction from the zone center to the chip.
    out: Vec2,
}

/// A zone's survey beacon (art theme, without the analysis layer).
#[derive(Component)]
pub struct ZoneBeacon(u32);

/// Where a prop sits relative to its chip, and its scale, with the
/// analysis layer on or off.
pub fn prop_place(out: Vec2, analysis: bool) -> (Vec3, f32) {
    if analysis {
        let at = out * PROP_OUT;
        (Vec3::new(at.x, at.y + 4.0, -0.05), PROP_SMALL)
    } else {
        let at = out * PROP_PUSH;
        (Vec3::new(at.x, at.y + PROP_LIFT, -0.05), 1.0)
    }
}

#[derive(Component)]
pub struct PropIce(u64);

/// Lock (gated) or cross (ashen) glyph on a node's chip.
#[derive(Component)]
pub struct ChipGlyph {
    node: u64,
    cross: bool,
}

#[derive(Component)]
pub struct StationLight(&'static str);

#[derive(Component)]
pub struct StationCracks(u8);

#[derive(Component)]
pub struct SlotPip(usize);

/// Put the station in place of the outpost icon and a prop beside every
/// node chip.
#[allow(clippy::too_many_arguments)]
pub fn spawn_props(
    mut commands: Commands,
    registry: Res<Registry>,
    replay: Res<ReplayRes>,
    mut icons: Query<(&mut Visibility, &ChildOf), With<OutpostIcon>>,
    chips: Query<(Entity, &NodeChip, &Transform)>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    zones: Query<(Entity, &ZoneRoot)>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    if palette::isometric() {
        for (mut vis, _) in &mut icons {
            *vis = Visibility::Hidden;
        }
        return;
    }
    let disc = meshes.add(Circle::new(1.0));
    if !super::discovery::refreshing(refresh.as_deref()) {
        for (mut vis, parent) in &mut icons {
            *vis = Visibility::Hidden;
            let Some(pad) = registry.sprite("structure/station/pad", 0.5, Color::WHITE) else {
                *vis = Visibility::Inherited;
                continue;
            };
            commands.entity(parent.parent()).with_children(|p| {
                p.spawn((pad, Transform::from_xyz(0.0, 0.0, 0.25)));
                for b in STATION_BUILDINGS {
                    let Some(sprite) = registry.sprite(
                        &format!("kit/{}", b.file),
                        b.width / KIT_AUTHORED,
                        Color::WHITE,
                    ) else {
                        continue;
                    };
                    // Farther up the pad draws behind (three-quarter view).
                    let z = 0.3 + (60.0 - b.y) * 0.001;
                    p.spawn((sprite, Transform::from_xyz(b.x, b.y + b.width / 2.0, z)))
                        .with_children(|s| {
                            if let Some(lane) = b.lane {
                                // The module light: bright as the lane's buffer is
                                // full, pulsing when critical, dark with the
                                // station down (update_station).
                                s.spawn((
                                    StationLight(lane),
                                    Mesh2d(disc.clone()),
                                    MeshMaterial2d(materials.add(palette::lane_color(lane))),
                                    Transform::from_xyz(0.0, b.width * 0.08, 0.02)
                                        .with_scale(Vec3::splat(4.5)),
                                ));
                            }
                            if b.cracks {
                                for n in 1..=2u8 {
                                    let Some(crack) = registry.sprite(
                                        "structure/station/crack",
                                        b.width / 64.0 * 0.8,
                                        Color::WHITE,
                                    ) else {
                                        continue;
                                    };
                                    let turn = if n == 2 {
                                        std::f32::consts::PI * 0.6
                                    } else {
                                        0.0
                                    };
                                    s.spawn((
                                        StationCracks(n),
                                        crack,
                                        Transform::from_xyz(0.0, 0.0, 0.01)
                                            .with_rotation(Quat::from_rotation_z(turn)),
                                        Visibility::Hidden,
                                    ));
                                }
                            }
                            if b.slots {
                                // Slot pips in a row over the hab's roof.
                                for k in 0..4 {
                                    s.spawn((
                                        SlotPip(k),
                                        Mesh2d(disc.clone()),
                                        MeshMaterial2d(materials.add(palette::STATION_AMBER)),
                                        Transform::from_xyz(
                                            (k as f32 - 1.5) * 6.0,
                                            b.width / 2.0 + 4.0,
                                            0.03,
                                        )
                                        .with_scale(Vec3::splat(2.2)),
                                        Visibility::Hidden,
                                    ));
                                }
                            }
                        });
                }
            });
        }
        for (entity, zone) in &zones {
            let outpost = replay
                .map
                .zones
                .iter()
                .any(|z| z.id == zone.0 && z.is_outpost);
            if outpost {
                continue;
            }
            if let Some(beacon) = registry.sprite("zone/beacon", BEACON_SCALE, Color::WHITE) {
                commands.entity(entity).with_children(|z| {
                    z.spawn((
                        ZoneBeacon(zone.0),
                        beacon,
                        Transform::from_xyz(0.0, BEACON_Y, 0.15),
                    ));
                });
            }
        }
    }
    for (entity, chip, t) in &chips {
        let Some(node) = replay.map.resources.iter().find(|n| n.id == chip.node) else {
            continue;
        };
        if !super::discovery::node_zone(refresh.as_deref(), node.zone_id) {
            continue;
        }
        let out = t.translation.truncate().normalize_or_zero();
        let (at, scale) = prop_place(out, false);
        let key = format!("node/{}/full", node.resource_type);
        let Some(prop) = registry.sprite(&key, PROP_SCALE, Color::WHITE) else {
            continue;
        };
        let ice = registry.sprite("node/ice", PROP_SCALE, Color::WHITE);
        let lock = registry.sprite("icon/lock", 0.2, palette::TEXT_MUTED);
        let cross = registry.sprite("icon/cross", 0.22, palette::BLOCKED);
        commands.entity(entity).with_children(|c| {
            c.spawn((
                NodeProp { node: node.id, out },
                prop,
                Transform::from_translation(at).with_scale(Vec3::splat(scale)),
            ))
            .with_children(|p| {
                if let Some(ice) = ice {
                    p.spawn((
                        PropIce(node.id),
                        ice,
                        Transform::from_xyz(0.0, 0.0, 0.01),
                        Visibility::Hidden,
                    ));
                }
            });
            if let Some(lock) = lock {
                c.spawn((
                    ChipGlyph {
                        node: node.id,
                        cross: false,
                    },
                    lock,
                    Transform::from_xyz(9.0, 9.0, 0.3),
                    Visibility::Hidden,
                ));
            }
            if let Some(cross) = cross {
                c.spawn((
                    ChipGlyph {
                        node: node.id,
                        cross: true,
                    },
                    cross,
                    Transform::from_xyz(0.0, 0.0, 0.3),
                    Visibility::Hidden,
                ));
            }
        });
    }
}

fn set_vis(vis: &mut Visibility, on: bool) {
    let target = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != target {
        *vis = target;
    }
}

/// Grey-violet for plague ash, plain grey for a finite node run dry.
fn ash_tint(look: &NodeLook) -> Color {
    if look.plagued {
        Color::WHITE
    } else {
        Color::srgb(0.8, 0.8, 0.8)
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_props(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    registry: Res<Registry>,
    mut history: ResMut<NodeHistory>,
    mut shared: ResMut<NodeLooks>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    mut props: Query<(&NodeProp, &mut Sprite, &mut Transform), Without<PropIce>>,
    mut ices: Query<(&PropIce, &mut Sprite, &mut Visibility), Without<NodeProp>>,
    mut glyphs: Query<(&ChipGlyph, &mut Visibility), (Without<PropIce>, Without<ZoneBeacon>)>,
    mut beacons: Query<
        (&ZoneBeacon, &mut Sprite, &mut Visibility),
        (Without<NodeProp>, Without<PropIce>, Without<ChipGlyph>),
    >,
) {
    let analysis = super::analysis_shown(&layers);
    for (beacon, mut sprite, mut vis) in &mut beacons {
        // The beacon stands where the zone's ring and id are; it takes the
        // zone's fog alpha, as they do.
        set_vis(&mut vis, !analysis);
        let c = Color::WHITE.with_alpha(fog.zone_alpha(beacon.0).line);
        if sprite.color != c {
            sprite.color = c;
        }
    }
    history.update(&replay);
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let tick = pb.tick.max(0.0) as u64;
    let focused = fog.focus.is_some();
    // (look, alpha) per node. In a focused fog view a node out of view
    // shows what the scientist remembers, never the truth: its stage from
    // the remembered quantity, a plague only if seen since, and the fog
    // alpha the chip uses.
    let looks: BTreeMap<u64, (NodeLook, f32)> = replay
        .map
        .resources
        .iter()
        .map(|n| {
            let f = frame
                .nodes
                .as_ref()
                .and_then(|ns| ns.iter().find(|f| f.id == n.id));
            let max = n.quantity_max.unwrap_or(0.0);
            let mut quantity = f.map_or(max, |f| f.q);
            let mut plagued = history.plagued.get(&n.id).copied();
            if focused
                && let Some(nf) = fog.node(n.id)
                && nf.state != FogState::InView
            {
                quantity = nf.remembered.unwrap_or(max);
                plagued = plagued.filter(|p| nf.seen.is_some_and(|s| s >= *p));
            }
            let look = node_look(
                quantity,
                max,
                f.is_none_or(|f| f.acc),
                n.requires_thaw_level,
                n.regen_rate,
                history.unlocked.get(&n.id).copied(),
                plagued,
                tick,
            );
            (n.id, (look, fog.node_alpha(n.id).line))
        })
        .collect();
    for (prop, mut sprite, mut t) in &mut props {
        let (at, scale) = prop_place(prop.out, analysis);
        if t.translation != at || t.scale.x != scale {
            t.translation = at;
            t.scale = Vec3::splat(scale);
        }
        let Some((look, alpha)) = looks.get(&prop.node) else {
            continue;
        };
        let Some(node) = replay.map.resources.iter().find(|n| n.id == prop.node) else {
            continue;
        };
        let key = format!("node/{}/{}", node.resource_type, look.stage);
        if let (Some(index), Some(atlas)) = (registry.index(&key), sprite.texture_atlas.as_mut())
            && atlas.index != index
        {
            atlas.index = index;
        }
        // The wither darkens toward ash before the ash frame replaces it.
        let color = if look.stage == "ashen" {
            ash_tint(look).with_alpha(*alpha)
        } else {
            let k = 1.0 - 0.55 * look.wither;
            Color::srgba(k, k * 0.92, k, *alpha)
        };
        if sprite.color != color {
            sprite.color = color;
        }
    }
    for (ice, mut sprite, mut vis) in &mut ices {
        let a = looks.get(&ice.0).map_or(0.0, |(l, alpha)| l.ice * alpha);
        set_vis(&mut vis, a > 0.0);
        let c = Color::WHITE.with_alpha(a);
        if sprite.color != c {
            sprite.color = c;
        }
    }
    for (glyph, mut vis) in &mut glyphs {
        // Chip glyphs are analysis marks: without the layer the ice and the
        // ash on the prop carry the state.
        let on = looks.get(&glyph.node).is_some_and(|(l, _)| {
            if glyph.cross {
                l.stage == "ashen"
            } else {
                l.ice >= 1.0
            }
        });
        set_vis(&mut vis, on && analysis);
    }
    shared.0 = looks;
}

/// Subsystem lights, slot pips and cracks from the frame.
#[allow(clippy::type_complexity)]
pub fn update_station(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    lights: Query<(&StationLight, &MeshMaterial2d<ColorMaterial>)>,
    mut cracks: Query<(&StationCracks, &mut Visibility), Without<SlotPip>>,
    mut pips: Query<(&SlotPip, &mut Visibility), Without<StationCracks>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let integrity = frame
        .base_health
        .map_or(1.0, |h| h / replay.episode.initial_integrity.max(1e-6));
    let power_down = frame.power_ok == Some(false);
    for (light, mat) in &lights {
        let frac = frame
            .buffers
            .as_ref()
            .and_then(|b| b.get(light.0))
            .zip(replay.subsystems.get(light.0))
            .map_or(1.0, |(v, s)| (v / s.buffer_max.max(1e-6)).clamp(0.0, 1.0));
        let mut level = 0.25 + 0.75 * frac;
        if frac < 0.2 {
            // Critical: pulse, as the HUD bar does (on replay time).
            level *= pb.pulse(6.0, 0.35);
        }
        if integrity <= 0.0 || (power_down && light.0 == "power") {
            level = 0.08;
        }
        let c = palette::lane_color(light.0).to_srgba();
        let color = Color::srgb(c.red * level, c.green * level, c.blue * level);
        if let Some(mut m) = materials.get_mut(&mat.0)
            && m.color != color
        {
            m.color = color;
        }
    }
    for (c, mut vis) in &mut cracks {
        let on = match c.0 {
            1 => integrity < 0.66,
            _ => integrity < 0.33,
        };
        set_vis(&mut vis, on);
    }
    let processing = frame
        .agents
        .iter()
        .filter(|a| a.action == "process" || a.action.starts_with("process"))
        .count();
    for (pip, mut vis) in &mut pips {
        set_vis(&mut vis, pip.0 < processing);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{EventFrame, Frame, NodeFrame, ResourceNode};

    #[test]
    fn a_prop_stands_in_for_its_chip_until_the_analysis_layer_is_on() {
        let out = Vec2::new(1.0, 0.0);
        let (world, big) = prop_place(out, false);
        assert_eq!(big, 1.0);
        assert!((world.x - PROP_PUSH).abs() < 1e-6 && world.y == PROP_LIFT);
        let (beside, small) = prop_place(out, true);
        // 24 px beside the chip, as ART-3 drew it.
        assert!((96.0 * PROP_SCALE * small - 24.0).abs() < 1e-3);
        assert!((beside.x - PROP_OUT).abs() < 1e-6);
    }

    #[test]
    fn stages_follow_the_quantity() {
        let look = |q| node_look(q, 90.0, true, 0.0, Some(0.01), None, None, 10).stage;
        assert_eq!(look(80.0), "full");
        assert_eq!(look(45.0), "partial");
        assert_eq!(look(5.0), "empty");
    }

    #[test]
    fn a_gated_node_is_iced_and_the_ice_cracks_away_after_the_unlock() {
        let gated = node_look(50.0, 50.0, false, 0.5, Some(0.0), None, None, 100);
        assert_eq!(gated.ice, 1.0);
        let during = node_look(50.0, 50.0, true, 0.5, Some(0.0), Some(100), None, 130);
        assert!((during.ice - 0.5).abs() < 1e-6);
        let after = node_look(50.0, 50.0, true, 0.5, Some(0.0), Some(100), None, 160);
        assert_eq!(after.ice, 0.0);
    }

    #[test]
    fn plague_withers_then_turns_ash_and_a_dry_finite_node_is_grey_ash() {
        let w = node_look(0.0, 80.0, true, 0.0, Some(0.004), None, Some(12000), 12030);
        assert!(w.plagued && (w.wither - 0.5).abs() < 1e-6 && w.stage == "empty");
        let ash = node_look(0.0, 80.0, true, 0.0, Some(0.004), None, Some(12000), 12060);
        assert_eq!(ash.stage, "ashen");
        let dry = node_look(0.0, 80.0, true, 0.0, Some(0.0), None, None, 5);
        assert!(dry.stage == "ashen" && !dry.plagued);
        // Empty but regrowing is not ash.
        assert_eq!(
            node_look(0.0, 80.0, true, 0.0, Some(0.003), None, None, 5).stage,
            "empty"
        );
    }

    fn node(id: u64, zone: u32, kind: &str) -> ResourceNode {
        ResourceNode {
            id,
            zone_id: zone,
            resource_type: kind.to_string(),
            quantity_max: Some(80.0),
            requires_thaw_level: 0.0,
            x: None,
            y: None,
            regen_rate: Some(0.004),
            quality: None,
        }
    }

    #[test]
    fn history_derives_plague_and_unlock_from_synthetic_frames() {
        // A synthetic frame test: the plague disaster names a zone and a
        // resource type, not a node (review R16).
        let mut r = Replay::default();
        r.map.resources = vec![node(10, 3, "cryo_crystal"), node(11, 3, "geothermal_ore")];
        r.map.resources[1].requires_thaw_level = 0.5;
        let nf = |id, acc| NodeFrame {
            id,
            q: 50.0,
            acc,
            by: None,
        };
        r.push_frame(Frame {
            tick: 100,
            nodes: Some(vec![nf(10, true), nf(11, false)]),
            ..default()
        });
        r.push_frame(Frame {
            tick: 200,
            nodes: Some(vec![nf(10, true), nf(11, true)]),
            events: vec![EventFrame {
                text: "disaster 0: plague:cryo_crystal".into(),
                kind: Some("disaster".into()),
                tick: Some(200),
                zones: vec![3],
                fauna: None,
                effect: None,
            }],
            ..default()
        });
        let mut h = NodeHistory::default();
        h.update(&r);
        assert_eq!(h.plagued.get(&10), Some(&200));
        assert_eq!(h.plagued.get(&11), None);
        assert_eq!(h.unlocked.get(&11), Some(&200));
    }
}
