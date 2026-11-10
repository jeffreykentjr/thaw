//! Focus (the team or one scientist) and the overlay layer toggles, with
//! their keys. Overlays read these resources; nothing here draws.
//!
//! Keys: 1 to 9 focus scientist 0 to 8, 0 or Escape back to the team; F fog,
//! V memory display, M messages, D decisions, E timeline markers, B timeline
//! background, C comparison (shift+C its next curve), A the map's analysis
//! marks in the art theme (zone rings, node chips and bars, route lengths,
//! the legend; `art/mod.rs`). Clicking a scientist's HUD block focuses it,
//! and clicking it again returns to the team. N, shift+N, `[` and `]` (the
//! timeline markers) are handled in `markers.rs`.

use crate::ui::interaction::UiInteraction;
use bevy::prelude::*;

use crate::live::ViewState;
use crate::replay::ReplayRes;

/// Whose view the overlays show.
#[derive(Resource, Debug, Default, Clone, Copy, PartialEq, Eq)]
pub enum Focus {
    #[default]
    Team,
    Scientist(usize),
}

impl Focus {
    pub fn scientist(self) -> Option<usize> {
        match self {
            Focus::Team => None,
            Focus::Scientist(k) => Some(k),
        }
    }
}

/// What the focused fog view shows for an out-of-view node (V).
#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
pub enum MemoryDisplay {
    #[default]
    Remembered,
    True,
    Difference,
}

impl MemoryDisplay {
    pub fn next(self) -> Self {
        match self {
            MemoryDisplay::Remembered => MemoryDisplay::True,
            MemoryDisplay::True => MemoryDisplay::Difference,
            MemoryDisplay::Difference => MemoryDisplay::Remembered,
        }
    }

    #[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
    pub fn label(self) -> &'static str {
        match self {
            MemoryDisplay::Remembered => "remembered",
            MemoryDisplay::True => "true",
            MemoryDisplay::Difference => "difference",
        }
    }
}

/// The signal behind the timeline's scrub track (B).
#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
pub enum TimelineBackground {
    #[default]
    Integrity,
    /// The lowest buffer fraction over the three lanes: the signal that
    /// moves in an endurance run that holds.
    LowestBuffer,
}

/// One toggle per overlay. All off by default, so the plain view is
/// unchanged until someone asks for a layer.
#[derive(Resource, Debug, Default, Clone, Copy, PartialEq, Eq)]
pub struct Layers {
    pub fog: bool,
    pub memory: MemoryDisplay,
    pub messages: bool,
    pub decisions: bool,
    pub markers: bool,
    pub background: TimelineBackground,
    pub compare: bool,
    /// Art theme: the map's analysis marks, off by default so the map reads
    /// as a world (`art/mod.rs`). The classic theme always shows them.
    pub analysis: bool,
}

/// Layer names for `--layers` and `?layers=`, in the order the legend
/// lists them.
pub const LAYER_NAMES: [&str; 6] = [
    "fog",
    "messages",
    "decisions",
    "markers",
    "compare",
    "analysis",
];

impl Layers {
    /// Parse "fog,messages". Unknown names are returned as the error.
    pub fn parse(list: &str) -> Result<Self, String> {
        let mut layers = Layers::default();
        for name in list.split(',').map(str::trim).filter(|n| !n.is_empty()) {
            match name {
                "fog" => layers.fog = true,
                "messages" => layers.messages = true,
                "decisions" => layers.decisions = true,
                "markers" => layers.markers = true,
                "compare" => layers.compare = true,
                "analysis" => layers.analysis = true,
                "lowest-buffer" => layers.background = TimelineBackground::LowestBuffer,
                other => return Err(format!("unknown layer: {other}")),
            }
        }
        Ok(layers)
    }

    /// The layers that are on, in legend order.
    pub fn on(&self) -> Vec<&'static str> {
        let flags = [
            self.fog,
            self.messages,
            self.decisions,
            self.markers,
            self.compare,
            self.analysis,
        ];
        LAYER_NAMES
            .iter()
            .zip(flags)
            .filter(|(_, on)| *on)
            .map(|(name, _)| *name)
            .collect()
    }

    /// Whether a layer computed in the viewer (tier "derived") is on. Such
    /// layers show the recording's stride.
    pub fn any_derived(&self) -> bool {
        self.fog
    }
}

/// A HUD block that focuses scientist k when clicked.
#[derive(Component, Debug, Clone, Copy)]
pub struct FocusButton(pub usize);

const DIGITS: [(KeyCode, KeyCode); 9] = [
    (KeyCode::Digit1, KeyCode::Numpad1),
    (KeyCode::Digit2, KeyCode::Numpad2),
    (KeyCode::Digit3, KeyCode::Numpad3),
    (KeyCode::Digit4, KeyCode::Numpad4),
    (KeyCode::Digit5, KeyCode::Numpad5),
    (KeyCode::Digit6, KeyCode::Numpad6),
    (KeyCode::Digit7, KeyCode::Numpad7),
    (KeyCode::Digit8, KeyCode::Numpad8),
    (KeyCode::Digit9, KeyCode::Numpad9),
];

/// Apply this frame's key presses to the focus and the layers. A digit for
/// a scientist the episode does not have is ignored.
pub fn apply_keys(
    keys: &ButtonInput<KeyCode>,
    agent_count: usize,
    focus: &mut Focus,
    layers: &mut Layers,
) {
    for (k, (digit, numpad)) in DIGITS.iter().enumerate() {
        if keys.any_just_pressed([*digit, *numpad]) && k < agent_count {
            *focus = Focus::Scientist(k);
        }
    }
    if keys.any_just_pressed([KeyCode::Digit0, KeyCode::Numpad0, KeyCode::Escape]) {
        *focus = Focus::Team;
    }
    if keys.just_pressed(KeyCode::KeyF) {
        layers.fog = !layers.fog;
    }
    if keys.just_pressed(KeyCode::KeyV) {
        layers.memory = layers.memory.next();
    }
    if keys.just_pressed(KeyCode::KeyM) {
        layers.messages = !layers.messages;
    }
    if keys.just_pressed(KeyCode::KeyD) {
        layers.decisions = !layers.decisions;
    }
    if keys.just_pressed(KeyCode::KeyE) {
        layers.markers = !layers.markers;
    }
    if keys.just_pressed(KeyCode::KeyB) {
        layers.background = match layers.background {
            TimelineBackground::Integrity => TimelineBackground::LowestBuffer,
            TimelineBackground::LowestBuffer => TimelineBackground::Integrity,
        };
    }
    // Shift+C picks the next comparison curve (`compare.rs`).
    let shift = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
    if keys.just_pressed(KeyCode::KeyC) && !shift {
        layers.compare = !layers.compare;
    }
    // The classic theme always shows the analysis marks.
    if keys.just_pressed(KeyCode::KeyA) && crate::palette::art() {
        layers.analysis = !layers.analysis;
    }
}

pub struct FocusPlugin {
    pub focus: Focus,
    pub layers: Layers,
}

impl Plugin for FocusPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(self.focus)
            .insert_resource(self.layers)
            .add_systems(
                PreUpdate,
                (focus_keys, focus_clicks)
                    .chain()
                    .in_set(crate::playback::StateWrite::Focus)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

fn focus_keys(
    keys: Res<ButtonInput<KeyCode>>,
    replay: Res<ReplayRes>,
    mut focus: ResMut<Focus>,
    mut layers: ResMut<Layers>,
) {
    // Work on copies so change detection fires only on a real change.
    let (mut f, mut l) = (*focus, *layers);
    apply_keys(&keys, replay.episode.agent_count, &mut f, &mut l);
    if f != *focus {
        *focus = f;
    }
    if l != *layers {
        *layers = l;
    }
}

fn focus_clicks(
    buttons: Query<(&UiInteraction, &FocusButton), Changed<UiInteraction>>,
    mut focus: ResMut<Focus>,
) {
    for (interaction, button) in &buttons {
        if *interaction == UiInteraction::Pressed {
            *focus = if *focus == Focus::Scientist(button.0) {
                Focus::Team
            } else {
                Focus::Scientist(button.0)
            };
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn press(keys: &[KeyCode], agents: usize, focus: &mut Focus, layers: &mut Layers) {
        let mut input = ButtonInput::<KeyCode>::default();
        for k in keys {
            input.press(*k);
        }
        apply_keys(&input, agents, focus, layers);
    }

    #[test]
    fn digits_focus_a_scientist_and_zero_or_escape_return_to_team() {
        let (mut focus, mut layers) = (Focus::default(), Layers::default());
        assert_eq!(focus, Focus::Team);
        press(&[KeyCode::Digit2], 3, &mut focus, &mut layers);
        assert_eq!(focus, Focus::Scientist(1));
        assert_eq!(focus.scientist(), Some(1));
        press(&[KeyCode::Numpad1], 3, &mut focus, &mut layers);
        assert_eq!(focus, Focus::Scientist(0));
        // No scientist 4 in a three-scientist episode.
        press(&[KeyCode::Digit5], 3, &mut focus, &mut layers);
        assert_eq!(focus, Focus::Scientist(0));
        press(&[KeyCode::Digit0], 3, &mut focus, &mut layers);
        assert_eq!(focus, Focus::Team);
        press(&[KeyCode::Digit3], 3, &mut focus, &mut layers);
        press(&[KeyCode::Escape], 3, &mut focus, &mut layers);
        assert_eq!(focus, Focus::Team);
        assert_eq!(layers, Layers::default(), "focus keys leave layers alone");
    }

    #[test]
    fn layer_keys_toggle_and_cycle() {
        let (mut focus, mut layers) = (Focus::default(), Layers::default());
        assert!(layers.on().is_empty(), "every layer off by default");
        press(&[KeyCode::KeyF], 2, &mut focus, &mut layers);
        assert!(layers.fog && layers.any_derived());
        press(&[KeyCode::KeyM, KeyCode::KeyD], 2, &mut focus, &mut layers);
        assert!(layers.messages && layers.decisions);
        press(&[KeyCode::KeyE, KeyCode::KeyC], 2, &mut focus, &mut layers);
        assert_eq!(
            layers.on(),
            vec!["fog", "messages", "decisions", "markers", "compare"]
        );
        press(&[KeyCode::KeyF], 2, &mut focus, &mut layers);
        assert!(!layers.fog && !layers.any_derived());
        assert_eq!(layers.memory, MemoryDisplay::Remembered);
        for want in [
            MemoryDisplay::True,
            MemoryDisplay::Difference,
            MemoryDisplay::Remembered,
        ] {
            press(&[KeyCode::KeyV], 2, &mut focus, &mut layers);
            assert_eq!(layers.memory, want);
        }
        press(&[KeyCode::KeyB], 2, &mut focus, &mut layers);
        assert_eq!(layers.background, TimelineBackground::LowestBuffer);
        press(&[KeyCode::KeyB], 2, &mut focus, &mut layers);
        assert_eq!(layers.background, TimelineBackground::Integrity);
        assert_eq!(focus, Focus::Team, "layer keys leave focus alone");
    }

    #[test]
    fn layers_parse_from_a_list() {
        let l = Layers::parse("fog, messages,lowest-buffer").unwrap();
        assert!(l.fog && l.messages && !l.decisions);
        assert_eq!(l.background, TimelineBackground::LowestBuffer);
        assert_eq!(Layers::parse("").unwrap(), Layers::default());
        assert!(Layers::parse("fog,bogus").is_err());
        let a = Layers::parse("analysis").unwrap();
        assert!(a.analysis && !a.fog);
        assert_eq!(a.on(), vec!["analysis"]);
    }

    #[test]
    fn keys_and_clicks_drive_the_resources_in_an_app() {
        use crate::replay::{AgentFrame, Frame, Replay};
        let mut replay = Replay::default();
        replay.push_frame(Frame {
            tick: 1,
            agents: vec![AgentFrame::default(), AgentFrame::default()],
            ..default()
        });
        let mut app = App::new();
        app.add_plugins(bevy::state::app::StatesPlugin)
            .init_state::<ViewState>()
            .insert_resource(ReplayRes(replay))
            .init_resource::<ButtonInput<KeyCode>>()
            .add_plugins(FocusPlugin {
                focus: Focus::Team,
                layers: Layers::default(),
            });
        app.world_mut()
            .resource_mut::<NextState<ViewState>>()
            .set(ViewState::Ready);
        app.update();
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::Digit2);
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .press(KeyCode::KeyF);
        app.update();
        assert_eq!(*app.world().resource::<Focus>(), Focus::Scientist(1));
        assert!(app.world().resource::<Layers>().fog);
        // The input plugin would clear the presses at the end of the frame.
        app.world_mut()
            .resource_mut::<ButtonInput<KeyCode>>()
            .clear();
        app.update();
        assert!(
            app.world().resource::<Layers>().fog,
            "one press, one toggle"
        );

        // A click on scientist 0's HUD block focuses it; a second click
        // returns to the team.
        let block = app
            .world_mut()
            .spawn((FocusButton(0), UiInteraction::Pressed))
            .id();
        app.update();
        assert_eq!(*app.world().resource::<Focus>(), Focus::Scientist(0));
        app.world_mut()
            .entity_mut(block)
            .insert(UiInteraction::Hovered);
        app.update();
        app.world_mut()
            .entity_mut(block)
            .insert(UiInteraction::Pressed);
        app.update();
        assert_eq!(*app.world().resource::<Focus>(), Focus::Team);
    }
}
