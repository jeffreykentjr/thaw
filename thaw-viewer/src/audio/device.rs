//! The desktop output: the speakers, or a file.
//!
//! `THAW_AUDIO_RECORD=out.wav` sends the running game's mix to a WAV at the
//! pace it would have been heard and opens no sound device, so a recorded
//! run is silent on the desktop. `out.jsonl` beside it gets one line per
//! cue, piece of music and radio call, with its time in the recording.

use std::fs::File;
use std::io::{BufWriter, Seek, SeekFrom, Write};
use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Arc, Mutex, OnceLock};
use std::time::{Duration, Instant};

use kira::backend::cpal::{CpalBackend, CpalBackendSettings};
use kira::backend::{Backend, Renderer};

const RATE: u32 = 48_000;
/// Stereo frames mixed at a time.
const BLOCK: usize = 1024;

static RENDERED: AtomicU64 = AtomicU64::new(0);
static LOG: OnceLock<Mutex<File>> = OnceLock::new();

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
                let stop = stop.clone();
                *job = Some(std::thread::spawn(move || record(renderer, wav, &stop)));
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
        block.fill(0.);
        renderer.on_start_processing();
        renderer.process(&mut block, 2);
        for s in &block {
            let v = (s.clamp(-1., 1.) * i16::MAX as f32) as i16;
            if wav.write_all(&v.to_le_bytes()).is_err() {
                return;
            }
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
