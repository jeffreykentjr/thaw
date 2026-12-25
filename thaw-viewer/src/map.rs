//! Map: routes, zones, the outpost and resource nodes. Built when the views
//! are (entering `ViewState::Ready`); zone terrain and node quantities
//! follow the frames when the replay carries them.

use bevy::asset::RenderAssetUsages;
use bevy::image::{CompressedImageFormats, ImageSampler, ImageType};
use bevy::prelude::*;
use bevy::sprite::Anchor;
use bevy::sprite_render::AlphaMode2d;

use crate::art::{self, AnalysisOnly, tokens};
use crate::camera::Grows;
use crate::focus::{Layers, MemoryDisplay};
use crate::live::ViewState;
use crate::overlay_fog::{FogCompute, FogState, FogView, NodeFog};
use crate::palette;
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::view::{ScreenScaled, Segment};

pub const ZONE_RADIUS: f32 = 17.0;
const RESOURCE_ORBIT: f32 = 33.0;
/// Direction of the middle of the node fan, in degrees from the +x axis.
const CHIP_FAN_CENTER: f32 = 25.0;
const QTY_BAR_WIDTH: f32 = 20.0;
const GATED_ALPHA: f32 = 0.38;

/// Kenney board-game icons (CC0), compiled in so wasm needs no asset fetch.
#[derive(Resource, Clone)]
pub struct Icons {
    pub scientist: Handle<Image>,
    pub outpost: Handle<Image>,
    pub ore: Handle<Image>,
    pub crystal: Handle<Image>,
    pub flora: Handle<Image>,
}

impl Icons {
    pub fn for_resource(&self, resource_type: &str) -> Handle<Image> {
        match resource_type {
            "geothermal_ore" => self.ore.clone(),
            "cryo_crystal" => self.crystal.clone(),
            _ => self.flora.clone(),
        }
    }
}

/// Zone disc whose color follows the zone's terrain.
#[derive(Component)]
pub struct ZoneFill {
    zone: u32,
    material: Handle<ColorMaterial>,
    is_outpost: bool,
}

/// Resource node chip: ring and icon dim when the node is gated, the ring
/// lights up while someone gathers, and a bar shows the quantity left.
#[derive(Component)]
pub struct NodeChip {
    pub(crate) node: u64,
    quantity_max: f32,
    ring: Handle<ColorMaterial>,
    /// The true-quantity bar's material, dimmed with the node by the fog view.
    fill: Handle<ColorMaterial>,
    color: Color,
}

/// The parts of a node's quantity bar: the track and the true quantity,
/// and, for a remembered node in a focused fog view, the remembered value
/// drawn hollow (outer and inner quads) and the gap between the two.
#[derive(Component, Debug, Clone, Copy, PartialEq, Eq)]
pub enum BarPart {
    Track,
    Fill,
    MemOuter,
    MemInner,
    Diff,
}

#[derive(Component)]
pub struct NodeBar {
    node: u64,
    part: BarPart,
}

/// A zone's outline ring, with its own material so the fog view can dim
/// one zone.
#[derive(Component)]
pub struct ZoneRing {
    zone: u32,
    material: Handle<ColorMaterial>,
    color: Color,
}

impl ZoneRing {
    /// The zone this ring outlines, for the lesson pointer.
    #[cfg_attr(
        not(all(feature = "expedition", not(target_arch = "wasm32"))),
        allow(dead_code)
    )]
    pub fn zone(&self) -> u32 {
        self.zone
    }
}

/// A zone's id, name or outpost icon, dimmed with its zone by the fog view.
#[derive(Component)]
pub struct ZoneMark {
    pub zone: u32,
    color: Color,
}

impl ZoneMark {
    pub fn zone(&self) -> u32 {
        self.zone
    }
}

/// A world label drawn on a small dark chip (art bible 9 markers over lit
/// snow): `size_marker_chips` gives it a `MarkerChip` child sized to the
/// text with 6x2 px of padding.
#[derive(Component)]
pub struct ChipBehind;

/// A chip fill of its own, for a label that has to stand out from the names.
#[derive(Component)]
pub struct ChipFill(pub Color);

/// The chip sprite under a `ChipBehind` label.
#[derive(Component)]
pub struct MarkerChip;

/// The chip's fill: dark glass at .55.
const CHIP_FILL: Color = Color::srgba(10.0 / 255.0, 18.0 / 255.0, 28.0 / 255.0, 0.55);

/// Give each chip-backed label its chip, and keep it the size of the text.
#[allow(clippy::type_complexity)]
pub fn size_marker_chips(
    mut commands: Commands,
    window: Single<&Window, With<bevy::window::PrimaryWindow>>,
    labels: Query<
        (
            Entity,
            &bevy::text::TextLayoutInfo,
            Option<&Anchor>,
            Option<&Children>,
            Option<&ChipFill>,
        ),
        With<ChipBehind>,
    >,
    mut chips: Query<(&mut Sprite, &mut Transform), With<MarkerChip>>,
) {
    if !palette::art() {
        return;
    }
    let scale = window.scale_factor().max(0.1);
    for (entity, layout, anchor, children, fill) in &labels {
        let size = layout.size / scale;
        let want = size + Vec2::new(12.0, 4.0);
        // The chip centers on the text, which sits off its anchor point.
        let at = -anchor.map_or(Vec2::ZERO, |a| a.0) * size;
        let chip = children.and_then(|c| c.iter().find(|&e| chips.contains(e)));
        match chip {
            Some(chip) => {
                if let Ok((mut sprite, mut t)) = chips.get_mut(chip) {
                    if sprite.custom_size != Some(want) {
                        sprite.custom_size = Some(want);
                    }
                    t.translation.x = at.x;
                    t.translation.y = at.y;
                }
            }
            None => {
                commands.entity(entity).with_child((
                    MarkerChip,
                    Sprite {
                        color: fill.map_or(CHIP_FILL, |f| f.0),
                        custom_size: Some(want),
                        ..default()
                    },
                    Transform::from_xyz(at.x, at.y, -0.03),
                ));
            }
        }
    }
}

/// A zone marker's own name, before any merge with a neighbor.
#[derive(Component, Clone)]
pub struct ZoneName(pub String);

/// A zone marker folded into a neighbor's ("ZONE 3 / 4") and hidden.
#[derive(Component)]
pub struct MergedAway;

/// "ZONE 3" and "ZONE 4" read "ZONE 3 / 4"; other names join whole.
pub fn merged_name(names: &[&str]) -> String {
    let mut out = names[0].to_string();
    let first_word = names[0].split(' ').next().unwrap_or("");
    for n in &names[1..] {
        let mut words = n.splitn(2, ' ');
        match (words.next(), words.next()) {
            (Some(w), Some(rest)) if w == first_word && rest.parse::<u32>().is_ok() => {
                out.push_str(" / ");
                out.push_str(rest);
            }
            _ => {
                out.push_str(" / ");
                out.push_str(n);
            }
        }
    }
    out
}

/// Small maps merge overlapping markers. Dense maps keep separated names
/// instead of joining long lists across the landscape; zoom reveals more.
#[allow(clippy::type_complexity)]
pub fn merge_zone_labels(
    mut commands: Commands,
    window: Single<&Window, With<bevy::window::PrimaryWindow>>,
    cameras: Query<(&Camera, &GlobalTransform), With<Camera2d>>,
    mut labels: Query<(
        Entity,
        &ZoneName,
        &GlobalTransform,
        &bevy::text::TextLayoutInfo,
        &Anchor,
        &mut Text2d,
        &mut Visibility,
        Has<MergedAway>,
    )>,
) {
    if !palette::art() {
        return;
    }
    let Some((camera, camera_at)) = cameras.iter().find(|(c, _)| c.is_active) else {
        return;
    };
    let scale = window.scale_factor().max(0.1);
    // Each marker's box as its own name would lay out: the current layout
    // stands in, as a merged name only grows to the right.
    let mut boxes: Vec<(Entity, String, Rect, f32)> = labels
        .iter()
        .filter_map(|(e, name, at, layout, anchor, ..)| {
            let p = camera.world_to_viewport(camera_at, at.translation()).ok()?;
            let h = (layout.size.y / scale).max(12.0);
            let w = name.0.chars().count() as f32 * 8.6 + 6.0;
            let size = Vec2::new(w, h);
            Some((
                e,
                name.0.clone(),
                crate::ui::cull::label_rect(p, size, anchor.0),
                p.x,
            ))
        })
        .collect();
    boxes.sort_by(|a, b| a.3.total_cmp(&b.3).then(a.2.min.y.total_cmp(&b.2.min.y)));
    let dense = boxes.len() > 12;
    let mut keep: Vec<(Entity, Vec<String>, Rect)> = Vec::new();
    let mut away: Vec<Entity> = Vec::new();
    for (e, name, r, _) in boxes {
        match keep
            .iter_mut()
            .find(|(_, _, k)| !k.inflate(2.0).intersect(r).is_empty())
        {
            Some((_, names, k)) => {
                if !dense {
                    names.push(name);
                    *k = k.union(r);
                }
                away.push(e);
            }
            None => keep.push((e, vec![name], r)),
        }
    }
    for (e, names, _) in &keep {
        let refs: Vec<&str> = names.iter().map(String::as_str).collect();
        let want = merged_name(&refs);
        if let Ok((.., mut text, mut vis, merged)) = labels.get_mut(*e) {
            if text.0 != want {
                text.0 = want;
            }
            if merged {
                *vis = Visibility::Inherited;
                commands.entity(*e).remove::<MergedAway>();
            }
        }
    }
    for e in away {
        if let Ok((.., mut vis, merged)) = labels.get_mut(e) {
            if *vis != Visibility::Hidden {
                *vis = Visibility::Hidden;
            }
            if !merged {
                commands.entity(e).insert(MergedAway);
            }
        }
    }
}

/// How far a zone marker is lifted, in screen pixels, to clear a panel just
/// below it (the scrubber) instead of being hidden; `ui::cull` sets it.
#[derive(Component, Default, Clone, Copy, PartialEq)]
pub struct ZoneNudge(pub f32);

/// Vertical label offset in projected pixels, kept stable when camera
/// elevation changes.
#[derive(Component)]
pub struct ZoneNameOffset(pub f32);

/// A route's two segments share these materials; floods recolor them.
#[derive(Component)]
pub struct RouteLine {
    id: Option<u32>,
    line: Handle<ColorMaterial>,
    glow: Handle<ColorMaterial>,
}

/// Biosphere glow behind a zone.
#[derive(Component)]
pub struct ZoneBio {
    zone: u32,
    material: Handle<ColorMaterial>,
}

#[derive(Component)]
pub struct ZoneFlood(u32);

/// The outpost's icon; the art theme puts the station sprite in its place.
#[derive(Component)]
pub struct OutpostIcon;

/// A zone's root entity (its marks are children), so the art theme can add
/// to it.
#[derive(Component)]
pub struct ZoneRoot(pub u32);

/// Both segments of a route (the glow and the line), so the art theme can
/// hide a plain trail's lines where the ground draws the trail.
#[derive(Component)]
pub struct RouteSeg(pub Option<u32>);

/// Terrain line under a zone's name.
#[derive(Component)]
pub struct ZoneTerrainText(u32);

const ROUTE_GLOW_ALPHA: f32 = 0.25;

/// "frozen", "thawing 45%", "FLOODED", "thawed, bio 30%".
pub fn terrain_label(terrain: &str, thaw: f32) -> String {
    match terrain {
        "thawing" => format!("thawing {:.0}%", thaw.clamp(0.0, 1.0) * 100.0),
        "flooded" => "FLOODED".to_string(),
        other => other.to_string(),
    }
}

pub fn terrain_text_color(terrain: &str) -> Color {
    match terrain {
        "flooded" => palette::FLOOD,
        "frozen" | "" => palette::TEXT_FAINT,
        other => palette::terrain_color(other).lighter(0.35),
    }
}

/// Line and glow colors of a route in a given state.
pub fn route_colors(terrain: &str, traversable: bool, art: bool) -> (Color, Color) {
    if art && terrain != "flooded" && traversable {
        return (
            tokens::TRAIL.color().with_alpha(0.55),
            tokens::TRAIL.color().with_alpha(0.10),
        );
    }
    if terrain == "flooded" {
        (palette::FLOOD, palette::FLOOD.with_alpha(0.35))
    } else if !traversable {
        (palette::BLOCKED, palette::BLOCKED.with_alpha(0.2))
    } else {
        (palette::ROUTE, palette::ROUTE.with_alpha(ROUTE_GLOW_ALPHA))
    }
}

#[derive(Component)]
pub struct NodeIcon(u64);

pub struct MapPlugin;

impl Plugin for MapPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, load_icons)
            .add_systems(OnEnter(ViewState::Ready), spawn_map)
            .add_systems(
                Update,
                (
                    update_zones,
                    update_zone_overlays,
                    update_zone_fog,
                    update_routes,
                    update_nodes,
                    mark_current_zone,
                    flip_zone_labels,
                    size_marker_chips,
                )
                    .after(FogCompute)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

/// An art zone marker reads left to right from its pip. Near the right
/// edge of the frame it flips, the text left of the pip, so it stays on
/// screen; what still would not fit is hidden by `ui::cull` and named by
/// an edge marker.
#[allow(clippy::type_complexity)]
fn flip_zone_labels(
    window: Single<&Window, With<bevy::window::PrimaryWindow>>,
    cameras: Query<(&Camera, &GlobalTransform), With<Camera2d>>,
    mut labels: Query<
        (
            &GlobalTransform,
            &bevy::text::TextLayoutInfo,
            &mut Anchor,
            &Children,
        ),
        (With<ZoneMark>, With<Text2d>),
    >,
    mut pips: Query<&mut Transform, (With<Sprite>, Without<ZoneMark>, Without<MarkerChip>)>,
) {
    if !palette::art() {
        return;
    }
    let Some((camera, camera_at)) = cameras.iter().find(|(c, _)| c.is_active) else {
        return;
    };
    let scale = window.scale_factor().max(0.1);
    let right = window.width() - crate::ui::cull::MARKER_INSET;
    for (at, layout, mut anchor, children) in &mut labels {
        let Ok(p) = camera.world_to_viewport(camera_at, at.translation()) else {
            continue;
        };
        // Which way it reads now does not matter: decide from the pip.
        let pip_x = if anchor.0.x > 0.0 {
            p.x + 10.0
        } else {
            p.x - 10.0
        };
        let w = layout.size.x / scale;
        let flip = pip_x + 10.0 + w > right && pip_x - 10.0 - w >= crate::ui::cull::MARKER_INSET;
        let (want, pip) = if flip {
            (Anchor::CENTER_RIGHT, 10.0)
        } else {
            (Anchor::CENTER_LEFT, -10.0)
        };
        if *anchor != want {
            *anchor = want;
            // The pip moves to the side the text now leaves open.
            for child in children.iter() {
                if let Ok(mut t) = pips.get_mut(child) {
                    t.translation.x = pip;
                }
            }
        }
    }
}

/// The world marker of the zone the seat's scientist stands in gets a
/// filled pip; the others show an open pip at 70% (art bible 9).
fn mark_current_zone(
    seat: Option<Res<crate::seat::SeatRes>>,
    ui_art: Option<Res<crate::ui::UiArt>>,
    labels: Query<(&ZoneMark, &Children)>,
    mut pips: Query<&mut Sprite, Without<MarkerChip>>,
) {
    let (Some(ui_art), true) = (ui_art, palette::art()) else {
        return;
    };
    let here = seat
        .as_ref()
        .and_then(|s| s.latest.as_ref())
        .and_then(|v| v.obs.agent.zone);
    for (mark, children) in &labels {
        let current = Some(mark.zone) == here;
        for child in children.iter() {
            if let Ok(mut sprite) = pips.get_mut(child) {
                let image = ui_art.frame(if current {
                    crate::ui::Frame::DiamondOn
                } else {
                    crate::ui::Frame::Diamond
                });
                let tint = crate::ui::tokens::color::ICE.with_alpha(if current || here.is_none() {
                    1.0
                } else {
                    0.7
                });
                if sprite.image != image {
                    sprite.image = image;
                }
                if sprite.color != tint {
                    sprite.color = tint;
                }
            }
        }
    }
}

fn png(images: &mut Assets<Image>, bytes: &[u8]) -> Handle<Image> {
    let image = Image::from_buffer(
        bytes,
        ImageType::Extension("png"),
        CompressedImageFormats::NONE,
        true,
        ImageSampler::linear(),
        RenderAssetUsages::default(),
    )
    .expect("bundled icon decodes");
    images.add(image)
}

pub fn load_icons(mut commands: Commands, mut images: ResMut<Assets<Image>>) {
    commands.insert_resource(Icons {
        scientist: png(&mut images, include_bytes!("../assets/icons/character.png")),
        outpost: png(
            &mut images,
            include_bytes!("../assets/icons/structure_house.png"),
        ),
        ore: png(
            &mut images,
            include_bytes!("../assets/icons/resource_iron.png"),
        ),
        crystal: png(
            &mut images,
            include_bytes!("../assets/icons/suit_diamonds.png"),
        ),
        flora: png(
            &mut images,
            include_bytes!("../assets/icons/resource_wheat.png"),
        ),
    });
}

pub fn label_font(size: f32) -> TextFont {
    TextFont {
        font_size: FontSize::Px(size),
        ..default()
    }
}

pub fn spawn_map(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    icons: Res<Icons>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    fonts: Res<crate::ui::UiFonts>,
    ui_art: Res<crate::ui::UiArt>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let art = palette::art();
    let outpost_color = palette::outpost();
    let unit_quad = meshes.add(Rectangle::new(1.0, 1.0));
    for route in &replay.map.routes {
        let a = Vec2::from(route.a);
        let b = Vec2::from(route.b);
        if !palette::isometric() {
            // Each route owns its materials so a flood can recolor just it.
            let (line_color, glow_color) = route_colors("", true, art);
            let route_mat = materials.add(line_color);
            let route_glow = materials.add(glow_color);
            commands.spawn((
                scope.clone(),
                RouteLine {
                    id: route.id,
                    line: route_mat.clone(),
                    glow: route_glow.clone(),
                },
                RouteSeg(route.id),
                Mesh2d(unit_quad.clone()),
                MeshMaterial2d(route_glow),
                Transform::default(),
                Segment {
                    a,
                    b,
                    width: 9.0,
                    z: 0.0,
                },
            ));
            commands.spawn((
                scope.clone(),
                RouteSeg(route.id),
                Mesh2d(unit_quad.clone()),
                MeshMaterial2d(route_mat),
                Transform::default(),
                Segment {
                    a,
                    b,
                    width: 2.5,
                    z: 0.1,
                },
            ));
        }
        if let Some(length) = route.length {
            let mid = (a + b) / 2.0;
            commands.spawn((
                scope.clone(),
                AnalysisOnly,
                Transform::from_translation(mid.extend(0.5)),
                Visibility::default(),
                ScreenScaled,
                children![(
                    Text2d::new(format!("{length:.0}")),
                    label_font(10.0),
                    TextColor(palette::TEXT_FAINT),
                    TextBackgroundColor(palette::BACKGROUND.with_alpha(0.85)),
                )],
            ));
        }
    }

    let outpost_glow = materials.add(outpost_color.with_alpha(if art { 0.16 } else { 0.10 }));
    let disc = meshes.add(Circle::new(1.0));
    let ring_mesh = meshes.add(Annulus::new(ZONE_RADIUS - 2.0, ZONE_RADIUS));
    let chip_ring = meshes.add(Annulus::new(9.5, 11.0));
    let chip_fill = materials.add(palette::BACKGROUND);
    let bar_track = materials.add(palette::TRACK);
    let bar_gap = materials.add(palette::WARN);
    let chip_assets = NodeChipAssets {
        disc: disc.clone(),
        chip_ring: chip_ring.clone(),
        unit_quad: unit_quad.clone(),
        chip_fill: chip_fill.clone(),
        bar_track: bar_track.clone(),
        bar_gap: bar_gap.clone(),
    };
    commands.insert_resource(chip_assets.clone());
    let flood_mesh = meshes.add(Annulus::new(ZONE_RADIUS + 1.0, ZONE_RADIUS + 4.5));
    let flood_mat = materials.add(palette::FLOOD);

    for zone in &replay.map.zones {
        let pos = Vec2::new(zone.x, zone.y);
        let fill_color = match (zone.is_outpost, art) {
            (true, _) => palette::outpost_fill(),
            (false, false) => palette::terrain_color(zone.terrain.as_deref().unwrap_or("frozen")),
            (false, true) => art::zone_fill(zone.terrain.as_deref().unwrap_or("frozen")),
        };
        let fill = materials.add(fill_color);
        let ring_color = if zone.is_outpost {
            outpost_color
        } else {
            palette::ZONE_RING
        };
        let ring = materials.add(ring_color);
        let mut root = commands.spawn((
            scope.clone(),
            ZoneRoot(zone.id),
            Transform::from_translation(pos.extend(1.0)),
            Visibility::default(),
            ScreenScaled,
            Grows,
        ));
        root.with_children(|p| {
            if zone.is_outpost {
                p.spawn((
                    AnalysisOnly,
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(outpost_glow.clone()),
                    Transform::from_xyz(0.0, 0.0, 0.0).with_scale(Vec3::splat(ZONE_RADIUS * 2.1)),
                ));
            }
            // The mesh world draws its own ground, so the flat disc exists
            // only in the classic and flat-art views.
            if !palette::isometric() {
                p.spawn((
                    ZoneFill {
                        zone: zone.id,
                        material: fill.clone(),
                        is_outpost: zone.is_outpost,
                    },
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(fill),
                    Transform::from_xyz(0.0, 0.0, 0.1).with_scale(Vec3::splat(ZONE_RADIUS)),
                ));
            }
            p.spawn((
                AnalysisOnly,
                ZoneRing {
                    zone: zone.id,
                    material: ring.clone(),
                    color: ring_color,
                },
                Mesh2d(ring_mesh.clone()),
                MeshMaterial2d(ring),
                Transform::from_xyz(0.0, 0.0, 0.2),
            ));
            // Biosphere glow behind the disc, brighter as activity grows.
            let bio = materials.add(palette::BIOSPHERE.with_alpha(0.0));
            p.spawn((
                AnalysisOnly,
                ZoneBio {
                    zone: zone.id,
                    material: bio.clone(),
                },
                Mesh2d(disc.clone()),
                MeshMaterial2d(bio),
                Transform::from_xyz(0.0, 0.0, -0.05).with_scale(Vec3::splat(ZONE_RADIUS * 1.7)),
            ));
            // Floodwater ring, shown while the zone is flooded.
            p.spawn((
                ZoneFlood(zone.id),
                Mesh2d(flood_mesh.clone()),
                MeshMaterial2d(flood_mat.clone()),
                Transform::from_xyz(0.0, 0.0, 0.25),
                Visibility::Hidden,
            ));
            if zone.is_outpost {
                p.spawn((
                    OutpostIcon,
                    ZoneMark {
                        zone: zone.id,
                        color: outpost_color,
                    },
                    Sprite {
                        image: icons.outpost.clone(),
                        color: outpost_color,
                        custom_size: Some(Vec2::splat(20.0)),
                        ..default()
                    },
                    Transform::from_xyz(0.0, 0.0, 0.3),
                ));
            } else {
                p.spawn((
                    AnalysisOnly,
                    ZoneMark {
                        zone: zone.id,
                        color: palette::TEXT_MUTED,
                    },
                    Text2d::new(zone.id.to_string()),
                    label_font(13.0),
                    TextColor(palette::TEXT_MUTED),
                    Transform::from_xyz(0.0, 0.0, 0.3),
                ));
            }
            let (name, color) = if art {
                // World markers: the glass kit's tracked capitals.
                (zone.name.to_uppercase(), crate::ui::tokens::color::INK)
            } else if zone.is_outpost {
                (zone.name.to_uppercase(), outpost_color)
            } else {
                (zone.name.clone(), palette::TEXT_MUTED)
            };
            let label_offset = if zone.is_outpost {
                -66.0
            } else {
                -ZONE_RADIUS - 6.0
            };
            let mut label = p.spawn((
                ZoneMark {
                    zone: zone.id,
                    color,
                },
                ZoneName(name.clone()),
                ChipBehind,
                ZoneNameOffset(label_offset),
                ZoneNudge::default(),
                Text2d::new(name),
                label_font(12.0),
                TextColor(color),
                // Classic: map text sits on a plate (art_design.md 1.1).
                TextBackgroundColor(tokens::plate()),
                Anchor::TOP_CENTER,
                Transform::from_translation(if palette::isometric() {
                    crate::camera::unproject_delta(Vec2::new(0.0, label_offset)).extend(0.4)
                } else {
                    Vec3::new(0.0, -ZONE_RADIUS - 6.0, 0.4)
                }),
            ));
            if art {
                // A world marker (art bible 9): a 9 px diamond pip in ice,
                // Condensed 600 14 px capitals at .14em, and a hard shadow.
                label.insert((
                    fonts.font(crate::ui::Face::Caption, 14.0),
                    bevy::text::LetterSpacing::Rem(crate::ui::tokens::tracking::MARKER),
                    // No plate: the hard shadow carries the capitals.
                    TextBackgroundColor(Color::NONE),
                    // A heavier shadow than the HUD's, so the capitals hold
                    // over lit snow.
                    bevy::sprite::Text2dShadow {
                        offset: Vec2::new(1.0, -1.0),
                        color: Color::srgba(0.0, 0.0, 0.0, 0.85),
                    },
                    Anchor::CENTER_LEFT,
                ));
                label.with_child((
                    Sprite {
                        image: ui_art.frame(if zone.is_outpost {
                            crate::ui::Frame::DiamondOn
                        } else {
                            crate::ui::Frame::Diamond
                        }),
                        color: crate::ui::tokens::color::ICE,
                        custom_size: Some(Vec2::splat(11.0)),
                        ..default()
                    },
                    Transform::from_xyz(-10.0, 0.0, -0.01),
                ));
            }
            let initial = zone.terrain.as_deref().unwrap_or("frozen");
            p.spawn((
                AnalysisOnly,
                ZoneTerrainText(zone.id),
                Text2d::new(terrain_label(initial, 0.0)),
                label_font(10.0),
                TextColor(terrain_text_color(initial)),
                TextBackgroundColor(tokens::plate()),
                Anchor::TOP_CENTER,
                Transform::from_xyz(0.0, -ZONE_RADIUS - 21.0, 0.4),
            ));

            spawn_node_chips(p, zone.id, &replay, &icons, &mut materials, &chip_assets);
        });
    }
}

#[derive(Resource, Clone)]
pub(crate) struct NodeChipAssets {
    disc: Handle<Mesh>,
    chip_ring: Handle<Mesh>,
    unit_quad: Handle<Mesh>,
    chip_fill: Handle<ColorMaterial>,
    bar_track: Handle<ColorMaterial>,
    bar_gap: Handle<ColorMaterial>,
}

fn spawn_node_chips(
    p: &mut ChildSpawnerCommands,
    zone: u32,
    replay: &crate::replay::Replay,
    icons: &Icons,
    materials: &mut Assets<ColorMaterial>,
    assets: &NodeChipAssets,
) {
    // Resource nodes as chips orbiting the zone on its right side.
    let nodes: Vec<_> = replay
        .map
        .resources
        .iter()
        .filter(|n| n.zone_id == zone)
        .collect();
    let count = nodes.len() as f32;
    for (i, node) in nodes.iter().enumerate() {
        // Fan on the upper right, clear of the name below the zone.
        let angle =
            CHIP_FAN_CENTER.to_radians() + ((count - 1.0) / 2.0 - i as f32) * 58f32.to_radians();
        let offset = Vec2::from_angle(angle) * RESOURCE_ORBIT;
        let gated = node.requires_thaw_level > 0.0;
        let alpha = if gated { GATED_ALPHA } else { 1.0 };
        let lane = palette::lane_color(palette::resource_lane(&node.resource_type));
        let ring = materials.add(lane.with_alpha(alpha));
        let fill_mat = materials.add(lane.with_alpha(0.85));
        let mem_line = materials.add(lane.with_alpha(0.9));
        p.spawn((
            NodeChip {
                node: node.id,
                quantity_max: node.quantity_max.unwrap_or(0.0),
                ring: ring.clone(),
                fill: fill_mat.clone(),
                color: lane,
            },
            Transform::from_translation(offset.extend(0.5)),
            Visibility::default(),
            children![
                (
                    AnalysisOnly,
                    Mesh2d(assets.disc.clone()),
                    MeshMaterial2d(assets.chip_fill.clone()),
                    Transform::from_xyz(0.0, 0.0, 0.0).with_scale(Vec3::splat(11.0)),
                ),
                (
                    AnalysisOnly,
                    Mesh2d(assets.chip_ring.clone()),
                    MeshMaterial2d(ring),
                    Transform::from_xyz(0.0, 0.0, 0.05),
                ),
                (
                    AnalysisOnly,
                    NodeIcon(node.id),
                    Sprite {
                        image: icons.for_resource(&node.resource_type),
                        color: lane.with_alpha(alpha),
                        custom_size: Some(Vec2::splat(14.0)),
                        ..default()
                    },
                    Transform::from_xyz(0.0, 0.0, 0.1),
                ),
                (
                    Mesh2d(assets.unit_quad.clone()),
                    MeshMaterial2d(assets.bar_track.clone()),
                    Transform::from_xyz(0.0, -15.0, 0.1).with_scale(Vec3::new(
                        QTY_BAR_WIDTH,
                        3.0,
                        1.0
                    )),
                    Visibility::Hidden,
                    NodeBar {
                        node: node.id,
                        part: BarPart::Track,
                    },
                ),
                (
                    Mesh2d(assets.unit_quad.clone()),
                    MeshMaterial2d(fill_mat),
                    Transform::from_xyz(0.0, -15.0, 0.2).with_scale(Vec3::new(
                        QTY_BAR_WIDTH,
                        3.0,
                        1.0
                    )),
                    Visibility::Hidden,
                    NodeBar {
                        node: node.id,
                        part: BarPart::Fill,
                    },
                ),
                (
                    Mesh2d(assets.unit_quad.clone()),
                    MeshMaterial2d(mem_line),
                    Transform::from_xyz(0.0, -14.5, 0.25),
                    Visibility::Hidden,
                    NodeBar {
                        node: node.id,
                        part: BarPart::MemOuter,
                    },
                ),
                (
                    Mesh2d(assets.unit_quad.clone()),
                    MeshMaterial2d(assets.chip_fill.clone()),
                    Transform::from_xyz(0.0, -14.5, 0.3),
                    Visibility::Hidden,
                    NodeBar {
                        node: node.id,
                        part: BarPart::MemInner,
                    },
                ),
                (
                    Mesh2d(assets.unit_quad.clone()),
                    MeshMaterial2d(assets.bar_gap.clone()),
                    Transform::from_xyz(0.0, -19.0, 0.3),
                    Visibility::Hidden,
                    NodeBar {
                        node: node.id,
                        part: BarPart::Diff,
                    },
                ),
            ],
        ));
    }
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn refresh_nodes(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    icons: Res<Icons>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    assets: Res<NodeChipAssets>,
    refresh: Res<crate::art::discovery::DiscoveryRefresh>,
    zones: Query<(Entity, &ZoneRoot)>,
    chips: Query<(Entity, &NodeChip, &ChildOf)>,
) {
    for (entity, _, parent) in &chips {
        if zones
            .get(parent.parent())
            .is_ok_and(|(_, zone)| refresh.nodes(zone.0))
        {
            commands.entity(entity).despawn();
        }
    }
    for (entity, zone) in &zones {
        if refresh.nodes(zone.0) {
            commands.entity(entity).with_children(|p| {
                spawn_node_chips(p, zone.0, &replay, &icons, &mut materials, &assets);
            });
        }
    }
}

/// Set a material's color. A material made from an opaque color ignores
/// alpha, so the alpha mode follows the color as `ColorMaterial::from`
/// sets it: blended below full alpha, opaque at full alpha. With the fog
/// layer off every color keeps its original alpha, so nothing changes.
fn set_material(materials: &mut Assets<ColorMaterial>, handle: &Handle<ColorMaterial>, c: Color) {
    let mode = if c.alpha() < 1.0 {
        AlphaMode2d::Blend
    } else {
        AlphaMode2d::Opaque
    };
    if let Some(mut mat) = materials.get_mut(handle)
        && (mat.color != c || mat.alpha_mode != mode)
    {
        mat.color = c;
        mat.alpha_mode = mode;
    }
}

/// `color` with its alpha scaled by `factor`.
fn faded(color: Color, factor: f32) -> Color {
    color.with_alpha(color.alpha() * factor)
}

fn update_zones(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    fills: Query<&ZoneFill>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(zones) = replay.try_frame(pb.tick).and_then(|f| f.zones.as_ref()) else {
        return;
    };
    for fill in &fills {
        let color = if fill.is_outpost {
            palette::outpost_fill()
        } else {
            let Some(z) = zones.iter().find(|z| z.id == fill.zone) else {
                continue;
            };
            if palette::art() {
                let c = faded(art::zone_fill(&z.terrain), fog.zone_alpha(fill.zone).fill);
                set_material(&mut materials, &fill.material, c);
                continue;
            }
            // Thawing ground brightens a little ahead of its terrain change.
            palette::terrain_color(&z.terrain).lighter(0.08 * z.thaw.clamp(0.0, 1.0))
        };
        // Fog hook: remembered zones are outline only, unseen ones dim.
        let color = faded(color, fog.zone_alpha(fill.zone).fill);
        set_material(&mut materials, &fill.material, color);
    }
}

/// Fog hook: zone rings, ids, names and the outpost icon dim with their
/// zone's fog state.
fn update_zone_fog(
    fog: Res<FogView>,
    rings: Query<&ZoneRing>,
    mut texts: Query<(&ZoneMark, &mut TextColor)>,
    mut sprites: Query<(&ZoneMark, &mut Sprite)>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    for ring in &rings {
        let c = faded(ring.color, fog.zone_alpha(ring.zone).line);
        set_material(&mut materials, &ring.material, c);
    }
    // Art markers keep 85% ink on far and remembered zones so the map
    // stays readable over snow; zone names are map knowledge, not sight.
    let floor = if palette::art() { 0.85 } else { 0.0 };
    for (mark, mut color) in &mut texts {
        let c = faded(mark.color, fog.zone_alpha(mark.zone).line.max(floor));
        if color.0 != c {
            color.0 = c;
        }
    }
    for (mark, mut sprite) in &mut sprites {
        let c = faded(mark.color, fog.zone_alpha(mark.zone).line);
        if sprite.color != c {
            sprite.color = c;
        }
    }
}

/// Terrain text, flood rings and biosphere glow.
#[allow(clippy::too_many_arguments)]
fn update_zone_overlays(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    mut texts: Query<(&ZoneTerrainText, &mut Text2d, &mut TextColor)>,
    mut floods: Query<(&ZoneFlood, &mut Visibility, &mut Transform)>,
    glows: Query<&ZoneBio>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(zones) = replay.try_frame(pb.tick).and_then(|f| f.zones.as_ref()) else {
        return;
    };
    let find = |id: u32| zones.iter().find(|z| z.id == id);
    for (text, mut value, mut color) in &mut texts {
        let Some(z) = find(text.0) else { continue };
        let mut label = terrain_label(&z.terrain, z.thaw);
        if z.bio >= 0.05 && z.terrain != "flooded" {
            label.push_str(&format!(", bio {:.0}%", z.bio * 100.0));
        }
        if value.0 != label {
            value.0 = label;
        }
        let c = faded(terrain_text_color(&z.terrain), fog.zone_alpha(text.0).line);
        if color.0 != c {
            color.0 = c;
        }
    }
    let pulse = pb.pulse(3.0, 0.05);
    // Art theme: the ground's ripple lines show a flood, so the ring is an
    // analysis mark.
    let rings = art::analysis_shown(&layers);
    for (flood, mut vis, mut t) in &mut floods {
        let flooded = find(flood.0).is_some_and(|z| z.terrain == "flooded") && rings;
        let target = if flooded {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
        if flooded {
            t.scale = Vec3::new(pulse, pulse, 1.0);
        }
    }
    for glow in &glows {
        let bio = find(glow.zone).map(|z| z.bio).unwrap_or(0.0);
        let color = palette::BIOSPHERE
            .with_alpha(0.28 * bio.clamp(0.0, 1.0) * fog.zone_alpha(glow.zone).line);
        set_material(&mut materials, &glow.material, color);
    }
}

fn update_routes(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    lines: Query<&RouteLine>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(routes) = replay.try_frame(pb.tick).and_then(|f| f.routes.as_ref()) else {
        return;
    };
    for line in &lines {
        let Some(r) = line.id.and_then(|id| routes.iter().find(|r| r.id == id)) else {
            continue;
        };
        let (main, glow) = route_colors(&r.terrain, r.ok, palette::art());
        for (handle, color) in [(&line.line, main), (&line.glow, glow)] {
            if let Some(mut mat) = materials.get_mut(handle)
                && mat.color != color
            {
                mat.color = color;
            }
        }
    }
}

/// Where one part of a node's quantity bar goes: from fraction `from` to
/// `to` of the bar's width, at `y` pixels below the chip, `h` pixels tall.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct BarSpan {
    pub from: f32,
    pub to: f32,
    pub y: f32,
    pub h: f32,
}

const BAR_Y: f32 = -15.0;
const BAR_H: f32 = 3.0;
/// The remembered value, hollow, sits where the bar is; the true value
/// shrinks to a thin bar under it.
const MEM_Y: f32 = -14.5;
const MEM_H: f32 = 5.0;
const THIN_Y: f32 = -19.0;
const THIN_H: f32 = 1.5;

/// The layout of a node's bar parts, in `BarPart` order (track, fill,
/// remembered outer, remembered inner, gap); None hides a part.
///
/// With fog off, in the team view and for a node in view: the track and
/// the true quantity, as without fog. Never seen by the focused scientist:
/// nothing. Remembered: the remembered (predicted) value hollow over a thin
/// bar of the true value, or of the gap between the two (V: difference),
/// or the plain bar (V: true).
pub fn bar_layout(
    true_frac: f32,
    fog: Option<NodeFog>,
    focused: bool,
    memory: MemoryDisplay,
    quantity_max: f32,
) -> [Option<BarSpan>; 5] {
    let span = |from: f32, to: f32, y: f32, h: f32| Some(BarSpan { from, to, y, h });
    let plain = [
        span(0.0, 1.0, BAR_Y, BAR_H),
        span(0.0, true_frac, BAR_Y, BAR_H),
        None,
        None,
        None,
    ];
    let Some(fog) = fog.filter(|_| focused) else {
        return plain;
    };
    match (fog.state, memory) {
        (FogState::InView, _) | (FogState::Remembered, MemoryDisplay::True) => plain,
        (FogState::Never, _) => [None; 5],
        (FogState::Remembered, display) => {
            let mem = match (fog.remembered, quantity_max > 0.0) {
                (Some(q), true) => (q / quantity_max).clamp(0.0, 1.0),
                _ => 0.0,
            };
            // The inner quad leaves a 1 px outline on each side.
            let inset = 1.0 / QTY_BAR_WIDTH;
            let inner = (mem - inset > inset).then_some(BarSpan {
                from: inset,
                to: mem - inset,
                y: MEM_Y,
                h: MEM_H - 2.0,
            });
            let (fill, gap) = if display == MemoryDisplay::Difference {
                (
                    None,
                    span(mem.min(true_frac), mem.max(true_frac), THIN_Y, THIN_H),
                )
            } else {
                (span(0.0, true_frac, THIN_Y, THIN_H), None)
            };
            [
                span(0.0, 1.0, THIN_Y, THIN_H),
                fill,
                span(0.0, mem, MEM_Y, MEM_H),
                inner,
                gap,
            ]
        }
    }
}

fn part_index(part: BarPart) -> usize {
    match part {
        BarPart::Track => 0,
        BarPart::Fill => 1,
        BarPart::MemOuter => 2,
        BarPart::MemInner => 3,
        BarPart::Diff => 4,
    }
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_nodes(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    chips: Query<&NodeChip>,
    mut icons: Query<(&NodeIcon, &mut Sprite)>,
    mut bars: Query<(&NodeBar, &mut Transform, &mut Visibility)>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(nodes) = replay.try_frame(pb.tick).and_then(|f| f.nodes.as_ref()) else {
        return;
    };
    let focused = fog.focus.is_some();
    // Art theme: the bars are analysis marks, shown with the analysis layer
    // or in a focused fog view (whose memory bars are the fog overlay's).
    // The mesh world draws its nodes in 3D, where these flat bars read as
    // colored sticks floating by the scientists; there they wait for the
    // analysis layer too.
    let bars_on = art::analysis_shown(&layers) || (fog.on && focused && !palette::isometric());
    let mut layouts = std::collections::HashMap::new();
    for chip in &chips {
        let Some(n) = nodes.iter().find(|n| n.id == chip.node) else {
            continue;
        };
        let node_fog = fog.node(chip.node);
        // Fog hook: a node out of the focused scientist's view dims, and
        // does not show who is gathering it.
        let fogged = focused && node_fog.is_some_and(|f| f.state != FogState::InView);
        let dim = fog.node_alpha(chip.node).line;
        let alpha = if n.acc { 1.0 } else { GATED_ALPHA } * dim;
        let ring = if n.by.is_some() && !fogged {
            palette::TEXT
        } else {
            chip.color.with_alpha(alpha)
        };
        set_material(&mut materials, &chip.ring, ring);
        set_material(
            &mut materials,
            &chip.fill,
            chip.color.with_alpha(0.85 * dim),
        );
        for (icon, mut sprite) in &mut icons {
            if icon.0 == chip.node {
                let c = chip.color.with_alpha(alpha);
                if sprite.color != c {
                    sprite.color = c;
                }
            }
        }
        let frac = if chip.quantity_max > 0.0 {
            (n.q / chip.quantity_max).clamp(0.0, 1.0)
        } else {
            0.0
        };
        layouts.insert(
            chip.node,
            bar_layout(frac, node_fog, focused, fog.memory, chip.quantity_max),
        );
    }
    for (bar, mut t, mut vis) in &mut bars {
        let span = layouts
            .get(&bar.node)
            .and_then(|l| l[part_index(bar.part)])
            .filter(|_| bars_on);
        let target = match span {
            Some(s) => {
                let w = (QTY_BAR_WIDTH * (s.to - s.from)).max(0.01);
                let x = -QTY_BAR_WIDTH / 2.0 + QTY_BAR_WIDTH * (s.from + s.to) / 2.0;
                t.translation.x = x;
                t.translation.y = s.y;
                t.scale.x = w;
                t.scale.y = s.h;
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn discovery_app(replay: crate::replay::ReplayRes) -> App {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = App::new();
        app.init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<ColorMaterial>>()
            .init_resource::<Assets<Image>>()
            .init_resource::<Assets<Font>>()
            .init_resource::<Assets<TextureAtlasLayout>>()
            .init_resource::<crate::ui::UiFonts>()
            .init_resource::<crate::ui::UiArt>()
            .init_resource::<crate::art::discovery::DiscoveryRefresh>()
            .insert_resource(replay)
            .insert_resource(Icons {
                scientist: default(),
                outpost: default(),
                ore: default(),
                crystal: default(),
                flora: default(),
            });
        app.world_mut().run_system_once(spawn_map).unwrap();
        app.world_mut()
            .run_system_once(crate::art::discovery::initial)
            .unwrap();
        app
    }

    fn drawn_chips(world: &mut World) -> std::collections::BTreeMap<u64, ([u32; 3], u32)> {
        world
            .query::<(&NodeChip, &Transform)>()
            .iter(world)
            .map(|(chip, transform)| {
                (
                    chip.node,
                    (
                        transform.translation.to_array().map(f32::to_bits),
                        chip.quantity_max.to_bits(),
                    ),
                )
            })
            .collect()
    }

    #[test]
    fn discovery_reflows_only_node_children_and_matches_direct_final_map() {
        use crate::art::discovery::{self, DiscoveryRefresh};
        use bevy::ecs::system::RunSystemOnce;
        let mut replay = crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        let zone = replay
            .map
            .zones
            .iter()
            .find(|zone| !zone.is_outpost && zone.id > 2)
            .unwrap()
            .id;
        let mut node = replay.map.resources[0].clone();
        node.id = 9001;
        node.zone_id = zone;
        node.resource_type = "public_sample".into();
        node.x = None;
        node.y = None;
        replay.map.resources = vec![node.clone()];
        let mut app = discovery_app(crate::replay::ReplayRes(replay.clone()));
        let static_roots: Vec<_> = app
            .world_mut()
            .query_filtered::<Entity, With<ZoneRoot>>()
            .iter(app.world())
            .collect();
        let old_chips = drawn_chips(app.world_mut());
        node.id += 1;
        node.quantity_max = Some(23.0);
        replay.map.resources.push(node);
        replay.generation += 1;
        app.insert_resource(crate::replay::ReplayRes(replay.clone()));
        app.world_mut().run_system_once(discovery::begin).unwrap();
        assert!(app.world().resource::<DiscoveryRefresh>().pending());
        app.world_mut().run_system_once(refresh_nodes).unwrap();
        app.world_mut().run_system_once(discovery::finish).unwrap();
        assert!(!app.world().resource::<DiscoveryRefresh>().pending());
        assert!(
            static_roots
                .iter()
                .all(|entity| app.world().get_entity(*entity).is_ok())
        );
        let refreshed = drawn_chips(app.world_mut());
        assert_eq!(refreshed.len(), 2);
        assert_ne!(
            old_chips[&9001].0, refreshed[&9001].0,
            "fan depends on total node count"
        );
        let mut direct = discovery_app(crate::replay::ReplayRes(replay));
        assert_eq!(refreshed, drawn_chips(direct.world_mut()));
        for _ in 0..3 {
            app.world_mut().run_system_once(discovery::begin).unwrap();
            app.world_mut().run_system_once(refresh_nodes).unwrap();
            app.world_mut().run_system_once(discovery::finish).unwrap();
        }
        assert_eq!(
            app.world_mut()
                .query::<&NodeChip>()
                .iter(app.world())
                .count(),
            2,
            "idempotent refresh leaves no duplicate roots"
        );
        assert_eq!(refreshed, drawn_chips(app.world_mut()));
    }

    fn remembered(q: f32) -> Option<NodeFog> {
        Some(NodeFog {
            state: FogState::Remembered,
            remembered: Some(q),
            seen: Some(10),
        })
    }

    #[test]
    fn neighboring_zone_markers_merge_as_the_target_draws_them() {
        assert_eq!(merged_name(&["ZONE 3", "ZONE 4"]), "ZONE 3 / 4");
        assert_eq!(
            merged_name(&["VENT RIDGE", "GLASS BASIN"]),
            "VENT RIDGE / GLASS BASIN"
        );
    }

    #[test]
    fn bars_without_fog_or_in_view_are_plain() {
        let plain = bar_layout(0.5, None, false, MemoryDisplay::Remembered, 80.0);
        assert_eq!(plain[0].unwrap().to, 1.0);
        assert_eq!(plain[1].unwrap().to, 0.5);
        assert!(plain[2..].iter().all(Option::is_none));
        // The team view shows the truth even for remembered nodes.
        assert_eq!(
            bar_layout(
                0.5,
                remembered(40.0),
                false,
                MemoryDisplay::Remembered,
                80.0
            ),
            plain
        );
        let in_view = Some(NodeFog {
            state: FogState::InView,
            remembered: None,
            seen: None,
        });
        assert_eq!(
            bar_layout(0.5, in_view, true, MemoryDisplay::Remembered, 80.0),
            plain
        );
    }

    #[test]
    fn remembered_bars_show_memory_hollow_over_the_truth() {
        // Remembers 60 of 80, truly 20 left.
        let l = bar_layout(
            0.25,
            remembered(60.0),
            true,
            MemoryDisplay::Remembered,
            80.0,
        );
        assert_eq!(l[2].unwrap().to, 0.75, "hollow at the remembered value");
        assert!(l[3].unwrap().to < 0.75 && l[3].unwrap().from > 0.0);
        assert_eq!(l[1].unwrap().to, 0.25, "thin true bar");
        assert_eq!(l[1].unwrap().h, THIN_H);
        assert!(l[4].is_none());
        let d = bar_layout(
            0.25,
            remembered(60.0),
            true,
            MemoryDisplay::Difference,
            80.0,
        );
        assert!(d[1].is_none());
        let gap = d[4].unwrap();
        assert_eq!((gap.from, gap.to), (0.25, 0.75));
        let t = bar_layout(0.25, remembered(60.0), true, MemoryDisplay::True, 80.0);
        assert_eq!(t, bar_layout(0.25, None, false, MemoryDisplay::True, 80.0));
        // Remembered empty: no inner quad to hollow out.
        let e = bar_layout(0.25, remembered(0.0), true, MemoryDisplay::Remembered, 80.0);
        assert!(e[3].is_none());
    }

    #[test]
    fn never_seen_nodes_hide_their_bar() {
        let never = Some(NodeFog {
            state: FogState::Never,
            remembered: None,
            seen: None,
        });
        assert_eq!(
            bar_layout(0.5, never, true, MemoryDisplay::Remembered, 80.0),
            [None; 5]
        );
    }
}
