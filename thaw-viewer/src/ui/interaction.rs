//! Pointer state shared by the HUD's controls. Keep press-on-down behavior
//! while Bevy's headless button supplies accessibility.

use bevy::input::{ButtonState, keyboard::KeyboardInput};
use bevy::input_focus::{FocusedInput, InputFocusSystems};
use bevy::picking::{Pickable, PickingSystems, events::*, hover::Hovered};
use bevy::prelude::*;
use bevy::ui::{FocusPolicy, InteractionDisabled, Pressed};
use bevy::ui_widgets::Activate;

#[derive(Component, Default, Clone, Copy, Debug, PartialEq, Eq)]
#[require(Hovered)]
pub enum UiInteraction {
    #[default]
    None,
    Hovered,
    Pressed,
}

#[derive(Component)]
#[require(bevy::ui_widgets::Button, UiInteraction)]
pub struct ControlButton;

// A down edge is an action, even if its matching up arrives before sampling.
#[derive(Component)]
struct PendingActivation;

#[derive(Resource, Default)]
pub(crate) struct ConsumedControlKeys(Vec<KeyCode>);

impl ConsumedControlKeys {
    pub(crate) fn contains(&self, key: KeyCode) -> bool {
        self.0.contains(&key)
    }
}

pub struct InteractionPlugin;

impl Plugin for InteractionPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<ConsumedControlKeys>()
            .add_observer(activate)
            .add_observer(focused_key)
            .add_observer(press)
            .add_observer(release)
            .add_observer(cancel)
            .add_observer(drag_end)
            .add_systems(PreUpdate, copy_focus_policy.before(PickingSystems::Backend))
            .add_systems(
                PreUpdate,
                update_state
                    .after(PickingSystems::Last)
                    .after(InputFocusSystems::Dispatch)
                    .before(bevy::ui::UiSystems::Focus),
            )
            .add_systems(Last, clear_consumed_keys);
    }
}

fn clear_consumed_keys(mut keys: ResMut<ConsumedControlKeys>) {
    keys.0.clear();
}

fn can_activate(disabled: bool, visibility: Option<&InheritedVisibility>) -> bool {
    !disabled && visibility.is_none_or(|visibility| visibility.get())
}

fn activate(
    event: On<Activate>,
    controls: Query<(Has<InteractionDisabled>, Option<&InheritedVisibility>), With<ControlButton>>,
    mut commands: Commands,
) {
    if let Ok((disabled, visibility)) = controls.get(event.entity)
        && can_activate(disabled, visibility)
    {
        commands.entity(event.entity).insert(PendingActivation);
    }
}

fn focused_key(
    mut event: On<FocusedInput<KeyboardInput>>,
    controls: Query<(Has<InteractionDisabled>, Option<&InheritedVisibility>), With<ControlButton>>,
    desk: Option<Res<crate::seat::controls::SeatDesk>>,
    mut consumed: ResMut<ConsumedControlKeys>,
    mut keys: Option<ResMut<ButtonInput<KeyCode>>>,
    mut commands: Commands,
) {
    // The composer owns all keyboard input while it is open.
    if desk.is_some_and(|desk| desk.mode == crate::seat::desk::Mode::Compose) {
        return;
    }
    let input = &event.input;
    if !input.repeat
        && input.state == ButtonState::Pressed
        && matches!(input.key_code, KeyCode::Enter | KeyCode::Space)
        && controls
            .get(event.focused_entity)
            .is_ok_and(|(disabled, visibility)| can_activate(disabled, visibility))
    {
        consumed.0.push(input.key_code);
        if let Some(keys) = keys.as_mut() {
            keys.clear_just_pressed(input.key_code);
        }
        event.propagate(false);
        commands.trigger(Activate {
            entity: event.focused_entity,
        });
    }
}

// Decoration nodes previously passed pointer focus through to their parent.
// The picking backend uses Pickable instead of FocusPolicy.
fn copy_focus_policy(
    mut commands: Commands,
    nodes: Query<(Entity, &FocusPolicy), Changed<FocusPolicy>>,
) {
    for (entity, policy) in &nodes {
        commands.entity(entity).insert(Pickable {
            should_block_lower: *policy == FocusPolicy::Block,
            is_hoverable: true,
        });
    }
}

type PointerControls<'w, 's> = Query<
    'w,
    's,
    (
        &'static Hovered,
        Has<InteractionDisabled>,
        Option<&'static InheritedVisibility>,
    ),
    With<UiInteraction>,
>;

fn press(mut event: On<PointerPress>, controls: PointerControls, mut commands: Commands) {
    if let Ok((hovered, disabled, visibility)) = controls.get(event.entity) {
        event.propagate(false);
        if event.button == bevy::picking::pointer::PointerButton::Primary
            && hovered.get()
            && can_activate(disabled, visibility)
        {
            commands
                .entity(event.entity)
                .insert((Pressed, PendingActivation));
        }
    }
}

fn release(
    mut event: On<PointerRelease>,
    controls: Query<(), With<UiInteraction>>,
    mut commands: Commands,
) {
    if controls.contains(event.entity) {
        event.propagate(false);
        if event.button == bevy::picking::pointer::PointerButton::Primary {
            commands.entity(event.entity).remove::<Pressed>();
        }
    }
}

fn cancel(
    event: On<PointerCancel>,
    controls: Query<(), With<UiInteraction>>,
    mut commands: Commands,
) {
    if controls.contains(event.entity) {
        commands
            .entity(event.entity)
            .remove::<(Pressed, PendingActivation)>();
    }
}

fn drag_end(
    event: On<PointerDragEnd>,
    controls: Query<(), With<UiInteraction>>,
    mut commands: Commands,
) {
    if event.button == bevy::picking::pointer::PointerButton::Primary
        && controls.contains(event.entity)
    {
        commands.entity(event.entity).remove::<Pressed>();
    }
}

#[allow(clippy::type_complexity)]
fn update_state(
    mut commands: Commands,
    mut controls: Query<(
        Entity,
        &mut UiInteraction,
        &Hovered,
        Has<Pressed>,
        Has<PendingActivation>,
        Has<InteractionDisabled>,
        Option<&InheritedVisibility>,
    )>,
) {
    for (entity, mut state, hovered, pressed, pending, disabled, visibility) in &mut controls {
        let enabled = can_activate(disabled, visibility);
        if pending {
            commands.entity(entity).remove::<PendingActivation>();
        }
        let next = if enabled && (pending || hovered.get() && pressed) {
            UiInteraction::Pressed
        } else if enabled && hovered.get() {
            UiInteraction::Hovered
        } else {
            if pressed {
                commands.entity(entity).remove::<Pressed>();
            }
            UiInteraction::None
        };
        state.set_if_neq(next);
        if pending && enabled {
            // A release/new-down batch can leave the sampled state unchanged.
            state.set_changed();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::ecs::system::RunSystemOnce;
    use bevy::picking::backend::HitData;
    use bevy::picking::pointer::{Location, PointerButton, PointerId};

    #[derive(Resource, Default)]
    struct Actions(usize);

    fn dispatch_actions(
        controls: Query<&UiInteraction, Changed<UiInteraction>>,
        mut actions: ResMut<Actions>,
    ) {
        actions.0 += controls
            .iter()
            .filter(|state| **state == UiInteraction::Pressed)
            .count();
    }

    fn action_app() -> (App, Entity) {
        let mut app = App::new();
        app.add_plugins(InteractionPlugin)
            .init_resource::<Actions>()
            .init_resource::<ButtonInput<KeyCode>>()
            .add_systems(Update, dispatch_actions);
        let entity = app.world_mut().spawn((ControlButton, Hovered(true))).id();
        app.update();
        (app, entity)
    }

    fn press_button(app: &mut App, entity: Entity, button: PointerButton) {
        app.world_mut().trigger(PointerPress {
            entity,
            pointer: pointer(),
            button,
            hit: HitData::new(Entity::PLACEHOLDER, 0.0, None, None),
            count: 1,
        });
    }

    fn release_button(app: &mut App, entity: Entity) {
        app.world_mut().trigger(PointerRelease {
            entity,
            pointer: pointer(),
            button: PointerButton::Primary,
            hit: HitData::new(Entity::PLACEHOLDER, 0.0, None, None),
        });
    }

    #[test]
    fn batched_pointer_edges_dispatch_each_new_primary_down_once() {
        let (mut app, entity) = action_app();
        // Both edges arrive before any UI system or action consumer runs.
        press_button(&mut app, entity, PointerButton::Primary);
        release_button(&mut app, entity);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 1);
        assert!(!app.world().entity(entity).contains::<Pressed>());
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 1);

        press_button(&mut app, entity, PointerButton::Primary);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 2);
        // A fresh down must dispatch even if the sampled state stays Pressed.
        release_button(&mut app, entity);
        press_button(&mut app, entity, PointerButton::Primary);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 3);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 3);
    }

    #[test]
    fn secondary_cancel_hidden_and_disabled_controls_do_not_dispatch() {
        let (mut app, entity) = action_app();
        press_button(&mut app, entity, PointerButton::Secondary);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
        app.world_mut().entity_mut(entity).insert(Hovered(false));
        press_button(&mut app, entity, PointerButton::Primary);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
        app.world_mut().entity_mut(entity).insert(Hovered(true));
        press_button(&mut app, entity, PointerButton::Primary);
        app.world_mut().trigger(PointerCancel {
            entity,
            pointer: pointer(),
            hit: HitData::new(Entity::PLACEHOLDER, 0.0, None, None),
        });
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
        assert!(!app.world().entity(entity).contains::<Pressed>());
        app.world_mut()
            .entity_mut(entity)
            .insert(InteractionDisabled);
        press_button(&mut app, entity, PointerButton::Primary);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
        app.world_mut()
            .entity_mut(entity)
            .remove::<InteractionDisabled>()
            .insert(InheritedVisibility::HIDDEN);
        press_button(&mut app, entity, PointerButton::Primary);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
        app.world_mut()
            .entity_mut(entity)
            .remove::<InheritedVisibility>();
        // Becoming hidden after accepting a down also blocks its action.
        press_button(&mut app, entity, PointerButton::Primary);
        app.world_mut()
            .entity_mut(entity)
            .insert(InheritedVisibility::HIDDEN);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
        assert!(!app.world().entity(entity).contains::<Pressed>());
    }

    fn keyboard(key_code: KeyCode, repeat: bool) -> KeyboardInput {
        KeyboardInput {
            key_code,
            logical_key: bevy::input::keyboard::Key::Unidentified(
                bevy::input::keyboard::NativeKey::Unidentified,
            ),
            state: ButtonState::Pressed,
            text: None,
            repeat,
            window: Entity::PLACEHOLDER,
        }
    }

    fn focused_input(app: &mut App, entity: Entity, key: KeyCode, repeat: bool) {
        app.world_mut().trigger(FocusedInput::new(
            entity,
            keyboard(key, repeat),
            Entity::PLACEHOLDER,
        ));
    }

    #[test]
    fn focused_keys_and_activate_dispatch_without_hover_and_consume_shortcuts() {
        let (mut app, entity) = action_app();
        app.world_mut().entity_mut(entity).insert(Hovered(false));
        for (i, key) in [KeyCode::Enter, KeyCode::Space].into_iter().enumerate() {
            app.world_mut()
                .resource_mut::<ButtonInput<KeyCode>>()
                .press(key);
            focused_input(&mut app, entity, key, false);
            assert!(app.world().resource::<ConsumedControlKeys>().contains(key));
            assert!(
                !app.world()
                    .resource::<ButtonInput<KeyCode>>()
                    .just_pressed(key)
            );
            app.update();
            assert_eq!(app.world().resource::<Actions>().0, i + 1);
            app.update();
            assert_eq!(app.world().resource::<Actions>().0, i + 1);
        }
        focused_input(&mut app, entity, KeyCode::Enter, true);
        focused_input(&mut app, entity, KeyCode::KeyA, false);
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 2);
        app.world_mut().trigger(Activate { entity });
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 3);
        app.world_mut()
            .entity_mut(entity)
            .insert(InteractionDisabled);
        focused_input(&mut app, entity, KeyCode::Enter, false);
        app.world_mut().trigger(Activate { entity });
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 3);
        app.world_mut()
            .entity_mut(entity)
            .remove::<InteractionDisabled>()
            .insert(InheritedVisibility::HIDDEN);
        focused_input(&mut app, entity, KeyCode::Enter, false);
        app.world_mut().trigger(Activate { entity });
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 3);
    }

    #[test]
    fn composer_keeps_focused_enter_and_space() {
        let (mut app, entity) = action_app();
        let mut desk = crate::seat::controls::SeatDesk::default();
        desk.mode = crate::seat::desk::Mode::Compose;
        app.insert_resource(desk);
        for key in [KeyCode::Enter, KeyCode::Space] {
            app.world_mut()
                .resource_mut::<ButtonInput<KeyCode>>()
                .press(key);
            focused_input(&mut app, entity, key, false);
            assert!(!app.world().resource::<ConsumedControlKeys>().contains(key));
            assert!(
                app.world()
                    .resource::<ButtonInput<KeyCode>>()
                    .just_pressed(key)
            );
        }
        app.update();
        assert_eq!(app.world().resource::<Actions>().0, 0);
    }

    #[test]
    fn focused_activation_stops_bubbling_only_when_accepted() {
        let (mut app, entity) = action_app();
        let parent = app.world_mut().spawn(Window::default()).id();
        app.world_mut().entity_mut(entity).insert(ChildOf(parent));
        app.world_mut().flush();
        app.update();
        let mut accepted = FocusedInput::new(entity, keyboard(KeyCode::Enter, false), parent);
        app.world_mut().trigger_ref(&mut accepted);
        assert_eq!(accepted.focused_entity, entity);
        app.world_mut()
            .entity_mut(entity)
            .insert(InteractionDisabled);
        let mut disabled = FocusedInput::new(entity, keyboard(KeyCode::Enter, false), parent);
        app.world_mut().trigger_ref(&mut disabled);
        assert_eq!(disabled.focused_entity, parent);
    }

    fn pointer() -> Pointer {
        Pointer::new(
            PointerId::Mouse,
            Location {
                target: bevy::camera::NormalizedRenderTarget::Image(
                    bevy::camera::ImageRenderTarget {
                        handle: Handle::default(),
                        scale_factor: bevy::window::WindowResolution::default().scale_factor(),
                    },
                ),
                position: Vec2::ZERO,
            },
        )
    }

    #[test]
    fn primary_press_release_and_cancel_keep_press_on_down() {
        let mut app = App::new();
        app.add_plugins(InteractionPlugin);
        let entity = app
            .world_mut()
            .spawn((UiInteraction::None, Hovered(true)))
            .id();
        let hit = HitData::new(Entity::PLACEHOLDER, 0.0, None, None);
        app.world_mut().trigger(PointerPress {
            entity,
            pointer: pointer(),
            button: PointerButton::Primary,
            hit: hit.clone(),
            count: 1,
        });
        app.world_mut().flush();
        app.world_mut().run_system_once(update_state).unwrap();
        assert_eq!(
            *app.world().get::<UiInteraction>(entity).unwrap(),
            UiInteraction::Pressed
        );
        app.world_mut().trigger(PointerRelease {
            entity,
            pointer: pointer(),
            button: PointerButton::Primary,
            hit: hit.clone(),
        });
        app.world_mut().flush();
        app.world_mut().run_system_once(update_state).unwrap();
        assert_eq!(
            *app.world().get::<UiInteraction>(entity).unwrap(),
            UiInteraction::Hovered
        );
        app.world_mut().trigger(PointerPress {
            entity,
            pointer: pointer(),
            button: PointerButton::Secondary,
            hit: hit.clone(),
            count: 1,
        });
        app.world_mut().flush();
        assert!(!app.world().entity(entity).contains::<Pressed>());
        app.world_mut().trigger(PointerPress {
            entity,
            pointer: pointer(),
            button: PointerButton::Primary,
            hit: hit.clone(),
            count: 1,
        });
        app.world_mut().trigger(PointerCancel {
            entity,
            pointer: pointer(),
            hit,
        });
        app.world_mut().flush();
        assert!(!app.world().entity(entity).contains::<Pressed>());
    }

    #[test]
    fn leaving_or_hiding_a_pressed_control_clears_it() {
        let mut world = World::new();
        let left = world
            .spawn((UiInteraction::Pressed, Hovered(false), Pressed))
            .id();
        let hidden = world
            .spawn((
                UiInteraction::Pressed,
                Hovered(true),
                Pressed,
                InheritedVisibility::HIDDEN,
            ))
            .id();
        world.run_system_once(update_state).unwrap();
        for entity in [left, hidden] {
            assert_eq!(
                *world.get::<UiInteraction>(entity).unwrap(),
                UiInteraction::None
            );
            assert!(!world.entity(entity).contains::<Pressed>());
        }
    }
}
