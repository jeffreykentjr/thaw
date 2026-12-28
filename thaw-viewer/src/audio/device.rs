//! The desktop output: the speakers, or a file.
//!
//! `THAW_AUDIO_RECORD=out.wav` sends the running game's mix to a WAV at the
//! pace it would have been heard and opens no sound device, so a recorded
//! run is silent on the desktop. `out.jsonl` beside it gets one line per
//! cue, piece of music and radio call, with its time in the recording.
//!
//! A `--clip` capture draws its frames slower or faster than they play, so
//! there the recorder keeps the clip's time (`Pace`): each finished frame
//! adds its own share of samples, starting with the first frame in the file.

use std::fs::File;
use std::io::{BufWriter, Seek, SeekFrom, Write};
use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Arc, Condvar, Mutex, OnceLock};
use std::time::{Duration, Instant};

use kira::backend::cpal::{CpalBackend, CpalBackendSettings};
use kira::backend::{Backend, Renderer};

const RATE: u32 = 48_000;
/// Stereo frames mixed at a time.
const BLOCK: usize = 1024;

static RENDERED: AtomicU64 = AtomicU64::new(0);
static LOG: OnceLock<Mutex<File>> = OnceLock::new();
static CLIP: OnceLock<Arc<Pace>> = OnceLock::new();

/// A clip's clock for the recorder, counted in finished frames.
struct Pace {
    fps: u32,
    state: Mutex<Paced>,
    turn: Condvar,
}

#[derive(Default)]
struct Paced {
    /// A recorder is waiting for frames.
    open: bool,
    drawn: u64,
    mixed: u64,
}

impl Pace {
    fn new(fps: u32) -> Self {
        Self {
            fps: fps.max(1),
            state: Mutex::default(),
            turn: Condvar::new(),
        }
    }

    /// Samples in the first `frames` frames.
    fn samples(&self, frames: u64) -> u64 {
        frames * RATE as u64 / self.fps as u64
    }

    fn open(&self, open: bool) {
        self.state.lock().unwrap().open = open;
        self.turn.notify_all();
    }

    /// Frame number `drawn`, counting from one, is in the clip. Wait until
    /// its sound is in the recording, so the next frame's cues follow it.
    fn frame(&self, drawn: u64) {
        let mut state = self.state.lock().unwrap();
        state.drawn = drawn;
        self.turn.notify_all();
        while state.open && state.mixed < state.drawn {
            state = self.turn.wait(state).unwrap();
        }
    }

    /// The next frame to mix, or None once the recording is over.
    fn next(&self) -> Option<u64> {
        let mut state = self.state.lock().unwrap();
        while state.open && state.mixed == state.drawn {
            state = self.turn.wait(state).unwrap();
        }
        state.open.then_some(state.mixed + 1)
    }

    fn mixed(&self, frame: u64) {
        self.state.lock().unwrap().mixed = frame;
        self.turn.notify_all();
    }
}

/// Record in the time of a clip at `fps`. Call before the sound starts.
pub fn follow_clip(fps: u32) {
    if record_path().is_some() {
        let _ = CLIP.set(Arc::new(Pace::new(fps)));
    }
}

/// The clip has `drawn` frames. Mix the sound up to there.
pub fn clip_frame(drawn: u32) {
    if let Some(pace) = CLIP.get() {
        pace.frame(drawn.into());
    }
}

/// Where to record, when the environment asks for it.
pub fn record_path() -> Option<PathBuf> {
    std::env::var_os("THAW_AUDIO_RECORD").map(PathBuf::from)
}

/// Add a line to the recording's log. Does nothing without a recording.
pub fn note(kind: &str, what: impl std::fmt::Debug) {
    if let Some(log) = LOG.get()
        && let Ok(mut log) = log.lock()
    {
        let t = RENDERED.load(Ordering::Relaxed) as f64 / RATE as f64;
        let line = serde_json::json!({
            "t": (t * 1000.).round() / 1000.,
            "kind": kind,
            "what": format!("{what:?}"),
        });
        let _ = writeln!(log, "{line}");
    }
}

pub enum Device {
    Speakers(CpalBackend),
    File {
        path: PathBuf,
        stop: Arc<AtomicBool>,
        job: Option<std::thread::JoinHandle<()>>,
    },
}

#[cfg(test)]
impl Device {
    pub fn speakers(&mut self) -> &mut CpalBackend {
        match self {
            Device::Speakers(b) => b,
            Device::File { .. } => panic!("recording to a file"),
        }
    }
}

impl Drop for Device {
    fn drop(&mut self) {
        if let Device::File { stop, job, .. } = self {
            stop.store(true, Ordering::Relaxed);
            if let Some(pace) = CLIP.get() {
                pace.open(false);
            }
            if let Some(job) = job.take() {
                let _ = job.join();
            }
        }
    }
}

impl Backend for Device {
    type Settings = CpalBackendSettings;
    type Error = String;

    fn setup(settings: Self::Settings, buffer: usize) -> Result<(Self, u32), String> {
        if let Some(path) = record_path() {
            let device = Device::File {
                path,
                stop: Arc::default(),
                job: None,
            };
            return Ok((device, RATE));
        }
        CpalBackend::setup(settings, buffer)
            .map(|(b, rate)| (Device::Speakers(b), rate))
            .map_err(|e| e.to_string())
    }

    fn start(&mut self, renderer: Renderer) -> Result<(), String> {
        match self {
            Device::Speakers(b) => b.start(renderer).map_err(|e| e.to_string()),
            Device::File { path, stop, job } => {
                let wav = File::create(&*path).map_err(|e| e.to_string())?;
                let log = File::create(path.with_extension("jsonl")).map_err(|e| e.to_string())?;
                let _ = LOG.set(Mutex::new(log));
                *job = Some(if let Some(pace) = CLIP.get() {
                    let pace = pace.clone();
                    pace.open(true);
                    std::thread::spawn(move || record_clip(renderer, wav, &pace))
                } else {
                    let stop = stop.clone();
                    std::thread::spawn(move || record(renderer, wav, &stop))
                });
                Ok(())
            }
        }
    }
}

/// A 16-bit stereo WAV header for `frames` frames.
fn header(frames: u64) -> Vec<u8> {
    let bytes = (frames * 4).min(u32::MAX as u64 - 36) as u32;
    let mut h = Vec::with_capacity(44);
    h.extend(b"RIFF");
    h.extend((36 + bytes).to_le_bytes());
    h.extend(b"WAVEfmt ");
    h.extend(16u32.to_le_bytes());
    h.extend(1u16.to_le_bytes());
    h.extend(2u16.to_le_bytes());
    h.extend(RATE.to_le_bytes());
    h.extend((RATE * 4).to_le_bytes());
    h.extend(4u16.to_le_bytes());
    h.extend(16u16.to_le_bytes());
    h.extend(b"data");
    h.extend(bytes.to_le_bytes());
    h
}

/// Mix the next `block`, stereo, into the file.
fn mix(renderer: &mut Renderer, block: &mut [f32], wav: &mut impl Write) -> std::io::Result<()> {
    block.fill(0.);
    renderer.on_start_processing();
    renderer.process(block, 2);
    for s in block {
        let v = (s.clamp(-1., 1.) * i16::MAX as f32) as i16;
        wav.write_all(&v.to_le_bytes())?;
    }
    Ok(())
}

fn record_clip(mut renderer: Renderer, wav: File, pace: &Pace) {
    let mut wav = BufWriter::new(wav);
    let mut block = Vec::new();
    let mut ok = wav.write_all(&header(0)).is_ok();
    while ok && let Some(frame) = pace.next() {
        let end = pace.samples(frame);
        block.resize((end - pace.samples(frame - 1)) as usize * 2, 0.);
        ok = mix(&mut renderer, &mut block, &mut wav).is_ok() && finish(&mut wav, end).is_ok();
        RENDERED.store(end, Ordering::Relaxed);
        pace.mixed(frame);
    }
    // Never leave the clip waiting for a file that cannot be written.
    pace.open(false);
}

fn record(mut renderer: Renderer, wav: File, stop: &AtomicBool) {
    let mut wav = BufWriter::new(wav);
    if wav.write_all(&header(0)).is_err() {
        return;
    }
    let mut block = vec![0f32; BLOCK * 2];
    let begun = Instant::now();
    let mut frames = 0u64;
    while !stop.load(Ordering::Relaxed) {
        let due = Duration::from_secs_f64(frames as f64 / RATE as f64);
        if let Some(early) = due.checked_sub(begun.elapsed()) {
            std::thread::sleep(early);
        }
        if mix(&mut renderer, &mut block, &mut wav).is_err() {
            return;
        }
        frames += BLOCK as u64;
        RENDERED.store(frames, Ordering::Relaxed);
        // A run that is killed still leaves a readable file.
        if frames.is_multiple_of(RATE as u64 / BLOCK as u64 * BLOCK as u64) {
            let _ = finish(&mut wav, frames);
        }
    }
    let _ = finish(&mut wav, frames);
}

fn finish(wav: &mut BufWriter<File>, frames: u64) -> std::io::Result<()> {
    wav.seek(SeekFrom::Start(0))?;
    wav.write_all(&header(frames))?;
    wav.seek(SeekFrom::End(0))?;
    wav.flush()
}

#[cfg(test)]
mod tests {
    use super::*;
    use kira::sound::static_sound::{StaticSoundData, StaticSoundSettings};
    use kira::{AudioManager, AudioManagerSettings, Frame};

    /// The clip recorder with its own clock, so tests share no globals.
    struct ClipFile(Arc<Pace>, PathBuf, Option<std::thread::JoinHandle<()>>);

    impl Backend for ClipFile {
        type Settings = Option<(Arc<Pace>, PathBuf)>;
        type Error = String;

        fn setup(settings: Self::Settings, _: usize) -> Result<(Self, u32), String> {
            let (pace, path) = settings.ok_or("no file")?;
            Ok((ClipFile(pace, path, None), RATE))
        }

        fn start(&mut self, renderer: Renderer) -> Result<(), String> {
            let wav = File::create(&self.1).map_err(|e| e.to_string())?;
            let pace = self.0.clone();
            pace.open(true);
            self.2 = Some(std::thread::spawn(move || {
                record_clip(renderer, wav, &pace)
            }));
            Ok(())
        }
    }

    impl Drop for ClipFile {
        fn drop(&mut self) {
            self.0.open(false);
            let _ = self.2.take().unwrap().join();
        }
    }

    /// Frames that take uneven time to draw still get exactly their share of
    /// samples, and a sound asked for in a frame starts within that frame.
    #[test]
    fn a_clip_recording_keeps_the_time_of_its_frames() {
        for fps in [24, 30, 62] {
            let path =
                std::env::temp_dir().join(format!("thaw-clip-{}-{fps}.wav", std::process::id()));
            let pace = Arc::new(Pace::new(fps));
            let mut manager = AudioManager::<ClipFile>::new(AudioManagerSettings {
                backend_settings: Some((pace.clone(), path.clone())),
                ..Default::default()
            })
            .unwrap();
            let click = StaticSoundData {
                sample_rate: RATE,
                frames: vec![Frame::from_mono(0.5); 64].into(),
                settings: StaticSoundSettings::default(),
                slice: None,
            };
            let cues = [2u64, 9, 31];
            for frame in 0..40 {
                if cues.contains(&frame) {
                    manager.play(click.clone()).unwrap();
                }
                std::thread::sleep(Duration::from_millis(frame * 7 % 11));
                pace.frame(frame + 1);
            }
            drop(manager);
            let bytes = std::fs::read(&path).unwrap();
            let _ = std::fs::remove_file(&path);
            assert_eq!(bytes[..44], header(pace.samples(40)));
            let left: Vec<i16> = (bytes[44..].as_chunks::<4>().0.iter())
                .map(|s| i16::from_le_bytes([s[0], s[1]]))
                .collect();
            assert_eq!(left.len() as u64, 40 * RATE as u64 / fps as u64);
            let mut onsets = Vec::new();
            let mut quiet = 1000;
            for (i, s) in left.iter().enumerate() {
                if *s != 0 && quiet > 300 {
                    onsets.push(i as u64);
                }
                quiet = if *s == 0 { quiet + 1 } else { 0 };
            }
            assert_eq!(onsets.len(), cues.len(), "{fps}: {onsets:?}");
            for (cue, onset) in cues.into_iter().zip(onsets) {
                assert!(
                    (pace.samples(cue)..pace.samples(cue + 1)).contains(&onset),
                    "{fps} fps: the cue in frame {cue} starts at sample {onset}"
                );
            }
        }
    }
}
