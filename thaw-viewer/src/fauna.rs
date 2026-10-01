//! Fauna and built structures. Both come and go during an episode, so each
//! has a fixed pool of markers, built with the views and filled from the
//! frame at the playhead every update; unused markers hide.
//!
//! Shapes tell the kinds apart without color: grazers are small discs,
//! stalkers triangles, leviathans a large ring around the zone they hold.
//! Field stations are squares, comm relays diamonds, each with a health bar.

use bevy::prelude::*;
use bevy::sprite::Anchor;

use crate::art::registry::Registry;
use crate::camera::Grows;
use crate::focus::Layers;
use crate::live::ViewState;
use crate::map::label_font;
use crate::overlay_fog::FogView;
use crate::palette;
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::view::ScreenScaled;

/// Most fauna drawn at once. The sim caps leviathans at two per episode
/// and spawns grazers in packs of a few per zone.
pub const FAUNA_POOL: usize = 48;
pub const STRUCTURE_POOL: usize = 16;

const KINDS: [&str; 3] = ["grazer", "stalker", "leviathan"];
pub const LEVIATHAN_RING: f32 = 25.0;
const STRUCTURE_BAR: f32 = 16.0;

#[derive(Component)]
struct FaunaSlot(usize);

/// The shapes of one kind inside a fauna marker.
#[derive(Component)]
struct FaunaShape(&'static str);

#[derive(Component)]
struct FaunaLabel(usize);

#[derive(Component)]
struct StructureSlot(usize);

#[derive(Component, Clone, Copy, PartialEq)]
enum StructurePart {
    Station,
    Relay,
    BarFill,
}

pub struct FaunaPlugin;

impl Plugin for FaunaPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(ViewState::Ready), spawn_pools)
            .add_systems(
                Update,
                (update_fauna, update_structures).run_if(in_state(ViewState::Ready)),
            );
    }
}

/// What a fauna label says: leviathans always, stalkers when they are
/// after someone, grazers never.
pub fn fauna_label(kind: &str, state: &str) -> String {
    match (kind, state) {
        ("leviathan", _) => "leviathan".to_string(),
        ("stalker", "hunting" | "attacking" | "alert") => format!("stalker {state}"),
        ("stalker", _) => "stalker".to_string(),
        _ => String::new(),
    }
}

fn spawn_pools(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let disc = meshes.add(Circle::new(1.0));
    let triangle = meshes.add(RegularPolygon::new(1.0, 3));
    let ring = meshes.add(Annulus::new(LEVIATHAN_RING - 3.0, LEVIATHAN_RING));
    let square = meshes.add(Rectangle::new(1.0, 1.0));
    let dark = materials.add(palette::BACKGROUND);
    let color = palette::fauna_color;
    let grazer = materials.add(color("grazer"));
    let stalker = materials.add(color("stalker"));
    let leviathan = materials.add(color("leviathan"));
    let leviathan_haze = materials.add(color("leviathan").with_alpha(0.14));
    let structure = materials.add(palette::STRUCTURE);
    let track = materials.add(palette::TRACK);
    let bar = materials.add(palette::health_color(1.0));

    for slot in 0..FAUNA_POOL {
        commands
            .spawn((
                scope.clone(),
                FaunaSlot(slot),
                Transform::from_xyz(0.0, 0.0, 15.0),
                Visibility::Hidden,
                ScreenScaled,
                Grows,
            ))
            .with_children(|p| {
                p.spawn((
                    FaunaShape("grazer"),
                    Transform::default(),
                    Visibility::Hidden,
                    children![
                        (
                            Mesh2d(disc.clone()),
                            MeshMaterial2d(dark.clone()),
                            Transform::from_xyz(0.0, 0.0, 0.0).with_scale(Vec3::splat(7.0)),
                        ),
                        (
                            Mesh2d(disc.clone()),
                            MeshMaterial2d(grazer.clone()),
                            Transform::from_xyz(0.0, 0.0, 0.1).with_scale(Vec3::splat(5.0)),
                        ),
                    ],
                ));
                p.spawn((
                    FaunaShape("stalker"),
                    Transform::default(),
                    Visibility::Hidden,
                    children![
                        (
                            Mesh2d(triangle.clone()),
                            MeshMaterial2d(dark.clone()),
                            Transform::from_xyz(0.0, 0.0, 0.0).with_scale(Vec3::splat(11.0)),
                        ),
                        (
                            Mesh2d(triangle.clone()),
                            MeshMaterial2d(stalker.clone()),
                            Transform::from_xyz(0.0, 0.0, 0.1).with_scale(Vec3::splat(8.0)),
                        ),
                    ],
                ));
                p.spawn((
                    FaunaShape("leviathan"),
                    Transform::default(),
                    Visibility::Hidden,
                    children![
                        (
                            Mesh2d(disc.clone()),
                            MeshMaterial2d(leviathan_haze.clone()),
                            Transform::from_xyz(0.0, 0.0, -0.1)
                                .with_scale(Vec3::splat(LEVIATHAN_RING + 6.0)),
                        ),
                        (
                            Mesh2d(ring.clone()),
                            MeshMaterial2d(leviathan.clone()),
                            Transform::from_xyz(0.0, 0.0, 0.1),
                        ),
                    ],
                ));
                p.spawn((
                    FaunaLabel(slot),
                    Text2d::new(""),
                    label_font(10.0),
                    TextColor(palette::TEXT),
                    TextBackgroundColor(palette::BACKGROUND.with_alpha(0.8)),
                    Anchor::CENTER_LEFT,
                    Transform::from_xyz(9.0, 0.0, 0.3),
                ));
            });
    }

    for slot in 0..STRUCTURE_POOL {
        commands.spawn((
            scope.clone(),
            StructureSlot(slot),
            Transform::from_xyz(0.0, 0.0, 12.0),
            Visibility::Hidden,
            ScreenScaled,
            Grows,
            children![
                (
                    StructurePart::Station,
                    Mesh2d(square.clone()),
                    MeshMaterial2d(structure.clone()),
                    Transform::from_xyz(0.0, 0.0, 0.1).with_scale(Vec3::splat(11.0)),
                ),
                (
                    StructurePart::Relay,
                    Mesh2d(square.clone()),
                    MeshMaterial2d(structure.clone()),
                    Transform::from_xyz(0.0, 0.0, 0.1)
                        .with_rotation(Quat::from_rotation_z(std::f32::consts::FRAC_PI_4))
                        .with_scale(Vec3::splat(10.0)),
                ),
                (
                    Mesh2d(square.clone()),
                    MeshMaterial2d(track.clone()),
                    Transform::from_xyz(0.0, -11.0, 0.1).with_scale(Vec3::new(
                        STRUCTURE_BAR,
                        3.0,
                        1.0
                    )),
                ),
                (
                    StructurePart::BarFill,
                    Mesh2d(square.clone()),
                    MeshMaterial2d(bar.clone()),
                    Transform::from_xyz(0.0, -11.0, 0.2).with_scale(Vec3::new(
                        STRUCTURE_BAR,
                        3.0,
                        1.0
                    )),
                ),
            ],
        ));
    }
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn update_fauna(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    registry: Option<Res<Registry>>,
    mut roots: Query<
        (&FaunaSlot, &mut Transform, &mut Visibility),
        (Without<FaunaShape>, Without<FaunaLabel>),
    >,
    mut shapes: Query<
        (&FaunaShape, &ChildOf, &mut Transform, &mut Visibility),
        (Without<FaunaSlot>, Without<FaunaLabel>),
    >,
    mut labels: Query<
        (
            &FaunaLabel,
            &mut Text2d,
            &mut TextColor,
            &mut Transform,
            &mut Anchor,
        ),
        (Without<FaunaSlot>, Without<FaunaShape>),
    >,
) {
    // Fog hook: in a focused fog view, fauna out of the scientist's view
    // are not drawn (they are not in its observation).
    let fauna: Vec<_> = replay
        .fauna_at(pb.tick)
        .into_iter()
        .filter(|(f, _)| !fog.fauna_hidden(f.id))
        .collect();
    let pulse = pb.pulse(4.0, 0.06);
    for (slot, mut t, mut vis) in &mut roots {
        let target = match fauna.get(slot.0) {
            Some((_, pos)) => {
                t.translation.x = pos.x;
                t.translation.y = pos.y;
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
    for (shape, parent, mut t, mut vis) in &mut shapes {
        let Ok((slot, _, _)) = roots.get(parent.parent()) else {
            continue;
        };
        // Art theme: a kind with art is drawn by `art/beasts.rs`.
        let drawn_by_art = fauna.get(slot.0).is_some_and(|(f, _)| {
            registry
                .as_ref()
                .is_some_and(|r| crate::art::beasts::has_art(r, &f.kind))
        });
        let kind = fauna.get(slot.0).map(|(f, _)| shape_kind(&f.kind));
        let target = if kind == Some(shape.0) && !drawn_by_art {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != target {
            *vis = target;
        }
        let hot = fauna
            .get(slot.0)
            .is_some_and(|(f, _)| matches!(f.state.as_str(), "hunting" | "attacking"));
        let scale = if shape.0 == "leviathan" || hot {
            pulse
        } else {
            1.0
        };
        t.scale = Vec3::splat(scale);
    }
    // Art theme: the labels are analysis marks.
    let labels_on = crate::art::analysis_shown(&layers);
    for (label, mut text, mut color, mut t, mut anchor) in &mut labels {
        let (value, c) = match fauna.get(label.0).filter(|_| labels_on) {
            Some((f, _)) => (
                fauna_label(&f.kind, &f.state),
                palette::fauna_color(&f.kind),
            ),
            None => (String::new(), palette::TEXT),
        };
        // A leviathan sits on its zone, whose name is below and nodes to
        // the right, so its label goes above the ring.
        let leviathan = fauna
            .get(label.0)
            .is_some_and(|(f, _)| f.kind == "leviathan");
        let (at, a) = if leviathan {
            (Vec2::new(0.0, LEVIATHAN_RING + 3.0), Anchor::BOTTOM_CENTER)
        } else {
            (Vec2::new(9.0, 0.0), Anchor::CENTER_LEFT)
        };
        if t.translation.truncate() != at {
            t.translation.x = at.x;
            t.translation.y = at.y;
        }
        if *anchor != a {
            *anchor = a;
        }
        if text.0 != value {
            text.0 = value;
        }
        if color.0 != c {
            color.0 = c;
        }
    }
}

#[allow(clippy::type_complexity)]
fn update_structures(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    mut roots: Query<
        (&StructureSlot, &Children, &mut Transform, &mut Visibility),
        Without<StructurePart>,
    >,
    mut parts: Query<(&StructurePart, &mut Transform, &mut Visibility), Without<StructureSlot>>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    for (slot, children, mut t, mut vis) in &mut roots {
        let Some(s) = frame.structures.get(slot.0) else {
            if *vis != Visibility::Hidden {
                *vis = Visibility::Hidden;
            }
            continue;
        };
        t.translation.x = s.x;
        t.translation.y = s.y;
        *vis = Visibility::Inherited;
        let relay = s.kind.contains("relay");
        let hp = s.hp.clamp(0.0, 1.0);
        for child in children.iter() {
            let Ok((part, mut pt, mut pvis)) = parts.get_mut(child) else {
                continue;
            };
            let show = match part {
                StructurePart::Station => !relay,
                StructurePart::Relay => relay,
                StructurePart::BarFill => {
                    pt.scale.x = (STRUCTURE_BAR * hp).max(0.01);
                    pt.translation.x = -STRUCTURE_BAR / 2.0 * (1.0 - hp);
                    true
                }
            };
            let target = if show {
                Visibility::Inherited
            } else {
                Visibility::Hidden
            };
            if *pvis != target {
                *pvis = target;
            }
        }
    }
}

/// The shape a fauna kind draws with: its own, or for an unknown kind from
/// a newer sim, the plainest one. This is the art registry's fallback for
/// fauna until ART-5 adds their sprites.
pub fn shape_kind(kind: &str) -> &'static str {
    KINDS
        .iter()
        .copied()
        .find(|k| *k == kind)
        .unwrap_or("grazer")
}

#[cfg(test)]
mod tests {
    #[test]
    fn an_unknown_fauna_kind_falls_back_to_the_plainest_shape() {
        assert_eq!(super::shape_kind("stalker"), "stalker");
        assert_eq!(super::shape_kind("wyrm"), "grazer");
    }

    use super::fauna_label;

    #[test]
    fn labels_name_the_dangerous_ones() {
        assert_eq!(fauna_label("grazer", "hunting"), "");
        assert_eq!(fauna_label("stalker", "lurking"), "stalker");
        assert_eq!(fauna_label("stalker", "hunting"), "stalker hunting");
        assert_eq!(fauna_label("leviathan", "patrolling"), "leviathan");
    }
}
