//! Where the authored art (GLB meshes, textures, WESL shaders) comes from.
//! This module is the one switch between the two sources:
//!
//! - Default native (release, CI): every file is compiled in with
//!   `include_bytes!` and served from Bevy's in-memory `embedded://` source,
//!   so the binary needs no asset directory.
//! - Web (wasm): the art is not compiled in. The page serves `assets/` next
//!   to the bundle (Trunk `copy-dir`); every [`ART`] file is fetched over
//!   HTTP in parallel at startup and put into the same `embedded://` source,
//!   and the views are built once the set is in, while the title card shows the
//!   progress ([`ArtLoad`]) and holds Begin.
//!   The wasm stays small and the files download side by side.
//! - `--features dev-assets` (native only): nothing is compiled in. Each file
//!   is read from `thaw-viewer/` at startup, and Bevy's embedded watcher
//!   reloads it in the running viewer when it changes on disk. Edit a GLB,
//!   texture or shader, save, and the window shows it without a rebuild.
//!
//! Code loads art the same way under both: `embedded://mesh/NAME.glb#Scene0`,
//! `embedded://materials/NAME.png`, and a fixed shader handle registered with
//! [`internal_shader`]. A new file needs one row in [`ART`] (or one
//! [`internal_shader`] call) and then follows the switch.

#[cfg(not(target_arch = "wasm32"))]
use bevy::asset::io::embedded::EmbeddedAssetRegistry;
use bevy::prelude::*;
use bevy::shader::Shader;

/// Whether assets come from disk with hot reload.
#[cfg(not(target_arch = "wasm32"))]
pub const DEV_ASSETS: bool = cfg!(all(feature = "dev-assets", not(target_arch = "wasm32")));

/// The bytes of a file under `thaw-viewer/`, compiled in unless the
/// `dev-assets` feature reads it from disk or the web build fetches it.
#[cfg(not(any(feature = "dev-assets", target_arch = "wasm32")))]
macro_rules! embed {
    ($source:literal) => {
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"), "/", $source)).as_slice()
    };
}
#[cfg(any(feature = "dev-assets", target_arch = "wasm32"))]
macro_rules! embed {
    ($source:literal) => {
        &[]
    };
}

/// [`embed!`] for the few files the web build compiles in as well.
#[cfg(not(all(feature = "dev-assets", not(target_arch = "wasm32"))))]
macro_rules! embed_startup {
    ($source:literal) => {
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"), "/", $source)).as_slice()
    };
}
#[cfg(all(feature = "dev-assets", not(target_arch = "wasm32")))]
macro_rules! embed_startup {
    ($source:literal) => {
        embed!($source)
    };
}

/// A file's text, compiled in unless the `dev-assets` feature reads it from
/// disk instead.
#[cfg(not(all(feature = "dev-assets", not(target_arch = "wasm32"))))]
macro_rules! embed_str {
    ($source:literal) => {
        include_str!(concat!(env!("CARGO_MANIFEST_DIR"), "/", $source))
    };
}
#[cfg(all(feature = "dev-assets", not(target_arch = "wasm32")))]
macro_rules! embed_str {
    ($source:literal) => {
        ""
    };
}
pub(crate) use embed_str;

/// One authored file: its path under `thaw-viewer/` (what the watcher
/// sees), its `embedded://` path (what the code loads), and its bytes.
pub struct ArtAsset {
    pub source: &'static str,
    pub path: &'static str,
    /// Empty where the bytes come from disk or over HTTP.
    pub bytes: &'static [u8],
}

macro_rules! art {
    ($source:literal => $path:literal) => {
        ArtAsset {
            source: $source,
            path: $path,
            bytes: embed!($source),
        }
    };
    // Small files loaded at startup, before the views wait for the fetch:
    // the web build compiles these in too.
    ($source:literal => $path:literal, startup) => {
        ArtAsset {
            source: $source,
            path: $path,
            bytes: embed_startup!($source),
        }
    };
}

/// Every art file the world loads through `embedded://`.
pub const ART: &[ArtAsset] = &[
    art!("assets/mesh/nansen_bench.glb" => "mesh/nansen_bench.glb"),
    art!("assets/mesh/thaw_station.glb" => "mesh/thaw_station.glb"),
    art!("assets/mesh/thaw_fieldworks.glb" => "mesh/thaw_fieldworks.glb"),
    art!("assets/mesh/thaw_obsidian_stock.glb" => "mesh/thaw_obsidian_stock.glb"),
    art!("assets/mesh/thaw_silica_stock.glb" => "mesh/thaw_silica_stock.glb"),
    art!("assets/mesh/thaw_transect_hub.glb" => "mesh/thaw_transect_hub.glb"),
    art!("assets/mesh/thaw_transect_crawler.glb" => "mesh/thaw_transect_crawler.glb"),
    art!("assets/mesh/thaw_transect_pylon.glb" => "mesh/thaw_transect_pylon.glb"),
    art!("assets/mesh/thaw_transect_sampler.glb" => "mesh/thaw_transect_sampler.glb"),
    art!("assets/mesh/thaw_moss_rocks.glb" => "mesh/thaw_moss_rocks.glb"),
    art!("assets/mesh/thaw_scree_cluster.glb" => "mesh/thaw_scree_cluster.glb"),
    art!("assets/mesh/thaw_moss_colony.glb" => "mesh/thaw_moss_colony.glb"),
    art!("assets/mesh/thaw_geothermal_site.glb" => "mesh/thaw_geothermal_site.glb"),
    art!("assets/mesh/thaw_trellis_moss_adult.glb" => "mesh/thaw_trellis_moss_adult.glb"),
    art!("assets/mesh/thaw_trellis_moss_juvenile.glb" => "mesh/thaw_trellis_moss_juvenile.glb"),
    art!("assets/mesh/thaw_trellis_moss_spent.glb" => "mesh/thaw_trellis_moss_spent.glb"),
    art!("assets/mesh/thaw_trellis_moss_frond.glb" => "mesh/thaw_trellis_moss_frond.glb"),
    art!("assets/materials/rock_face_04_albedo_neutral_512.png" => "materials/rock_face_04_albedo_neutral_512.png"),
    art!("assets/materials/coastal_thermal_projected_512x192.png" => "materials/coastal_thermal_projected_512x192.png"),
    art!("assets/mesh/thaw_leviathan.glb" => "mesh/thaw_leviathan.glb"),
    art!("assets/mesh/thaw_grazer.glb" => "mesh/thaw_grazer.glb"),
    art!("assets/mesh/thaw_grazer_striking.glb" => "mesh/thaw_grazer_striking.glb"),
    art!("assets/mesh/thaw_ore_mite.glb" => "mesh/thaw_ore_mite.glb"),
    art!("assets/mesh/thaw_seed_carrier.glb" => "mesh/thaw_seed_carrier.glb"),
    art!("assets/mesh/thaw_depot.glb" => "mesh/thaw_depot.glb"),
    art!("assets/mesh/thaw_overgrowth.glb" => "mesh/thaw_overgrowth.glb"),
    art!("assets/mesh/thaw_surge_pods.glb" => "mesh/thaw_surge_pods.glb"),
    art!("assets/mesh/thaw_stalker.glb" => "mesh/thaw_stalker.glb"),
    art!("assets/mesh/thaw_scientist_surveyor.glb" => "mesh/thaw_scientist_surveyor.glb"),
    art!("assets/mesh/thaw_scientist_engineer.glb" => "mesh/thaw_scientist_engineer.glb"),
    art!("assets/mesh/thaw_scientist_biologist.glb" => "mesh/thaw_scientist_biologist.glb"),
    art!("assets/mesh/thaw_scientist_cartographer.glb" => "mesh/thaw_scientist_cartographer.glb"),
    art!("assets/mesh/thaw_scientist_clips.glb" => "mesh/thaw_scientist_clips.glb"),
    art!("assets/mesh/thaw_cargo.glb" => "mesh/thaw_cargo.glb"),
    art!("assets/mesh/thaw_field_forearm.glb" => "mesh/thaw_field_forearm.glb"),
    art!("assets/mesh/thaw_field_instrument.glb" => "mesh/thaw_field_instrument.glb"),
    art!("assets/mesh/thaw_cryo_outcrop.glb" => "mesh/thaw_cryo_outcrop.glb"),
    art!("assets/mesh/thaw_crystal_cluster.glb" => "mesh/thaw_crystal_cluster.glb"),
    art!("assets/ui/fauna_grazer_close.png" => "ui/fauna_grazer_close.png", startup),
    art!("assets/ui/fauna_grazer_striking_close.png" => "ui/fauna_grazer_striking_close.png", startup),
    art!("assets/ui/fauna_ore_mite_close.png" => "ui/fauna_ore_mite_close.png", startup),
    art!("assets/ui/fauna_seed_carrier_close.png" => "ui/fauna_seed_carrier_close.png", startup),
    art!("assets/ui/fauna_stalker_close.png" => "ui/fauna_stalker_close.png", startup),
    art!("assets/ui/fauna_leviathan_close.png" => "ui/fauna_leviathan_close.png", startup),
    art!("assets/fonts/ibm-plex-sans/IBMPlexSans-SemiBold.ttf" => "ui/fauna_close_font.ttf", startup),
];

/// Files the code decodes itself, by bytes, when it builds the world
/// (after the views wait for the art): compiled in on native, fetched with
/// the art on the web. Read them with [`raw`].
pub struct RawFile {
    pub source: &'static str,
    /// Empty on the web.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub bytes: &'static [u8],
}

#[cfg(not(target_arch = "wasm32"))]
macro_rules! embed_raw {
    ($source:literal) => {
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"), "/", $source)).as_slice()
    };
}
#[cfg(target_arch = "wasm32")]
macro_rules! embed_raw {
    ($source:literal) => {
        &[]
    };
}

macro_rules! raw_file {
    ($source:literal) => {
        RawFile {
            source: $source,
            bytes: embed_raw!($source),
        }
    };
}

pub const RAW: &[RawFile] = &[
    raw_file!("assets/terrain/layers_albedo_height.png"),
    raw_file!("assets/terrain/layers_normal_rough.png"),
    raw_file!("assets/terrain/near_rock_albedo_512.png"),
    raw_file!("assets/terrain/near_rock_normal_512.png"),
    raw_file!("assets/materials/overgrowth_albedo_512.png"),
    raw_file!("assets/materials/overgrowth_normal_512.png"),
    raw_file!("assets/terrain/rime_field_v1_f32.bin"),
    raw_file!("assets/terrain/patches/rime_glass_section_v1.f32"),
    raw_file!("assets/terrain/patches/rime_glass_section_v1_classes.png"),
    raw_file!("assets/terrain/patches/rime_glass_section_v1_regions.png"),
    raw_file!("assets/terrain/patches/vent_pass_section_v1.f32"),
    raw_file!("assets/terrain/patches/vent_pass_section_v1_classes.png"),
    raw_file!("assets/terrain/patches/vent_pass_section_v1_regions.png"),
    raw_file!("assets/terrain/patches/west_massif_section_v1.f32"),
    raw_file!("assets/terrain/patches/west_massif_section_v1_classes.png"),
    raw_file!("assets/terrain/patches/west_massif_section_v1_regions.png"),
];

/// Files the web build fetches by bytes, in fetch order: the [`RAW`] files,
/// then the sound bank, whose list lives in `audio/bank.rs` (the bank
/// compiles its own samples in on native).
#[cfg_attr(not(target_arch = "wasm32"), allow(dead_code))]
pub const RAW_COUNT: usize = RAW.len() + crate::audio::SOUND_FILES.len();

pub fn raw_sources() -> impl Iterator<Item = &'static str> {
    RAW.iter()
        .map(|file| file.source)
        .chain(crate::audio::SOUND_FILES.iter().copied())
        .chain(crate::audio::contact_sources())
}

/// An optional fetch cannot establish which sound the decoder will choose.
/// Required world bytes still hold the loading screen in its failure state.
#[cfg(any(test, target_arch = "wasm32"))]
fn record_fetch_error(load: &mut ArtLoad, source: &'static str, error: &str) -> (bool, String) {
    if source.starts_with("pack://") {
        (
            true,
            format!(
                "cannot fetch optional sound {source}: {error}; optional replacement unavailable"
            ),
        )
    } else {
        load.failed.get_or_insert(source);
        (false, format!("cannot fetch {source}: {error}"))
    }
}

/// The bytes of a [`RAW`] file, or on the web a sound bank file. On the
/// web this is only valid once the art is in, which holds for anything
/// built on entering `ViewState::Ready`; the mixer waits for [`raw_ready`].
pub fn raw(source: &str) -> &'static [u8] {
    let index = raw_sources()
        .position(|s| s == source)
        .unwrap_or_else(|| panic!("{source} is not in asset_source::RAW or the sound bank"));
    #[cfg(target_arch = "wasm32")]
    {
        web::raw_bytes(index).unwrap_or_else(|| {
            error!("{source} was not fetched (read too early, or the fetch failed)");
            &[]
        })
    }
    #[cfg(not(target_arch = "wasm32"))]
    RAW.get(index)
        .unwrap_or_else(|| panic!("{source} is compiled in by the sound bank on native"))
        .bytes
}

/// Optional pack audio may be absent without making the base bank unavailable.
#[cfg(target_arch = "wasm32")]
pub(crate) fn optional_raw(source: &str) -> Option<&'static [u8]> {
    web::raw_bytes(raw_sources().position(|s| s == source)?)
}

/// Whether every [`RAW`] and sound bank file can be read: always on native, and on the
/// web once the fetch has finished.
pub fn raw_ready() -> bool {
    #[cfg(target_arch = "wasm32")]
    {
        web::all_fetched()
    }
    #[cfg(not(target_arch = "wasm32"))]
    true
}

/// The web build's art download, for a loading screen: files in so far,
/// files in all, and megabytes in. Only the web build inserts it; where it
/// is missing the art is compiled in and there is nothing to wait for.
#[derive(Resource, Clone, Copy, Debug, Default)]
#[cfg_attr(not(target_arch = "wasm32"), allow(dead_code))]
pub struct ArtLoad {
    pub done: usize,
    pub total: usize,
    pub megabytes: f32,
    /// The first required file that failed; optional contacts retain Gather.
    pub failed: Option<&'static str>,
}

#[cfg_attr(not(target_arch = "wasm32"), allow(dead_code))]
impl ArtLoad {
    pub fn complete(&self) -> bool {
        self.done >= self.total && self.failed.is_none()
    }

    pub fn message(&self) -> String {
        match self.failed {
            Some(source) => {
                format!("World loading failed: could not load {source}. Reload to try again.")
            }
            None => format!(
                "Loading the world {}/{}, {:.1} MB",
                self.done, self.total, self.megabytes
            ),
        }
    }
}

#[cfg_attr(not(target_arch = "wasm32"), allow(dead_code))]
fn missing_required_raw(raw: &[Option<&[u8]>]) -> Option<usize> {
    (0..RAW_COUNT).find(|&index| {
        raw.get(index)
            .copied()
            .flatten()
            .is_none_or(<[u8]>::is_empty)
    })
}

/// Point Bevy's file watcher at `thaw-viewer/` before any plugin starts, so
/// a dev binary run from its target directory still watches the sources.
/// Call first thing in `main`, while the process has one thread.
pub fn init() {
    #[cfg(all(feature = "dev-assets", not(target_arch = "wasm32")))]
    if std::env::var_os("BEVY_ASSET_ROOT").is_none() {
        // SAFETY: called at the top of main, before any thread exists.
        unsafe { std::env::set_var("BEVY_ASSET_ROOT", env!("CARGO_MANIFEST_DIR")) };
    }
}

/// The asset plugin. A one-shot capture never watches files: it would
/// gain nothing, and parallel dev-assets captures would run out of inotify
/// instances.
pub fn asset_plugin(one_shot: bool) -> AssetPlugin {
    AssetPlugin {
        watch_for_changes_override: one_shot.then_some(false),
        ..default()
    }
}

/// Serve every [`ART`] file from `embedded://`. A file of the same relative
/// path under `override_root` (native only, `--asset-override`) replaces it.
/// Returns how many files the override replaced.
pub fn register_art(app: &mut App, override_root: Option<&std::path::Path>) -> usize {
    #[cfg(target_arch = "wasm32")]
    {
        let _ = override_root;
        app.add_plugins(web::WebArtPlugin);
        0
    }
    #[cfg(not(target_arch = "wasm32"))]
    ART.iter()
        .map(|asset| {
            usize::from(register(
                app,
                override_root,
                asset.source,
                asset.path,
                asset.bytes,
            ))
        })
        .sum()
}

#[cfg(not(target_arch = "wasm32"))]
fn register(
    app: &mut App,
    override_root: Option<&std::path::Path>,
    source: &str,
    path: &str,
    embedded_bytes: &'static [u8],
) -> bool {
    let replacement = override_root.and_then(|root| {
        let candidate = root.join(path);
        candidate.is_file().then(|| {
            let bytes = std::fs::read(&candidate).unwrap_or_else(|e| {
                panic!("cannot read art override {}: {e}", candidate.display())
            });
            println!("art override: {}", candidate.display());
            bytes
        })
    });
    let overridden = replacement.is_some();
    let registry = app.world_mut().resource_mut::<EmbeddedAssetRegistry>();
    let source_path = std::path::PathBuf::from(source);
    let path = std::path::Path::new(path);
    if let Some(bytes) = replacement {
        registry.insert_asset(source_path, path, bytes);
    } else if DEV_ASSETS {
        registry.insert_asset(source_path, path, read_source(source));
    } else {
        registry.insert_asset(source_path, path, embedded_bytes);
    }
    overridden
}

/// A file under `thaw-viewer/`, read at startup in a dev-assets build.
#[cfg(not(target_arch = "wasm32"))]
fn read_source(source: &str) -> Vec<u8> {
    let full = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join(source);
    std::fs::read(&full).unwrap_or_else(|e| panic!("cannot read {}: {e}", full.display()))
}

/// Register a WESL shader under a fixed handle, as material code expects.
/// `source` is its path under `thaw-viewer/` and `wesl` its text from
/// [`embed_str!`]. Under `dev-assets` the text is read from disk, and the
/// file is also watched as plain text: every save is compiled into the
/// fixed handle, which makes the pipeline cache rebuild the materials that
/// use it. (Watching it as a second `Shader` asset would add a shader the
/// embedded build lacks, and that changes some frames.)
pub fn internal_shader(
    app: &mut App,
    handle: Handle<Shader>,
    source: &'static str,
    wesl: &'static str,
) {
    let name = source.strip_prefix("src/").unwrap_or(source);
    #[cfg(all(feature = "dev-assets", not(target_arch = "wasm32")))]
    let wesl: std::borrow::Cow<'static, str> = {
        let _ = wesl;
        let text = String::from_utf8(read_source(source))
            .unwrap_or_else(|e| panic!("{source} is not UTF-8: {e}"));
        dev::watch_shader(app, handle.clone(), source, name, text.clone());
        text.into()
    };
    let _ = app
        .world_mut()
        .resource_mut::<Assets<Shader>>()
        .insert(handle.id(), Shader::from_wesl(wesl, name));
}

#[cfg(all(feature = "dev-assets", not(target_arch = "wasm32")))]
mod dev {
    use bevy::asset::io::Reader;
    use bevy::asset::io::embedded::EmbeddedAssetRegistry;
    use bevy::asset::{AssetLoader, LoadContext};
    use bevy::prelude::*;
    use bevy::shader::Shader;

    /// A shader file's text, watched on disk.
    #[derive(Asset, TypePath)]
    struct WeslText(String);

    #[derive(Default, TypePath)]
    struct WeslTextLoader;

    impl AssetLoader for WeslTextLoader {
        type Asset = WeslText;
        type Settings = ();
        type Error = std::io::Error;

        async fn load(
            &self,
            reader: &mut dyn Reader,
            _settings: &(),
            _context: &mut LoadContext<'_>,
        ) -> Result<WeslText, std::io::Error> {
            let mut bytes = Vec::new();
            reader.read_to_end(&mut bytes).await?;
            String::from_utf8(bytes)
                .map(WeslText)
                .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))
        }
    }

    /// Each watched file, the fixed handle it feeds, and the shader's name
    /// as the compiled-in build gives it.
    #[derive(Resource, Default)]
    struct WatchedShaders(Vec<(Handle<WeslText>, Handle<Shader>, &'static str)>);

    pub fn watch_shader(
        app: &mut App,
        fixed: Handle<Shader>,
        source: &'static str,
        name: &'static str,
        text: String,
    ) {
        if !app.world().contains_resource::<WatchedShaders>() {
            app.init_asset::<WeslText>()
                .register_asset_loader(WeslTextLoader)
                .init_resource::<WatchedShaders>()
                .add_systems(PreUpdate, compile_saved_shaders);
        }
        let path = format!("shaders/{name}");
        app.world_mut()
            .resource_mut::<EmbeddedAssetRegistry>()
            .insert_asset(
                source.into(),
                std::path::Path::new(&path),
                text.into_bytes(),
            );
        let text = app
            .world()
            .resource::<AssetServer>()
            .load::<WeslText>(format!("embedded://{path}"));
        app.world_mut()
            .resource_mut::<WatchedShaders>()
            .0
            .push((text, fixed, name));
    }

    /// The fixed handle already holds the startup text, so only a change
    /// on disk (a `Modified` event) is compiled in.
    fn compile_saved_shaders(
        mut events: MessageReader<AssetEvent<WeslText>>,
        watched: Res<WatchedShaders>,
        texts: Res<Assets<WeslText>>,
        mut shaders: ResMut<Assets<Shader>>,
    ) {
        for event in events.read() {
            let AssetEvent::Modified { id } = event else {
                continue;
            };
            for (text, fixed, name) in &watched.0 {
                if text.id() != *id {
                    continue;
                }
                let Some(WeslText(source)) = texts.get(text) else {
                    continue;
                };
                info!("dev-assets: reloaded shader {name}");
                let _ = shaders.insert(fixed.id(), Shader::from_wesl(source.clone(), *name));
            }
        }
    }
}

#[cfg(target_arch = "wasm32")]
mod web {
    //! Fetch the art over HTTP in the browser; see the module docs above.

    use std::sync::{Mutex, mpsc};

    use bevy::asset::io::embedded::EmbeddedAssetRegistry;
    use bevy::asset::io::{AssetSourceId, Reader};
    use bevy::prelude::*;
    use bevy::tasks::IoTaskPool;

    use super::{ART, ArtLoad, RAW_COUNT, missing_required_raw, raw_sources};

    /// Total files the page waits for.
    fn total() -> usize {
        ART.len() + RAW_COUNT + crate::audio::contact_sources().count()
    }

    /// The fetched RAW files, leaked: they live as long as the page.
    static RAW_BYTES: Mutex<Vec<Option<&'static [u8]>>> = Mutex::new(Vec::new());

    static ALL_FETCHED: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);

    pub fn all_fetched() -> bool {
        ALL_FETCHED.load(std::sync::atomic::Ordering::Acquire)
    }

    pub fn raw_bytes(index: usize) -> Option<&'static [u8]> {
        RAW_BYTES.lock().ok()?.get(index).copied().flatten()
    }
    use crate::live::ViewState;

    pub struct WebArtPlugin;

    /// Where the fetch results arrive, and the progress so far.
    /// An [`ART`] index and its bytes, or why the fetch failed.
    type Fetched = (usize, Result<Vec<u8>, String>);

    #[derive(Resource)]
    struct Fetches {
        receiver: Mutex<mpsc::Receiver<Fetched>>,
        done: usize,
        bytes: usize,
        started: f64,
    }

    impl Plugin for WebArtPlugin {
        fn build(&self, app: &mut App) {
            ALL_FETCHED.store(false, std::sync::atomic::Ordering::Release);
            if let Ok(mut raw) = RAW_BYTES.lock() {
                raw.clear();
            }
            let server = app.world().resource::<AssetServer>().clone();
            let (sender, receiver) = mpsc::channel();
            let pool = IoTaskPool::get();
            let registry = app.world().resource::<EmbeddedAssetRegistry>();
            for asset in ART.iter().filter(|a| !a.bytes.is_empty()) {
                registry.insert_asset(
                    asset.source.into(),
                    std::path::Path::new(asset.path),
                    asset.bytes,
                );
            }
            // ART files first, then the RAW and sound files, numbered on
            // from ART.
            let sources = ART
                .iter()
                .enumerate()
                .filter(|(_, a)| a.bytes.is_empty())
                .map(|(i, a)| (i, a.source))
                .chain(raw_sources().enumerate().map(|(i, s)| (ART.len() + i, s)));
            for (index, source) in sources {
                let server = server.clone();
                let sender = sender.clone();
                // The default source reads assets/ next to the page.
                let path = source.strip_prefix("assets/").unwrap_or(source);
                pool.spawn(async move {
                    let result = fetch(&server, path).await;
                    let _ = sender.send((index, result));
                })
                .detach();
            }
            app.insert_resource(ArtLoad {
                done: ART.iter().filter(|a| !a.bytes.is_empty()).count(),
                total: total(),
                megabytes: 0.0,
                failed: None,
            })
            .insert_resource(Fetches {
                receiver: Mutex::new(receiver),
                // The compiled-in startup files count as in.
                done: ART.iter().filter(|a| !a.bytes.is_empty()).count(),
                bytes: 0,
                started: now_ms(),
            })
            // After every view-state writer (playback::StateWrite, where
            // check_ready asks for Ready) and before the state transition.
            .add_systems(
                PreUpdate,
                (collect, hold_views)
                    .chain()
                    .after(crate::playback::StateWrite::Fog),
            )
            .add_systems(OnEnter(ViewState::Ready), log_views);
        }
    }

    async fn fetch(server: &AssetServer, path: &'static str) -> Result<Vec<u8>, String> {
        let (source_id, path) = if let Some(path) = path.strip_prefix("pack://") {
            (AssetSourceId::from("pack"), path)
        } else {
            (AssetSourceId::Default, path)
        };
        let source = server.get_source(source_id).map_err(|e| e.to_string())?;
        let mut reader = source
            .reader()
            .read(std::path::Path::new(path))
            .await
            .map_err(|e| e.to_string())?;
        let mut bytes = Vec::new();
        reader
            .read_to_end(&mut bytes)
            .await
            .map_err(|e| e.to_string())?;
        Ok(bytes)
    }

    fn now_ms() -> f64 {
        web_sys::window()
            .and_then(|w| w.performance())
            .map_or(0.0, |p| p.now())
    }

    fn collect(
        mut fetches: ResMut<Fetches>,
        mut load: ResMut<ArtLoad>,
        registry: Res<EmbeddedAssetRegistry>,
    ) {
        if fetches.done == total() {
            return;
        }
        let arrived: Vec<_> = fetches
            .receiver
            .lock()
            .map(|r| r.try_iter().collect())
            .unwrap_or_default();
        for (index, result) in arrived {
            let source = ART
                .get(index)
                .map(|a| a.source)
                .or_else(|| raw_sources().nth(index - ART.len()))
                .unwrap_or("?");
            let result = match result {
                Ok(bytes) if index < ART.len() + RAW_COUNT && bytes.is_empty() => {
                    Err("empty required response".into())
                }
                result => result,
            };
            match result {
                Ok(bytes) => {
                    fetches.bytes += bytes.len();
                    if let Some(asset) = ART.get(index) {
                        registry.insert_asset(
                            asset.source.into(),
                            std::path::Path::new(asset.path),
                            bytes,
                        );
                    } else if let Ok(mut raw) = RAW_BYTES.lock() {
                        raw.resize(total() - ART.len(), None);
                        raw[index - ART.len()] = Some(Vec::leak(bytes));
                    }
                }
                // A missing file leaves that asset unloaded, as a bad path
                // would; the rest of the world still comes up.
                Err(e) => {
                    let (optional, message) = super::record_fetch_error(&mut load, source, &e);
                    if optional {
                        warn!("{message}");
                    } else {
                        error!("{message}");
                    }
                }
            }
            fetches.done += 1;
        }
        let (done, total, mb) = (fetches.done, total(), fetches.bytes as f64 / 1e6);
        *load = ArtLoad {
            done,
            total,
            megabytes: mb as f32,
            failed: load.failed,
        };
        if load.complete() {
            let missing = RAW_BYTES
                .lock()
                .ok()
                .and_then(|raw| missing_required_raw(&raw))
                .or_else(|| RAW_BYTES.is_poisoned().then_some(0));
            if let Some(index) = missing {
                let source = raw_sources().nth(index).unwrap_or("required world bytes");
                load.failed = Some(source);
                error!("required bytes unavailable after fetch: {source}");
            }
        }
        if load.complete() {
            ALL_FETCHED.store(true, std::sync::atomic::Ordering::Release);
            info!(
                "art: fetched {mb:.1} MB in {:.0} ms, {:.0} ms after page load",
                now_ms() - fetches.started,
                now_ms()
            );
        }
    }

    fn log_views() {
        info!("art: views built {:.0} ms after page load", now_ms());
    }

    /// Hold the views back until the art is in: every `embedded://` load
    /// then finds its bytes.
    fn hold_views(load: Res<ArtLoad>, mut next: ResMut<NextState<ViewState>>) {
        if (!load.complete() || !all_fetched())
            && matches!(
                *next,
                NextState::Pending(ViewState::Ready)
                    | NextState::PendingIfDifferent(ViewState::Ready)
            )
        {
            next.reset();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn optional_sound_fetch_failures_name_the_error_without_claiming_a_fallback() {
        for source in [
            "pack://process_start.ogg",
            "pack://process_work.ogg",
            "pack://process_complete.ogg",
            "pack://repel_charge.ogg",
            "pack://repel.ogg",
            "pack://leviathan_retreat.ogg",
            "pack://crystal.ogg",
        ] {
            let mut load = ArtLoad {
                done: 9,
                total: 9,
                ..default()
            };
            let (optional, message) = record_fetch_error(&mut load, source, "HTTP 404 fixture");
            assert!(optional);
            assert!(load.complete());
            assert_eq!(load.failed, None);
            assert!(message.contains(source));
            assert!(message.contains("HTTP 404 fixture"));
            assert!(message.contains("optional replacement unavailable"));
            assert!(!message.contains("Gather"));
            assert!(!message.contains("contact"));
            assert!(!message.contains("using"));
        }
    }

    #[test]
    fn required_fetch_error_dispatch_stays_terminal_and_keeps_the_first_failure() {
        let mut load = ArtLoad {
            done: 9,
            total: 9,
            ..default()
        };
        let source = "assets/terrain/rime_field_v1_f32.bin";
        let (optional, message) = record_fetch_error(&mut load, source, "HTTP 503 fixture");
        assert!(!optional);
        assert_eq!(load.failed, Some(source));
        assert!(!load.complete());
        assert_eq!(message, format!("cannot fetch {source}: HTTP 503 fixture"));
        let (optional, _) = record_fetch_error(&mut load, "assets/sound/process.ogg", "empty body");
        assert!(!optional);
        assert_eq!(load.failed, Some(source));
    }

    #[test]
    fn required_raw_readiness_rejects_missing_and_empty_bytes_only_for_required_slots() {
        let bytes = [1_u8];
        let mut raw = vec![Some(bytes.as_slice()); RAW_COUNT + 3];
        assert_eq!(missing_required_raw(&raw), None);
        for index in 0..RAW_COUNT {
            raw[index] = None;
            assert_eq!(missing_required_raw(&raw), Some(index));
            raw[index] = Some(&[]);
            assert_eq!(missing_required_raw(&raw), Some(index));
            raw[index] = Some(&bytes);
        }
        raw[RAW_COUNT] = None;
        raw[RAW_COUNT + 1] = Some(&[]);
        assert_eq!(missing_required_raw(&raw), None);
        assert_eq!(
            missing_required_raw(&raw[..RAW_COUNT - 1]),
            Some(RAW_COUNT - 1)
        );
    }

    #[test]
    fn a_settled_required_failure_is_terminal_instead_of_ready() {
        let load = ArtLoad {
            done: 9,
            total: 9,
            failed: Some("assets/terrain/rime_field_v1_f32.bin"),
            ..default()
        };
        assert!(!load.complete());
        assert!(load.message().contains("World loading failed"));
        assert!(load.message().contains("Reload"));
        assert!(
            ArtLoad {
                failed: None,
                ..load
            }
            .complete()
        );
    }

    fn sources(dir: &std::path::Path, out: &mut Vec<String>) {
        for entry in std::fs::read_dir(dir).unwrap().flatten() {
            let path = entry.path();
            if path.is_dir() {
                sources(&path, out);
            } else if path.extension().is_some_and(|e| e == "rs") {
                out.push(std::fs::read_to_string(&path).unwrap());
            }
        }
    }

    /// A file loaded through `embedded://` with no ART row loads on native
    /// only by accident and is missing from the web build; every row's
    /// file must exist.
    #[test]
    fn every_embedded_path_has_an_art_row_and_a_file() {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
        let mut texts = Vec::new();
        sources(&root.join("src"), &mut texts);
        let mut missing = Vec::new();
        for text in &texts {
            for (i, _) in text.match_indices("\"embedded://") {
                let rest = &text[i + 12..];
                let end = rest.find(['"', '#', '{']).unwrap_or(rest.len());
                let path = &rest[..end];
                // Formatted paths ("{...}") and shader copies are skipped.
                if path.is_empty() || path.contains(' ') || path.ends_with('/') {
                    continue;
                }
                if !ART.iter().any(|a| a.path == path) {
                    missing.push(path.to_string());
                }
            }
        }
        assert!(
            missing.is_empty(),
            "embedded:// paths without an ART row: {missing:?}"
        );
        for file in ART.iter().map(|a| a.source).chain(super::raw_sources()) {
            assert!(root.join(file).is_file(), "{file} is listed but missing");
        }
    }
}
