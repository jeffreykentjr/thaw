//! The mix without an audio device: buses, the listener at the camera
//! focus (or at the eye in first person), panning, distance attenuation and
//! low-pass, the reverb send of the place the listener stands, the ambience
//! layers and the ducking envelope. `Speaker` is the output; the engine and
//! the tests each implement it.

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
    /// The player's switch for the score.
    pub music_on: bool,
    /// The player's switch for the world, the ambience and the interface.
    /// Crew radio is speech and keeps its own level.
    pub effects_on: bool,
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
            music_on: true,
            effects_on: true,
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
        let on = match bus {
            Bus::Music => self.music_on,
            Bus::Ui | Bus::World | Bus::Ambience => self.effects_on,
            Bus::Radio => true,
        };
        if !on {
            return 0.0;
        }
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
    /// Driving snow, where the seat's scientist stands in it.
    Storm,
    /// A stalker growling lower the longer the seat's scientist stands still.
    Warning,
    /// The ground stirring in a surge the seat can see.
    Surge,
}

impl Layer {
    pub const ALL: [Layer; 6] = [
        Layer::Wind,
        Layer::Hum,
        Layer::Vent,
        Layer::Storm,
        Layer::Warning,
        Layer::Surge,
    ];

    pub fn sound(self) -> Sound {
        match self {
            Layer::Wind => Sound::Wind,
            Layer::Hum => Sound::Hum,
            Layer::Vent => Sound::Vent,
            Layer::Storm => Sound::AmbStorm,
            Layer::Warning => Sound::Warning,
            Layer::Surge => Sound::AmbSurge,
        }
    }

    /// Level of the layer where it is loudest, before the bus.
    fn level(self) -> f32 {
        match self {
            Layer::Wind => 0.4,
            Layer::Hum => 0.6,
            Layer::Vent => 0.5,
            Layer::Storm | Layer::Warning | Layer::Surge => 1.0,
        }
    }

    /// How far the layer carries, relative to the listener's reach.
    fn spread(self) -> f32 {
        match self {
            Layer::Wind => 1.6,
            Layer::Hum => 0.6,
            Layer::Vent => 0.5,
            Layer::Storm | Layer::Warning | Layer::Surge => 1.0,
        }
    }
}

/// The low-pass cutoff, Hz, at and above which a sound is left unfiltered.
pub const OPEN: f32 = 12_000.0;

/// How one one-shot is heard: linear gain, pan from -1 (left) to 1, start
/// `delay` seconds from now, low-pass `cutoff` in Hz (`OPEN` or more: none),
/// `wet`, the linear level of its send to the reverb, and whether it is an
/// `alert` (alerts have world voices of their own, so routine work cannot
/// crowd them out).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Shot {
    pub gain: f32,
    pub pan: f32,
    pub delay: f32,
    pub cutoff: f32,
    pub wet: f32,
    pub alert: bool,
}

impl Shot {
    /// Centered, unfiltered and dry: the interface, the stingers, the
    /// head-locked radio.
    pub fn flat(gain: f32) -> Self {
        Shot {
            gain,
            pan: 0.0,
            delay: 0.0,
            cutoff: OPEN,
            wet: 0.0,
            alert: false,
        }
    }

    /// Whether it needs a voice of its own (a filter or a send); a flat
    /// shot plays straight on its bus.
    pub fn shaped(&self) -> bool {
        self.cutoff < OPEN || self.wet > 0.0
    }
}

/// Where the audio output hears from.
pub trait Speaker {
    /// A one-shot on a bus. False when it was not started (a repeat inside
    /// the refractory time, or no voice free). Cutoff and send apply on the
    /// world and radio buses.
    fn play(&mut self, sound: Sound, bus: Bus, shot: Shot) -> bool;
    /// Set a looping layer's gain, pan and low-pass cutoff; a gain of 0
    /// silences it.
    fn layer(&mut self, layer: Layer, gain: f32, pan: f32, cutoff: f32);
    /// The loop of observed processing or building, stopped immediately when
    /// the work ceases.
    fn work(&mut self, _work: Option<(Sound, Shot)>) {}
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
/// and the distance at which a world sound falls to half its gain. In
/// first person it stands at the eye and has a facing: pan follows the
/// bearing of a sound, not its distance across the screen, and a sound
/// behind is duller.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Listener {
    pub center: Vec2,
    /// World vector per unit of screen-right, scaled so that the edge of
    /// the visible area is 1.
    pub right: Vec2,
    pub reach: f32,
    /// First person only: the eye's facing on the map.
    pub facing: Option<Vec2>,
    /// 0 out on the open ice, 1 among the station's buildings.
    pub room: f32,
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
            facing: None,
            room: 0.0,
        }
    }

    /// A listener at the first-person eye standing at `at` on the map,
    /// facing `facing`, with `right` its right-hand side (both on the map).
    pub fn eye(at: Vec2, facing: Vec2, right: Vec2) -> Self {
        Listener {
            facing: Some(facing.normalize_or(Vec2::Y)),
            ..Listener::new(at, right, EYE_HALF_WIDTH)
        }
    }

    /// The same listener with the room set for where it stands.
    pub fn in_room(self, room: f32) -> Self {
        Listener {
            room: room.clamp(0.0, 1.0),
            ..self
        }
    }

    /// Gain from 0 to 1 and pan from -1 to 1 for a sound at `at`, spread
    /// as `spread` times the reach.
    pub fn place(&self, at: Vec2, spread: f32) -> (f32, f32) {
        let d = at.distance(self.center) / (self.reach * spread).max(1e-3);
        let gain = 1.0 / (1.0 + d * d);
        let rel = at - self.center;
        let side = match self.facing {
            Some(_) => rel.normalize_or_zero().dot(self.right.normalize_or_zero()),
            None => rel.dot(self.right),
        };
        (gain, side.clamp(-1.0, 1.0) * 0.85)
    }

    /// The low-pass cutoff in Hz for a sound at `at`: open close by, duller
    /// with distance (air and snow take the highs first), and in first
    /// person duller again behind the head.
    pub fn cutoff(&self, at: Vec2, spread: f32) -> f32 {
        let d = at.distance(self.center) / (self.reach * spread).max(1e-3);
        let mut hz = 18_000.0 / (1.0 + 1.2 * d * d);
        if let Some(facing) = self.facing {
            let front = (at - self.center).normalize_or_zero().dot(facing);
            hz *= 0.8 + 0.2 * front;
        }
        if hz >= OPEN { OPEN } else { hz.max(700.0) }
    }

    /// The linear level of a placed sound's send to the reverb: a little
    /// on the open ice, more among the station's walls.
    pub fn wet(&self) -> f32 {
        0.1 + 0.4 * self.room
    }
}

/// Half the width, in world units, that the first-person listener hears
/// across: a sound 60 units away is at half gain (the eye is 16.5 high).
pub const EYE_HALF_WIDTH: f32 = 100.0;

/// How enclosed the listener at `at` is: 1 within the station's yard,
/// falling to 0 on the open ice. Reads only the public map.
pub fn room(replay: &Replay, at: Vec2) -> f32 {
    let d = replay
        .map
        .zones
        .iter()
        .filter(|z| z.is_outpost)
        .map(|z| at.distance(Vec2::new(z.x, z.y)))
        .fold(f32::MAX, f32::min);
    1.0 - ((d - 80.0) / 140.0).clamp(0.0, 1.0)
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

/// How a cue of `class` heard at `at` (None: not placed) plays: placed
/// cues are filtered for distance and sent to the room; the rest are flat.
pub fn cue_shot(listener: &Listener, class: Class, at: Option<Vec2>) -> Shot {
    let (gain, pan) = cue_gain(listener, class, at);
    let placed = matches!(class, Class::Action | Class::Alert);
    match at.filter(|_| placed) {
        Some(p) => {
            let cutoff = listener.cutoff(p, 1.0);
            Shot {
                gain,
                pan,
                delay: 0.0,
                // An alert stays legible however far off it is.
                cutoff: if class == Class::Alert {
                    cutoff.max(ALERT_CUTOFF)
                } else {
                    cutoff
                },
                wet: listener.wet(),
                alert: class == Class::Alert,
            }
        }
        None => Shot {
            pan,
            alert: class == Class::Alert,
            ..Shot::flat(gain)
        },
    }
}

/// How a radio message plays: from the sender, when the seat knows where
/// the sender stands (`at`) and it is within earshot of the listener;
/// otherwise head-locked, centered and dry in the headset. The voice stays
/// intelligible either way.
pub fn radio_shot(listener: Option<&Listener>, at: Option<Vec2>) -> Shot {
    if let (Some(listener), Some(at)) = (listener, at) {
        let (g, pan) = listener.place(at, 1.0);
        if g >= EARSHOT {
            return Shot {
                gain: 0.6 + 0.4 * g,
                pan,
                delay: 0.0,
                cutoff: listener.cutoff(at, 1.0),
                wet: listener.wet(),
                alert: false,
            };
        }
    }
    Shot::flat(1.0)
}

/// The lowest cutoff, Hz, an alert is filtered to.
pub const ALERT_CUTOFF: f32 = 2_500.0;

/// Placed gain below which a speaker is out of earshot (about 2 reaches).
pub const EARSHOT: f32 = 0.2;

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

/// Each layer's gain, pan and cutoff at the listener: gains combine as
/// independent sources (never above 1), pans and cutoffs as gain-weighted
/// means.
pub fn layer_levels(listener: &Listener, emitters: &[(Layer, Vec2)]) -> [(f32, f32, f32); 6] {
    let mut out = [(0.0, 0.0, OPEN); 6];
    for (i, layer) in Layer::ALL.iter().enumerate() {
        let mut quiet = 1.0;
        let mut pan_sum = 0.0;
        let mut cutoff_sum = 0.0;
        let mut weight = 0.0;
        for (_, at) in emitters.iter().filter(|(l, _)| l == layer) {
            let (g, p) = listener.place(*at, layer.spread());
            quiet *= 1.0 - g;
            pan_sum += g * p;
            cutoff_sum += g * listener.cutoff(*at, layer.spread());
            weight += g;
        }
        let gain = (1.0 - quiet) * layer.level();
        if weight > 0.0 {
            out[i] = (gain, pan_sum / weight, cutoff_sum / weight);
        }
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

    /// Multiplier on the music: a shallower dip (about -6 dB), so a big
    /// moment has the front of the mix without the score dropping out.
    pub fn music(&self) -> f32 {
        1.0 - 0.5 * self.level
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
        assert_eq!(levels[1].2, OPEN, "the hum at the focus is not filtered");
        assert!(levels[2].0 < 0.1 && levels[2].1 < 0.0, "vent far left");
        assert!(levels[2].2 < 2000.0, "the far vent is muffled");
        assert_eq!(levels[0].0, 0.0, "no frozen zone, no wind");
    }

    #[test]
    fn far_sounds_lose_their_highs() {
        let l = Listener::new(Vec2::ZERO, Vec2::X, 100.0);
        let near = l.cutoff(Vec2::new(20.0, 0.0), 1.0);
        let mid = l.cutoff(Vec2::new(60.0, 0.0), 1.0);
        let far = l.cutoff(Vec2::new(240.0, 0.0), 1.0);
        assert_eq!(near, OPEN);
        assert!(mid < OPEN && far < mid && far >= 700.0, "{mid} {far}");
        // An unplaced cue and a stinger stay flat and dry.
        assert_eq!(cue_shot(&l, Class::Action, None).cutoff, OPEN);
        let stinger = cue_shot(&l, Class::Stinger, Some(Vec2::new(240.0, 0.0)));
        assert_eq!((stinger.cutoff, stinger.wet), (OPEN, 0.0));
        let alert = cue_shot(&l, Class::Alert, Some(Vec2::new(900.0, 0.0)));
        assert_eq!(alert.cutoff, ALERT_CUTOFF, "a far alert stays legible");
    }

    #[test]
    fn the_eye_pans_by_bearing_and_hears_behind_duller() {
        // Facing north (map +y), right-hand side east (+x).
        let l = Listener::eye(Vec2::ZERO, Vec2::Y, Vec2::X);
        let (_, right) = l.place(Vec2::new(30.0, 0.0), 1.0);
        let (_, ahead) = l.place(Vec2::new(0.0, 30.0), 1.0);
        let (_, left_far) = l.place(Vec2::new(-200.0, 5.0), 1.0);
        assert!(
            (right - 0.85).abs() < 1e-4,
            "a sound to the right pans hard right"
        );
        assert!(ahead.abs() < 1e-4);
        assert!(left_far < -0.8, "bearing, not distance, sets the pan");
        let front = l.cutoff(Vec2::new(0.0, 150.0), 1.0);
        let back = l.cutoff(Vec2::new(0.0, -150.0), 1.0);
        assert!(back < front * 0.7, "{front} {back}");
        // The iso listener pans a near sound to the right only a little.
        let iso = Listener::new(Vec2::ZERO, Vec2::X, 100.0);
        assert!(iso.place(Vec2::new(30.0, 0.0), 1.0).1 < 0.3);
    }

    #[test]
    fn the_station_is_wetter_than_the_open_ice() {
        let replay: Replay =
            Replay::from_json(include_str!("../../assets/sample_replay.json")).unwrap();
        let outpost = replay.map.zones.iter().find(|z| z.is_outpost).unwrap();
        let at = Vec2::new(outpost.x, outpost.y);
        assert_eq!(room(&replay, at), 1.0);
        assert_eq!(room(&replay, at + Vec2::new(400.0, 0.0)), 0.0);
        let l = Listener::eye(at, Vec2::Y, Vec2::X);
        let station = l.in_room(room(&replay, at)).wet();
        let ice = l.in_room(room(&replay, at + Vec2::new(400.0, 0.0))).wet();
        assert!(station > 3.0 * ice && ice > 0.0, "{station} {ice}");
    }

    #[test]
    fn radio_is_positional_only_for_a_known_sender_in_earshot() {
        let l = Listener::eye(Vec2::ZERO, Vec2::Y, Vec2::X);
        let headset = Shot::flat(1.0);
        assert_eq!(radio_shot(Some(&l), None), headset, "sender not seen");
        assert_eq!(radio_shot(None, Some(Vec2::X)), headset, "no listener");
        assert_eq!(
            radio_shot(Some(&l), Some(Vec2::new(0.0, -2000.0))),
            headset,
            "out of earshot"
        );
        let near = radio_shot(Some(&l), Some(Vec2::new(40.0, 0.0)));
        assert!(
            near.pan > 0.5 && near.wet > 0.0 && near.gain >= 0.6,
            "{near:?}"
        );
    }
}
