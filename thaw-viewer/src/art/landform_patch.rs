//! Baked landform patches over the analytic ground.
//!
//! A patch is a height delta authored offline (a Blender scene built from the
//! exported public ground, see `tools/viewer/bake_landform_patch.py`) on a
//! regular grid in public map coordinates. The runtime terrain, the actor
//! ground contact and the terrain material all sample the same patch, so the
//! authored topology replaces the analytic relief instead of standing beside
//! it as a separate mesh.
//!
//! Format, one pair of files per patch under `assets/terrain/patches/`:
//! - `<name>.json`: `version`, `name`, `heights` (file, relative to the JSON),
//!   `min` (map x, y of sample 0), `cell` (meters between samples), `nx`,
//!   `ny`, `falloff` (meters over which the delta fades to zero toward the
//!   bounds), `sites` (public zone id and position that must be known), and
//!   optionally `detail` (a PNG covering the same bounds).
//! - `<name>.f32`: `nx * ny` little-endian f32 height deltas in meters, row
//!   major, x fastest. Row `j` is map y `min.y + j * cell`.
//! - `<name>_detail.png` (optional): RGBA8, rows running with map y. R and G
//!   hold the patch surface normal's x and z as `n * 0.5 + 0.5`, B holds
//!   baked ambient occlusion (1 is open), A holds patch coverage (the
//!   falloff), so a shader can blend the detail out at the edges.
//!
//! Fog contract: a patch contributes only when every listed site is a zone
//! the viewing seat knows. The sites are public map data, so the gate never
//! reads hidden state, and an unseen patch leaves the old public ground.

use std::sync::OnceLock;

use bevy::asset::RenderAssetUsages;
use bevy::image::{CompressedImageFormats, ImageSampler, ImageType};
use bevy::prelude::*;
use serde::Deserialize;

use crate::replay::MapData;

use super::iso_surface::GROUND_SPACING;
use super::regions::Region;

/// The newest patch format this viewer reads.
pub(crate) const FORMAT_VERSION: u32 = 1;

struct Embedded {
    json: &'static str,
    heights: &'static [u8],
    detail: Option<&'static [u8]>,
    classes: Option<&'static [u8]>,
    regions: Option<&'static [u8]>,
}

// Patches apply in this order and add up. A later patch is authored over the
// sum of the ones before it. The binary files are fetched with the art on
// the web (asset_source::RAW).
fn embedded() -> [Embedded; 4] {
    use crate::asset_source::raw;
    [
        Embedded {
            json: include_str!("../../assets/terrain/patches/rime_field_v1.json"),
            heights: raw("assets/terrain/rime_field_v1_f32.bin"),
            detail: None,
            classes: None,
            regions: None,
        },
        Embedded {
            json: include_str!("../../assets/terrain/patches/rime_glass_section_v1.json"),
            heights: raw("assets/terrain/patches/rime_glass_section_v1.f32"),
            detail: None,
            classes: Some(raw(
                "assets/terrain/patches/rime_glass_section_v1_classes.png",
            )),
            regions: Some(raw(
                "assets/terrain/patches/rime_glass_section_v1_regions.png",
            )),
        },
        Embedded {
            json: include_str!("../../assets/terrain/patches/vent_pass_section_v1.json"),
            heights: raw("assets/terrain/patches/vent_pass_section_v1.f32"),
            detail: None,
            classes: Some(raw(
                "assets/terrain/patches/vent_pass_section_v1_classes.png",
            )),
            regions: Some(raw(
                "assets/terrain/patches/vent_pass_section_v1_regions.png",
            )),
        },
        Embedded {
            json: include_str!("../../assets/terrain/patches/west_massif_section_v1.json"),
            heights: raw("assets/terrain/patches/west_massif_section_v1.f32"),
            detail: None,
            classes: Some(raw(
                "assets/terrain/patches/west_massif_section_v1_classes.png",
            )),
            regions: Some(raw(
                "assets/terrain/patches/west_massif_section_v1_regions.png",
            )),
        },
    ]
}

#[derive(Debug, Clone, Deserialize)]
pub(crate) struct Site {
    pub id: u32,
    pub x: f32,
    pub y: f32,
}

#[derive(Debug, Clone, Deserialize)]
pub(crate) struct Anchor {
    pub kind: String,
    pub x: f32,
    pub y: f32,
    #[serde(default = "unit")]
    pub size: f32,
}

fn default_layers() -> [String; 4] {
    ["snow", "rock", "gravel", "ice"].map(String::from)
}

fn unit() -> f32 {
    1.0
}

impl Site {
    pub fn pos(&self) -> Vec2 {
        Vec2::new(self.x, self.y)
    }
}

#[derive(Debug, Clone, Deserialize)]
pub(crate) struct PatchMeta {
    pub version: u32,
    pub name: String,
    #[allow(dead_code, reason = "names the file the registry embeds")]
    pub heights: String,
    pub min: [f32; 2],
    pub cell: f32,
    pub nx: usize,
    pub ny: usize,
    #[serde(default)]
    pub falloff: f32,
    #[serde(default)]
    pub sites: Vec<Site>,
    /// Terrain mesh spacing over the patch bounds, when finer than the
    /// default 3 m grid is needed for the authored relief to show.
    #[serde(default)]
    pub mesh_cell: Option<f32>,
    /// The terrain layers the class map's R, G, B and A weight, by name
    /// (snow, rock, gravel, ice, wet, moss, vent).
    #[serde(default = "default_layers")]
    pub layers: [String; 4],
    /// Authored public anchor points for dressing that belongs to the
    /// landform, such as the mineral beds crystal clusters root in.
    #[serde(default)]
    pub anchors: Vec<Anchor>,
    #[serde(default)]
    #[allow(dead_code, reason = "names the file the registry embeds")]
    pub detail: Option<String>,
    #[serde(default)]
    #[allow(dead_code, reason = "names the file the registry embeds")]
    pub classes: Option<String>,
    #[serde(default)]
    #[allow(dead_code, reason = "names the file the registry embeds")]
    pub regions: Option<String>,
}

pub(crate) struct Patch {
    pub meta: PatchMeta,
    heights: Vec<f32>,
    detail: Option<&'static [u8]>,
    /// Authored terrain layer weights (snow, rock, gravel, ice), RGBA8
    /// rows over the patch bounds, and the image size.
    classes: Option<(Vec<u8>, UVec2)>,
    /// Semantic regions for the material, same layout: basin floor (smooth
    /// low-roughness ice), cliff face, cap snow shelf, talus toe.
    regions: Option<(Vec<u8>, UVec2)>,
}

impl Patch {
    fn parse(embedded: &Embedded) -> Result<Self, String> {
        let meta: PatchMeta =
            serde_json::from_str(embedded.json).map_err(|e| format!("patch json: {e}"))?;
        if meta.version > FORMAT_VERSION {
            return Err(format!(
                "patch {} has format {} (newest known {FORMAT_VERSION})",
                meta.name, meta.version
            ));
        }
        if meta.nx < 2 || meta.ny < 2 || meta.cell <= 0.0 {
            return Err(format!("patch {} has an empty grid", meta.name));
        }
        if embedded.heights.len() != meta.nx * meta.ny * 4 {
            return Err(format!(
                "patch {} has {} height bytes, expected {}",
                meta.name,
                embedded.heights.len(),
                meta.nx * meta.ny * 4
            ));
        }
        let meta_name = meta.name.clone();
        let heights = embedded
            .heights
            .as_chunks::<4>()
            .0
            .iter()
            .map(|b| f32::from_le_bytes(*b))
            .collect();
        Ok(Self {
            meta,
            heights,
            detail: embedded.detail,
            classes: embedded
                .classes
                .map(decode_rgba8)
                .transpose()
                .map_err(|e| format!("{meta_name}: {e}"))?,
            regions: embedded
                .regions
                .map(decode_rgba8)
                .transpose()
                .map_err(|e| format!("{meta_name}: {e}"))?,
        })
    }

    pub fn min(&self) -> Vec2 {
        Vec2::from_array(self.meta.min)
    }

    pub fn size(&self) -> Vec2 {
        Vec2::new(
            (self.meta.nx - 1) as f32 * self.meta.cell,
            (self.meta.ny - 1) as f32 * self.meta.cell,
        )
    }

    /// All the patch's sites are on this public map.
    pub fn on_map(&self, map: &MapData) -> bool {
        self.meta.sites.iter().all(|site| {
            map.zones.iter().any(|zone| {
                zone.id == site.id && Vec2::new(zone.x, zone.y).distance(site.pos()) < 0.25
            })
        })
    }

    /// Not switched off for an A/B review.
    pub fn switched_on(&self) -> bool {
        enabled(&self.meta.name)
    }

    /// The seat knows every site, so it may see the authored ground.
    pub fn visible(&self, known: &[Region], map: &MapData) -> bool {
        self.switched_on()
            && self.on_map(map)
            && self
                .meta
                .sites
                .iter()
                .all(|site| known.iter().any(|region| region.zone == site.id))
    }

    /// Edge coverage, 1 inside and 0 at and beyond the bounds.
    pub fn coverage(&self, p: Vec2) -> f32 {
        let local = p - self.min();
        let size = self.size();
        let edge = local.min(size - local).min_element();
        if edge < 0.0 {
            return 0.0;
        }
        if self.meta.falloff <= 0.0 {
            return 1.0;
        }
        let t = (edge / self.meta.falloff).clamp(0.0, 1.0);
        t * t * (3.0 - 2.0 * t)
    }

    /// Authored layer weights at a map point (snow, rock, gravel, ice),
    /// already faded by the coverage, or `None` without a class map.
    pub fn classes(&self, p: Vec2) -> Option<Vec4> {
        self.sample_map(self.classes.as_ref()?, p)
    }

    /// Semantic region weights at a map point (basin floor, cliff face,
    /// cap shelf, talus toe), faded by the coverage, or `None` without a
    /// region map.
    pub fn regions(&self, p: Vec2) -> Option<Vec4> {
        self.sample_map(self.regions.as_ref()?, p)
    }

    fn sample_map(&self, (data, size): &(Vec<u8>, UVec2), p: Vec2) -> Option<Vec4> {
        let uv = (p - self.min()) / self.size();
        if !(0.0..=1.0).contains(&uv.x) || !(0.0..=1.0).contains(&uv.y) {
            return Some(Vec4::ZERO);
        }
        let at = |x: u32, y: u32| {
            let i = ((y * size.x + x) * 4) as usize;
            Vec4::new(
                data[i] as f32,
                data[i + 1] as f32,
                data[i + 2] as f32,
                data[i + 3] as f32,
            ) / 255.0
        };
        let fx = uv.x * (size.x - 1) as f32;
        let fy = uv.y * (size.y - 1) as f32;
        let (x0, y0) = (fx as u32, fy as u32);
        let (x1, y1) = ((x0 + 1).min(size.x - 1), (y0 + 1).min(size.y - 1));
        let (tx, ty) = (fx.fract(), fy.fract());
        let near = at(x0, y0).lerp(at(x1, y0), tx);
        let far = at(x0, y1).lerp(at(x1, y1), tx);
        Some(near.lerp(far, ty))
    }

    /// The patch's height delta at a map point, bilinear, faded at the edge.
    pub fn delta(&self, p: Vec2) -> f32 {
        let x = (p.x - self.meta.min[0]) / self.meta.cell;
        let y = (p.y - self.meta.min[1]) / self.meta.cell;
        if !(0.0..(self.meta.nx - 1) as f32).contains(&x)
            || !(0.0..(self.meta.ny - 1) as f32).contains(&y)
        {
            return 0.0;
        }
        let ix = x as usize;
        let iy = y as usize;
        let (fx, fy) = (x.fract(), y.fract());
        let at = |dx: usize, dy: usize| self.heights[(iy + dy) * self.meta.nx + ix + dx];
        let near = at(0, 0) + (at(1, 0) - at(0, 0)) * fx;
        let far = at(0, 1) + (at(1, 1) - at(0, 1)) * fx;
        (near + (far - near) * fy) * self.coverage(p)
    }
}

fn enabled(name: &str) -> bool {
    #[cfg(not(target_arch = "wasm32"))]
    {
        // A comma list of patch names to leave out, or "all", for A/B review.
        static DISABLED: OnceLock<Vec<String>> = OnceLock::new();
        let disabled = DISABLED.get_or_init(|| {
            let mut names: Vec<String> = std::env::var("THAW_DISABLE_LANDFORM_PATCHES")
                .unwrap_or_default()
                .split(',')
                .map(|s| s.trim().to_string())
                .filter(|s| !s.is_empty())
                .collect();
            // The older switch for the first field still works.
            if std::env::var_os("THAW_DISABLE_RIME_FIELD").is_some_and(|v| v == "1") {
                names.push("rime_field_v1".into());
            }
            names
        });
        !disabled.iter().any(|d| d == "all" || d == name)
    }
    #[cfg(target_arch = "wasm32")]
    {
        let _ = name;
        true
    }
}

static PATCHES: OnceLock<Vec<Patch>> = OnceLock::new();

#[cfg(test)]
pub(super) fn patches_initialized() -> bool {
    PATCHES.get().is_some()
}

pub(crate) fn patches() -> &'static [Patch] {
    PATCHES.get_or_init(|| {
        embedded()
            .iter()
            .filter_map(|embedded| match Patch::parse(embedded) {
                Ok(patch) => Some(patch),
                Err(e) => {
                    warn!("skipping landform patch: {e}");
                    None
                }
            })
            .collect()
    })
}

/// The patches this seat may see, in application order.
pub(crate) fn visible<'a>(
    known: &'a [Region],
    map: &'a MapData,
) -> impl Iterator<Item = &'static Patch> + 'a {
    patches()
        .iter()
        .filter(move |patch| patch.visible(known, map))
}

/// Indices into `patches()` of the patches this seat may see.
pub(crate) fn visible_indices(known: &[Region], map: &MapData) -> Vec<usize> {
    patches()
        .iter()
        .enumerate()
        .filter(|(_, patch)| patch.visible(known, map))
        .map(|(index, _)| index)
        .collect()
}

/// Per-vertex patch samples for a fixed set of mesh vertices, taken once
/// per patch the first time it becomes visible. A fog change then only
/// sums cached values instead of resampling every patch at every vertex.
#[derive(Default)]
pub(crate) struct VertexSamples {
    per_patch: Vec<Option<PatchSamples>>,
}

struct PatchSamples {
    delta: Vec<f32>,
    slope: Vec<Vec2>,
    classes: Option<Vec<Vec4>>,
    regions: Option<Vec<Vec4>>,
}

impl VertexSamples {
    /// A staged constructor must hold complete samples for every applied
    /// patch before it can become an installed surface.
    pub(super) fn complete(&self, active: &[usize], vertices: usize) -> bool {
        active.iter().all(|&index| {
            self.per_patch
                .get(index)
                .and_then(Option::as_ref)
                .is_some_and(|s| {
                    s.delta.len() == vertices
                        && s.slope.len() == vertices
                        && s.classes.as_ref().is_none_or(|v| v.len() == vertices)
                        && s.regions.as_ref().is_none_or(|v| v.len() == vertices)
                })
        })
    }
    /// Sample every patch in `active` that has not been sampled yet.
    pub fn ensure(&mut self, active: &[usize], sources: &[Vec2]) {
        let all = patches();
        self.per_patch.resize_with(all.len(), || None);
        for &index in active {
            if self.per_patch[index].is_some() {
                continue;
            }
            let patch = &all[index];
            let one = [patch];
            self.per_patch[index] = Some(PatchSamples {
                delta: sources.iter().map(|&p| patch.delta(p)).collect(),
                slope: sources.iter().map(|&p| gradient(p, &one, 0.75)).collect(),
                classes: patch.classes.as_ref().map(|_| {
                    sources
                        .iter()
                        .map(|&p| patch.classes(p).unwrap_or(Vec4::ZERO))
                        .collect()
                }),
                regions: patch.regions.as_ref().map(|_| {
                    sources
                        .iter()
                        .map(|&p| patch.regions(p).unwrap_or(Vec4::ZERO))
                        .collect()
                }),
            });
        }
    }

    /// Append one constructor's immutable source range in order. Partial
    /// samples stay in the worker until every required source is present.
    pub(super) fn append_range(
        &mut self,
        active: &[usize],
        sources: &[Vec2],
        start: usize,
        end: usize,
    ) {
        let all = patches();
        self.per_patch.resize_with(all.len(), || None);
        for &index in active {
            let patch = &all[index];
            let samples = self.per_patch[index].get_or_insert_with(|| PatchSamples {
                delta: vec![],
                slope: vec![],
                classes: patch.classes.as_ref().map(|_| vec![]),
                regions: patch.regions.as_ref().map(|_| vec![]),
            });
            assert_eq!(
                samples.delta.len(),
                start,
                "patch sources must append in constructor order"
            );
            let one = [patch];
            for &p in &sources[start..end] {
                samples.delta.push(patch.delta(p));
                samples.slope.push(gradient(p, &one, 0.75));
                if let Some(classes) = &mut samples.classes {
                    classes.push(patch.classes(p).unwrap_or(Vec4::ZERO));
                }
                if let Some(regions) = &mut samples.regions {
                    regions.push(patch.regions(p).unwrap_or(Vec4::ZERO));
                }
            }
        }
    }

    fn each<'a>(&'a self, active: &'a [usize]) -> impl Iterator<Item = &'a PatchSamples> + 'a {
        active
            .iter()
            .filter_map(|&index| self.per_patch.get(index)?.as_ref())
    }

    pub fn delta(&self, vertex: usize, active: &[usize]) -> f32 {
        self.each(active).map(|s| s.delta[vertex]).sum()
    }

    pub fn slope(&self, vertex: usize, active: &[usize]) -> Vec2 {
        self.each(active).map(|s| s.slope[vertex]).sum()
    }

    /// Semantic regions (basin floor, cliff face, cap shelf, talus toe)
    /// from the last visible patch whose region map covers the vertex. The
    /// terrain material reads the basin channel as a smooth ice floor.
    #[allow(
        dead_code,
        reason = "read by the layered terrain material at integration"
    )]
    pub fn regions(&self, vertex: usize, active: &[usize]) -> Vec4 {
        self.each(active)
            .filter_map(|s| s.regions.as_ref().map(|r| r[vertex]))
            .filter(|w| *w != Vec4::ZERO)
            .last()
            .unwrap_or(Vec4::ZERO)
    }

    /// The authored layer weights at a vertex and the layer names they
    /// weight, from the last visible patch whose class map covers it.
    pub fn authored(
        &self,
        vertex: usize,
        active: &[usize],
    ) -> Option<(Vec4, &'static [String; 4])> {
        let all = patches();
        active
            .iter()
            .filter_map(|&index| {
                let samples = self.per_patch.get(index)?.as_ref()?;
                let weights = samples.classes.as_ref()?[vertex];
                (weights != Vec4::ZERO).then(|| (weights, &all[index].meta.layers))
            })
            .next_back()
    }
}

/// The summed delta of the visible patches at a map point.
pub(crate) fn delta(p: Vec2, active: &[&Patch]) -> f32 {
    active.iter().map(|patch| patch.delta(p)).sum()
}

fn decode_rgba8(bytes: &[u8]) -> Result<(Vec<u8>, UVec2), String> {
    let image = Image::from_buffer(
        bytes,
        ImageType::Extension("png"),
        CompressedImageFormats::NONE,
        false,
        ImageSampler::Default,
        RenderAssetUsages::MAIN_WORLD,
    )
    .map_err(|e| format!("class map: {e}"))?;
    let size = image.size();
    let data = image.data.ok_or("class map has no pixels")?;
    if data.len() != (size.x * size.y * 4) as usize {
        return Err("class map is not RGBA8".into());
    }
    Ok((data, size))
}

/// The delta's gradient by central differences over `h` meters.
pub(crate) fn gradient(p: Vec2, active: &[&Patch], h: f32) -> Vec2 {
    Vec2::new(
        delta(p + Vec2::X * h, active) - delta(p - Vec2::X * h, active),
        delta(p + Vec2::Y * h, active) - delta(p - Vec2::Y * h, active),
    ) / (2.0 * h)
}

/// The detail map of the one visible patch that carries it, for the terrain
/// material: the image, and the bounds as (min.x, min.y, size.x, size.y).
/// `enabled` is false when no visible patch carries a detail map; the image
/// is then a neutral 1 x 1 texel so the binding stays valid.
#[derive(Resource, Clone)]
pub struct LandformDetail {
    pub image: Handle<Image>,
    pub bounds: Vec4,
    pub enabled: bool,
    images: Vec<(String, Handle<Image>)>,
    neutral: Handle<Image>,
}

impl LandformDetail {
    pub fn load(images: &mut Assets<Image>) -> Self {
        let neutral = images.add(Image::new_fill(
            bevy::render::render_resource::Extent3d {
                width: 1,
                height: 1,
                depth_or_array_layers: 1,
            },
            bevy::render::render_resource::TextureDimension::D2,
            &[128, 128, 255, 0],
            bevy::render::render_resource::TextureFormat::Rgba8Unorm,
            RenderAssetUsages::RENDER_WORLD,
        ));
        let detail_images = patches()
            .iter()
            .filter_map(|patch| {
                let bytes = patch.detail?;
                match Image::from_buffer(
                    bytes,
                    ImageType::Extension("png"),
                    CompressedImageFormats::NONE,
                    false,
                    ImageSampler::linear(),
                    RenderAssetUsages::RENDER_WORLD,
                ) {
                    Ok(image) => Some((patch.meta.name.clone(), images.add(image))),
                    Err(e) => {
                        warn!("landform detail {}: {e}", patch.meta.name);
                        None
                    }
                }
            })
            .collect();
        Self {
            image: neutral.clone(),
            bounds: Vec4::ZERO,
            enabled: false,
            images: detail_images,
            neutral,
        }
    }

    /// Point at the last visible patch with a detail map. Returns whether
    /// anything changed.
    pub fn select(&mut self, active: &[&Patch]) -> bool {
        let chosen = active.iter().rev().find_map(|patch| {
            self.images
                .iter()
                .find(|(name, _)| *name == patch.meta.name)
                .map(|(_, handle)| (patch, handle.clone()))
        });
        let (image, bounds, enabled) = match chosen {
            Some((patch, handle)) => (
                handle,
                patch.min().extend(patch.size().x).extend(patch.size().y),
                true,
            ),
            None => (self.neutral.clone(), Vec4::ZERO, false),
        };
        let changed = self.image != image || self.bounds != bounds || self.enabled != enabled;
        self.image = image;
        self.bounds = bounds;
        self.enabled = enabled;
        changed
    }
}

/// One axis of the terrain grid: uniform runs of cells, fine over patches
/// that ask for it and about `coarse` meters elsewhere. The grid stays a
/// tensor product, so refined rows and columns have no T-junctions.
#[derive(Debug, Clone)]
pub(crate) struct Axis {
    // (start, step, cells)
    runs: Vec<(f32, f32, usize)>,
}

impl Axis {
    pub fn new(lo: f32, hi: f32, coarse: f32, fine: &[(f32, f32, f32)]) -> Self {
        let mut fine: Vec<(f32, f32, f32)> = fine
            .iter()
            .map(|&(a, b, step)| (a.max(lo), b.min(hi), step))
            .filter(|&(a, b, _)| b > a)
            .collect();
        fine.sort_by(|a, b| a.0.total_cmp(&b.0));
        let mut merged: Vec<(f32, f32, f32)> = Vec::new();
        for run in fine {
            match merged.last_mut() {
                Some(last) if run.0 <= last.1 => {
                    last.1 = last.1.max(run.1);
                    last.2 = last.2.min(run.2);
                }
                _ => merged.push(run),
            }
        }
        let mut runs = Vec::new();
        let mut push = |a: f32, b: f32, step: f32| {
            if b - a > 1e-3 {
                let cells = ((b - a) / step).ceil().max(1.0) as usize;
                runs.push((a, (b - a) / cells as f32, cells));
            }
        };
        let mut at = lo;
        for (a, b, step) in merged {
            push(at, a, coarse);
            push(a, b, step);
            at = b;
        }
        push(at, hi, coarse);
        if runs.is_empty() {
            runs.push((lo, (hi - lo).max(1e-3), 1));
        }
        Self { runs }
    }

    /// Number of cells.
    pub fn cells(&self) -> usize {
        self.runs.iter().map(|run| run.2).sum()
    }

    /// Grid line coordinates, `cells() + 1` of them.
    pub fn lines(&self) -> Vec<f32> {
        let mut lines = Vec::with_capacity(self.cells() + 1);
        for &(start, step, cells) in &self.runs {
            lines.extend((0..cells).map(|i| start + i as f32 * step));
        }
        let &(start, step, cells) = self.runs.last().expect("axis has a run");
        lines.push(start + cells as f32 * step);
        lines
    }

    /// The cell holding `v` (clamped): its index, lower line and width.
    pub fn locate(&self, v: f32) -> (usize, f32, f32) {
        let mut index = 0;
        for (n, &(start, step, cells)) in self.runs.iter().enumerate() {
            let end = start + cells as f32 * step;
            if v < end || n + 1 == self.runs.len() {
                let i = ((v - start) / step).floor().clamp(0.0, (cells - 1) as f32) as usize;
                return (index + i, start + i as f32 * step, step);
            }
            index += cells;
        }
        unreachable!("axis has a run")
    }
}

/// A point inside an authored section on this map: a patch with its own
/// mesh cell. Loose scatter placed on the analytic ground stays out of it,
/// since the section owns its ground. Depends only on the public map.
pub(crate) fn in_section(p: Vec2, map: &MapData) -> bool {
    patches().iter().any(|patch| {
        patch.meta.mesh_cell.is_some()
            && patch.switched_on()
            && patch.on_map(map)
            && patch.coverage(p) > 0.0
    })
}

/// Anchors of one kind from the sections on this map: position and size.
pub(crate) fn section_anchors(map: &MapData, kind: &str) -> Vec<(Vec2, f32)> {
    patches()
        .iter()
        .filter(|patch| patch.switched_on() && patch.on_map(map))
        .flat_map(|patch| patch.meta.anchors.iter())
        .filter(|anchor| anchor.kind == kind)
        .map(|anchor| (Vec2::new(anchor.x, anchor.y), anchor.size))
        .collect()
}

/// The terrain grid axes for a map: the ground spacing, refined over the bounds of every
/// patch on this map that sets `mesh_cell`. They depend only on the public
/// map, never on what a seat has seen.
pub(crate) fn mesh_axes(lo: Vec2, hi: Vec2, map: &MapData) -> std::sync::Arc<(Axis, Axis)> {
    grid_axes(lo, hi, map, None)
}

/// Axes for a grid over `lo..hi`: the terrain mesh's own (refined over
/// sections) when `spacing` is `None`, else a uniform grid. Actors and the
/// shelf builder sample the ground many times a frame, so the axes are
/// cached per thread under an allocation-free key.
pub(crate) fn grid_axes(
    lo: Vec2,
    hi: Vec2,
    map: &MapData,
    spacing: Option<f32>,
) -> std::sync::Arc<(Axis, Axis)> {
    use std::cell::RefCell;
    use std::hash::{Hash, Hasher};
    type Axes = std::sync::Arc<(Axis, Axis)>;
    thread_local! {
        static CACHE: RefCell<Vec<(u64, Axes)>> = const { RefCell::new(Vec::new()) };
    }
    let mut hasher = std::collections::hash_map::DefaultHasher::new();
    [lo.x, lo.y, hi.x, hi.y, spacing.unwrap_or(-1.0)]
        .map(f32::to_bits)
        .hash(&mut hasher);
    for zone in &map.zones {
        (zone.id, zone.x.to_bits(), zone.y.to_bits()).hash(&mut hasher);
    }
    let key = hasher.finish();
    CACHE.with(|cache| {
        if let Some((_, axes)) = cache.borrow().iter().find(|(k, _)| *k == key) {
            return axes.clone();
        }
        let axes: Axes = std::sync::Arc::new(match spacing {
            None => build_axes(lo, hi, map),
            Some(step) => (
                Axis::new(lo.x, hi.x, step, &[]),
                Axis::new(lo.y, hi.y, step, &[]),
            ),
        });
        let mut cache = cache.borrow_mut();
        if cache.len() >= 8 {
            cache.remove(0);
        }
        cache.push((key, axes.clone()));
        axes
    })
}

fn build_axes(lo: Vec2, hi: Vec2, map: &MapData) -> (Axis, Axis) {
    let fine: Vec<_> = patches()
        .iter()
        .filter(|patch| patch.switched_on() && patch.on_map(map))
        .filter_map(|patch| {
            let step = patch.meta.mesh_cell?;
            Some((patch.min(), patch.min() + patch.size(), step))
        })
        .collect();
    let along = |pick: fn(Vec2) -> f32| -> Vec<(f32, f32, f32)> {
        fine.iter()
            .map(|&(a, b, step)| (pick(a), pick(b), step))
            .collect()
    };
    (
        Axis::new(lo.x, hi.x, GROUND_SPACING, &along(|v| v.x)),
        Axis::new(lo.y, hi.y, GROUND_SPACING, &along(|v| v.y)),
    )
}

pub(crate) fn spawn_detail(mut commands: Commands, mut images: ResMut<Assets<Image>>) {
    commands.insert_resource(LandformDetail::load(&mut images));
}

/// Point the terrain material's detail map at what this seat may see.
pub(crate) fn update_detail(
    replay: Res<crate::replay::ReplayRes>,
    fog: Res<crate::overlay_fog::FogView>,
    mut detail: ResMut<LandformDetail>,
) {
    let known: Vec<_> = super::regions::regions(&replay)
        .into_iter()
        .filter(|region| super::regions::region_known(&fog, region.zone))
        .collect();
    let active: Vec<_> = visible(&known, &replay.map).collect();
    detail.select(&active);
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::art::regions::Biome;
    use crate::replay::Zone;

    fn map() -> MapData {
        let zone = |id, x, y| Zone {
            id,
            name: String::new(),
            x,
            y,
            is_outpost: false,
            terrain: None,
        };
        MapData {
            zones: vec![zone(3, 90.0, 30.0), zone(4, 180.0, 30.0)],
            routes: vec![],
            resources: vec![],
        }
    }

    fn region(zone: u32) -> Region {
        Region {
            zone,
            center: Vec2::ZERO,
            radius: 20.0,
            biome: Biome::IceSheet,
        }
    }

    #[test]
    fn every_embedded_patch_parses() {
        assert_eq!(patches().len(), embedded().len());
    }

    #[test]
    fn patch_needs_every_site_known() {
        let zone = |site: &Site| Zone {
            id: site.id,
            name: String::new(),
            x: site.x,
            y: site.y,
            is_outpost: false,
            terrain: None,
        };
        for patch in patches() {
            let sites = &patch.meta.sites;
            assert!(sites.len() >= 2, "{}", patch.meta.name);
            let map = MapData {
                zones: sites.iter().map(zone).collect(),
                routes: vec![],
                resources: vec![],
            };
            let all: Vec<_> = sites.iter().map(|site| region(site.id)).collect();
            let moved = MapData {
                zones: vec![map.zones[0].clone()],
                ..map.clone()
            };
            assert!(!patch.visible(&[], &map));
            assert!(!patch.visible(&all[..1], &map));
            assert!(patch.visible(&all, &map));
            assert!(!patch.visible(&all, &moved));
            // An unseen patch adds nothing to the ground anywhere.
            let unseen: Vec<_> = visible(&all[..1], &map)
                .filter(|p| p.meta.name == patch.meta.name)
                .collect();
            assert!(unseen.is_empty());
            assert_eq!(delta(patch.min() + patch.size() * 0.5, &unseen), 0.0);
        }
    }

    #[test]
    fn rime_field_matches_the_old_sampler() {
        // The first patch is the old field; its samples must not move.
        let rime = &patches()[0];
        for p in [
            Vec2::new(150.0, -30.0),
            Vec2::new(230.5, 140.25),
            Vec2::new(-400.0, 0.0),
            Vec2::new(0.0, 0.0),
        ] {
            let x = (p.x + 360.0) / 3.0;
            let z = (p.y + 380.0) / 3.0;
            let old = if !(0.0..260.0).contains(&x) || !(0.0..227.0).contains(&z) {
                0.0
            } else {
                let at = |ix: usize, iz: usize| rime.heights[iz * 261 + ix];
                let (ix, iz) = (x as usize, z as usize);
                let near = at(ix, iz) * (1.0 - x.fract()) + at(ix + 1, iz) * x.fract();
                let far = at(ix, iz + 1) * (1.0 - x.fract()) + at(ix + 1, iz + 1) * x.fract();
                near * (1.0 - z.fract()) + far * z.fract()
            };
            assert!((rime.delta(p) - old).abs() < 1e-3, "{p}");
        }
    }

    #[test]
    fn axis_refines_only_the_fine_run() {
        let axis = Axis::new(-30.0, 30.0, 3.0, &[(0.0, 10.0, 1.0)]);
        let lines = axis.lines();
        assert_eq!(lines.len(), axis.cells() + 1);
        assert_eq!(lines[0], -30.0);
        assert!((lines[lines.len() - 1] - 30.0).abs() < 1e-4);
        assert!(lines.windows(2).all(|w| w[1] > w[0]));
        assert!(lines.contains(&0.0));
        let (i, x0, step) = axis.locate(4.5);
        assert!((x0 - 4.0).abs() < 1e-4 && (step - 1.0).abs() < 1e-4);
        assert_eq!(lines[i], x0);
        let (_, x0, step) = axis.locate(-20.0);
        assert!((step - 3.0).abs() < 1e-4 && x0 <= -20.0 && x0 + step > -20.0);
        assert_eq!(axis.locate(99.0).0, axis.cells() - 1);
        assert_eq!(axis.locate(-99.0).0, 0);
        // Without a fine run it is the old uniform 3 m grid.
        let plain = Axis::new(-30.0, 30.0, 3.0, &[]);
        assert_eq!(plain.cells(), 20);
    }

    #[test]
    fn authored_classes_are_weights_inside_and_zero_outside() {
        let map = map();
        let points: Vec<Vec2> = (0..40)
            .flat_map(|i| {
                (0..40).map(move |j| Vec2::new(30.0 + i as f32 * 7.5, -105.0 + j as f32 * 8.0))
            })
            .chain([Vec2::new(-200.0, 0.0)])
            .collect();
        let active = visible_indices(&[region(3), region(4)], &map);
        let mut samples = VertexSamples::default();
        samples.ensure(&active, &points);
        let mut seen = Vec4::ZERO;
        for (vertex, p) in points.iter().enumerate() {
            let w = samples
                .authored(vertex, &active)
                .map_or(Vec4::ZERO, |(w, _)| w);
            assert!(w.min_element() >= 0.0 && w.element_sum() <= 1.02, "{p} {w}");
            // The cache agrees with direct sampling.
            let direct = delta(
                *p,
                &visible(&[region(3), region(4)], &map).collect::<Vec<_>>(),
            );
            assert!((samples.delta(vertex, &active) - direct).abs() < 1e-4);
            seen = seen.max(w);
        }
        // The section carries snow, rock and ice somewhere, and gravel on
        // the sunlit toe.
        assert!(seen.x > 0.3 && seen.y > 0.3 && seen.w > 0.3, "{seen}");
        assert!(seen.z > 0.05, "{seen}");
        let mut regions = Vec4::ZERO;
        for vertex in 0..points.len() {
            regions = regions.max(samples.regions(vertex, &active));
        }
        // Basin floor, cliff face, cap shelf and talus toe are all marked.
        assert!(regions.min_element() > 0.5, "{regions}");
        assert_eq!(
            samples
                .authored(points.len() - 1, &active)
                .map_or(Vec4::ZERO, |(w, _)| w),
            Vec4::ZERO
        );
        let unseen = visible_indices(&[region(3)], &map);
        assert!(unseen.is_empty());
        assert_eq!(samples.delta(0, &unseen), 0.0);
    }

    #[test]
    fn falloff_reaches_zero_at_the_bounds() {
        let heights: Vec<u8> = std::iter::repeat_n(5.0_f32.to_le_bytes(), 11 * 11)
            .flatten()
            .collect();
        let heights: &'static [u8] = heights.leak();
        let patch = Patch::parse(&Embedded {
            json: r#"{"version":1,"name":"t","heights":"t.f32","min":[0,0],"cell":1,
                "nx":11,"ny":11,"falloff":4,"sites":[]}"#,
            heights,
            detail: None,
            classes: None,
            regions: None,
        })
        .unwrap();
        assert_eq!(patch.delta(Vec2::new(0.0, 5.0)), 0.0);
        assert!((patch.delta(Vec2::new(5.0, 5.0)) - 5.0).abs() < 1e-5);
        assert!(patch.delta(Vec2::new(1.0, 5.0)) < 2.0);
        assert_eq!(patch.delta(Vec2::new(-3.0, 5.0)), 0.0);
    }
}
