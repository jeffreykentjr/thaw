//! The HUD's motion clock. Live play runs the pulses, eases and tweens on
//! real time. A still capture (`--screenshot`, `--live-shot`,
//! `--ui-gallery`) holds still: every one-shot motion finishes at once and
//! every pulse holds one phase, so two captures of the same tick give the
//! same HUD pixels however many frames each one waited. A `--clip` runs
//! them on its fixed frame clock instead, so the clip is repeatable.

use bevy::ecs::system::SystemParam;
use bevy::prelude::*;

use super::tokens::motion;

/// How HUD motion keeps time; see the module docs.
#[derive(Resource, Default, Clone, Copy, Debug, PartialEq, Eq)]
pub enum Motion {
    #[default]
    Live,
    /// `--clip`: the virtual clock, which the clip steps by a fixed frame.
    Clip,
    Still,
}

/// A frame step long enough to finish any HUD tween, ease or count-up.
const SETTLE_DT: f32 = 1000.0;

/// The pulse phase a still frame holds: the peak of `widgets::pulse`.
pub const STILL_ELAPSED: f32 = motion::PULSE / 2.0;

#[derive(SystemParam)]
pub struct UiClock<'w> {
    real: Res<'w, Time<Real>>,
    frame: Res<'w, Time>,
    motion: Option<Res<'w, Motion>>,
}

impl UiClock<'_> {
    fn motion(&self) -> Motion {
        self.motion.as_deref().copied().unwrap_or_default()
    }

    pub fn still(&self) -> bool {
        self.motion() == Motion::Still
    }

    fn source(&self) -> (f32, f32) {
        match self.motion() {
            Motion::Clip => (self.frame.delta_secs(), self.frame.elapsed_secs()),
            _ => (self.real.delta_secs(), self.real.elapsed_secs()),
        }
    }

    /// The step one-shot motion advances by this frame.
    pub fn dt(&self) -> f32 {
        step(self.still(), self.source().0)
    }

    /// The time the looping pulses read.
    pub fn elapsed(&self) -> f32 {
        phase(self.still(), self.source().1)
    }
}

fn step(still: bool, dt: f32) -> f32 {
    if still { SETTLE_DT } else { dt }
}

fn phase(still: bool, elapsed: f32) -> f32 {
    if still { STILL_ELAPSED } else { elapsed }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::ui::tween::Tween;
    use crate::ui::widgets::{ease_toward, pulse};

    #[test]
    fn a_still_frame_is_the_same_after_any_warm_up() {
        // Two captures that waited different numbers of frames of different
        // lengths end on the same pulse phase, ease value and tween value.
        let run = |frames: usize, dt: f32| {
            let mut shown = 0.0;
            let mut tween = Tween::slide_x(-40.0, 0.5).delay(0.25);
            let mut elapsed = 0.0;
            for _ in 0..frames {
                elapsed += dt;
                shown = ease_toward(shown, 0.7, step(true, dt));
                tween.advance(step(true, dt));
            }
            (pulse(phase(true, elapsed)), shown, tween.value())
        };
        assert_eq!(run(3, 0.016), run(40, 0.033));
        assert_eq!(run(1, 0.5), run(200, 0.007));
        let (glow, shown, slide) = run(5, 0.02);
        assert!((glow - 1.0).abs() < 1e-6);
        assert_eq!(shown, 0.7);
        assert_eq!(slide, 0.0);
    }

    #[test]
    fn live_play_keeps_the_pulse_moving() {
        assert_ne!(pulse(phase(false, 0.1)), pulse(phase(false, 0.5)));
        assert_eq!(step(false, 0.016), 0.016);
    }
}
