//! The sample set, compiled into the native binary; the web build fetches
//! `FILES` with the art (`asset_source::raw_sources`), so a new sample is
//! one line in `bank!` below. `tools/viewer/build_audio_samples.py`
//! rebuilds the files from their CC0 sources.

use std::sync::OnceLock;

struct ContactSample {
    sound: Sound,
    source: String,
    #[cfg(not(target_arch = "wasm32"))]
    bytes: Vec<u8>,
}

static CONTACTS: OnceLock<Vec<ContactSample>> = OnceLock::new();

/// Select only the explicit pack's optional sounds, before web fetching starts.
/// The ordinary bundled bank and its existing radio cast are unchanged.
pub(crate) fn configure_contact_samples(root: &str) {
    #[cfg(target_arch = "wasm32")]
    let _ = root;
    let samples = crate::art::presentation::contact_sounds()
        .map(|(kind, path)| {
            let sound = match kind {
                "crystal" => Sound::GatherCrystal,
                "ore" => Sound::GatherOre,
                "biological" => Sound::GatherBiological,
                _ => unreachable!("validated contact class"),
            };
            #[cfg(not(target_arch = "wasm32"))]
            let bytes = read_contact(std::path::Path::new(root), path).unwrap_or_else(|error| {
                bevy::log::warn!("contact sample {path}: {error}; using Gather");
                Vec::new()
            });
            ContactSample {
                sound,
                source: format!("pack://{path}"),
                #[cfg(not(target_arch = "wasm32"))]
                bytes,
            }
        })
        .collect();
    let _ = CONTACTS.set(samples);
}

/// Open each member relative to an already-held directory. A path swap cannot
/// redirect the read through a symlink, and nonblocking open cannot wait on a
/// FIFO. Inspect the opened descriptor before reading any bytes.
#[cfg(unix)]
pub(super) fn read_contact(root: &std::path::Path, path: &str) -> std::io::Result<Vec<u8>> {
    use rustix::fs::{Mode, OFlags, open, openat};
    use std::io::Read;
    use std::path::Component;
    let flags = OFlags::RDONLY | OFlags::CLOEXEC | OFlags::NOFOLLOW | OFlags::NONBLOCK;
    let root = root.canonicalize()?;
    let mut directory = open("/", flags | OFlags::DIRECTORY, Mode::empty())?;
    for part in root.components() {
        if let Component::Normal(name) = part {
            directory = openat(&directory, name, flags | OFlags::DIRECTORY, Mode::empty())?;
        }
    }
    let mut parts = std::path::Path::new(path).components().peekable();
    while let Some(part) = parts.next() {
        let Component::Normal(name) = part else {
            if part == Component::CurDir {
                continue;
            }
            return Err(std::io::Error::other("contact path is not relative"));
        };
        if parts.peek().is_some() {
            directory = openat(&directory, name, flags | OFlags::DIRECTORY, Mode::empty())?;
        } else {
            let file = std::fs::File::from(openat(&directory, name, flags, Mode::empty())?);
            if !file.metadata()?.is_file() {
                return Err(std::io::Error::other(
                    "contact sound must be a regular file",
                ));
            }
            let mut bytes = Vec::new();
            file.take(1_048_577).read_to_end(&mut bytes)?;
            if bytes.len() > 1_048_576 {
                return Err(std::io::Error::other("contact sound exceeds 1 MiB"));
            }
            return Ok(bytes);
        }
    }
    Err(std::io::Error::other("contact sound requires a file"))
}

// Unsupported native platforms retain the ordinary generic sound, rather
// than opening an optional member without the confinement contract.
#[cfg(all(not(unix), not(target_arch = "wasm32")))]
fn read_contact(_: &std::path::Path, _: &str) -> std::io::Result<Vec<u8>> {
    Err(std::io::Error::other("confined contact reads unavailable"))
}

pub(crate) fn contact_sources() -> impl Iterator<Item = &'static str> {
    CONTACTS.get().into_iter().flat_map(|samples| {
        samples
            .iter()
            .enumerate()
            .filter(move |(i, s)| {
                !samples[..*i]
                    .iter()
                    .any(|earlier| earlier.source == s.source)
            })
            .map(|(_, s)| s.source.as_str())
    })
}

pub(super) fn contact_bytes(sound: Sound) -> Option<&'static [u8]> {
    let sample = CONTACTS.get()?.iter().find(|s| s.sound == sound)?;
    #[cfg(not(target_arch = "wasm32"))]
    return Some(&sample.bytes);
    #[cfg(target_arch = "wasm32")]
    return crate::asset_source::optional_raw(&sample.source);
}

macro_rules! bank {
    ($($sound:ident => $file:literal),* $(,)?) => {
        /// Every sample's path, in `Sound` order.
        pub const FILES: &[&str] = &[$(concat!("assets/audio/", $file, ".ogg")),*];

        #[derive(Clone, Copy, Debug, PartialEq, Eq)]
        pub enum Sound {
            $($sound),*,
            GatherCrystal,
            GatherOre,
            GatherBiological,
        }

        impl Sound {
            pub const ALL: &[Sound] = &[$(Sound::$sound),*,
                Sound::GatherCrystal, Sound::GatherOre, Sound::GatherBiological];

            #[cfg_attr(not(target_arch = "wasm32"), allow(dead_code))]
            fn path(self) -> &'static str {
                FILES[if self.contact() { Sound::Gather as usize } else { self as usize }]
            }

            /// On the web the samples are fetched with the art; read
            /// them once `asset_source::raw_ready`.
            pub fn bytes(self) -> &'static [u8] {
                #[cfg(not(target_arch = "wasm32"))]
                return match self {
                    $(Sound::$sound => include_bytes!(
                        concat!("../../assets/audio/", $file, ".ogg")
                    )),*,
                    Sound::GatherCrystal | Sound::GatherOre | Sound::GatherBiological =>
                        include_bytes!("../../assets/audio/gather.ogg"),
                };
                #[cfg(target_arch = "wasm32")]
                return crate::asset_source::raw(self.path());
            }
        }
    };
}

bank! {
    DepositThermal => "deposit_thermal",
    DepositPower => "deposit_power",
    DepositBio => "deposit_bio",
    Process => "process",
    Gather => "gather",
    Critical => "critical",
    Failed => "failed",
    PowerDown => "power_down",
    Ice => "ice",
    Front => "front",
    Flood => "flood",
    Plague => "plague",
    Grazer => "grazer",
    Stalker => "stalker",
    Leviathan => "leviathan",
    Repel => "repel",
    Message => "message",
    Rejected => "rejected",
    Quarantine => "quarantine",
    Win => "win",
    Loss => "loss",
    UiClick => "ui_click",
    UiHover => "ui_hover",
    UiOpen => "ui_open",
    UiClose => "ui_close",
    UiConfirm => "ui_confirm",
    UiError => "ui_error",
    UiToast => "ui_toast",
    Wind => "amb_wind",
    Hum => "amb_hum",
    Vent => "amb_vent",
    RadioFourierReturning => "radio_fourier_returning",
    RadioFourierHeat => "radio_fourier_heat",
    RadioFourierRidge => "radio_fourier_ridge",
    RadioFourierFrozen => "radio_fourier_frozen",
    RadioFourierClear => "radio_fourier_clear",
    RadioKeplerProcessing => "radio_kepler_processing",
    RadioKeplerBuild => "radio_kepler_build",
    RadioKeplerRepair => "radio_kepler_repair",
    RadioKeplerGlass => "radio_kepler_glass",
    RadioKeplerPower => "radio_kepler_power",
    RadioMargulisThaw => "radio_margulis_thaw",
    RadioMargulisPollution => "radio_margulis_pollution",
    RadioMargulisRain => "radio_margulis_rain",
    RadioMargulisLeviathan => "radio_margulis_leviathan",
    RadioMargulisReady => "radio_margulis_ready",
    RadioMargulisReceipts => "radio_margulis_receipts",
}

impl Sound {
    fn contact(self) -> bool {
        matches!(
            self,
            Self::GatherCrystal | Self::GatherOre | Self::GatherBiological
        )
    }
    pub const RADIO: [Sound; 16] = [
        Sound::RadioFourierReturning,
        Sound::RadioFourierHeat,
        Sound::RadioFourierRidge,
        Sound::RadioFourierFrozen,
        Sound::RadioFourierClear,
        Sound::RadioKeplerProcessing,
        Sound::RadioKeplerBuild,
        Sound::RadioKeplerRepair,
        Sound::RadioKeplerGlass,
        Sound::RadioKeplerPower,
        Sound::RadioMargulisThaw,
        Sound::RadioMargulisPollution,
        Sound::RadioMargulisRain,
        Sound::RadioMargulisLeviathan,
        Sound::RadioMargulisReady,
        Sound::RadioMargulisReceipts,
    ];
}

#[cfg(all(test, unix))]
mod tests {
    use super::read_contact;
    use rustix::fs::{CWD, FileType, Mode, mknodat};
    use std::{fs, os::unix::fs::symlink};

    #[test]
    fn optional_contact_reads_are_confined_regular_and_bounded() {
        let root = std::env::temp_dir().join(format!("thaw-contact-read-{}", std::process::id()));
        fs::create_dir(&root).unwrap();
        fs::create_dir(root.join("sub")).unwrap();
        fs::write(root.join("sub/valid.ogg"), b"owned regular bytes").unwrap();
        assert_eq!(
            read_contact(&root, "sub/valid.ogg").unwrap(),
            b"owned regular bytes"
        );
        assert_eq!(
            read_contact(&root, "./sub/./valid.ogg").unwrap(),
            b"owned regular bytes"
        );
        symlink(root.join("sub/valid.ogg"), root.join("inside.ogg")).unwrap();
        symlink(root.join("sub"), root.join("linked")).unwrap();
        symlink("/etc/hosts", root.join("outside.ogg")).unwrap();
        mknodat(
            CWD,
            root.join("pipe.ogg"),
            FileType::Fifo,
            Mode::RUSR | Mode::WUSR,
            0,
        )
        .unwrap();
        fs::write(root.join("large.ogg"), vec![1; 1_048_577]).unwrap();
        for name in [
            "inside.ogg",
            "outside.ogg",
            "linked/valid.ogg",
            "pipe.ogg",
            "sub",
            "../hosts",
            "absent.ogg",
            "large.ogg",
        ] {
            assert!(read_contact(&root, name).is_err(), "accepted {name}");
        }
        fs::remove_dir_all(root).unwrap();
    }
}
