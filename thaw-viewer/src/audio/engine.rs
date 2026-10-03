//! The kira mixer behind `Speaker`: one sub-track per bus under the main
//! track, the samples decoded once, the ambience layers as looping sounds
//! whose gain and pan follow the camera.
//!
//! `Capture` (tests only) is a backend with no device: the caller pulls
//! the mixed output, which is how the mixdown test records a replay segment.

use std::collections::VecDeque;
use std::io::Cursor;
#[cfg(test)]
use std::sync::{Arc, Mutex};
use std::time::Duration;

use kira::backend::Backend;
#[cfg(test)]
use kira::backend::Renderer;
use kira::effect::Effect;
use kira::effect::compressor::CompressorBuilder;
use kira::info::Info;
use kira::sound::PlaybackState;
use kira::sound::static_sound::{StaticSoundData, StaticSoundHandle};
use kira::track::{MainTrackBuilder, TrackBuilder, TrackHandle};
use kira::{AudioManager, AudioManagerSettings, Decibels, Frame, Panning, StartTime, Tween};

/// Gain the bus compressor adds back, which sets the mix's loudness.
const MAKEUP_DB: f32 = 8.7;

/// Seconds before a world sound may start again on itself.
const REFRACTORY: f64 = 0.15;

use super::bank::Sound;
use super::mix::{Bus, Layer, Speaker, db};

fn tween(ms: u64) -> Tween {
    Tween {
        duration: Duration::from_millis(ms),
        ..Tween::default()
    }
}

pub struct Engine<B: Backend = kira::backend::DefaultBackend> {
    manager: AudioManager<B>,
    buses: Vec<TrackHandle>,
    bus_db: [f32; 6],
    sounds: Vec<StaticSoundData>,
    layers: [Option<StaticSoundHandle>; 3],
    layer_set: [(f32, f32); 3],
    shots: Vec<(Sound, StaticSoundHandle)>,
    radio: Option<StaticSoundHandle>,
}

impl<B: Backend> Engine<B> {
    pub fn new(backend_settings: B::Settings) -> Result<Self, String> {
        let mut manager = AudioManager::<B>::new(AudioManagerSettings {
            capacities: Default::default(),
            // A bus compressor that brings the mix up to level, then a fast
            // limiter so stacked cues stay under full scale; the master
            // volume after them leaves the headroom.
            main_track_builder: MainTrackBuilder::new()
                .with_effect(
                    CompressorBuilder::new()
                        .threshold(-14.0)
                        .ratio(4.0)
                        .attack_duration(Duration::from_millis(3))
                        .release_duration(Duration::from_millis(150))
                        .makeup_gain(Decibels(MAKEUP_DB)),
                )
                .with_built_effect(Box::new(Limiter::default())),
            internal_buffer_size: 128,
            backend_settings,
        })
        .map_err(|_| "no audio output device".to_string())?;
        let mut buses = Vec::new();
        for _ in Bus::ALL {
            buses.push(
                manager
                    .add_sub_track(TrackBuilder::new())
                    .map_err(|e| e.to_string())?,
            );
        }
        let sounds = Sound::ALL
            .iter()
            .map(|s| {
                StaticSoundData::from_cursor(Cursor::new(s.bytes()))
                    .map_err(|e| format!("{s:?}: {e}"))
            })
            .collect::<Result<Vec<_>, _>>()?;
        Ok(Engine {
            manager,
            buses,
            bus_db: [f32::NAN; 6],
            sounds,
            layers: [None, None, None],
            layer_set: [(f32::NAN, f32::NAN); 3],
            shots: Vec::new(),
            radio: None,
        })
    }

    fn data(&self, sound: Sound) -> StaticSoundData {
        self.sounds[sound as usize].clone()
    }
}

impl<B: Backend> Speaker for Engine<B> {
    fn play(&mut self, sound: Sound, bus: Bus, gain: f32, pan: f32, delay: f32) -> bool {
        if bus == Bus::Radio
            && self
                .radio
                .as_ref()
                .is_some_and(|h| h.state() != PlaybackState::Stopped)
        {
            return false;
        }
        if bus == Bus::World {
            self.shots
                .retain(|(_, h)| !matches!(h.state(), PlaybackState::Stopped));
            // A world sound does not restart on itself within REFRACTORY
            // (a deposit reported on two frames in a row reads as a flam).
            if self
                .shots
                .iter()
                .any(|(s, h)| *s == sound && h.position() < REFRACTORY)
            {
                return false;
            }
        }
        let data = self
            .data(sound)
            .volume(Decibels(db(gain)))
            .panning(Panning(pan.clamp(-1.0, 1.0)))
            .start_time(StartTime::Delayed(Duration::from_secs_f32(delay.max(0.0))));
        match self.buses[bus as usize].play(data) {
            Ok(handle) => {
                if bus == Bus::Radio {
                    self.radio = Some(handle);
                    return true;
                }
                if bus == Bus::World {
                    self.shots.push((sound, handle));
                }
                true
            }
            Err(_) => false,
        }
    }

    fn layer(&mut self, layer: Layer, gain: f32, pan: f32) {
        let i = layer as usize;
        let (old_gain, old_pan) = self.layer_set[i];
        if (db(gain) - db(old_gain)).abs() < 0.2 && (pan - old_pan).abs() < 0.01 {
            return;
        }
        self.layer_set[i] = (gain, pan);
        if self.layers[i].is_none() {
            if gain <= 0.001 {
                return;
            }
            let data = self
                .data(layer.sound())
                .loop_region(..)
                .volume(Decibels::SILENCE)
                .panning(Panning(pan));
            self.layers[i] = self.buses[Bus::Ambience as usize].play(data).ok();
        }
        if let Some(handle) = &mut self.layers[i] {
            handle.set_volume(Decibels(db(gain)), tween(150));
            handle.set_panning(Panning(pan.clamp(-1.0, 1.0)), tween(150));
        }
    }

    fn buses(&mut self, master: f32, gains: [f32; 5]) {
        let levels = [
            db(master),
            db(gains[0]),
            db(gains[1]),
            db(gains[2]),
            db(gains[3]),
            db(gains[4]),
        ];
        for (i, level) in levels.into_iter().enumerate() {
            if (level - self.bus_db[i]).abs() < 0.05 {
                continue;
            }
            self.bus_db[i] = level;
            if i == 0 {
                self.manager
                    .main_track()
                    .set_volume(Decibels(level), tween(40));
            } else {
                self.buses[i - 1].set_volume(Decibels(level), tween(40));
            }
        }
    }

    fn stop(&mut self) {
        if let Some(mut radio) = self.radio.take() {
            radio.stop(tween(40));
        }
        for (_, mut handle) in self.shots.drain(..) {
            handle.stop(tween(40));
        }
    }
}

/// A brickwall limiter with 2 ms of lookahead: the gain reaches the level a
/// peak needs before that peak leaves the delay line, then recovers over
/// about 80 ms. The output never exceeds `CEILING`.
struct Limiter {
    delay: VecDeque<Frame>,
    targets: VecDeque<f32>,
    gain: f32,
    lookahead: usize,
    attack: f32,
    release: f32,
}

impl Limiter {
    /// Sample-peak ceiling, 10^(-1.5/20): true peaks land near -1 dBTP.
    const CEILING: f32 = 0.841;
}

impl Default for Limiter {
    fn default() -> Self {
        let mut limiter = Limiter {
            delay: VecDeque::new(),
            targets: VecDeque::new(),
            gain: 1.0,
            lookahead: 0,
            attack: 0.0,
            release: 0.0,
        };
        limiter.init(44_100, 128);
        limiter
    }
}

impl Effect for Limiter {
    fn init(&mut self, sample_rate: u32, _internal_buffer_size: usize) {
        self.lookahead = (sample_rate as usize / 500).max(1);
        self.delay = VecDeque::from(vec![Frame::ZERO; self.lookahead]);
        self.targets = VecDeque::from(vec![1.0; self.lookahead]);
        self.attack = 1.0 - (-4.0 / self.lookahead as f32).exp();
        self.release = 1.0 - (-1.0 / (0.08 * sample_rate as f32)).exp();
    }

    fn on_change_sample_rate(&mut self, sample_rate: u32) {
        self.init(sample_rate, 0);
    }

    fn process(&mut self, input: &mut [Frame], _dt: f64, _info: &Info) {
        for frame in input {
            let peak = frame.left.abs().max(frame.right.abs());
            let target = if peak > Self::CEILING {
                Self::CEILING / peak
            } else {
                1.0
            };
            self.delay.push_back(*frame);
            self.targets.push_back(target);
            let out = self.delay.pop_front().unwrap_or(Frame::ZERO);
            self.targets.pop_front();
            let need = self.targets.iter().copied().fold(1.0, f32::min);
            let rate = if need < self.gain {
                self.attack
            } else {
                self.release
            };
            self.gain += (need - self.gain) * rate;
            let c = Self::CEILING;
            *frame = Frame {
                left: (out.left * self.gain).clamp(-c, c),
                right: (out.right * self.gain).clamp(-c, c),
            };
        }
    }
}

/// A backend without a device. `render` pulls the next samples of the mix.
#[cfg(test)]
pub struct Capture {
    renderer: Arc<Mutex<Option<Renderer>>>,
}

#[cfg(test)]
#[derive(Clone)]
pub struct CaptureSettings {
    pub rate: u32,
    pub renderer: Arc<Mutex<Option<Renderer>>>,
}

#[cfg(test)]
impl Backend for Capture {
    type Settings = CaptureSettings;
    type Error = ();

    fn setup(settings: CaptureSettings, _buffer: usize) -> Result<(Self, u32), ()> {
        Ok((
            Capture {
                renderer: settings.renderer,
            },
            settings.rate,
        ))
    }

    fn start(&mut self, renderer: Renderer) -> Result<(), ()> {
        *self.renderer.lock().map_err(|_| ())? = Some(renderer);
        Ok(())
    }
}

/// Mix `frames` stereo frames into `out` (interleaved left, right).
#[cfg(test)]
pub fn render(slot: &Mutex<Option<Renderer>>, out: &mut Vec<f32>, frames: usize) {
    let mut guard = slot.lock().expect("renderer lock");
    let renderer = guard.as_mut().expect("capture backend started");
    renderer.on_start_processing();
    let start = out.len();
    out.resize(start + frames * 2, 0.0);
    renderer.process(&mut out[start..], 2);
}
