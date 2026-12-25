//! The player's sound settings, kept in `sound.json` beside the profile.
//! Only an interactive game reads or writes them, so a muted or recorded
//! run never changes what the player chose.

use std::path::PathBuf;

use bevy::prelude::*;
use serde::{Deserialize, Serialize};

use crate::audio::AudioMix;

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(default)]
struct Saved {
    sound: bool,
    music_on: bool,
    effects_on: bool,
    master: f32,
    music: f32,
    effects: f32,
    ambience: f32,
    interface: f32,
    radio: f32,
}

impl Default for Saved {
    fn default() -> Self {
        Self::from(&AudioMix {
            enabled: true,
            ..default()
        })
    }
}

impl From<&AudioMix> for Saved {
    fn from(m: &AudioMix) -> Self {
        Self {
            sound: m.enabled,
            music_on: m.music_on,
            effects_on: m.effects_on,
            master: m.master,
            music: m.music,
            effects: m.world,
            ambience: m.ambience,
            interface: m.ui,
            radio: m.radio,
        }
    }
}

impl Saved {
    fn mix(&self) -> AudioMix {
        let level = |v: f32| {
            if v.is_finite() { v.clamp(0., 1.) } else { 1. }
        };
        AudioMix {
            enabled: self.sound,
            music_on: self.music_on,
            effects_on: self.effects_on,
            master: level(self.master),
            music: level(self.music),
            world: level(self.effects),
            ambience: level(self.ambience),
            ui: level(self.interface),
            radio: level(self.radio),
        }
    }
}

#[derive(Resource)]
struct File {
    path: PathBuf,
    saved: Saved,
}

/// Take up the player's saved sound settings and keep them saved.
pub fn remember(app: &mut App) {
    let Some(path) = super::campaign::profile().map(|p| p.with_file_name("sound.json")) else {
        return;
    };
    let saved: Saved = std::fs::read(&path)
        .ok()
        .and_then(|b| serde_json::from_slice(&b).ok())
        .unwrap_or_default();
    app.insert_resource(saved.mix())
        .insert_resource(File { path, saved })
        .add_systems(Last, save);
}

/// Write a change once the slider has rested for half a second, or at exit.
fn save(
    time: Res<Time<Real>>,
    mix: Res<AudioMix>,
    mut file: ResMut<File>,
    mut waited: Local<f32>,
    exit: MessageReader<AppExit>,
) {
    if mix.is_changed() {
        *waited = 0.;
    }
    *waited += time.delta_secs();
    if *waited < 0.5 && exit.is_empty() {
        return;
    }
    let now = Saved::from(&*mix);
    if now == file.saved {
        return;
    }
    let write = || -> std::io::Result<()> {
        if let Some(folder) = file.path.parent() {
            std::fs::create_dir_all(folder)?;
        }
        let tmp = file
            .path
            .with_extension(format!("{}.tmp", std::process::id()));
        std::fs::write(&tmp, serde_json::to_vec_pretty(&now)?)?;
        std::fs::rename(tmp, &file.path)
    };
    if let Err(e) = write() {
        warn!("sound settings were not saved: {e}");
    }
    file.saved = now;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_switches_and_levels_come_back() {
        let mix = AudioMix {
            enabled: true,
            music_on: false,
            world: 0.35,
            music: 0.8,
            ..default()
        };
        let text = serde_json::to_string(&Saved::from(&mix)).unwrap();
        assert_eq!(serde_json::from_str::<Saved>(&text).unwrap().mix(), mix);
        assert_eq!(mix.gain(crate::audio::Bus::Music), 0.);
        assert_eq!(mix.gain(crate::audio::Bus::World), 0.35);
    }

    #[test]
    fn a_partial_or_damaged_file_still_gives_sound() {
        let s: Saved = serde_json::from_str(r#"{"music":7.0}"#).unwrap();
        assert!(s.sound && s.music_on && s.effects_on);
        assert_eq!(s.mix().music, 1.);
    }
}
