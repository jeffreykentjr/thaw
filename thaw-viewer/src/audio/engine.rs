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
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
use kira::sound::{
    FromFileError,
    streaming::{StreamingSoundData, StreamingSoundHandle},
};
use kira::track::{MainTrackBuilder, SendTrackBuilder, SendTrackHandle, TrackBuilder, TrackHandle};
use kira::{AudioManager, AudioManagerSettings, Decibels, Frame, Mix, Panning, StartTime, Tween};

/// Gain the bus compressor adds back, which sets the mix's loudness.
const MAKEUP_DB: f32 = 8.7;

/// Leave room under a report, whichever starts first.
const HISS_UNDER_SPEECH: Decibels = Decibels(-10.);

/// Seconds before a world sound may start again on itself.
const REFRACTORY: f64 = 0.15;

use super::bank::Sound;
use super::mix::{Bus, Layer, OPEN, Shot, Speaker, db};

/// World one-shots that can ring at once, each on its own filtered voice.
/// The last `ALERT_VOICES` of them take only alerts.
const WORLD_VOICES: usize = 10;
const ALERT_VOICES: usize = 2;

/// How far into the motor's start its loop comes in.
const WORK_ENTRY: Duration = Duration::from_millis(1200);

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
        let filter = add_filter(&mut builder);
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

// On some CPUs a decaying filter or reverb costs more to mix than the
// original sound once its feedback falls into the subnormal range. Apply
// a -480 dBFS bias before each, alternating polarity every mixer block.
struct DenormalGuard(f32);

fn denormal_guard() -> Box<dyn Effect> {
    Box::new(DenormalGuard(1e-24))
}

impl Effect for DenormalGuard {
    fn process(&mut self, input: &mut [Frame], _dt: f64, _info: &Info) {
        self.0 = -self.0;
        for frame in input {
            frame.left += self.0;
            frame.right += self.0;
        }
    }
}

/// A Butterworth low-pass, passed through dry until a cutoff is set.
fn add_filter(builder: &mut TrackBuilder) -> FilterHandle {
    builder.add_built_effect(denormal_guard());
    builder.add_effect(
        FilterBuilder::new()
            .cutoff(OPEN as f64)
            .resonance(0.3)
            .mix(Mix::DRY),
    )
}

/// Low-pass at `cutoff`; at `OPEN` or above, the filter is bypassed.
fn set_cutoff(filter: &mut FilterHandle, cutoff: f32, tween: Tween) {
    let open = cutoff >= OPEN;
    filter.set_cutoff(cutoff.min(OPEN) as f64, tween);
    filter.set_mix(if open { Mix::DRY } else { Mix::WET }, tween);
}

/// The desktop game can also record itself; everything else plays straight
/// to the default device.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
pub type Device = super::device::Device;
#[cfg(not(all(feature = "expedition", not(target_arch = "wasm32"))))]
pub type Device = kira::backend::DefaultBackend;

pub struct Engine<B: Backend = Device> {
    manager: AudioManager<B>,
    buses: Vec<TrackHandle>,
    bus_db: [f32; 6],
    sounds: Vec<StaticSoundData>,
    /// The reverbs of the world and the radio buses, in that order.
    rooms: [SendTrackHandle; 2],
    layers: [Option<StaticSoundHandle>; Layer::ALL.len()],
    layer_tracks: Vec<(TrackHandle, FilterHandle)>,
    layer_set: [(f32, f32, f32); Layer::ALL.len()],
    voices: Vec<Voice>,
    /// World sounds that need no voice (flat and dry: stingers, team
    /// chimes, cues with no place), playing straight on the World bus.
    direct: Vec<(Sound, StaticSoundHandle)>,
    radio: Voice,
    hiss: Option<StaticSoundHandle>,
    /// A radio line is sounding.
    speaking: bool,
    take_index: [u8; Sound::ALL.len()],
    work: Voice,
    work_shot: Option<Shot>,
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    score: Score,
}

/// The music's own track: a low-pass for the pause menu, and the piece on it.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
struct Score {
    track: TrackHandle,
    filter: FilterHandle,
    held: bool,
    playing: Option<StreamingSoundHandle<FromFileError>>,
}

// CPAL's ALSA default can negotiate a 512-frame period and then limit
// the buffer to two periods. PipeWire can ask for 2048 frames at once.
// Request enough for that graph cycle even when another app sets its size.
// The 128-frame DSP blocks inside the mixer are independent of this buffer.
#[cfg(target_os = "linux")]
fn linux_output() -> Option<kira::backend::cpal::CpalBackendSettings> {
    use kira::backend::cpal::{
        CpalBackendSettings,
        cpal::{
            BufferSize, default_host,
            traits::{DeviceTrait, HostTrait},
        },
    };
    let device = default_host().default_output_device()?;
    let mut config = device.default_output_config().ok()?.config();
    config.buffer_size = BufferSize::Fixed(1024);
    Some(CpalBackendSettings {
        // Let Kira continue to follow changes in the default device.
        device: None,
        config: Some(config),
    })
}

impl Engine {
    pub(super) fn open() -> Result<Self, String> {
        // A recording needs no device, so do not look for one.
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        if super::device::record_path().is_some() {
            return Self::new(Default::default());
        }
        #[cfg(target_os = "linux")]
        if let Some(settings) = linux_output() {
            match Self::new(settings) {
                Ok(engine) => return Ok(engine),
                Err(_) => bevy::log::warn!("Retrying audio with the device's default buffer"),
            }
        }
        Self::new(Default::default())
    }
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
                    SendTrackBuilder::new()
                        .with_built_effect(denormal_guard())
                        .with_effect(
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
        let work = Voice::new(&mut buses[Bus::World as usize], &rooms[0])?;
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        let score = {
            let mut builder = TrackBuilder::new();
            let filter = add_filter(&mut builder);
            let track = buses[Bus::Music as usize]
                .add_sub_track(builder)
                .map_err(|e| e.to_string())?;
            Score {
                track,
                filter,
                held: false,
                playing: None,
            }
        };
        let mut layer_tracks = Vec::new();
        for _ in Layer::ALL {
            let mut builder = TrackBuilder::new();
            let filter = add_filter(&mut builder);
            let track = buses[Bus::Ambience as usize]
                .add_sub_track(builder)
                .map_err(|e| e.to_string())?;
            layer_tracks.push((track, filter));
        }
        let sounds = Sound::ALL
            .iter()
            .map(|&s| load_sound(s, super::bank::contact_bytes(s)))
            .collect::<Result<Vec<_>, _>>()?;
        Ok(Engine {
            manager,
            buses,
            bus_db: [f32::NAN; 6],
            sounds,
            rooms,
            layers: [const { None }; Layer::ALL.len()],
            layer_tracks,
            layer_set: [(f32::NAN, f32::NAN, f32::NAN); Layer::ALL.len()],
            voices,
            direct: Vec::new(),
            radio,
            hiss: None,
            take_index: [0; Sound::ALL.len()],
            speaking: false,
            work,
            work_shot: None,
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            score,
        })
    }

    // Keep duplicate suppression and voice allocation on the logical sound.
    // A dropped or repeated report must not consume a new recording.
    fn play_take(&mut self, sound: Sound, bus: Bus, shot: Shot, data: StaticSoundData) -> bool {
        let data = data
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

    /// A brief band of the bundled wind makes a burst of radio static.
    /// Keep the headset voice free for incoming reports, even mid-burst.
    pub(super) fn surge_hiss(&mut self) {
        let mut clip = self.data(Sound::Wind);
        let rate = clip.sample_rate as usize;
        let count = (rate * 55 / 100).min(clip.frames.len());
        let mut hiss = Vec::with_capacity(count);
        let (mut slow, mut fast) = (0_f32, 0_f32);
        for (i, frame) in clip.frames.iter().take(count).enumerate() {
            // Subtract two low-pass filters to leave the handset band.
            let sample = frame.as_mono().left;
            slow += 0.15 * (sample - slow);
            fast += 0.50 * (sample - fast);
            let attack = i as f32 / (rate as f32 * 0.011);
            let release = (count - 1 - i) as f32 / (rate as f32 * 0.095);
            hiss.push(Frame::from_mono(
                (fast - slow) * attack.min(release).min(1.),
            ));
        }
        clip.frames = hiss.into();
        if self.radio.busy() {
            clip = clip.volume(HISS_UNDER_SPEECH);
        }
        self.hiss = self.buses[Bus::Radio as usize].play(clip).ok();
    }

    pub(super) fn data(&self, sound: Sound) -> StaticSoundData {
        self.sounds[sound as usize].clone()
    }
}

/// The score streams from the binary: a decoded piece would hold about
/// 20 MB a minute.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
impl<B: Backend> Engine<B> {
    pub fn music_play(&mut self, piece: &super::music::Piece, fade: f32) {
        self.music_clear(fade);
        let data = match StreamingSoundData::from_cursor(Cursor::new(piece.bytes)) {
            Ok(data) => data
                .volume(Decibels(piece.level))
                .fade_in_tween(tween((fade * 1000.) as u64)),
            Err(e) => {
                bevy::log::warn!("music {:?}: {e}", piece.title);
                return;
            }
        };
        self.score.playing = self.score.track.play(data).ok();
    }

    /// Fade out the piece that is playing. It keeps sounding while it fades.
    pub fn music_clear(&mut self, fade: f32) {
        if let Some(mut handle) = self.score.playing.take() {
            handle.stop(tween((fade * 1000.) as u64));
        }
    }

    pub fn music_sounding(&self) -> bool {
        self.score
            .playing
            .as_ref()
            .is_some_and(|h| h.state() != PlaybackState::Stopped)
    }

    /// While a shift is held, its music goes on behind a closed door.
    pub fn music_place(&mut self, held: bool) {
        if self.score.held != held {
            self.score.held = held;
            set_cutoff(
                &mut self.score.filter,
                if held { 650. } else { OPEN },
                tween(350),
            );
            self.score
                .track
                .set_volume(Decibels(if held { -7. } else { 0. }), tween(350));
        }
    }
}

/// Candidate failures retain the bundled generic sound. The material identity
/// stays attached to the executed contact, so fallback never reclassifies it.
pub(super) fn load_sound(
    sound: Sound,
    candidate: Option<&[u8]>,
) -> Result<StaticSoundData, String> {
    if let Some(bytes) = candidate {
        let decoded = if bytes.len() > 1_048_576 {
            Err("optional sound exceeds 1 MiB".into())
        } else {
            StaticSoundData::from_cursor(Cursor::new(bytes))
                .map_err(|error| error.to_string())
                .and_then(|data| {
                    if sound.action() {
                        validate_action(&data)
                    } else {
                        validate_contact(&data)
                    }
                    .map(|()| data)
                })
        };
        match decoded {
            Ok(data) => return Ok(data),
            Err(error) => bevy::log::warn!(
                "{sound:?}: {error}; using {}",
                if sound.phase() {
                    "silence"
                } else {
                    "its bundled fallback"
                }
            ),
        }
    }
    let fallback = if sound.contact() {
        Sound::Gather
    } else {
        sound
    };
    let mut data = StaticSoundData::from_cursor(Cursor::new(fallback.bytes()))
        .map_err(|error| format!("{sound:?}: {error}"))?;
    // A pack that supplies a phase and gets it wrong is silent there, rather
    // than playing the bundled sound of another device.
    if sound.phase() && candidate.is_some() {
        data.frames = vec![Frame::ZERO; 4410].into();
    }
    Ok(data)
}

fn validate_action(data: &StaticSoundData) -> Result<(), String> {
    let rate = data.sample_rate as usize;
    if rate == 0 || !(0.1..=6.0).contains(&(data.frames.len() as f64 / rate as f64)) {
        return Err("action sound must last 0.1 to 6 seconds".into());
    }
    let mut peak = 0.0_f32;
    for frame in data.frames.iter() {
        if !frame.left.is_finite() || !frame.right.is_finite() {
            return Err("action sound has nonfinite samples".into());
        }
        peak = peak.max(frame.left.abs()).max(frame.right.abs());
    }
    if peak == 0.0
        || peak > 10_f32.powf(-1.0 / 20.0)
        || reconstructed_contact_peak(&data.frames) > 10_f64.powf(-1.0 / 20.0)
    {
        return Err(
            "action sound must be nonzero with at least 1 dB decoded and reconstructed headroom"
                .into(),
        );
    }
    Ok(())
}

fn validate_contact(data: &StaticSoundData) -> Result<(), String> {
    let rate = data.sample_rate as usize;
    let frames = &data.frames;
    if rate == 0 || !(0.15..=0.5).contains(&(frames.len() as f64 / rate as f64)) {
        return Err("contact must last 0.15 to 0.5 seconds".into());
    }
    let mut peak = 0.0_f32;
    let mut peak_at = 0;
    for (i, frame) in frames.iter().enumerate() {
        if !frame.left.is_finite() || !frame.right.is_finite() {
            return Err("contact has nonfinite samples".into());
        }
        let amplitude = frame.left.abs().max(frame.right.abs());
        if amplitude > peak {
            peak = amplitude;
            peak_at = i;
        }
    }
    if peak == 0.0 || peak > 10_f32.powf(-1.0 / 20.0) {
        return Err("contact must be nonzero and decoded peak at most -1 dBFS".into());
    }
    if reconstructed_contact_peak(frames) > 10_f64.powf(-1.0 / 20.0) {
        return Err("contact reconstructed 4x peak must be at most -1 dBTP".into());
    }
    let power = |slice: &[Frame]| {
        slice
            .iter()
            .map(|f| (f.left as f64).powi(2) + (f.right as f64).powi(2))
            .sum::<f64>()
            / slice.len() as f64
    };
    let onset = rate / 10;
    let tail = rate / 25;
    if onset == 0
        || tail == 0
        || peak_at >= onset
        || power(&frames[frames.len() - tail..]) >= 0.01 * power(&frames[..onset])
    {
        return Err("contact must peak in its first 100 ms and decay by 20 dB".into());
    }
    Ok(())
}

/// Four samples per source frame, with a 32-tap Kaiser-windowed sinc (beta 9)
/// and mirrored edges. These are the explicit 4x SWResampler settings used by
/// the offline authoring check. Evaluate both channels on native and WASM;
/// sample peaks alone miss contacts whose largest pressure lies between them.
fn reconstructed_contact_peak(frames: &[Frame]) -> f64 {
    const TAPS: usize = 32;
    fn bessel0(x: f64) -> f64 {
        let mut sum = 1.0;
        let mut term = 1.0;
        for k in 1..64 {
            term *= (x / (2.0 * k as f64)).powi(2);
            sum += term;
            if term < sum * f64::EPSILON {
                break;
            }
        }
        sum
    }
    let normalizer = bessel0(9.0);
    let mut filters = [[0.0; TAPS]; 4];
    // Phase zero is the original frame. The other three interpolate its gaps.
    filters[0][15] = 1.0;
    for (phase, filter) in filters.iter_mut().enumerate().take(3).skip(1) {
        for (tap, coefficient) in filter.iter_mut().enumerate() {
            let distance = tap as f64 - 15.0 - phase as f64 / 4.0;
            let angle = std::f64::consts::PI * distance;
            let sinc = angle.sin() / angle;
            let radius = distance / 16.0;
            let window = bessel0(9.0 * (1.0 - radius * radius).max(0.0).sqrt());
            *coefficient = sinc * window / normalizer;
        }
    }
    for tap in 0..TAPS {
        filters[3][tap] = filters[1][TAPS - 1 - tap];
    }
    let frame_at = |index: isize| {
        // Fold repeatedly for unusually low-rate clips with fewer than 16
        // frames as well. Admission must fall back rather than index outside.
        let index = index.unsigned_abs() % (2 * frames.len());
        let index = if index >= frames.len() {
            2 * frames.len() - index - 1
        } else {
            index
        };
        frames[index]
    };
    let mut peak = 0.0_f64;
    for index in 0..frames.len() {
        for filter in &filters {
            let mut left = 0.0;
            let mut right = 0.0;
            for (tap, coefficient) in filter.iter().enumerate() {
                let frame = frame_at(index as isize + tap as isize - 15);
                left += frame.left as f64 * coefficient;
                right += frame.right as f64 * coefficient;
            }
            peak = peak.max(left.abs()).max(right.abs());
        }
    }
    peak
}

impl<B: Backend> Speaker for Engine<B> {
    fn work(&mut self, work: Option<(Sound, Shot)>) {
        let Some((sound, shot)) = work else {
            self.work_shot = None;
            if self
                .work
                .playing
                .as_ref()
                .is_some_and(|(_, h)| h.state() == PlaybackState::Playing)
            {
                self.work.stop();
            }
            return;
        };
        if self.work.playing.as_ref().is_some_and(|(s, _)| *s != sound) {
            self.work.stop();
            self.work_shot = None;
        }
        if self.work_shot == Some(shot)
            && self
                .work
                .playing
                .as_ref()
                .is_some_and(|(_, h)| h.state() == PlaybackState::Playing)
        {
            return;
        }
        self.work_shot = Some(shot);
        set_cutoff(&mut self.work.filter, shot.cutoff, tween(40));
        let _ = self
            .work
            .track
            .set_send(self.rooms[0].id(), Decibels(db(shot.wet)), tween(40));
        if let Some((_, handle)) = &mut self.work.playing
            && handle.state() == PlaybackState::Playing
        {
            handle.set_volume(Decibels(db(shot.gain)), tween(40));
            handle.set_panning(Panning(shot.pan.clamp(-1.0, 1.0)), tween(40));
            return;
        }
        if self.work.busy() {
            return;
        }
        // The motor's start (`ProcessStart`) runs into its loop.
        let entry = if sound == Sound::ProcessWork {
            WORK_ENTRY
        } else {
            Duration::ZERO
        };
        let data = self
            .data(sound)
            .loop_region(..)
            .volume(Decibels(db(shot.gain)))
            .panning(Panning(shot.pan.clamp(-1.0, 1.0)))
            .start_time(StartTime::Delayed(entry))
            .fade_in_tween(Tween {
                start_time: StartTime::Delayed(entry),
                ..tween(80)
            });
        if let Ok(handle) = self.work.track.play(data) {
            self.work.playing = Some((sound, handle));
        }
    }
    fn play(&mut self, sound: Sound, bus: Bus, shot: Shot) -> bool {
        let index = self.take_index[sound as usize];
        let take = sound.take(index);
        let mut data = self.data(take);
        // The world drops under speech; an alert that starts then does not.
        let over = if shot.alert && self.speaking {
            2.0
        } else {
            1.0
        };
        let shot = Shot {
            gain: shot.gain * over * 10f32.powf(take.level() / 20.),
            ..shot
        };
        if sound == Sound::Repel {
            // The charge rises until the pulse leaves.
            let ringing = self.voices.iter_mut().filter_map(|v| v.playing.as_mut());
            for (_, handle) in ringing
                .map(|(s, h)| (*s, h))
                .chain(self.direct.iter_mut().map(|(s, h)| (*s, h)))
                .filter(|(s, _)| *s == Sound::RepelCharge)
            {
                handle.stop(tween(40));
            }
        }
        if bus == Bus::World && !shot.alert {
            // No two strokes or steps alike: up to 3% in speed, in an order
            // that repeats only with the replay.
            data = data.playback_rate(1.0 + 0.03 * (f64::from(index) * 2.4).sin());
        }
        if !self.play_take(sound, bus, shot, data) {
            return false;
        }
        if bus == Bus::Radio
            && let Some(hiss) = &mut self.hiss
        {
            hiss.set_volume(HISS_UNDER_SPEECH, tween(15));
        }
        self.take_index[sound as usize] = index.wrapping_add(1);
        true
    }

    fn layer(&mut self, layer: Layer, gain: f32, pan: f32, cutoff: f32) {
        let i = layer as usize;
        let gain = gain * 10f32.powf(layer.sound().level() / 20.);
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
            // The scientist walks out of a storm and a surge dies down;
            // neither switches off.
            let ms = if matches!(layer, Layer::Storm | Layer::Surge) && gain <= 0.001 {
                4000
            } else {
                150
            };
            handle.set_volume(Decibels(db(gain)), tween(ms));
            handle.set_panning(Panning(pan.clamp(-1.0, 1.0)), tween(150));
        }
    }

    fn buses(&mut self, master: f32, gains: [f32; 5]) {
        // Follow actual speech playback, including its release. A muted
        // headset should never lower the rest of the mix.
        let speaking = gains[Bus::Radio as usize] > 0.001 && self.radio.busy();
        self.speaking = speaking;
        let mut levels = [0.0; 6];
        levels[0] = db(master);
        for bus in Bus::ALL {
            let gain = match (speaking, bus) {
                (true, Bus::Ambience | Bus::Music) => 0.56,
                (true, Bus::World) => 0.38,
                _ => 1.0,
            };
            levels[bus as usize + 1] = db(gains[bus as usize] * gain);
        }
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
                let fade = if speaking || level <= -60.0 { 15 } else { 350 };
                self.buses[i - 1].set_volume(Decibels(level), tween(fade));
                // The bus's reverb return follows the bus.
                let room = match Bus::ALL[i - 1] {
                    Bus::World => Some(&mut self.rooms[0]),
                    Bus::Radio => Some(&mut self.rooms[1]),
                    _ => None,
                };
                if let Some(room) = room {
                    room.set_volume(Decibels(level), tween(fade));
                }
            }
        }
    }

    fn stop(&mut self) {
        self.take_index.fill(0);
        self.radio.stop();
        if let Some(mut handle) = self.hiss.take() {
            handle.stop(tween(40));
        }
        self.work.stop();
        self.work_shot = None;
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
    targets: VecDeque<(u64, f32)>,
    cursor: u64,
    gain: f32,
    lookahead: usize,
    attack: f32,
    release: f32,
}

impl Limiter {
    /// Sample-peak ceiling, 10^(-1.5/20): true peaks land near -1 dBTP.
    const CEILING: f32 = 0.841;

    // Only store peaks that can affect the lookahead minimum. A later,
    // stronger peak stays in the window longer and supersedes weaker ones.
    // Every peak enters and leaves at most once, with no callback allocation.
    fn minimum(&mut self, target: f32) -> f32 {
        if self
            .targets
            .front()
            .is_some_and(|&(end, _)| end == self.cursor)
        {
            self.targets.pop_front();
        }
        if target < 1.0 {
            while self.targets.back().is_some_and(|&(_, v)| v >= target) {
                self.targets.pop_back();
            }
            self.targets
                .push_back((self.cursor + self.lookahead as u64, target));
        }
        self.cursor += 1;
        self.targets.front().map_or(1.0, |&(_, v)| v)
    }
}

impl Default for Limiter {
    fn default() -> Self {
        let mut limiter = Limiter {
            delay: VecDeque::new(),
            targets: VecDeque::new(),
            cursor: 0,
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
        self.targets = VecDeque::with_capacity(self.lookahead);
        self.cursor = 0;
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
            let out = self.delay.pop_front().unwrap_or(Frame::ZERO);
            self.delay.push_back(*frame);
            let need = self.minimum(target);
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

    // Exercise the actual Linux stream. A device-free mixdown cannot
    // catch a buffer that is smaller than one desktop audio cycle.
    #[cfg(target_os = "linux")]
    #[test]
    #[ignore = "run in release mode on a private PipeWire sink with a 2048-frame quantum"]
    fn desktop_audio_keeps_up_with_the_device() {
        let mut engine = Engine::open().unwrap();
        engine.buses(1., [0.6, 1., 0.35, 0.4, 0.8]);
        engine.layer(Layer::Wind, 0.2, 0., OPEN);
        assert!(engine.play(Sound::RadioKeplerPacked, Bus::Radio, Shot::flat(0.5)));
        let backend = engine.manager.backend_mut();
        #[cfg(feature = "expedition")]
        let backend = backend.speakers();
        // The stream manager forwards driver errors every half second.
        for _ in 0..4 {
            std::thread::sleep(Duration::from_millis(500));
            assert!(backend.pop_cpu_usage().is_some(), "no audio callbacks");
            while backend.pop_cpu_usage().is_some() {}
            if let Some(error) = backend.pop_error() {
                panic!("audio stream: {error}");
            }
        }
        assert_eq!(backend.num_stream_errors_discarded(), Some(0));
    }

    #[test]
    fn limiter_matches_the_full_lookahead_window_without_growing() {
        let mut limiter = Limiter::default();
        for rate in [44_100, 48_000, 96_000] {
            limiter.on_change_sample_rate(rate);
            let capacity = limiter.targets.capacity();
            let mut window = VecDeque::from(vec![1.0_f32; limiter.lookahead]);
            for i in 0..limiter.lookahead * 6 {
                let target = match i / limiter.lookahead {
                    0 => (i + 1) as f32 / (limiter.lookahead + 1) as f32,
                    2 => ((i * 53) % 97) as f32 / 97.,
                    4 => 0.4,
                    _ => 1.0,
                };
                window.pop_front();
                window.push_back(target);
                let previous = window.iter().copied().fold(1.0, f32::min);
                assert_eq!(limiter.minimum(target), previous);
                assert_eq!(limiter.targets.capacity(), capacity);
            }
        }
    }

    #[test]
    fn material_contact_decoding_retains_generic_for_missing_or_invalid_samples() {
        let generic = load_sound(Sound::Gather, None).unwrap();
        for sound in [
            Sound::GatherCrystal,
            Sound::GatherOre,
            Sound::GatherBiological,
        ] {
            for bytes in [None, Some(b"invalid Vorbis".as_slice()), Some(&[])] {
                assert!(load_sound(sound, bytes).unwrap() == generic);
            }
        }
    }

    #[test]
    fn material_contact_decoded_headroom_and_decay_are_required() {
        let mut data = load_sound(Sound::Gather, None).unwrap();
        data.sample_rate = RATE;
        let frames = (0..(RATE / 4))
            .map(|i| {
                let time = i as f32 / RATE as f32;
                Frame::from_mono(0.5 * (time * 1200.0).sin() * (-30.0 * time).exp())
            })
            .collect::<Vec<_>>();
        data.frames = frames.clone().into();
        assert!(validate_contact(&data).is_ok());
        for bad in [f32::NAN, f32::INFINITY, 0.92] {
            let mut invalid = frames.clone();
            invalid[40] = Frame::from_mono(bad);
            data.frames = invalid.into();
            assert!(validate_contact(&data).is_err(), "invalid decoded {bad}");
        }
        data.frames = vec![Frame::from_mono(0.0); RATE as usize / 4].into();
        assert!(validate_contact(&data).is_err());
        data.frames = vec![Frame::from_mono(0.3); RATE as usize / 4].into();
        assert!(validate_contact(&data).is_err());
        let mut late = frames;
        late[(RATE / 5) as usize] = Frame::from_mono(0.8);
        data.frames = late.into();
        assert!(validate_contact(&data).is_err());
    }

    #[test]
    fn material_contact_reconstruction_checks_both_channels_between_samples() {
        let mut data = load_sound(Sound::Gather, None).unwrap();
        data.sample_rate = RATE;
        for right_channel in [false, true] {
            let frames = (0..RATE / 4)
                .map(|i| {
                    let time = i as f32 / RATE as f32;
                    let value = 1.08
                        * (std::f32::consts::FRAC_PI_2 * i as f32 + std::f32::consts::FRAC_PI_4)
                            .sin()
                        * (-30.0 * time).exp();
                    if right_channel {
                        Frame {
                            left: 0.0,
                            right: value,
                        }
                    } else {
                        Frame {
                            left: value,
                            right: 0.0,
                        }
                    }
                })
                .collect::<Vec<_>>();
            assert!(
                frames
                    .iter()
                    .all(|f| f.left.abs().max(f.right.abs()) < 10_f32.powf(-1.0 / 20.0))
            );
            assert!(reconstructed_contact_peak(&frames) > 1.0);
            data.frames = frames.into();
            assert!(
                validate_contact(&data)
                    .unwrap_err()
                    .contains("reconstructed")
            );
        }
    }

    #[test]
    fn material_contact_low_rate_short_frame_data_falls_back_without_panicking() {
        let mut data = load_sound(Sound::Gather, None).unwrap();
        data.sample_rate = 4;
        data.frames = vec![Frame::from_mono(0.1)].into();
        assert!(reconstructed_contact_peak(&data.frames).is_finite());
        assert!(validate_contact(&data).is_err());
    }

    #[test]
    fn invalid_action_phases_are_silent_and_old_actions_keep_their_fallback() {
        for sound in [
            Sound::ProcessStart,
            Sound::ProcessWork,
            Sound::RepelCharge,
            Sound::LeviathanRetreat,
        ] {
            let silent = |bytes| {
                let data = load_sound(sound, bytes).unwrap();
                data.frames.iter().all(|f| *f == Frame::ZERO)
            };
            assert!(silent(Some(&b"invalid"[..])), "a broken pack member");
            assert!(!silent(None), "{sound:?} ships with a sound");
        }
        for sound in [Sound::Process, Sound::Repel] {
            assert!(
                load_sound(sound, Some(b"invalid")).unwrap() == load_sound(sound, None).unwrap()
            );
        }
        let mut data = load_sound(Sound::Gather, None).unwrap();
        data.frames = vec![Frame::from_mono(f32::NAN); 4410].into();
        assert!(validate_action(&data).is_err());
        data.frames = vec![Frame::from_mono(0.95); 4410].into();
        assert!(validate_action(&data).is_err());
        data.frames = vec![Frame::from_mono(0.1); 7 * data.sample_rate as usize].into();
        assert!(validate_action(&data).is_err());
    }

    #[test]
    #[ignore = "requires explicit candidate pack, run alone to isolate global selection"]
    fn physical_pack_loop_mutes_room_and_stops_on_reset() {
        let path = std::path::PathBuf::from(std::env::var("THAW_PHYSICAL_TEST_PACK").unwrap());
        let pack =
            crate::art::presentation::parse(&std::fs::read_to_string(&path).unwrap()).unwrap();
        let root = path.parent().unwrap().join(&pack.root);
        let selected: Vec<_> = pack
            .action_sounds
            .keys()
            .map(|key| Sound::from_action_key(key).unwrap())
            .collect();
        crate::art::presentation::install(pack);
        super::super::bank::configure_contact_samples(root.to_str().unwrap());
        let (mut engine, slot) = capture();
        for sound in selected {
            assert!(
                engine.data(sound) != load_sound(sound, None).unwrap(),
                "{sound:?} fell back"
            );
        }
        engine.buses(1.0, [1.0; 5]);
        engine.work(Some((
            Sound::ProcessWork,
            Shot {
                wet: 1.0,
                cutoff: 3000.0,
                ..Shot::flat(1.0)
            },
        )));
        let mut out = Vec::new();
        render(&slot, &mut out, RATE as usize);
        assert!(
            out.iter().any(|s| s.abs() > 0.01),
            "real work candidate must reach the mixer"
        );
        assert!(engine.work.busy());
        assert!(
            engine.voices.iter().all(|v| !v.busy()),
            "work must leave routine and alert voices available"
        );
        let mut gains = [1.0; 5];
        gains[Bus::World as usize] = 0.0;
        engine.buses(1.0, gains);
        out.clear();
        render(&slot, &mut out, RATE as usize / 5);
        out.clear();
        render(&slot, &mut out, RATE as usize / 5);
        assert!(
            out.iter().all(|s| s.abs() < 1e-4),
            "world mute must silence the work room too"
        );
        engine.work(None);
        out.clear();
        render(&slot, &mut out, RATE as usize / 5);
        assert!(!engine.work.busy());
        engine.work(Some((Sound::ProcessWork, Shot::flat(1.0))));
        out.clear();
        render(&slot, &mut out, RATE as usize / 5);
        assert!(engine.work.busy());
        engine.stop();
        out.clear();
        render(&slot, &mut out, RATE as usize / 5);
        assert!(
            !engine.work.busy(),
            "reset cannot retain a stale machinery loop"
        );
    }

    /// Run against real externally authored Vorbis bytes without an audio device.
    /// THAW_CONTACT_TEST_PACK supplies a pack; THAW_CONTACT_REJECT lists classes
    /// expected to use the bundled generic sound (comma-separated, or empty).
    #[test]
    #[ignore = "requires external opt-in contact pack"]
    #[cfg(unix)]
    fn contact_pack_admission() {
        let path = std::path::PathBuf::from(std::env::var("THAW_CONTACT_TEST_PACK").unwrap());
        let pack =
            crate::art::presentation::parse(&std::fs::read_to_string(&path).unwrap()).unwrap();
        let root = path.parent().unwrap().join(&pack.root);
        let rejects = std::env::var("THAW_CONTACT_REJECT").unwrap_or_default();
        let generic = load_sound(Sound::Gather, None).unwrap();
        for (class, name) in &pack.contact_sounds {
            let sound = match class.as_str() {
                "crystal" => Sound::GatherCrystal,
                "ore" => Sound::GatherOre,
                "biological" => Sound::GatherBiological,
                _ => unreachable!(),
            };
            let bytes = super::super::bank::read_contact(&root, name).unwrap_or_default();
            let data = load_sound(sound, Some(&bytes)).unwrap();
            let rejected = data == generic;
            assert_eq!(rejected, rejects.split(',').any(|c| c == class), "{class}");
            println!(
                "{class}: {}",
                if rejected {
                    "generic fallback"
                } else {
                    "actual optional Vorbis"
                }
            );
        }
    }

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
    fn surge_static_is_brief_and_uses_the_headset_without_holding_up_speech() {
        let (mut engine, slot) = capture();
        let mut levels = [1.; 5];
        let mut out = Vec::new();
        engine.buses(1., levels);
        engine.surge_hiss();
        render(&slot, &mut out, RATE as usize);
        assert!(out.iter().any(|v| v.abs() > 0.01));
        assert!(out[out.len() * 3 / 4..].iter().all(|v| v.abs() < 1e-4));

        levels[Bus::Radio as usize] = 0.;
        engine.buses(1., levels);
        render(&slot, &mut out, RATE as usize / 5);
        out.clear();
        engine.surge_hiss();
        assert!(engine.play(Sound::RadioKeplerPacked, Bus::Radio, Shot::flat(1.)));
        render(&slot, &mut out, RATE as usize / 2);
        assert!(out.iter().all(|v| v.abs() < 1e-4));
    }

    #[test]
    fn delivered_speech_makes_room_only_while_audible() {
        let (mut engine, slot) = capture();
        let mut levels = [1.; 5];
        let world = Bus::World as usize + 1;
        let air = Bus::Ambience as usize + 1;
        engine.buses(1., levels);
        assert!(engine.play(Sound::RadioKeplerPacked, Bus::Radio, Shot::flat(1.)));
        engine.buses(1., levels);
        // Boots and tools drop about 8 dB, so they never cover a word.
        assert!(engine.bus_db[air] < 0. && engine.bus_db[world] < -8.);
        assert_eq!(engine.bus_db[Bus::Radio as usize + 1], 0.);
        levels[Bus::Radio as usize] = 0.;
        engine.buses(1., levels);
        assert_eq!(engine.bus_db[world], 0.);
        render(&slot, &mut Vec::new(), RATE as usize * 4);
        engine.buses(1., [1.; 5]);
        assert_eq!(engine.bus_db[air], 0.);
    }

    #[test]
    fn takes_rotate_independently_across_actions_and_restart_on_seek() {
        let (mut engine, _slot) = capture();
        let action = Sound::GatherCrystal;
        let shot = Shot::flat(0.5);
        assert!(engine.play(action, Bus::World, shot));
        assert!(!engine.play(action, Bus::World, shot));
        for expected in [1, 2, 0] {
            assert!(engine.play(Sound::UiClick, Bus::Ui, shot));
            let next = engine.take_index[Sound::UiClick as usize];
            assert_eq!(
                Sound::UiClick.take(next),
                [Sound::UiClick, Sound::UiClickTake2, Sound::UiClickTake3][expected]
            );
        }
        assert_eq!(engine.take_index[action as usize], 1);
        engine.stop();
        assert_eq!(engine.take_index[action as usize], 0);
        assert_eq!(Sound::Critical.take(2), Sound::Critical);
    }

    #[test]
    fn ordinary_gathers_have_distinct_material_contacts() {
        let generic = load_sound(Sound::Gather, None).unwrap();
        let mut heard = vec![generic];
        for sound in [
            Sound::GatherOre,
            Sound::GatherCrystal,
            Sound::GatherBiological,
        ] {
            for index in 0..3 {
                let take = sound.take(index);
                let data = load_sound(take, super::super::bank::contact_bytes(take)).unwrap();
                assert!(!heard.contains(&data));
                validate_contact(&data).unwrap();
                heard.push(data);
            }
        }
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
