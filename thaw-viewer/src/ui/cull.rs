//! Keep world text out from under the HUD and on screen: a world label (a
//! zone marker, an actor's role marker, an edge marker's name) whose screen
//! box meets a panel, or runs past the frame's edge, is hidden until
//! the panel moves or the label comes clear. No world label ever draws
//! partly off screen; a zone off the frame is named by its edge marker.
//!
//! Only the label's own `Visibility` is touched. The systems that place
//! labels drive their parents (a marker root, a zone), so the two never
//! fight over one component.

use bevy::prelude::*;
use bevy::text::TextLayoutInfo;
use bevy::window::PrimaryWindow;

use super::widgets::GlassDecor;

/// A label this system hid.
#[derive(Component)]
pub struct HiddenUnderHud;

/// Extra room around a panel, in window pixels.
const MARGIN: f32 = 6.0;
/// How far inside the frame's edge a world label must stay.
pub const SCREEN_INSET: f32 = 4.0;
/// The art zone markers keep a wider safe inset (art bible 9).
pub const MARKER_INSET: f32 = 28.0;

/// A world label's box on screen, in window pixels (y down), from where
/// its anchor point projects, its laid-out size and its anchor.
pub fn label_rect(at: Vec2, size: Vec2, anchor: Vec2) -> Rect {
    let center = Vec2::new(at.x - anchor.x * size.x, at.y + anchor.y * size.y);
    Rect::from_center_size(center, size)
}

#[allow(clippy::type_complexity)]
pub fn cull_world_text(
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))] briefing: (
        Option<Res<crate::expedition::Expedition>>,
        Option<Res<super::screens::Screen>>,
        Option<Res<crate::seat::SeatRes>>,
    ),
    mut commands: Commands,
    window: Single<&Window, With<PrimaryWindow>>,
    cameras: Query<(&Camera, &GlobalTransform), With<Camera2d>>,
    panels: Query<
        (&ComputedNode, &UiGlobalTransform, &InheritedVisibility),
        Or<(With<GlassDecor>, With<crate::seat::controls::Blocks>)>,
    >,
    nameless: Query<&ChildOf, (With<HiddenUnderHud>, With<crate::map::ZoneMark>)>,
    mut labels: Query<
        (
            Entity,
            &ChildOf,
            &GlobalTransform,
            &TextLayoutInfo,
            Option<&bevy::sprite::Anchor>,
            &mut Visibility,
            Has<HiddenUnderHud>,
            Has<crate::map::ZoneMark>,
            Option<&mut crate::map::ZoneNudge>,
        ),
        With<Text2d>,
    >,
) {
    let Some((camera, camera_at)) = cameras.iter().find(|(c, _)| c.is_active) else {
        return;
    };
    let scale = window.scale_factor().max(0.1);
    let rects: Vec<Rect> = panels
        .iter()
        .filter(|(_, _, v)| v.get())
        .map(|(node, at, _)| {
            let size = node.size() / scale;
            let center = at.translation / scale;
            Rect::from_center_size(center, size + Vec2::splat(2.0 * MARGIN))
        })
        .collect();
    let screen = Rect::new(0.0, 0.0, window.width(), window.height());
    for (entity, parent, at, layout, anchor, mut vis, hidden, zone, mut nudge) in &mut labels {
        let inset = if zone && crate::palette::art() {
            MARKER_INSET
        } else {
            SCREEN_INSET
        };
        let frame = screen.inflate(-inset);
        let Ok(p) = camera.world_to_viewport(camera_at, at.translation()) else {
            continue;
        };
        let size = layout.size / scale;
        let mut label = label_rect(p, size, anchor.map_or(Vec2::ZERO, |a| a.0));
        // A zone marker keeps 28 px clear of a panel, like the frame edge.
        let clear = if zone && crate::palette::art() {
            MARKER_INSET - MARGIN
        } else {
            0.0
        };
        // A zone marker just above a panel (the scrubber, the team channel)
        // lifts up to 48 px to clear it rather than disappear.
        if let Some(nudge) = nudge.as_mut() {
            let lifted = nudge.0;
            let base = Rect::from_corners(
                label.min + Vec2::new(0.0, lifted),
                label.max + Vec2::new(0.0, lifted),
            );
            let lift = rects
                .iter()
                .map(|r| r.inflate(clear))
                .filter(|r| !r.intersect(base).is_empty() && r.min.y > base.center().y)
                .map(|r| base.max.y - r.min.y)
                .fold(0.0f32, f32::max);
            let moved = Rect::from_corners(
                base.min - Vec2::new(0.0, lift),
                base.max - Vec2::new(0.0, lift),
            );
            let fits = lift <= 48.0
                && frame.union(moved) == frame
                && !rects
                    .iter()
                    .any(|r| !r.inflate(clear).intersect(moved).is_empty());
            let want = if fits { lift } else { 0.0 };
            if nudge.0 != want {
                nudge.0 = want;
            }
            label = if fits { moved } else { base };
        }
        let off_screen = size.min_element() > 0.0 && frame.union(label) != frame;
        // What a site's name is followed by means nothing without the name.
        let orphan = !zone && nameless.iter().any(|name| name.parent() == parent.parent());
        let covered = off_screen
            || orphan
            || rects
                .iter()
                .any(|r| !r.inflate(clear).intersect(label).is_empty());
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        let covered = covered
            || (briefing.0.is_some()
                && (briefing.1.as_deref() != Some(&super::screens::Screen::Play)
                    || briefing.2.as_deref().is_some_and(|seat| seat.end.is_some())));
        if covered {
            if *vis != Visibility::Hidden {
                *vis = Visibility::Hidden;
                commands.entity(entity).insert(HiddenUnderHud);
            }
        } else if hidden {
            *vis = Visibility::Inherited;
            commands.entity(entity).remove::<HiddenUnderHud>();
        }
    }
}
