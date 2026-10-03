//! The mix without an audio device: buses, the listener at the camera
//! focus, panning and distance attenuation, the ambience layers and the
//! ducking envelope. `Speaker` is the output; the engine and the tests
//! each implement it.

use bevy::prelude::*;

use super::bank::Sound;
use crate::replay::{Frame, Replay};

/// A mixer bus. Every sound goes through exactly one.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Bus {
    Ui,
    World,
    Ambience,
    Music,
    Radio,
}

impl Bus {
    pub const ALL: [Bus; 5] = [Bus::Ui, Bus::World, Bus::Ambience, Bus::Music, Bus::Radio];
}

/// The player's mix, in linear gain from 0 to 1. A settings screen binds
/// to this resource; the native F-keys and the web panel write it too.
#[derive(Resource, Clone, Debug, PartialEq)]
pub struct AudioMix {
    pub enabled: bool,
    pub master: f32,
    pub ui: f32,
    pub world: f32,
    pub ambience: f32,
    pub music: f32,
    pub radio: f32,
}

impl Default for AudioMix {
    fn default() -> Self {
        AudioMix {
            enabled: false,
            master: 1.0,
            ui: 0.6,
            world: 1.0,
            ambience: 0.35,
            music: 0.4,
            radio: 0.8,
        }
    }
}

impl AudioMix {
    pub fn gain(&self, bus: Bus) -> f32 {
        match bus {
            Bus::Ui => self.ui,
            Bus::World => self.world,
            Bus::Ambience => self.ambience,
            Bus::Music => self.music,
            Bus::Radio => self.radio,
        }
    }

    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub fn gain_mut(&mut self, bus: Bus) -> &mut f32 {
        match bus {
            Bus::Ui => &mut self.ui,
            Bus::World => &mut self.world,
            Bus::Ambience => &mut self.ambience,
            Bus::Music => &mut self.music,
            Bus::Radio => &mut self.radio,
        }
    }
}

/// A looping ambience layer.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Layer {
    /// Wind over frozen ground.
    Wind,
    /// The station's hum at the outpost.
    Hum,
    /// Rumble at the geothermal vents.
    Vent,
}

impl Layer {
    pub const ALL: [Layer; 3] = [Layer::Wind, Layer::Hum, Layer::Vent];

    pub fn sound(self) -> Sound {
        match self {
            Layer::Wind => Sound::Wind,
            Layer::Hum => Sound::Hum,
            Layer::Vent => Sound::Vent,
        }
    }

    /// Level of the layer where it is loudest, before the bus.
    fn level(self) -> f32 {
        match self {
            Layer::Wind => 0.4,
            Layer::Hum => 0.6,
            Layer::Vent => 0.5,
        }
    }

    /// How far the layer carries, relative to the listener's reach.
    fn spread(self) -> f32 {
        match self {
            Layer::Wind => 1.6,
            Layer::Hum => 0.6,
            Layer::Vent => 0.5,
        }
    }
}

/// Where the audio output hears from.
pub trait Speaker {
    /// A one-shot on a bus, at a linear gain and a pan from -1 (left) to 1,
    /// starting `delay` seconds from now. False when it was not started (a
    /// repeat inside the refractory time, or no voice free).
    fn play(&mut self, sound: Sound, bus: Bus, gain: f32, pan: f32, delay: f32) -> bool;
    /// Set a looping layer's gain and pan; a gain of 0 silences it.
    fn layer(&mut self, layer: Layer, gain: f32, pan: f32);
    /// Set the master and the four bus gains.
    fn buses(&mut self, master: f32, gains: [f32; 5]);
    /// Stop the world one-shots in flight (a seek or a reset).
    fn stop(&mut self);
}

/// Linear gain to decibels, with -60 dB as silence.
pub fn db(gain: f32) -> f32 {
    if gain <= 0.001 {
        -60.0
    } else {
        (20.0 * gain.log10()).max(-60.0)
    }
}

/// The listener: the camera's focus, its screen-right axis in world units,
/// and the distance at which a world sound falls to half its gain.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Listener {
    pub center: Vec2,
    /// World vector per unit of screen-right, scaled so that the edge of
    /// the visible area is 1.
    pub right: Vec2,
    pub reach: f32,
}

impl Listener {
    /// A listener at `center`, whose view is `half_width` world units to
    /// either side along `axis` (the world direction of screen-right).
    pub fn new(center: Vec2, axis: Vec2, half_width: f32) -> Self {
        let half_width = half_width.max(1.0);
        Listener {
            center,
            right: axis.normalize_or(Vec2::X) / half_width,
            reach: 0.6 * half_width,
        }
    }

    /// Gain from 0 to 1 and pan from -1 to 1 for a sound at `at`, spread
    /// as `spread` times the reach.
    pub fn place(&self, at: Vec2, spread: f32) -> (f32, f32) {
        let d = at.distance(self.center) / (self.reach * spread).max(1e-3);
        let gain = 1.0 / (1.0 + d * d);
        let pan = ((at - self.center).dot(self.right)).clamp(-1.0, 1.0) * 0.85;
        (gain, pan)
    }
}

/// How the cue sits in the mix.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Class {
    /// A scientist's action: placed and attenuated.
    Action,
    /// A world alert: placed, but never quieter than half, and it ducks
    /// the ambience.
    Alert,
    /// Team messages: centered.
    Comms,
    /// The ending: centered, and it ducks the ambience.
    Stinger,
}

/// Gain and pan for a cue of `class` heard at `at` (None: not placed).
pub fn cue_gain(listener: &Listener, class: Class, at: Option<Vec2>) -> (f32, f32) {
    let placed = at.map(|p| listener.place(p, 1.0));
    match class {
        Class::Action => placed.map_or((0.8, 0.0), |(g, p)| (g.max(0.08), p)),
        Class::Alert => placed.map_or((1.0, 0.0), |(g, p)| (0.5 + 0.5 * g, p)),
        Class::Comms => (0.7, 0.0),
        Class::Stinger => (1.0, 0.0),
    }
}

/// The ambience emitters in a frame: wind at each frozen zone, the hum at
/// the outpost, a rumble at each geothermal node. Everything comes from
/// `replay` and `frame`, which in seat mode hold only what the seat knows:
/// zones as last seen, and the nodes it has seen or been told of.
pub fn emitters(replay: &Replay, frame: &Frame) -> Vec<(Layer, Vec2)> {
    let mut out = Vec::new();
    for zone in &replay.map.zones {
        let at = Vec2::new(zone.x, zone.y);
        if zone.is_outpost {
            out.push((Layer::Hum, at));
        }
        let terrain = frame
            .zones
            .as_ref()
            .and_then(|zones| zones.iter().find(|z| z.id == zone.id))
            .map(|z| z.terrain.as_str())
            .or(zone.terrain.as_deref());
        if terrain.is_some_and(|t| t == "frozen" || t == "ice" || t == "snow") {
            out.push((Layer::Wind, at));
        }
    }
    for node in &replay.map.resources {
        let known = frame
            .nodes
            .as_ref()
            .is_none_or(|nodes| nodes.iter().any(|n| n.id == node.id));
        if node.resource_type == "geothermal_ore"
            && known
            && let Some(at) = replay.node_position(node)
        {
            out.push((Layer::Vent, at));
        }
    }
    out
}

/// Each layer's gain and pan at the listener: gains combine as independent
/// sources (never above 1), pans as a gain-weighted mean.
pub fn layer_levels(listener: &Listener, emitters: &[(Layer, Vec2)]) -> [(f32, f32); 3] {
    let mut out = [(0.0, 0.0); 3];
    for (i, layer) in Layer::ALL.iter().enumerate() {
        let mut quiet = 1.0;
        let mut pan_sum = 0.0;
        let mut weight = 0.0;
        for (_, at) in emitters.iter().filter(|(l, _)| l == layer) {
            let (g, p) = listener.place(*at, layer.spread());
            quiet *= 1.0 - g;
            pan_sum += g * p;
            weight += g;
        }
        let gain = (1.0 - quiet) * layer.level();
        let pan = if weight > 0.0 { pan_sum / weight } else { 0.0 };
        out[i] = (gain, pan);
    }
    out
}

/// Ducking of the ambience under alerts: a fast dip, a slow release.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Duck {
    level: f32,
}

impl Duck {
    /// How far the ambience drops at full duck (about -10 dB).
    const DEPTH: f32 = 0.7;
    /// Release time constant, seconds.
    const RELEASE: f32 = 1.4;

    pub fn trigger(&mut self) {
        self.level = 1.0;
    }

    pub fn update(&mut self, dt: f32) {
        self.level *= (-dt.max(0.0) / Self::RELEASE).exp();
    }

    /// Multiplier on the ambience bus.
    pub fn gain(&self) -> f32 {
        1.0 - Self::DEPTH * self.level
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn far_sounds_are_quieter_and_pan_follows_the_screen() {
        let l = Listener::new(Vec2::ZERO, Vec2::X, 100.0);
        let (near, center) = l.place(Vec2::ZERO, 1.0);
        let (far, right) = l.place(Vec2::new(90.0, 0.0), 1.0);
        let (_, left) = l.place(Vec2::new(-90.0, 0.0), 1.0);
        assert_eq!((near, center), (1.0, 0.0));
        assert!(far < 0.5 && far > 0.1);
        assert!(right > 0.5 && left < -0.5);
    }

    #[test]
    fn alerts_stay_audible_and_duck_releases() {
        let l = Listener::new(Vec2::ZERO, Vec2::X, 10.0);
        let far = Some(Vec2::new(1000.0, 0.0));
        assert!(cue_gain(&l, Class::Alert, far).0 >= 0.5);
        assert!(cue_gain(&l, Class::Action, far).0 < 0.1);
        let mut duck = Duck::default();
        assert_eq!(duck.gain(), 1.0);
        duck.trigger();
        assert!(duck.gain() < 0.35);
        duck.update(5.0);
        assert!(duck.gain() > 0.95);
    }

    #[test]
    fn layers_follow_the_nearest_emitters() {
        let l = Listener::new(Vec2::ZERO, Vec2::X, 100.0);
        let levels = layer_levels(
            &l,
            &[
                (Layer::Hum, Vec2::ZERO),
                (Layer::Vent, Vec2::new(-300.0, 0.0)),
            ],
        );
        assert!(levels[1].0 > 0.5, "hum at the focus");
        assert!(levels[2].0 < 0.1 && levels[2].1 < 0.0, "vent far left");
        assert_eq!(levels[0].0, 0.0, "no frozen zone, no wind");
    }
}
