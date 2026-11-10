//! The game HUD's design system, shared by the seat and the spectator
//! views:
//!
//! - `tokens`: the type scale, spacing, radii, frame insets, palette slots
//!   and motion timings a skin sets.
//! - `assets`: the one font resource (the body face also replaces Bevy's
//!   default font in the art theme), the icon grid and the 9-slice frames,
//!   built from `art-src/ui/` by `tools/viewer/build_atlas.py`.
//! - `widgets`: glass panels, buttons, hexagon command keys, reserve
//!   gauges, segmented bars, cargo pips, meters, stat chips and tooltips.
//! - `shapes`: the SDF `UiMaterial` that draws gauges, the turn ring and
//!   hexagons.
//! - `tween`: slides, fades, pops, count-ups and pulses on `Time`.
//! - `minimap`: a fog-honest minimap built from the seat model.
//! - `toasts`: the event toast lane, fed by the sound cues' frame diff.
//! - `screens`: the title card, the pause menu and sound settings, and the
//!   replay debrief.
//! - `gallery`: `--ui-gallery`, every HUD state captured in one run.
//! - `words`: the player-facing wording (mission clock, roles, quantity
//!   words).
//!
//! Nothing here reads sim state; callers pass what their view may show.

pub mod assets;
pub mod clock;
pub mod cull;
#[cfg(not(target_arch = "wasm32"))]
pub mod gallery;
pub mod interaction;
pub mod minimap;
pub mod screens;
pub mod shapes;
pub mod toasts;
pub mod tokens;
pub mod tween;
pub mod widgets;
pub mod words;

use bevy::prelude::*;

pub use assets::{Face, Frame, UiArt, UiFonts, UiIcon};
pub use widgets::UiKit;

/// Runs after input and before the views' own HUD updates read widgets.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct UiMotion;

pub struct UiPlugin {
    /// Show the title card first (interactive runs).
    pub title: bool,
    /// `--ui-gallery DIR`.
    pub gallery: Option<String>,
    /// How HUD motion keeps time: live, on a clip's clock, or still.
    pub motion: clock::Motion,
}

impl Plugin for UiPlugin {
    fn build(&self, app: &mut App) {
        #[cfg(not(target_arch = "wasm32"))]
        if let Some(dir) = &self.gallery {
            app.add_plugins(gallery::GalleryPlugin { dir: dir.clone() });
        }
        #[cfg(target_arch = "wasm32")]
        let _ = &self.gallery;
        if crate::palette::art() {
            assets::replace_default_font(app.world_mut());
        }
        shapes::register(app);
        app.add_plugins(interaction::InteractionPlugin);
        app.insert_resource(self.motion)
            .init_resource::<UiFonts>()
            .init_resource::<UiArt>()
            .add_plugins(toasts::ToastPlugin)
            .add_plugins(screens::ScreensPlugin { title: self.title })
            .add_systems(Startup, widgets::spawn_tooltip)
            .add_systems(
                Update,
                (
                    widgets::decorate_glass,
                    tween::run_tweens,
                    tween::run_count_ups,
                    widgets::button_visuals,
                    widgets::hex_key_visuals,
                    widgets::run_meters,
                    widgets::run_gauges,
                    widgets::run_segments,
                    widgets::run_pips,
                    widgets::fit_ui_scale,
                    widgets::run_tooltip,
                )
                    .in_set(UiMotion),
            );
        register_world_label_culling(app);
    }
}

fn register_world_label_culling(app: &mut App) {
    app.add_systems(
        PostUpdate,
        (crate::map::merge_zone_labels, cull::cull_world_text)
            .chain()
            .after(bevy::transform::TransformSystems::Propagate)
            .before(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate)
            .run_if(crate::camera::not_ego),
    );
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::camera::visibility::VisibilityPlugin;
    use bevy::camera::{ComputedCameraValues, RenderTargetInfo};
    use bevy::ecs::schedule::SingleThreadedExecutor;
    use bevy::mesh::skinning::SkinnedMeshInverseBindposes;
    use bevy::text::TextLayoutInfo;
    use bevy::transform::TransformPlugin;
    use bevy::window::PrimaryWindow;

    #[test]
    fn moving_parent_hides_and_restores_label_in_the_same_frame() {
        let mut app = App::new();
        // Register the consumer first so registration order cannot supply
        // the production scheduling dependency by accident.
        register_world_label_culling(&mut app);
        app.init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<SkinnedMeshInverseBindposes>>()
            .add_plugins((TransformPlugin, VisibilityPlugin));
        app.edit_schedule(PostUpdate, |schedule| {
            schedule.set_executor(SingleThreadedExecutor::new());
        });
        app.world_mut().spawn((
            Window {
                resolution: (100, 100).into(),
                ..default()
            },
            PrimaryWindow,
        ));
        app.world_mut().spawn((
            Camera2d,
            Camera {
                computed: ComputedCameraValues {
                    clip_from_view: Mat4::IDENTITY,
                    target_info: Some(RenderTargetInfo {
                        physical_size: UVec2::splat(100),
                        scale_factor: 1.0,
                    }),
                    ..default()
                },
                ..default()
            },
        ));
        let parent = app
            .world_mut()
            .spawn((Transform::default(), Visibility::Inherited))
            .id();
        let label = app
            .world_mut()
            .spawn((
                Text2d::new("Moving label"),
                TextLayoutInfo {
                    size: Vec2::splat(10.0),
                    ..default()
                },
                ChildOf(parent),
            ))
            .id();
        for (x, visible) in [(0.0, true), (2.0, false), (0.0, true), (2.0, false)] {
            app.world_mut()
                .get_mut::<Transform>(parent)
                .unwrap()
                .translation
                .x = x;
            app.update();
            let world = app.world();
            assert_eq!(
                *world.get::<Visibility>(label).unwrap() != Visibility::Hidden,
                visible
            );
            assert_eq!(
                world.get::<InheritedVisibility>(label).unwrap().get(),
                visible
            );
            assert_eq!(world.get::<cull::HiddenUnderHud>(label).is_none(), visible);
        }
    }
}
