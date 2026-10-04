//! The kira mixer behind `Speaker`: one sub-track per bus under the main
//! track, the samples decoded once, the ambience layers as looping sounds
//! whose gain, pan and low-pass follow the listener. World one-shots and
//! the radio play on voice tracks, each with its own low-pass and a send
//! to its bus's reverb, so each sound is filtered for its own distance.
//! A voice's send leaves before its bus, so each reverb's return follows
//! that bus's level: a muted bus mutes its reverb too.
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
use kira::effect::filter::{FilterBuilder, FilterHandle};
use kira::effect::reverb::ReverbBuilder;
use kira::info::Info;
use kira::sound::PlaybackState;
use kira::sound::static_sound::{StaticSoundData, StaticSoundHandle};
use kira::track::{MainTrackBuilder, SendTrackBuilder, SendTrackHandle, TrackBuilder, TrackHandle};
use kira::{AudioManager, AudioManagerSettings, Decibels, Frame, Mix, Panning, StartTime, Tween};

/// Gain the bus compressor adds back, which sets the mix's loudness.
const MAKEUP_DB: f32 = 8.7;

/// Seconds before a world sound may start again on itself.
const REFRACTORY: f64 = 0.15;

use super::bank::Sound;
use super::mix::{Bus, Layer, OPEN, Shot, Speaker, db};

/// World one-shots that can ring at once, each on its own filtered voice.
/// The last `ALERT_VOICES` of them take only alerts.
const WORLD_VOICES: usize = 10;
const ALERT_VOICES: usize = 2;

fn tween(ms: u64) -> Tween {
    Tween {
        duration: Duration::from_millis(ms),
        ..Tween::default()
    }
}

/// A track with its own low-pass and a send to its bus's room, and the
/// sound playing on it (kept while it fades out, so the voice stays busy).
struct Voice {
    track: TrackHandle,
    filter: FilterHandle,
    playing: Option<(Sound, StaticSoundHandle)>,
}

impl Voice {
    fn new(parent: &mut TrackHandle, room: &SendTrackHandle) -> Result<Self, String> {
        // `shape` sets the send level per sound.
        let mut builder = TrackBuilder::new().with_send(room.id(), Decibels::SILENCE);
        let filter = builder.add_effect(filter());
        let track = parent.add_sub_track(builder).map_err(|e| e.to_string())?;
        Ok(Voice {
            track,
            filter,
            playing: None,
        })
    }

    fn busy(&self) -> bool {
        self.playing
            .as_ref()
            .is_some_and(|(_, h)| h.state() != PlaybackState::Stopped)
    }

    /// Set the filter and the send for the next sound at once. Only called
    /// on an idle voice (nothing playing or fading on it), so nothing
    /// audible jumps.
    fn shape(&mut self, room: &SendTrackHandle, cutoff: f32, wet: f32) {
        set_cutoff(&mut self.filter, cutoff, tween(0));
        let _ = self.track.set_send(room.id(), Decibels(db(wet)), tween(0));
    }

    fn stop(&mut self) {
        if let Some((_, handle)) = &mut self.playing {
            handle.stop(tween(40));
        }
    }
}

/// A Butterworth low-pass, passed through dry until a cutoff is set.
fn filter() -> FilterBuilder {
    FilterBuilder::new()
        .cutoff(OPEN as f64)
        .resonance(0.3)
        .mix(Mix::DRY)
}

/// Low-pass at `cutoff`; at `OPEN` or above, the filter is bypassed.
fn set_cutoff(filter: &mut FilterHandle, cutoff: f32, tween: Tween) {
    let open = cutoff >= OPEN;
    filter.set_cutoff(cutoff.min(OPEN) as f64, tween);
    filter.set_mix(if open { Mix::DRY } else { Mix::WET }, tween);
}

pub struct Engine<B: Backend = kira::backend::DefaultBackend> {
    manager: AudioManager<B>,
    buses: Vec<TrackHandle>,
    bus_db: [f32; 6],
    sounds: Vec<StaticSoundData>,
    /// The reverbs of the world and the radio buses, in that order.
    rooms: [SendTrackHandle; 2],
    layers: [Option<StaticSoundHandle>; 3],
    layer_tracks: Vec<(TrackHandle, FilterHandle)>,
    layer_set: [(f32, f32, f32); 3],
    voices: Vec<Voice>,
    /// World sounds that need no voice (flat and dry: stingers, team
    /// chimes, cues with no place), playing straight on the World bus.
    direct: Vec<(Sound, StaticSoundHandle)>,
    radio: Voice,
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
        // The room: a short, damped reverb, one for each bus that sends to
        // it; how much of each sound reaches it is the voice's send, set by
        // where the listener stands.
        let mut room = || {
            manager
                .add_send_track(
                    SendTrackBuilder::new().with_effect(
                        ReverbBuilder::new()
                            .feedback(0.72)
                            .damping(0.55)
                            .mix(Mix::WET),
                    ),
                )
                .map_err(|e| e.to_string())
        };
        let rooms = [room()?, room()?];
        let mut buses = Vec::new();
        for _ in Bus::ALL {
            buses.push(
                manager
                    .add_sub_track(TrackBuilder::new())
                    .map_err(|e| e.to_string())?,
            );
        }
        let voices = (0..WORLD_VOICES)
            .map(|_| Voice::new(&mut buses[Bus::World as usize], &rooms[0]))
            .collect::<Result<Vec<_>, _>>()?;
        let radio = Voice::new(&mut buses[Bus::Radio as usize], &rooms[1])?;
        let mut layer_tracks = Vec::new();
        for _ in Layer::ALL {
            let mut builder = TrackBuilder::new();
            let filter = builder.add_effect(filter());
            let track = buses[Bus::Ambience as usize]
                .add_sub_track(builder)
                .map_err(|e| e.to_string())?;
            layer_tracks.push((track, filter));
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
            rooms,
            layers: [None, None, None],
            layer_tracks,
            layer_set: [(f32::NAN, f32::NAN, f32::NAN); 3],
            voices,
            direct: Vec::new(),
            radio,
        })
    }

    fn data(&self, sound: Sound) -> StaticSoundData {
        self.sounds[sound as usize].clone()
    }
}

impl<B: Backend> Speaker for Engine<B> {
    fn play(&mut self, sound: Sound, bus: Bus, shot: Shot) -> bool {
        let data = self
            .data(sound)
            .volume(Decibels(db(shot.gain)))
            .panning(Panning(shot.pan.clamp(-1.0, 1.0)))
            .start_time(StartTime::Delayed(Duration::from_secs_f32(
                shot.delay.max(0.0),
            )));
        let voice = match bus {
            Bus::Radio => {
                if self.radio.busy() {
                    return false;
                }
                &mut self.radio
            }
            Bus::World => {
                self.direct
                    .retain(|(_, h)| h.state() != PlaybackState::Stopped);
                let ringing = self
                    .voices
                    .iter()
                    .filter_map(|v| v.playing.as_ref().filter(|_| v.busy()))
                    .chain(self.direct.iter());
                let mut again = ringing.filter(|(s, _)| *s == sound);
                // A world sound does not restart on itself within REFRACTORY
                // (a deposit reported on two frames in a row reads as a flam),
                // and an alert still sounding is not stacked on itself (a
                // low buffer repeats its alert).
                if again.any(|(_, h)| shot.alert || h.position() < REFRACTORY) {
                    return false;
                }
                if !shot.shaped() {
                    return match self.buses[Bus::World as usize].play(data) {
                        Ok(handle) => {
                            self.direct.push((sound, handle));
                            true
                        }
                        Err(_) => false,
                    };
                }
                // An idle voice, alerts first on their own; with all of
                // them ringing or fading, the cue is dropped rather than
                // cut into a sound still heard.
                let routine = WORLD_VOICES - ALERT_VOICES;
                let mut order: Vec<usize> = (0..WORLD_VOICES).collect();
                if shot.alert {
                    order.rotate_left(routine);
                } else {
                    order.truncate(routine);
                }
                let Some(i) = order.into_iter().find(|&i| !self.voices[i].busy()) else {
                    return false;
                };
                &mut self.voices[i]
            }
            _ => return self.buses[bus as usize].play(data).is_ok(),
        };
        let room = &self.rooms[if bus == Bus::Radio { 1 } else { 0 }];
        voice.shape(room, shot.cutoff, shot.wet);
        match voice.track.play(data) {
            Ok(handle) => {
                voice.playing = Some((sound, handle));
                true
            }
            Err(_) => false,
        }
    }

    fn layer(&mut self, layer: Layer, gain: f32, pan: f32, cutoff: f32) {
        let i = layer as usize;
        let (old_gain, old_pan, old_cutoff) = self.layer_set[i];
        if (db(gain) - db(old_gain)).abs() < 0.2
            && (pan - old_pan).abs() < 0.01
            && (cutoff / old_cutoff - 1.0).abs() < 0.05
        {
            return;
        }
        self.layer_set[i] = (gain, pan, cutoff);
        set_cutoff(&mut self.layer_tracks[i].1, cutoff, tween(150));
        if self.layers[i].is_none() {
            if gain <= 0.001 {
                return;
            }
            let data = self
                .data(layer.sound())
                .loop_region(..)
                .volume(Decibels::SILENCE)
                .panning(Panning(pan));
            self.layers[i] = self.layer_tracks[i].0.play(data).ok();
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
                // The bus's reverb return follows the bus.
                let room = match Bus::ALL[i - 1] {
                    Bus::World => Some(&mut self.rooms[0]),
                    Bus::Radio => Some(&mut self.rooms[1]),
                    _ => None,
                };
                if let Some(room) = room {
                    room.set_volume(Decibels(level), tween(40));
                }
            }
        }
    }

    fn stop(&mut self) {
        self.radio.stop();
        for (_, handle) in &mut self.direct {
            handle.stop(tween(40));
        }
        for voice in &mut self.voices {
            voice.stop();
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

#[cfg(test)]
mod tests {
    use super::*;

    const RATE: u32 = 44_100;

    fn capture() -> (Engine<Capture>, Arc<Mutex<Option<Renderer>>>) {
        let slot = Arc::new(Mutex::new(None));
        let engine = Engine::new(CaptureSettings {
            rate: RATE,
            renderer: slot.clone(),
        })
        .unwrap();
        (engine, slot)
    }

    #[test]
    fn a_muted_bus_mutes_its_reverb() {
        let (mut engine, slot) = capture();
        let shot = Shot {
            gain: 1.0,
            pan: 0.3,
            delay: 0.0,
            cutoff: 3_000.0,
            wet: 1.0,
            alert: false,
        };
        // Peak of the mix over a second after `sound` on `bus`, with that
        // bus at `level` and the others at full; what was playing stops
        // and the bus settles first.
        let mut peak = |sound, bus: Bus, level| {
            let mut gains = [1.0; 5];
            gains[bus as usize] = level;
            engine.buses(1.0, gains);
            engine.stop();
            let mut out = Vec::new();
            render(&slot, &mut out, RATE as usize / 5);
            assert!(engine.play(sound, bus, shot));
            out.clear();
            render(&slot, &mut out, RATE as usize);
            out.iter().fold(0.0f32, |m, s| m.max(s.abs()))
        };
        for (sound, bus) in [
            (Sound::Leviathan, Bus::World),
            (Sound::RadioFourierReturning, Bus::Radio),
        ] {
            assert!(peak(sound, bus, 1.0) > 0.05, "{bus:?} plays at full");
            // Under -80 dB: the earlier bus's reverb tail is still dying.
            let muted = peak(sound, bus, 0.0);
            assert!(muted < 1e-4, "{bus:?} muted, reverb too: {muted}");
        }
    }

    #[test]
    fn alerts_keep_voices_and_a_busy_voice_is_never_reshaped() {
        let (mut engine, slot) = capture();
        let placed = Shot {
            cutoff: 3_000.0,
            wet: 0.3,
            ..Shot::flat(1.0)
        };
        let alert = Shot {
            alert: true,
            ..placed
        };
        let routine = [
            Sound::DepositThermal,
            Sound::DepositPower,
            Sound::DepositBio,
            Sound::Process,
            Sound::Gather,
            Sound::Repel,
            Sound::Quarantine,
            Sound::Ice,
            Sound::Message,
        ];
        let played: Vec<bool> = routine
            .iter()
            .map(|&s| engine.play(s, Bus::World, placed))
            .collect();
        let free = WORLD_VOICES - ALERT_VOICES;
        assert!(played[..free].iter().all(|p| *p));
        assert!(!played[free], "routine work never takes an alert voice");
        // Alerts still play, one voice each however often they repeat.
        assert!(engine.play(Sound::Critical, Bus::World, alert));
        assert!(!engine.play(Sound::Critical, Bus::World, alert));
        assert!(engine.play(Sound::Leviathan, Bus::World, alert));
        assert!(
            !engine.play(Sound::Failed, Bus::World, alert),
            "all ringing"
        );
        // A flat sound (a stinger) needs no voice.
        assert!(engine.play(Sound::Win, Bus::World, Shot::flat(1.0)));

        // A stopped voice stays busy until its 40 ms fade ends.
        engine.stop();
        let mut out = Vec::new();
        render(&slot, &mut out, RATE as usize / 100);
        assert!(
            !engine.play(Sound::Front, Bus::World, placed),
            "still fading"
        );
        render(&slot, &mut out, RATE as usize * 6 / 100);
        assert!(engine.play(Sound::Front, Bus::World, placed), "faded out");
    }
}
