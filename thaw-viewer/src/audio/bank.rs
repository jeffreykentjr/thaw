//! The sample set, compiled into the native binary; the web build fetches
//! `FILES` with the art (`asset_source::raw_sources`), so a new sample is
//! one line in `bank!` below. `tools/viewer/build_audio_samples.py`
//! rebuilds the files from their CC0 sources.

macro_rules! bank {
    ($($sound:ident => $file:literal),* $(,)?) => {
        /// Every sample's path, in `Sound` order.
        pub const FILES: &[&str] = &[$(concat!("assets/audio/", $file, ".ogg")),*];

        #[derive(Clone, Copy, Debug, PartialEq, Eq)]
        pub enum Sound {
            $($sound),*
        }

        impl Sound {
            pub const ALL: &[Sound] = &[$(Sound::$sound),*];

            #[cfg_attr(not(target_arch = "wasm32"), allow(dead_code))]
            fn path(self) -> &'static str {
                FILES[self as usize]
            }

            /// On the web the samples are fetched with the art; read
            /// them once `asset_source::raw_ready`.
            pub fn bytes(self) -> &'static [u8] {
                #[cfg(not(target_arch = "wasm32"))]
                return match self {
                    $(Sound::$sound => include_bytes!(
                        concat!("../../assets/audio/", $file, ".ogg")
                    )),*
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
}
