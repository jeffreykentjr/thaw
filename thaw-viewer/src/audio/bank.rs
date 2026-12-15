//! The sample set, compiled into the native binary; the web build fetches
//! `FILES` with the art (`asset_source::raw_sources`), so a new sample is
//! one line in `bank!` below. `tools/viewer/build_audio_samples.py`
//! rebuilds the ordinary files from CC0 and public domain sources. Explicit packs can
//! add separately licensed physical action stems.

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
/// Action stems use the same native confinement and browser fetch contract.
pub(crate) fn configure_contact_samples(root: &str) {
    #[cfg(target_arch = "wasm32")]
    let _ = root;
    let samples = crate::art::presentation::contact_sounds()
        .chain(crate::art::presentation::action_sounds())
        .map(|(kind, path)| {
            let sound = match kind {
                "crystal" => Sound::GatherCrystal,
                "ore" => Sound::GatherOre,
                "biological" => Sound::GatherBiological,
                _ => Sound::from_action_key(kind).expect("validated action sound class"),
            };
            #[cfg(not(target_arch = "wasm32"))]
            let bytes = read_contact(std::path::Path::new(root), path).unwrap_or_else(|error| {
                bevy::log::warn!(
                    "optional sound {path}: {error}; using {}",
                    if sound.phase() {
                        "silence"
                    } else {
                        "its bundled fallback"
                    }
                );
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
    let Some(sample) = CONTACTS
        .get()
        .and_then(|samples| samples.iter().find(|s| s.sound == sound))
    else {
        return (sound.contact() || sound == Sound::LeviathanRetreat).then(|| sound.bytes());
    };
    #[cfg(not(target_arch = "wasm32"))]
    return Some(&sample.bytes);
    #[cfg(target_arch = "wasm32")]
    return crate::asset_source::optional_raw(&sample.source);
}

macro_rules! bank {
    ($($(#[$gate:meta])? $sound:ident => $file:literal),* $(,)?) => {
        /// Every sample's path, in `Sound` order.
        pub const FILES: &[&str] = &[$($(#[$gate])? concat!("assets/audio/", $file, ".ogg")),*];

        #[derive(Clone, Copy, Debug, PartialEq, Eq)]
        pub enum Sound {
            $($(#[$gate])? $sound),*,
            ProcessStart,
            ProcessWork,
            RepelCharge,
        }

        impl Sound {
            pub const ALL: &[Sound] = &[$($(#[$gate])? Sound::$sound),*,
                Sound::ProcessStart, Sound::ProcessWork, Sound::RepelCharge];

            #[cfg_attr(not(any(test, target_arch = "wasm32")), allow(dead_code))]
            pub(super) fn path(self) -> &'static str {
                FILES[if self.phase() && self != Sound::LeviathanRetreat { Sound::Gather as usize } else { self as usize }]
            }

            /// On the web the samples are fetched with the art; read
            /// them once `asset_source::raw_ready`.
            pub fn bytes(self) -> &'static [u8] {
                #[cfg(not(target_arch = "wasm32"))]
                return match self {
                    $($(#[$gate])? Sound::$sound => include_bytes!(
                        concat!("../../assets/audio/", $file, ".ogg")
                    )),*,
                    Sound::ProcessStart | Sound::ProcessWork | Sound::RepelCharge =>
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
    GatherCrystal => "gather_crystal",
    GatherOre => "gather_ore",
    GatherBiological => "gather_biological",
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
    LeviathanRetreat => "retreat",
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
    GatherTake2 => "gather_2",
    GatherTake3 => "gather_3",
    GatherCrystalTake2 => "gather_crystal_2",
    GatherCrystalTake3 => "gather_crystal_3",
    GatherOreTake2 => "gather_ore_2",
    GatherOreTake3 => "gather_ore_3",
    GatherBiologicalTake2 => "gather_biological_2",
    GatherBiologicalTake3 => "gather_biological_3",
    ProcessTake2 => "process_2",
    ProcessTake3 => "process_3",
    RepelTake2 => "repel_2",
    RepelTake3 => "repel_3",
    GrazerTake2 => "grazer_2",
    GrazerTake3 => "grazer_3",
    UiClickTake2 => "ui_click_2",
    UiClickTake3 => "ui_click_3",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldWarmth => "field_warmth",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldThaw => "field_thaw",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldHerd => "field_herd",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldHorizon => "field_horizon",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldCollector => "field_collector",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldRelay => "field_relay",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldChannel => "field_channel",
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    FieldLake => "field_lake",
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
    RadioKeplerStopped => "radio_kepler_stopped",
    RadioMargulisStopped => "radio_margulis_stopped",
    RadioKeplerForagers => "radio_kepler_foragers",
    RadioMargulisLimit => "radio_margulis_limit",
    RadioMargulisClear => "radio_margulis_clear",
    RadioKeplerPacked => "radio_kepler_packed",
}

pub(super) fn selected(sound: Sound) -> bool {
    CONTACTS
        .get()
        .is_some_and(|samples| samples.iter().any(|s| s.sound == sound))
}

impl Sound {
    /// Alternate recordings share the first take's gameplay identity. A pack
    /// that supplies its own action or contact owns every take of that sound.
    pub(super) fn take(self, index: u8) -> Self {
        if index == 0 || selected(self) {
            return self;
        }
        let (second, third) = match self {
            Self::Gather => (Self::GatherTake2, Self::GatherTake3),
            Self::GatherCrystal => (Self::GatherCrystalTake2, Self::GatherCrystalTake3),
            Self::GatherOre => (Self::GatherOreTake2, Self::GatherOreTake3),
            Self::GatherBiological => (Self::GatherBiologicalTake2, Self::GatherBiologicalTake3),
            Self::Process => (Self::ProcessTake2, Self::ProcessTake3),
            Self::Repel => (Self::RepelTake2, Self::RepelTake3),
            Self::Grazer => (Self::GrazerTake2, Self::GrazerTake3),
            Self::UiClick => (Self::UiClickTake2, Self::UiClickTake3),
            _ => return self,
        };
        if index == 1 { second } else { third }
    }

    pub(super) fn from_action_key(key: &str) -> Option<Self> {
        Some(match key {
            "process_start" => Self::ProcessStart,
            "process_work" => Self::ProcessWork,
            "process_complete" => Self::Process,
            "repel_charge" => Self::RepelCharge,
            "repel" => Self::Repel,
            "leviathan_retreat" => Self::LeviathanRetreat,
            _ => return None,
        })
    }
    pub(super) fn phase(self) -> bool {
        matches!(
            self,
            Self::ProcessStart | Self::ProcessWork | Self::RepelCharge | Self::LeviathanRetreat
        )
    }
    pub(super) fn action(self) -> bool {
        self.phase() || matches!(self, Self::Process | Self::Repel)
    }
    pub(super) fn contact(self) -> bool {
        matches!(
            self,
            Self::GatherCrystal | Self::GatherOre | Self::GatherBiological
        )
    }
    pub const RADIO: [Sound; 22] = [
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
        Sound::RadioKeplerStopped,
        Sound::RadioMargulisStopped,
        Sound::RadioKeplerForagers,
        Sound::RadioMargulisLimit,
        Sound::RadioMargulisClear,
        Sound::RadioKeplerPacked,
    ];
}

#[cfg(all(test, unix))]
mod tests {
    use super::read_contact;
    use std::{fs, os::unix::fs::symlink, process::Command};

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
        // macOS has the POSIX utility but lacks rustix's mknodat.
        assert!(
            Command::new("mkfifo")
                .args(["-m", "600"])
                .arg(root.join("pipe.ogg"))
                .status()
                .unwrap()
                .success()
        );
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
