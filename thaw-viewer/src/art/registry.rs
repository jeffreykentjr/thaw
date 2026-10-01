//! The sprite registry (art_design.md section 3.4): the sim's own names
//! mapped to regions of the art atlas.
//!
//! Keys:
//! - `actor/scientist/<pose>/<frame>` (idle, walk, work, repel, exhausted)
//! - `actor/helmet`, `actor/helmet_low`, `actor/pack/<k>`, `actor/pip/<raw|goods>`
//! - `fauna/<fauna_type>/<behavior_state>`
//! - `node/<resource_type>/<full|partial|empty|ashen>`, `node/ice`
//! - `structure/station/pad`, `structure/station/crack`
//! - `kit/<file>`: a vendored Kenney CC0 sprite (`art-src/kenney/`),
//!   recolored to the art palette by `build_atlas.py`
//! - `dress/<name>`: region dressing with no state (seracs, rocks)
//! - `fx/<name>`: weather and effects (steam)
//! - `icon/<action or state>`
//!
//! The atlas is packed at `density` atlas pixels per authored pixel (2),
//! so the follow camera can grow the art without blurring it; sizes here
//! are authored sizes.
//!
//! A missing key returns None, and the caller draws today's shape: a new
//! mechanic (a fauna type, an action such as `accuse`, a structure) renders
//! on day one and gets art by adding an SVG under `art-src/` and rebuilding
//! the atlas (`tools/viewer/build_atlas.py`). A missing key is logged once.

use std::collections::{BTreeMap, HashSet};
use std::sync::Mutex;

use bevy::asset::RenderAssetUsages;
use bevy::image::{CompressedImageFormats, ImageSampler, ImageType};
use bevy::prelude::*;
use serde::Deserialize;

const ATLAS_PNG: &[u8] = include_bytes!("../../assets/art/atlas.png");
const ATLAS_JSON: &str = include_str!("../../assets/art/atlas.json");

#[derive(Deserialize)]
struct AtlasFile {
    size: [u32; 2],
    /// Atlas pixels per authored pixel (1 in atlases from before v2).
    #[serde(default = "one")]
    density: f32,
    regions: BTreeMap<String, [u32; 4]>,
}

fn one() -> f32 {
    1.0
}

/// The registry key of an atlas region, from its source path under
/// `art-src/`.
pub fn key_for_region(region: &str) -> Option<String> {
    let (group, name) = region.split_once('/')?;
    Some(match group {
        "icons" => format!("icon/{name}"),
        "station" => format!("structure/station/{name}"),
        "kenney" => format!("kit/{name}"),
        "dress" => format!("dress/{name}"),
        "fx" => format!("fx/{name}"),
        "props" => match name {
            "ice" => "node/ice".to_string(),
            _ => {
                let (resource, state) = name.rsplit_once('_')?;
                format!("node/{resource}/{state}")
            }
        },
        "actors" => {
            if let Some(rest) = name.strip_prefix("suit_") {
                match rest.rsplit_once('_') {
                    Some((pose, frame)) if frame.parse::<u32>().is_ok() => {
                        format!("actor/scientist/{pose}/{frame}")
                    }
                    _ => format!("actor/scientist/{rest}/0"),
                }
            } else if let Some(k) = name.strip_prefix("pack_") {
                format!("actor/pack/{k}")
            } else if let Some(k) = name.strip_prefix("pip_") {
                format!("actor/pip/{k}")
            } else {
                format!("actor/{name}")
            }
        }
        "fauna" => {
            let (kind, state) = name.split_once('_')?;
            format!("fauna/{kind}/{state}")
        }
        "zone" => format!("zone/{name}"),
        _ => return None,
    })
}

/// Parsed atlas: key to (index into the layout, size in atlas pixels).
pub struct AtlasIndex {
    pub size: UVec2,
    pub density: f32,
    pub rects: Vec<URect>,
    pub keys: BTreeMap<String, usize>,
}

pub fn parse_atlas(json: &str) -> AtlasIndex {
    let file: AtlasFile = serde_json::from_str(json).expect("bundled atlas.json parses");
    let mut rects = Vec::new();
    let mut keys = BTreeMap::new();
    for (region, [x, y, w, h]) in &file.regions {
        if let Some(key) = key_for_region(region) {
            keys.insert(key, rects.len());
            rects.push(URect::new(*x, *y, x + w, y + h));
        }
    }
    AtlasIndex {
        size: UVec2::new(file.size[0], file.size[1]),
        density: file.density.max(1e-3),
        rects,
        keys,
    }
}

#[derive(Resource)]
pub struct Registry {
    pub image: Handle<Image>,
    pub layout: Handle<TextureAtlasLayout>,
    keys: BTreeMap<String, usize>,
    sizes: Vec<Vec2>,
    missing: Mutex<HashSet<String>>,
}

impl Registry {
    /// Whether the atlas has art for `key`. A miss is logged once.
    pub fn has(&self, key: &str) -> bool {
        if self.keys.contains_key(key) {
            return true;
        }
        if let Ok(mut missing) = self.missing.lock()
            && missing.insert(key.to_string())
        {
            info!("art registry: no art for {key}, drawing the fallback");
        }
        false
    }

    /// A sprite of `key` at `scale` of its authored size (sources are 2x,
    /// so 0.5 is its on-screen size), or None to draw the fallback.
    pub fn sprite(&self, key: &str, scale: f32, color: Color) -> Option<Sprite> {
        if !self.has(key) {
            return None;
        }
        let index = self.keys[key];
        Some(Sprite {
            image: self.image.clone(),
            texture_atlas: Some(TextureAtlas {
                layout: self.layout.clone(),
                index,
            }),
            color,
            custom_size: Some(self.sizes[index] * scale),
            ..default()
        })
    }

    /// Whether the atlas has art for `key`, without logging a miss (for
    /// probing a fallback chain).
    pub fn has_quiet(&self, key: &str) -> bool {
        self.keys.contains_key(key)
    }

    /// The authored size of `key`'s region (atlas pixels over the density).
    pub fn size(&self, key: &str) -> Option<Vec2> {
        self.keys.get(key).map(|i| self.sizes[*i])
    }

    /// The atlas index of `key`, for swapping frames on an existing sprite.
    pub fn index(&self, key: &str) -> Option<usize> {
        self.has(key).then(|| self.keys[key])
    }
}

pub fn load_registry(
    mut commands: Commands,
    mut images: ResMut<Assets<Image>>,
    mut layouts: ResMut<Assets<TextureAtlasLayout>>,
) {
    let atlas = parse_atlas(ATLAS_JSON);
    let image = Image::from_buffer(
        ATLAS_PNG,
        ImageType::Extension("png"),
        CompressedImageFormats::NONE,
        true,
        ImageSampler::linear(),
        RenderAssetUsages::default(),
    )
    .expect("bundled atlas decodes");
    let mut layout = TextureAtlasLayout::new_empty(atlas.size);
    let mut sizes = Vec::new();
    for r in &atlas.rects {
        layout.add_texture(*r);
        sizes.push(r.size().as_vec2() / atlas.density);
    }
    commands.insert_resource(Registry {
        image: images.add(image),
        layout: layouts.add(layout),
        keys: atlas.keys,
        sizes,
        missing: Mutex::new(HashSet::new()),
    });
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::{Path, PathBuf};

    #[test]
    fn region_names_map_to_sim_keys() {
        assert_eq!(key_for_region("icons/move").unwrap(), "icon/move");
        assert_eq!(
            key_for_region("props/cryo_crystal_partial").unwrap(),
            "node/cryo_crystal/partial"
        );
        assert_eq!(
            key_for_region("props/xenoflora_sample_ashen").unwrap(),
            "node/xenoflora_sample/ashen"
        );
        assert_eq!(
            key_for_region("actors/suit_walk_2").unwrap(),
            "actor/scientist/walk/2"
        );
        assert_eq!(
            key_for_region("actors/suit_exhausted").unwrap(),
            "actor/scientist/exhausted/0"
        );
        assert_eq!(
            key_for_region("fauna/stalker_hunting").unwrap(),
            "fauna/stalker/hunting"
        );
        assert_eq!(
            key_for_region("station/crack").unwrap(),
            "structure/station/crack"
        );
        assert_eq!(
            key_for_region("kenney/scifiStructure_10").unwrap(),
            "kit/scifiStructure_10"
        );
        assert_eq!(key_for_region("fx/steam").unwrap(), "fx/steam");
    }

    #[test]
    fn the_bundled_atlas_covers_the_built_keys_and_misses_unknown_fauna() {
        let atlas = parse_atlas(ATLAS_JSON);
        for key in [
            "structure/station/pad",
            "structure/station/crack",
            "kit/scifiStructure_10",
            "dress/serac",
            "fx/steam",
            "node/geothermal_ore/full",
            "node/cryo_crystal/empty",
            "node/xenoflora_sample/ashen",
            "node/ice",
            "actor/scientist/walk/3",
            "actor/pack/7",
            "icon/gather",
            "zone/beacon",
            "fauna/grazer/patrolling",
            "fauna/stalker/hunting",
            "fauna/stalker/lurking",
            "fauna/leviathan/patrolling",
        ] {
            assert!(atlas.keys.contains_key(key), "{key}");
        }
        // A kind the art does not know (from a newer sim) falls back to
        // the classic shape.
        assert!(!atlas.keys.contains_key("fauna/wyrm/patrolling"));
        for r in &atlas.rects {
            assert!(r.max.x <= atlas.size.x && r.max.y <= atlas.size.y);
        }
    }

    fn assets_dir() -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR")).join("assets")
    }

    fn files_under(dir: &Path, root: &Path, out: &mut Vec<String>) {
        for entry in std::fs::read_dir(dir).unwrap() {
            let path = entry.unwrap().path();
            if path.is_dir() {
                files_under(&path, root, out);
            } else {
                let rel = path
                    .strip_prefix(root)
                    .unwrap()
                    .to_string_lossy()
                    .into_owned();
                if rel != "LICENSES.md" && !rel.starts_with('.') {
                    out.push(rel);
                }
            }
        }
    }

    /// The first column of every row of the LICENSES.md file table: a
    /// backticked path under `assets/`.
    fn license_rows(text: &str) -> Vec<String> {
        text.lines()
            .filter_map(|l| l.strip_prefix("| `"))
            .filter_map(|l| l.split_once('`').map(|(path, _)| path.to_string()))
            .collect()
    }

    /// Files missing a row, and rows naming missing files.
    fn license_problems(files: &[String], rows: &[String]) -> Vec<String> {
        let mut out = Vec::new();
        for f in files {
            if !rows.contains(f) {
                out.push(format!("{f} has no row in assets/LICENSES.md"));
            }
        }
        for r in rows {
            if !files.contains(r) {
                out.push(format!(
                    "assets/LICENSES.md names {r}, which does not exist"
                ));
            }
        }
        out
    }

    #[test]
    fn every_asset_has_a_license_row_and_every_row_a_file() {
        let root = assets_dir();
        let mut files = Vec::new();
        files_under(&root, &root, &mut files);
        // Third-party sources vendored for the atlas carry rows too, named
        // from the crate root.
        let crate_root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let kit = crate_root.join("art-src").join("kenney");
        files_under(&kit, crate_root, &mut files);
        let rows = license_rows(&std::fs::read_to_string(root.join("LICENSES.md")).unwrap());
        let problems = license_problems(&files, &rows);
        assert!(problems.is_empty(), "{problems:#?}");
    }

    #[test]
    fn embedded_mesh_images_use_the_viewers_png_decoder() {
        // A GLB with JPEG images compiles successfully but silently loses its
        // scene at runtime: the small native and WebGL builds omit JPEG.
        for entry in std::fs::read_dir(assets_dir().join("mesh")).unwrap() {
            let path = entry.unwrap().path();
            if path.extension().is_none_or(|ext| ext != "glb") {
                continue;
            }
            let bytes = std::fs::read(&path).unwrap();
            assert!(bytes.len() >= 20 && &bytes[..4] == b"glTF", "{path:?}");
            let json_len = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
            assert!(20 + json_len <= bytes.len(), "invalid GLB JSON: {path:?}");
            let document: serde_json::Value =
                serde_json::from_slice(&bytes[20..20 + json_len]).unwrap();
            if let Some(images) = document.get("images").and_then(|v| v.as_array()) {
                for (index, image) in images.iter().enumerate() {
                    assert_eq!(
                        image.get("mimeType").and_then(|v| v.as_str()),
                        Some("image/png"),
                        "{path:?} image {index} must be embedded PNG"
                    );
                    assert!(
                        image.get("bufferView").is_some(),
                        "{path:?} image {index} must be embedded"
                    );
                }
            }
        }
    }

    #[test]
    fn the_license_check_catches_both_directions() {
        let files = vec!["art/atlas.png".to_string(), "art/new.png".to_string()];
        let rows = vec!["art/atlas.png".to_string(), "art/gone.png".to_string()];
        let problems = license_problems(&files, &rows);
        assert_eq!(problems.len(), 2, "{problems:?}");
        assert!(problems[0].contains("art/new.png"));
        assert!(problems[1].contains("art/gone.png"));
    }
}
