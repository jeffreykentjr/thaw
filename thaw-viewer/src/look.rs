//! The look of the 3D world: the key and fill lights, the sky that lights
//! the scene (an environment map made here from a few colors), exposure,
//! tonemapping, bloom, the color grade, the aerial haze, the vignette,
//! anti-aliasing, shadows and how strongly emissive materials glow.
//!
//! Every value lives in `assets/look.ron`, so an art direction drops in
//! as values only. The file holds one `look` and a quality `preset` per
//! renderer: `full` (native and WebGPU) and `webgl2` (the reduced web
//! build). A native debug build reads the file from disk and reloads it
//! when it changes; `THAW_LOOK_FILE` points any native build at another
//! file (and turns reloading on), and `THAW_LOOK_PRESET` picks a preset.
//! Release and web builds use the copy compiled in.
//!
//! Only presentation: nothing here reads or writes replay or seat state,
//! so the fog visibility contract and determinism are untouched.

use std::collections::{BTreeMap, HashMap};

use bevy::anti_alias::smaa::{Smaa, SmaaPreset};
use bevy::asset::RenderAssetUsages;
use bevy::camera::Hdr;
use bevy::core_pipeline::Skybox;
use bevy::gltf::GltfMaterialName;
use bevy::light::{
    CascadeShadowConfig, CascadeShadowConfigBuilder, DirectionalLightShadowMap,
    EnvironmentMapLight, ShadowFilteringMethod,
};
use bevy::pbr::{DistanceFog, FogFalloff};
use bevy::post_process::bloom::{Bloom, BloomCompositeMode, BloomPrefilter};
use bevy::post_process::effect_stack::Vignette;
use bevy::prelude::*;
use bevy::render::render_resource::{
    Extent3d, TextureDimension, TextureFormat, TextureViewDescriptor, TextureViewDimension,
};
use bevy::render::view::Tonemapping;
use bevy::render::view::{ColorGrading, ColorGradingGlobal, ColorGradingSection};
use bevy::window::PrimaryWindow;
use serde::Deserialize;

use crate::camera::{CameraRig, IsoCamera};
use crate::live::ViewState;

pub(crate) const EMBEDDED: &str = include_str!("../assets/look.ron");

/// How far the art camera sits back from the point it looks at
/// (`camera::fit_iso_camera`).
pub const CAMERA_DISTANCE: f32 = 640.0;
/// Terrain relief and tall props above and below the ground plane, in
/// world units, kept inside the fitted shadow and fog ranges.
const RELIEF_MARGIN: f32 = 90.0;

/// A color as `#rrggbb` (sRGB).
#[derive(Deserialize, Clone, Debug, PartialEq)]
#[serde(transparent)]
pub struct Hex(pub String);

impl Hex {
    pub fn color(&self) -> Color {
        Srgba::hex(self.0.trim_start_matches('#'))
            .map(Color::Srgba)
            .unwrap_or(Color::srgb(1.0, 0.0, 1.0))
    }

    fn linear(&self) -> LinearRgba {
        self.color().to_linear()
    }
}

/// The file: one look and the quality presets.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct LookFile {
    pub look: Look,
    pub presets: BTreeMap<String, Quality>,
    /// Other hours a mission can be lit for, by name. The look is day.
    #[serde(default)]
    pub hours: BTreeMap<String, Hour>,
}

/// What another hour changes: the lights, the air and the sky. Materials,
/// cameras and grades stay the look's.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct Hour {
    /// The key and the fill on every camera, in place of their own.
    pub sun: DirLight,
    pub fill: DirLight,
    pub ambient: Ambient,
    pub sky: Sky,
    /// The far haze and the clouds at the frame's edge. The helmet's haze is
    /// the sky's horizon.
    pub haze: Hex,
    /// Opacity of the glare in the corner, in the sky's glow color.
    pub glare: f32,
    /// The density of the helmet's haze, in place of the look's.
    #[serde(default)]
    pub ego_fog_density: Option<f32>,
    /// How much cirrus and cloud the helmet's sky shows, over the look's.
    pub cloud: f32,
    /// The station's lamp.
    pub station: PointLook,
    /// Each scientist's suit lamp.
    pub suit: PointLook,
}

impl Hour {
    fn light(&self, config: &mut LookConfig) {
        let look = &mut config.look;
        look.sun = self.sun.clone();
        look.fill = self.fill.clone();
        look.ambient = self.ambient.clone();
        look.sky = self.sky.clone();
        let key = Some(self.sun.color.clone());
        look.camera.scene_sun_color = key.clone();
        look.camera.full_sun_color = key.clone();
        look.camera.scene_fill = None;
        if let Some(ego) = &mut look.camera.ego {
            ego.sun_color = key;
            if let Some(density) = self.ego_fog_density {
                ego.fog_density = density;
            }
            ego.sky_bands *= self.cloud;
            ego.sky_cloud *= self.cloud;
            // The key is only light here; no body hangs in the sky.
            ego.sun_disk.gain = 0.0;
        }
        // The atmosphere draws a day. The painted sky takes this hour's colors.
        config.quality.atmosphere = false;
        look.fog.color = self.haze.clone();
        look.edge_clouds.color = self.haze.clone();
        look.glare.color = self.sky.sun_glow.clone();
        look.glare.alpha = self.glare;
        look.glare.core = None;
        look.point_lights.station = self.station.clone();
        look.point_lights.suit = Some(self.suit.clone());
    }
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct Look {
    pub camera: CameraLook,
    /// The key light: low and warm, casts the shadows.
    pub sun: DirLight,
    /// The fill: cool, from the other side, no shadows.
    pub fill: DirLight,
    /// Flat ambient on top of the sky. Near zero: the sky does this job.
    pub ambient: Ambient,
    pub sky: Sky,
    /// Camera exposure in EV100 (Bevy's default is 9.7).
    pub exposure_ev100: f32,
    pub tonemapper: Tonemapper,
    pub bloom: BloomLook,
    pub grade: Grade,
    pub fog: FogLook,
    pub vignette: VignetteLook,
    pub glare: GlareLook,
    pub edge_clouds: EdgeCloudLook,
    pub emissive: EmissiveLook,
    pub point_lights: PointLights,
    /// What the full tier adds in first person (`render_tier.rs`).
    #[serde(default)]
    pub tier: crate::render_tier::TierLook,
    /// How the sky, fill and ambient answer a sun lower than the look's own.
    #[serde(default)]
    pub low_sun: LowSun,
    /// Per-biome tint hooks (biome name to a multiply color), for the
    /// terrain and dressing to read. Nothing in the look applies them.
    pub biome_tint: BTreeMap<String, Hex>,
}

/// The art camera's pitch above the ground, in degrees: the full map and
/// follow cameras, and the closer scene camera a seat starts on.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct CameraLook {
    pub pitch_deg: f32,
    pub scene_pitch_deg: f32,
    /// Added to `exposure_ev100` on the scene camera: the seat looks at a
    /// smaller, closer patch of ground and can need its own exposure
    /// (negative is brighter).
    pub scene_exposure_ev: f32,
    /// The key light on the scene camera: its color, and a gain on its
    /// lux. The seats' targets carry a warmer, stronger low sun than the
    /// full map and follow frames.
    #[serde(default)]
    pub scene_sun_color: Option<Hex>,
    #[serde(default = "one")]
    pub scene_sun_gain: f32,
    /// Added to `exposure_ev100` on the follow (and free) camera.
    #[serde(default)]
    pub follow_exposure_ev: f32,
    /// The key light's color on the full-map camera, in place of the
    /// look's: the full frame needs a cooler balance than the play cameras.
    #[serde(default)]
    pub full_sun_color: Option<Hex>,
    /// The fill light on the scene camera, color and lux, in place of the
    /// look's.
    #[serde(default)]
    pub scene_fill: Option<(Hex, f32)>,
    /// The scene camera's own color grade, in place of the look's.
    #[serde(default)]
    pub scene_grade: Option<Grade>,
    /// The first-person camera's own values (`ego.rs`); without them it
    /// takes the look's with `EgoLook::default`.
    #[serde(default)]
    pub ego: Option<EgoLook>,
    /// What the scene camera changes over each kind of ground, by biome
    /// name (`ice_sheet`, `vent_field`, `crystal_field`, `moss_hollow`,
    /// `camp`): the dark vent bowl and the bright camp cannot share one
    /// exposure. Each takes hold as the camera's aim nears a zone of that
    /// biome (`scene_place`), so it is a function of where the camera
    /// looks and nothing else.
    #[serde(default)]
    pub scene_biomes: BTreeMap<String, ScenePlace>,
    /// The bloom threshold on the scene camera, in place of the look's.
    /// Its stronger key (`scene_sun_gain`) lifts lit snow past the look's
    /// threshold, and bloom from a whole snowfield is a veil over the
    /// frame; this keeps the threshold over the snow, so windows and vent
    /// cracks bloom and snow does not.
    #[serde(default)]
    pub scene_bloom_threshold: Option<f32>,
}

/// The scene camera's offsets over one kind of ground; the defaults change
/// nothing.
#[derive(Deserialize, Clone, Copy, Debug, PartialEq)]
#[serde(default)]
pub struct ScenePlace {
    /// Added to the exposure (negative is brighter).
    pub exposure_ev: f32,
    /// Gains on the key light's lux, the fill's and the sky light's.
    pub sun_gain: f32,
    pub fill_gain: f32,
    pub sky_gain: f32,
    /// A gain on the grade's highlights gain (scene levels over about
    /// 0.8, which is lit snow, ice and cream walls). The grade's sections
    /// blend across a level margin of 0.2, so the product with the grade's
    /// own gain is held to `HIGHLIGHT_GAIN_MIN` or more: under it the
    /// curve would fold, brighter ground drawing darker.
    pub highlights_gain: f32,
}

/// The least highlights gain whose tone curve still rises through the
/// blend from the midtones (gain 1) at levels 0.6 to 0.8: the slope at the
/// top of the blend is `g - 0.8 * (1 - g) / 0.2`, which is zero at 0.8.
pub const HIGHLIGHT_GAIN_MIN: f32 = 0.8;

impl Default for ScenePlace {
    fn default() -> Self {
        ScenePlace {
            exposure_ev: 0.0,
            sun_gain: 1.0,
            fill_gain: 1.0,
            sky_gain: 1.0,
            highlights_gain: 1.0,
        }
    }
}

impl ScenePlace {
    fn toward(self, other: ScenePlace, t: f32) -> ScenePlace {
        let mix = |a: f32, b: f32| a + (b - a) * t;
        ScenePlace {
            exposure_ev: mix(self.exposure_ev, other.exposure_ev),
            sun_gain: mix(self.sun_gain, other.sun_gain),
            fill_gain: mix(self.fill_gain, other.fill_gain),
            sky_gain: mix(self.sky_gain, other.sky_gain),
            highlights_gain: mix(self.highlights_gain, other.highlights_gain),
        }
    }
}

/// The look's name for a biome (`CameraLook::scene_biomes`).
pub fn biome_name(biome: crate::art::regions::Biome) -> &'static str {
    use crate::art::regions::Biome;
    match biome {
        Biome::IceSheet => "ice_sheet",
        Biome::VentField => "vent_field",
        Biome::CrystalField => "crystal_field",
        Biome::MossHollow => "moss_hollow",
        Biome::Camp => "camp",
    }
}

/// How far a zone's place reaches, in region radii: whole inside
/// `PLACE_FULL`, gone by `PLACE_END`.
const PLACE_FULL: f32 = 1.0;
const PLACE_END: f32 = 2.2;

/// The scene camera's offsets where it aims at `at` (map units): each
/// zone's biome values weighted by nearness to the zone, the nearest zones
/// sharing the aim when their reaches overlap. Continuous in `at`, and a
/// function of the map and the aim only, so a pan crosses it smoothly and a
/// seek lands on the same value.
pub fn scene_place(
    biomes: &BTreeMap<String, ScenePlace>,
    regions: &[crate::art::regions::Region],
    at: Vec2,
) -> ScenePlace {
    let neutral = ScenePlace::default();
    if biomes.is_empty() {
        return neutral;
    }
    let mut total = 0.0;
    let mut sum = ScenePlace {
        exposure_ev: 0.0,
        sun_gain: 0.0,
        fill_gain: 0.0,
        sky_gain: 0.0,
        highlights_gain: 0.0,
    };
    for region in regions {
        let d = at.distance(region.center) / region.radius.max(1e-3);
        let w = 1.0 - smooth01((d - PLACE_FULL) / (PLACE_END - PLACE_FULL));
        if w <= 0.0 {
            continue;
        }
        let place = biomes
            .get(biome_name(region.biome))
            .copied()
            .unwrap_or(neutral);
        total += w;
        sum.exposure_ev += place.exposure_ev * w;
        sum.sun_gain += place.sun_gain * w;
        sum.fill_gain += place.fill_gain * w;
        sum.sky_gain += place.sky_gain * w;
        sum.highlights_gain += place.highlights_gain * w;
    }
    if total <= 0.0 {
        return neutral;
    }
    let mean = ScenePlace {
        exposure_ev: sum.exposure_ev / total,
        sun_gain: sum.sun_gain / total,
        fill_gain: sum.fill_gain / total,
        sky_gain: sum.sky_gain / total,
        highlights_gain: sum.highlights_gain / total,
    };
    // Between zones the weights fall under one and the look's own values
    // come back.
    neutral.toward(mean, total.min(1.0))
}

fn one() -> f32 {
    1.0
}

/// The first-person camera: a perspective view at eye level, which sees the
/// ground run out to the horizon, so its haze is a true aerial fog by
/// distance from the eye rather than a band across the screen.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct EgoLook {
    /// Added to `exposure_ev100` (negative is brighter).
    pub exposure_ev: f32,
    /// The key light's color, in place of the look's, and a gain on its lux.
    #[serde(default)]
    pub sun_color: Option<Hex>,
    #[serde(default = "one")]
    pub sun_gain: f32,
    /// Its own color grade, in place of the look's.
    #[serde(default)]
    pub grade: Option<Grade>,
    /// Exponential squared fog: the haze's density per world unit, and its
    /// color (the sky's horizon when left out). Full opacity: far ground
    /// takes the whole color.
    pub fog_density: f32,
    #[serde(default)]
    pub fog_color: Option<Hex>,
    /// The haze's glow toward the sun, and its tightness.
    pub fog_sun_color: Hex,
    pub fog_sun_exponent: f32,
    /// How far shadows reach from the eye, and the first cascade's far
    /// bound (kept tight round the player so near shadows stay sharp).
    pub shadow_distance: f32,
    pub first_cascade: f32,
    /// The bloom threshold, in place of the look's: at eye level the low
    /// sun glances off snow crests seen edge on, which the threshold for the
    /// cameras looking down would bloom into a halo.
    #[serde(default)]
    pub bloom_threshold: Option<f32>,
    /// The sky drawn behind the world (`Skybox`): the haze color at the
    /// horizon, so the far ground, which the haze takes entirely, meets the
    /// sky without a seam, rising toward the look's zenith color, halfway
    /// there at an elevation whose sine is `horizon_haze`. Below the
    /// horizon it is the haze color.
    #[serde(default = "horizon_haze")]
    pub horizon_haze: f32,
    /// The red dwarf, drawn as a disk in the sun's direction: its angular
    /// radius in degrees, its color at the center and at the limb (the
    /// copper edge), and its brightness over the sky's.
    #[serde(default)]
    pub sun_disk: SunDisk,
    /// How strongly the sky draws its horizon band (lighter and warmer on
    /// the sun's side), the haze strata over it and its high cirrus
    /// streaks; 0 leaves a plain gradient.
    #[serde(default = "sky_bands")]
    pub sky_bands: f32,
    /// How much of the sky the soft high cloud sheet covers at its densest,
    /// 0 to 1 (0 draws none). The sheet is lit from the sun's side and
    /// shaded on the far side, a fixed pattern in world directions.
    #[serde(default = "sky_cloud")]
    pub sky_cloud: f32,
}

fn sky_cloud() -> f32 {
    0.55
}

fn sky_bands() -> f32 {
    1.0
}

fn horizon_haze() -> f32 {
    0.22
}

/// The red dwarf as the first-person sky draws it.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct SunDisk {
    pub radius_deg: f32,
    pub core: Hex,
    pub limb: Hex,
    pub gain: f32,
    /// The copper light round the disk, at its edge, over the sky's.
    #[serde(default = "aureole")]
    pub aureole: f32,
    /// The disk's hot middle: the face runs from `limb` through `core` to
    /// this, so the disk reads as a lit ball and not a flat coin.
    #[serde(default = "hot")]
    pub hot: Hex,
}

fn aureole() -> f32 {
    1.6
}

fn hot() -> Hex {
    Hex("#ffe6c0".into())
}

impl Default for SunDisk {
    fn default() -> Self {
        SunDisk {
            radius_deg: 2.4,
            core: Hex("#ffb27a".into()),
            limb: Hex("#c04a1c".into()),
            gain: 3.2,
            aureole: aureole(),
            hot: hot(),
        }
    }
}

impl Default for EgoLook {
    fn default() -> Self {
        EgoLook {
            exposure_ev: 0.0,
            sun_color: None,
            sun_gain: 1.0,
            grade: None,
            fog_density: 0.0012,
            fog_color: None,
            fog_sun_color: Hex("#ffd9b0".into()),
            fog_sun_exponent: 12.0,
            shadow_distance: 900.0,
            first_cascade: 60.0,
            bloom_threshold: None,
            horizon_haze: horizon_haze(),
            sun_disk: SunDisk::default(),
            sky_bands: sky_bands(),
            sky_cloud: sky_cloud(),
        }
    }
}

impl CameraLook {
    /// The first-person values in force.
    pub fn ego(&self) -> EgoLook {
        self.ego.clone().unwrap_or_default()
    }
}

/// The warm glare of the low sun in the top-left corner: a screen-space
/// radial gradient drawn under the HUD.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct GlareLook {
    pub color: Hex,
    /// Opacity at the center (0 turns the glare off).
    pub alpha: f32,
    /// Center, in percent of the window from its top-left corner.
    pub x_percent: f32,
    pub y_percent: f32,
    /// Where it fades to nothing, in percent of the window width.
    pub radius_vw: f32,
    /// The glare's opacity scale on the seat's closer scene camera, which
    /// looks at ground, not sky.
    pub scene_alpha: f32,
    /// Opacity scale on the follow camera (and a free camera).
    #[serde(default = "one")]
    pub follow_alpha: f32,
    /// A brighter core at the center, fading into `color` at its radius,
    /// so the corner reads as a light source and not a tint.
    #[serde(default)]
    pub core: Option<GlareCore>,
}

/// The glare's hot core.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct GlareCore {
    pub color: Hex,
    pub alpha: f32,
    /// Where the core has blended into the glare color, in percent of the
    /// window width.
    pub radius_vw: f32,
}

/// Soft cloud banks along the left and top edges of the frame, drawn
/// under the HUD. A procedural cloud texture with a baked edge falloff.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct EdgeCloudLook {
    pub color: Hex,
    /// Opacity at the very edge (0 turns the clouds off).
    pub alpha: f32,
    /// How far the left bank reaches in, in percent of the window width,
    /// and the top bank in percent of the window height.
    pub left_vw: f32,
    pub top_vh: f32,
    /// Opacity scale on the scene camera.
    pub scene_alpha: f32,
    /// Opacity scale on the follow camera (and a free camera).
    #[serde(default = "one")]
    pub follow_alpha: f32,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct DirLight {
    /// Around the ground, relative to the view: 0 lights from the camera,
    /// 90 from screen right, 180 from behind the scene (screen top), 270
    /// from screen left.
    pub azimuth_deg: f32,
    /// Above the horizon.
    pub elevation_deg: f32,
    pub color: Hex,
    pub lux: f32,
}

/// A low sun grazes the ground: flat ground takes the sine of its
/// elevation, so at 9 degrees it has a quarter of the light it has at 35 and
/// everything the sun misses falls to black. A real low sun comes with a
/// sky that is bright by comparison. These gains raise the light that does
/// not come from the sun as it sinks: 1 at `reference_deg` and above, the
/// value here at the horizon, by the sine in between. The stock sun sits at
/// the reference, so the review cameras draw as without it.
#[derive(Deserialize, Clone, Copy, Debug, PartialEq)]
#[serde(default)]
pub struct LowSun {
    pub reference_deg: f32,
    pub sky_gain: f32,
    pub fill_gain: f32,
    pub ambient_gain: f32,
}

impl Default for LowSun {
    fn default() -> Self {
        LowSun {
            reference_deg: 35.0,
            sky_gain: 1.0,
            fill_gain: 1.0,
            ambient_gain: 1.0,
        }
    }
}

impl LowSun {
    /// How low the sun is: 0 at the reference elevation or above, 1 at the
    /// horizon.
    pub fn depth(&self, elevation_deg: f32) -> f32 {
        let sin = |deg: f32| deg.clamp(0.0, 90.0).to_radians().sin();
        (1.0 - sin(elevation_deg) / sin(self.reference_deg).max(1e-3)).clamp(0.0, 1.0)
    }

    /// The (sky, fill, ambient) gains at a sun elevation.
    pub fn gains(&self, elevation_deg: f32) -> (f32, f32, f32) {
        let k = self.depth(elevation_deg);
        let at = |gain: f32| 1.0 + (gain - 1.0) * k;
        (at(self.sky_gain), at(self.fill_gain), at(self.ambient_gain))
    }
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct Ambient {
    pub color: Hex,
    pub brightness: f32,
}

/// The sky that lights the scene: a gradient from zenith to horizon to
/// the snow below, and a glow around the sun. It is not drawn; the camera
/// looks down at the ground.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct Sky {
    pub zenith: Hex,
    pub horizon: Hex,
    pub ground: Hex,
    pub sun_glow: Hex,
    /// Width of the glow around the sun, in degrees.
    pub sun_glow_deg: f32,
    /// Scale on the whole sky, in cd/m2.
    pub intensity: f32,
}

#[derive(Deserialize, Clone, Copy, Debug, PartialEq)]
pub enum Tonemapper {
    AgX,
    TonyMcMapface,
    AcesFitted,
    SomewhatBoringDisplayTransform,
    ReinhardLuminance,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct BloomLook {
    pub intensity: f32,
    pub low_frequency_boost: f32,
    pub low_frequency_boost_curvature: f32,
    pub high_pass_frequency: f32,
    /// Only brighter than this glows (1.0 is display white before the
    /// tonemapper), so emissives and hot speculars bloom, not snow.
    pub threshold: f32,
    pub threshold_softness: f32,
    /// Additive instead of energy conserving.
    pub additive: bool,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct Grade {
    pub exposure: f32,
    pub temperature: f32,
    pub tint: f32,
    pub hue: f32,
    pub post_saturation: f32,
    pub shadows: GradeSection,
    pub midtones: GradeSection,
    pub highlights: GradeSection,
}

#[derive(Deserialize, Clone, Copy, Debug, PartialEq)]
pub struct GradeSection {
    pub saturation: f32,
    pub contrast: f32,
    pub gamma: f32,
    pub gain: f32,
    pub lift: f32,
}

/// Aerial haze. The camera looks down at an angle, so distance from it
/// runs from the bottom of the screen (near) to the top (far). `near`
/// and `far` are fractions of the ground the full map shows, 0 at its
/// bottom edge and 1 at its top; a zoomed camera sees the slice around
/// its target, so close views stay clear.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct FogLook {
    pub color: Hex,
    /// Most of the fog color the far ground takes (the alpha).
    pub density: f32,
    /// Glow toward the sun, and its tightness.
    pub sun_color: Hex,
    pub sun_exponent: f32,
    pub near: f32,
    pub far: f32,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct VignetteLook {
    pub intensity: f32,
    pub radius: f32,
    pub smoothness: f32,
    pub roundness: f32,
    pub color: Hex,
}

/// Glowing materials. Bevy scales emissive light by the camera exposure,
/// which leaves authored glTF glows invisible; here an emissive of 1 is
/// display white before the tonemapper, so values above the bloom
/// threshold glow.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct EmissiveLook {
    /// Multiplies every authored emissive (glTF and code materials).
    pub gain: f32,
    /// Extra glows for glTF materials, the first rule that matches.
    pub materials: Vec<EmissiveRule>,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct EmissiveRule {
    /// Part of the glTF material name or of its asset path (for example
    /// `thaw_station.glb`).
    pub material: String,
    /// The glow color; the material's base color when left out. With a
    /// key, a multiplier on the keyed texels.
    pub color: Option<Hex>,
    pub strength: f32,
    /// Glow only where the base color texture falls inside this key
    /// (lit windows painted into a texture atlas).
    #[serde(default)]
    pub key: Option<EmissiveKey>,
}

/// A range of base colors, in HSV: hue in degrees, the rest 0 to 1.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct EmissiveKey {
    pub hue: (f32, f32),
    pub min_saturation: f32,
    pub min_value: f32,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct PointLights {
    /// The station's warm light, the focal accent of the map.
    pub station: PointLook,
    /// The Moss Hollow heat glow.
    pub moss: PointLook,
    /// Scales the transect's hub and sampler lamps.
    pub transect_gain: f32,
    /// Each scientist's suit lamp. Day has none.
    #[serde(default)]
    pub suit: Option<PointLook>,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct PointLook {
    pub color: Hex,
    pub intensity: f32,
    pub range: f32,
    pub height: f32,
}

/// What a renderer can afford.
#[derive(Deserialize, Clone, Debug, PartialEq)]
pub struct Quality {
    /// The fill light, a second directional light (WebGL2 draws one;
    /// read when the world is built, not on reload).
    pub fill_light: bool,
    pub bloom: bool,
    pub fog: bool,
    pub vignette: bool,
    pub sky_light: bool,
    /// SMAA preset (Low, Medium, High, Ultra) with MSAA off, or None for
    /// 4x MSAA on both cameras.
    pub smaa: Option<String>,
    pub shadow_map_size: usize,
    /// Shadow cascades over the visible ground (1 on WebGL2).
    pub cascades: usize,
    /// Screen-space ambient occlusion in first person (needs compute;
    /// native only: Bevy runs it on neither WebGL2 nor WebGPU).
    pub ssao: bool,
    /// Contact shadows from the sun in first person (`render_tier.rs`).
    #[serde(default)]
    pub contact_shadows: bool,
    /// Bevy's atmosphere draws the first-person sky (`render_tier.rs`);
    /// without it the hand drawn cubemap does.
    #[serde(default)]
    pub atmosphere: bool,
}

/// The look in force, with the preset chosen for this renderer.
#[derive(Resource, Clone, Debug, PartialEq)]
pub struct LookConfig {
    pub look: Look,
    pub quality: Quality,
    pub preset: String,
}

/// The hour the current mission is lit for: a name in the look's `hours`, or
/// None for day.
#[derive(Resource, Clone, Copy, Debug, Default, PartialEq)]
pub struct HourOfDay(pub Option<&'static str>);

/// The look as the file has it, before the hour.
#[derive(Resource, Clone, Debug, PartialEq)]
struct DayLook {
    day: LookConfig,
    hours: BTreeMap<String, Hour>,
}

impl DayLook {
    fn at(&self, hour: HourOfDay) -> LookConfig {
        let mut look = self.day.clone();
        if let Some(name) = hour.0 {
            match self.hours.get(name) {
                Some(hour) => hour.light(&mut look),
                None => warn!("the look has no hour {name}; using day"),
            }
        }
        look
    }
}

/// The package capture asks for WARP explicitly. A Windows desktop with
/// a graphics card keeps the native look, as does DX12 alone.
pub(crate) fn forced_warp() -> bool {
    cfg!(target_os = "windows")
        && warp_requested(
            std::env::var("WGPU_BACKEND").ok().as_deref(),
            std::env::var("WGPU_FORCE_FALLBACK_ADAPTER").ok().as_deref(),
        )
}

fn warp_requested(backend: Option<&str>, fallback: Option<&str>) -> bool {
    backend.is_some_and(|s| s.eq_ignore_ascii_case("dx12")) && fallback == Some("1")
}

/// The preset this build uses unless `THAW_LOOK_PRESET` says otherwise.
/// On WARP, reuse the smaller shadow map and single-sample HDR target.
pub fn default_preset() -> &'static str {
    preset_for(
        cfg!(all(target_arch = "wasm32", not(feature = "webgpu"))),
        forced_warp(),
    )
}

fn preset_for(webgl: bool, warp: bool) -> &'static str {
    if webgl || warp { "webgl2" } else { "full" }
}

#[cfg(test)]
pub fn parse(text: &str, preset: &str) -> Result<LookConfig, String> {
    Ok(parse_hours(text, preset)?.day)
}

fn parse_hours(text: &str, preset: &str) -> Result<DayLook, String> {
    let file: LookFile = ron::from_str(text).map_err(|e| e.to_string())?;
    let quality = file
        .presets
        .get(preset)
        .cloned()
        .ok_or_else(|| format!("look has no preset {preset}"))?;
    Ok(DayLook {
        day: LookConfig {
            look: file.look,
            quality,
            preset: preset.to_string(),
        },
        hours: file.hours,
    })
}

/// Where a native build reloads the look from, if it does.
/// A one-shot capture (`--screenshot`, `--clip`) reads the file once and
/// never reloads it, so parallel captures stay deterministic.
#[cfg(not(target_arch = "wasm32"))]
fn watched_path() -> Option<std::path::PathBuf> {
    if std::env::args().any(|a| a == "--screenshot" || a == "--clip") {
        return None;
    }
    watch_candidate()
}

#[cfg(not(target_arch = "wasm32"))]
fn watch_candidate() -> Option<std::path::PathBuf> {
    if let Ok(p) = std::env::var("THAW_LOOK_FILE") {
        return Some(p.into());
    }
    if cfg!(debug_assertions) {
        let p = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("assets/look.ron");
        return p.exists().then_some(p);
    }
    None
}

#[derive(Resource, Default)]
struct LookWatch {
    #[cfg(not(target_arch = "wasm32"))]
    path: Option<std::path::PathBuf>,
    #[cfg(not(target_arch = "wasm32"))]
    modified: Option<std::time::SystemTime>,
    #[cfg(not(target_arch = "wasm32"))]
    since: f32,
}

fn initial_look() -> (DayLook, LookWatch) {
    #[cfg(not(target_arch = "wasm32"))]
    let preset = std::env::var("THAW_LOOK_PRESET").unwrap_or_else(|_| default_preset().into());
    #[cfg(target_arch = "wasm32")]
    let preset = default_preset().to_string();
    let embedded = || parse_hours(EMBEDDED, &preset).expect("the compiled-in look.ron parses");
    #[cfg(not(target_arch = "wasm32"))]
    {
        let path = watched_path();
        let from_disk = watch_candidate().and_then(|p| {
            let text = std::fs::read_to_string(&p).ok()?;
            parse_hours(&text, &preset)
                .map_err(|e| warn!("look {}: {e}; using the compiled-in look", p.display()))
                .ok()
        });
        let modified = path
            .as_ref()
            .and_then(|p| std::fs::metadata(p).ok()?.modified().ok());
        let watch = LookWatch {
            path,
            modified,
            since: 0.0,
        };
        (from_disk.unwrap_or_else(embedded), watch)
    }
    #[cfg(target_arch = "wasm32")]
    (embedded(), LookWatch::default())
}

pub struct LookPlugin;

impl Plugin for LookPlugin {
    fn build(&self, app: &mut App) {
        let (day, watch) = initial_look();
        let look = day.day.clone();
        let c = &look.look.camera;
        crate::camera::set_pitch(c.pitch_deg, c.scene_pitch_deg);
        app.insert_resource(DirectionalLightShadowMap {
            size: look.quality.shadow_map_size,
        })
        .insert_resource(look)
        .insert_resource(day)
        .init_resource::<HourOfDay>()
        .insert_resource(watch)
        .init_resource::<EmissiveBase>()
        .add_plugins(crate::render_tier::RenderTierPlugin)
        .add_systems(OnEnter(ViewState::Ready), spawn_lights)
        // The look is state the presentation systems read (the sun for
        // lit steam, the rig's exposure), so it is applied in PreUpdate,
        // after camera input and before any of them. Emissive rules apply
        // in Last, after every Update system has spawned or swapped its
        // materials this frame.
        .add_systems(
            PreUpdate,
            (
                reload_look,
                set_hour,
                apply_camera_look,
                crate::render_tier::apply_render_tier,
                apply_light_look,
                apply_glare,
                apply_exposure,
            )
                .chain()
                .after(crate::camera::CameraInput)
                .after(bevy::ui::UiSystems::Focus),
        )
        .add_systems(
            PostUpdate,
            hold_suit_lamps.before(TransformSystems::Propagate),
        )
        .add_systems(Last, apply_emissive.run_if(in_state(ViewState::Ready)))
        .add_systems(
            PostUpdate,
            fit_shadows_and_fog
                .after(crate::camera::fit_iso_camera)
                .before(TransformSystems::Propagate),
        );
    }
}

#[allow(unused_variables, unused_mut)]
fn reload_look(time: Res<Time<Real>>, mut watch: ResMut<LookWatch>, mut look: ResMut<DayLook>) {
    #[cfg(not(target_arch = "wasm32"))]
    {
        watch.since += time.delta_secs();
        if watch.since < 0.25 {
            return;
        }
        watch.since = 0.0;
        let Some(path) = watch.path.clone() else {
            return;
        };
        let modified = std::fs::metadata(&path)
            .ok()
            .and_then(|m| m.modified().ok());
        if modified == watch.modified {
            return;
        }
        watch.modified = modified;
        let Ok(text) = std::fs::read_to_string(&path) else {
            return;
        };
        match parse_hours(&text, &look.day.preset) {
            Ok(new) => {
                if *look != new {
                    info!("look reloaded from {}", path.display());
                    *look = new;
                }
            }
            Err(e) => warn!("look {}: {e}; keeping the last good look", path.display()),
        }
    }
}

/// Light the world for the mission's hour.
fn set_hour(hour: Res<HourOfDay>, day: Res<DayLook>, mut look: ResMut<LookConfig>) {
    if !hour.is_changed() && !day.is_changed() {
        return;
    }
    let want = day.at(*hour);
    if *look != want {
        *look = want;
    }
}

/// The key light.
#[derive(Component)]
pub struct Sun;

/// The sun-corner glare node.
#[derive(Component)]
pub struct SunGlare;

/// A screen-space layer that belongs to the world frame, not the HUD (the
/// glare and the edge haze): a world-only capture keeps it.
#[derive(Component)]
pub struct WorldOverlay;

fn glare_gradient(g: &GlareLook, scale: f32) -> BackgroundGradient {
    let color = g.color.color();
    let alpha = g.alpha * scale;
    RadialGradient::new(
        UiPosition::TOP_LEFT.at_percent(g.x_percent, g.y_percent),
        RadialGradientShape::Circle(Val::Vw(g.radius_vw)),
        match &g.core {
            Some(core) => vec![
                ColorStop::new(
                    core.color.color().with_alpha(core.alpha * scale),
                    Val::Percent(0.0),
                ),
                ColorStop::new(color.with_alpha(alpha), Val::Vw(core.radius_vw)),
                ColorStop::new(color.with_alpha(0.0), Val::Vw(g.radius_vw)),
            ],
            None => vec![
                ColorStop::new(color.with_alpha(alpha), Val::Percent(0.0)),
                ColorStop::new(color.with_alpha(0.0), Val::Vw(g.radius_vw)),
            ],
        },
    )
    .into()
}

/// A cloud bank along one edge.
#[derive(Component, Clone, Copy, PartialEq, Eq)]
pub enum EdgeCloud {
    Left,
    Top,
}

/// Fractal value noise in 0..1, tiling at `period` cells.
fn cloud_noise(x: f32, y: f32) -> f32 {
    fn hash(ix: i32, iy: i32) -> f32 {
        let mut h = (ix as u32)
            .wrapping_mul(374_761_393)
            .wrapping_add((iy as u32).wrapping_mul(668_265_263));
        h = (h ^ (h >> 13)).wrapping_mul(1_274_126_177);
        h ^= h >> 16;
        (h & 0xffff) as f32 / 65535.0
    }
    fn value(x: f32, y: f32) -> f32 {
        let (ix, iy) = (x.floor() as i32, y.floor() as i32);
        let (fx, fy) = (x - x.floor(), y - y.floor());
        let s = |t: f32| t * t * (3.0 - 2.0 * t);
        let (sx, sy) = (s(fx), s(fy));
        let a = hash(ix, iy) + (hash(ix + 1, iy) - hash(ix, iy)) * sx;
        let b = hash(ix, iy + 1) + (hash(ix + 1, iy + 1) - hash(ix, iy + 1)) * sx;
        a + (b - a) * sy
    }
    let mut sum = 0.0;
    let mut amp = 0.5;
    let mut f = 1.0;
    for _ in 0..5 {
        sum += value(x * f, y * f) * amp;
        amp *= 0.5;
        f *= 2.0;
    }
    sum
}

/// A white cloud bank, denser toward the edge it hugs (`u` runs from the
/// edge inward).
fn cloud_image(edge: EdgeCloud) -> Image {
    let (w, h) = match edge {
        EdgeCloud::Left => (128u32, 256u32),
        EdgeCloud::Top => (256, 128),
    };
    let mut data = Vec::with_capacity((w * h * 4) as usize);
    for y in 0..h {
        for x in 0..w {
            let (u, v) = match edge {
                EdgeCloud::Left => (x as f32 / w as f32, y as f32 / h as f32),
                EdgeCloud::Top => (y as f32 / h as f32, x as f32 / w as f32),
            };
            let n = cloud_noise(v * 6.0 + 11.0, u * 3.0 + 3.0);
            let falloff = (1.0 - u).powf(1.6);
            let density = ((n - 0.35) * 2.2).clamp(0.0, 1.0) * falloff + falloff * 0.25;
            let a = (density.clamp(0.0, 1.0) * 255.0) as u8;
            data.extend_from_slice(&[255, 255, 255, a]);
        }
    }
    Image::new(
        Extent3d {
            width: w,
            height: h,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        data,
        TextureFormat::Rgba8UnormSrgb,
        RenderAssetUsages::RENDER_WORLD,
    )
}

fn cloud_node(edge: EdgeCloud, c: &EdgeCloudLook) -> Node {
    match edge {
        EdgeCloud::Left => Node {
            position_type: PositionType::Absolute,
            left: Val::Px(0.0),
            top: Val::Px(0.0),
            width: Val::Vw(c.left_vw),
            height: Val::Percent(100.0),
            ..default()
        },
        EdgeCloud::Top => Node {
            position_type: PositionType::Absolute,
            left: Val::Px(0.0),
            top: Val::Px(0.0),
            width: Val::Percent(100.0),
            height: Val::Vh(c.top_vh),
            ..default()
        },
    }
}

/// Keep the glare and the cloud banks on the look, weaker on the scene
/// camera.
#[allow(clippy::type_complexity)]
fn apply_glare(
    look: Res<LookConfig>,
    (rig, dolly): (Res<CameraRig>, Option<Res<crate::camera::Dolly>>),
    mut last: Local<Option<(u8, f32)>>,
    mut glare: Query<&mut BackgroundGradient, With<SunGlare>>,
    mut clouds: Query<(&EdgeCloud, &mut Node, &mut ImageNode)>,
    added: Query<(), Or<(Added<SunGlare>, Added<EdgeCloud>)>>,
    mut overlays: Query<&mut Visibility, With<WorldOverlay>>,
) {
    // The glare and cloud banks stand in for a sky the orthographic cameras
    // never see. First person sees the real sky, so they go.
    let shown = if rig.mode.is_ego() || dolly.is_some() {
        Visibility::Hidden
    } else {
        Visibility::Inherited
    };
    for mut vis in &mut overlays {
        if *vis != shown {
            *vis = shown;
        }
    }
    // Which camera: 0 the full map, 1 follow or free, 2 the seat's scene.
    let cam = if rig.scene_projection() {
        2u8
    } else if rig.mode == crate::camera::CameraMode::Full {
        0
    } else {
        1
    };
    let key = (cam, look.look.exposure_ev100);
    if !look.is_changed() && added.is_empty() && *last == Some(key) {
        return;
    }
    *last = Some(key);
    let l = &look.look;
    let pick = |scene: f32, follow: f32| match cam {
        2 => scene,
        1 => follow,
        _ => 1.0,
    };
    let g_scale = pick(l.glare.scene_alpha, l.glare.follow_alpha);
    for mut g in &mut glare {
        *g = glare_gradient(&l.glare, g_scale);
    }
    let c_scale = pick(l.edge_clouds.scene_alpha, l.edge_clouds.follow_alpha);
    for (edge, mut node, mut image) in &mut clouds {
        *node = cloud_node(*edge, &l.edge_clouds);
        image.color = l
            .edge_clouds
            .color
            .color()
            .with_alpha(l.edge_clouds.alpha * c_scale);
    }
}

/// The art camera's exposure and the key light: the look's, with the
/// scene camera's offsets.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn apply_exposure(
    look: Res<LookConfig>,
    dolly: Option<Res<crate::camera::Dolly>>,
    rig: Res<CameraRig>,
    mut cameras: Query<
        (
            &mut bevy::camera::Exposure,
            Option<&mut ColorGrading>,
            Option<&mut Bloom>,
            Option<&mut Skybox>,
            Option<&mut EnvironmentMapLight>,
        ),
        With<IsoCamera>,
    >,
    mut suns: Query<&mut DirectionalLight, (With<Sun>, Without<Fill>)>,
    mut fills: Query<&mut DirectionalLight, (With<Fill>, Without<Sun>)>,
    air: Res<crate::render_tier::AirSupport>,
    regions: Option<Res<crate::art::regions::Regions>>,
    mut ambient: ResMut<GlobalAmbientLight>,
) {
    let scene = rig.scene_projection() && dolly.is_none();
    let ego_view = rig.mode.is_ego() || dolly.is_some();
    // The scene camera's place: the ground it aims at.
    let place = match (&regions, scene && !ego_view) {
        (Some(regions), true) => scene_place(
            &look.look.camera.scene_biomes,
            &regions.0,
            rig.area_center(),
        ),
        _ => ScenePlace::default(),
    };
    let (low_sky, low_fill, low_ambient) = look.look.low_sun.gains(look.look.sun.elevation_deg);
    let (fill_color, fill_lux) = match (&look.look.camera.scene_fill, scene) {
        (Some((c, lux)), true) => (c.color(), *lux),
        _ => (look.look.fill.color.color(), look.look.fill.lux),
    };
    let fill_lux = fill_lux * place.fill_gain * low_fill;
    if crate::palette::isometric() {
        let want = look.look.ambient.brightness * low_ambient;
        if ambient.brightness != want {
            ambient.brightness = want;
        }
    }
    let fill_color = crate::render_tier::through_air(
        &look,
        *air,
        ego_view,
        fill_color,
        look.look.fill.elevation_deg,
    );
    for mut fill in &mut fills {
        if fill.color != fill_color || fill.illuminance != fill_lux {
            fill.color = fill_color;
            fill.illuminance = fill_lux;
        }
    }
    let c = &look.look.camera;
    let ego = ego_view.then(|| c.ego());
    let (color, lux) = if let Some(e) = &ego {
        (
            e.sun_color.as_ref().unwrap_or(&look.look.sun.color).color(),
            look.look.sun.lux * e.sun_gain,
        )
    } else if scene {
        (
            c.scene_sun_color
                .as_ref()
                .unwrap_or(&look.look.sun.color)
                .color(),
            look.look.sun.lux * c.scene_sun_gain,
        )
    } else if rig.mode == crate::camera::CameraMode::Full {
        (
            c.full_sun_color
                .as_ref()
                .unwrap_or(&look.look.sun.color)
                .color(),
            look.look.sun.lux,
        )
    } else {
        (look.look.sun.color.color(), look.look.sun.lux)
    };
    let lux = lux * place.sun_gain;
    let color =
        crate::render_tier::through_air(&look, *air, ego_view, color, look.look.sun.elevation_deg);
    for mut sun in &mut suns {
        if sun.color != color || sun.illuminance != lux {
            sun.color = color;
            sun.illuminance = lux;
        }
    }
    let l = &look.look;
    let sky_intensity = l.sky.intensity * place.sky_gain * low_sky;
    let ev = l.exposure_ev100
        + place.exposure_ev
        + if let Some(e) = &ego {
            e.exposure_ev
        } else if rig.scene_projection() {
            l.camera.scene_exposure_ev
        } else if rig.mode == crate::camera::CameraMode::Full {
            0.0
        } else {
            l.camera.follow_exposure_ev
        };
    let grade = match (&ego, &look.look.camera.scene_grade, rig.scene_projection()) {
        (Some(e), _, _) => e.grade.as_ref().unwrap_or(&look.look.grade),
        (None, Some(g), true) => g,
        _ => &look.look.grade,
    };
    let threshold = match &ego {
        Some(e) => e.bloom_threshold,
        None if scene => l.camera.scene_bloom_threshold,
        None => None,
    }
    .unwrap_or(l.bloom.threshold);
    for (mut e, grading, bloom, sky, sky_light) in &mut cameras {
        if e.ev100 != ev {
            e.ev100 = ev;
        }
        if let Some(mut sky_light) = sky_light
            && sky_light.intensity != sky_intensity
        {
            sky_light.intensity = sky_intensity;
        }
        if let Some(mut sky) = sky
            && sky.brightness != sky_brightness(ev)
        {
            sky.brightness = sky_brightness(ev);
        }
        if let Some(mut bloom) = bloom
            && bloom.prefilter.threshold != threshold
        {
            bloom.prefilter.threshold = threshold;
        }
        if let Some(mut grading) = grading {
            let mut want = color_grading(grade);
            if place.highlights_gain != 1.0 {
                let gain = want.highlights.gain * place.highlights_gain;
                want.highlights.gain = gain.max(HIGHLIGHT_GAIN_MIN.min(want.highlights.gain));
            }
            if grading.global.exposure != want.global.exposure
                || grading.shadows != want.shadows
                || grading.midtones != want.midtones
                || grading.highlights != want.highlights
            {
                *grading = want;
            }
        }
    }
}

/// The fill light.
#[derive(Component)]
pub struct Fill;

/// A point light whose color and strength come from the look.
#[derive(Component, Clone, Copy)]
pub enum LookPointLight {
    Station,
    Moss,
    /// A scientist's lamp, out while the look has none.
    Suit,
    /// A transect lamp, with its own base color and intensity.
    Transect(LinearRgba, f32),
}

impl LookPointLight {
    pub fn light(self, look: &Look) -> PointLight {
        let p = &look.point_lights;
        let (color, intensity, range) = match self {
            LookPointLight::Station => (
                p.station.color.color(),
                p.station.intensity,
                p.station.range,
            ),
            LookPointLight::Moss => (p.moss.color.color(), p.moss.intensity, p.moss.range),
            LookPointLight::Suit => p.suit.as_ref().map_or((Color::WHITE, 0.0, 1.0), |s| {
                (s.color.color(), s.intensity, s.range)
            }),
            LookPointLight::Transect(c, i) => (Color::from(c), i * p.transect_gain, 28.0),
        };
        PointLight {
            color,
            intensity,
            range,
            shadow_maps_enabled: false,
            ..default()
        }
    }
}

/// Hold each lit suit lamp over the side the art cameras see, whichever way
/// its scientist faces, so the suit keeps its color at night. A lamp hides
/// and fades with its scientist.
#[allow(clippy::type_complexity)]
fn hold_suit_lamps(
    look: Res<LookConfig>,
    parents: Query<(&Transform, Option<&crate::art::presence::Solid>), Without<LookPointLight>>,
    mut lamps: Query<(
        &LookPointLight,
        &ChildOf,
        &mut Transform,
        &mut Visibility,
        &mut PointLight,
    )>,
) {
    let suit = look.look.point_lights.suit.as_ref();
    for (kind, parent, mut at, mut visibility, mut light) in &mut lamps {
        if !matches!(kind, LookPointLight::Suit) {
            continue;
        }
        visibility.set_if_neq(match suit {
            Some(_) => Visibility::Inherited,
            None => Visibility::Hidden,
        });
        if let (Some(suit), Ok((root, solid))) = (suit, parents.get(parent.parent())) {
            let intensity = suit.intensity * solid.map_or(1.0, |s| s.0);
            if light.intensity != intensity {
                light.intensity = intensity;
            }
            let front = Vec3::new(-1.0, 0.0, 1.0).normalize() * SUIT_LAMP_REACH;
            let held = root.rotation.inverse() * (front + Vec3::Y * suit.height) / root.scale;
            if at.translation != held {
                at.translation = held;
            }
        }
    }
}

/// How far a suit lamp stands out from its scientist.
const SUIT_LAMP_REACH: f32 = 13.0;

/// The direction toward a light, from its azimuth relative to the view
/// and its elevation.
pub fn light_direction(light: &DirLight) -> Vec3 {
    // The art camera sits back along -x, +z (camera.rs) and looks along
    // +x, -z; screen right on the ground is +x, +z.
    let back = Vec3::new(-1.0, 0.0, 1.0).normalize();
    let right = Vec3::new(1.0, 0.0, 1.0).normalize();
    let (sa, ca) = light.azimuth_deg.to_radians().sin_cos();
    let (se, ce) = light.elevation_deg.to_radians().sin_cos();
    ((back * ca + right * sa) * ce + Vec3::Y * se).normalize()
}

fn light_transform(light: &DirLight) -> Transform {
    Transform::from_translation(light_direction(light) * 200.0).looking_at(Vec3::ZERO, Vec3::Y)
}

fn spawn_lights(mut commands: Commands, look: Res<LookConfig>, mut images: ResMut<Assets<Image>>) {
    if !crate::palette::isometric() {
        return;
    }
    let scope = DespawnOnExit(ViewState::Ready);
    let l = &look.look;
    commands.spawn((
        scope.clone(),
        SunGlare,
        WorldOverlay,
        Node {
            position_type: PositionType::Absolute,
            width: Val::Percent(100.0),
            height: Val::Percent(100.0),
            ..default()
        },
        // Under every HUD root.
        GlobalZIndex(-1000),
        glare_gradient(&l.glare, 1.0),
    ));
    for edge in [EdgeCloud::Left, EdgeCloud::Top] {
        commands.spawn((
            scope.clone(),
            edge,
            WorldOverlay,
            cloud_node(edge, &l.edge_clouds),
            ImageNode::new(images.add(cloud_image(edge)))
                .with_color(l.edge_clouds.color.color().with_alpha(l.edge_clouds.alpha))
                .with_mode(NodeImageMode::Stretch),
            GlobalZIndex(-999),
        ));
    }
    commands.spawn((
        scope.clone(),
        Sun,
        DirectionalLight {
            color: l.sun.color.color(),
            illuminance: l.sun.lux,
            shadow_maps_enabled: true,
            ..default()
        },
        light_transform(&l.sun),
    ));
    // WebGL2 draws one directional light and would drop either one.
    if !look.quality.fill_light {
        return;
    }
    commands.spawn((
        scope,
        Fill,
        DirectionalLight {
            color: l.fill.color.color(),
            illuminance: l.fill.lux,
            shadow_maps_enabled: false,
            ..default()
        },
        light_transform(&l.fill),
    ));
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn apply_light_look(
    look: Res<LookConfig>,
    mut ambient: ResMut<GlobalAmbientLight>,
    mut shadow_map: ResMut<DirectionalLightShadowMap>,
    mut sun: Query<(&mut DirectionalLight, &mut Transform), (With<Sun>, Without<Fill>)>,
    mut fill: Query<(&mut DirectionalLight, &mut Transform), (With<Fill>, Without<Sun>)>,
    added_points: Query<(), Added<LookPointLight>>,
    mut points: Query<(&LookPointLight, &mut PointLight)>,
    added_sun: Query<(), Or<(Added<Sun>, Added<Fill>)>>,
) {
    if !look.is_changed() && added_sun.is_empty() && added_points.is_empty() {
        return;
    }
    let l = &look.look;
    if crate::palette::isometric() {
        ambient.color = l.ambient.color.color();
        ambient.brightness = l.ambient.brightness;
    }
    if shadow_map.size != look.quality.shadow_map_size {
        shadow_map.size = look.quality.shadow_map_size;
    }
    for (mut light, mut t) in &mut sun {
        light.color = l.sun.color.color();
        light.illuminance = l.sun.lux;
        *t = light_transform(&l.sun);
    }
    for (mut light, mut t) in &mut fill {
        light.color = l.fill.color.color();
        light.illuminance = l.fill.lux;
        *t = light_transform(&l.fill);
    }
    for (kind, mut light) in &mut points {
        let want = kind.light(l);
        light.color = want.color;
        light.intensity = want.intensity;
        light.range = want.range;
    }
}

fn tonemapping(t: Tonemapper) -> Tonemapping {
    match t {
        Tonemapper::AgX => Tonemapping::AgX,
        Tonemapper::TonyMcMapface => Tonemapping::TonyMcMapface,
        Tonemapper::AcesFitted => Tonemapping::AcesFitted,
        Tonemapper::SomewhatBoringDisplayTransform => Tonemapping::SomewhatBoringDisplayTransform,
        Tonemapper::ReinhardLuminance => Tonemapping::ReinhardLuminance,
    }
}

fn section(s: &GradeSection) -> ColorGradingSection {
    ColorGradingSection {
        saturation: s.saturation,
        contrast: s.contrast,
        gamma: s.gamma,
        gain: s.gain,
        lift: s.lift,
    }
}

pub fn color_grading(g: &Grade) -> ColorGrading {
    ColorGrading {
        global: ColorGradingGlobal {
            exposure: g.exposure,
            temperature: g.temperature,
            tint: g.tint,
            hue: g.hue,
            post_saturation: g.post_saturation,
            ..default()
        },
        shadows: section(&g.shadows),
        midtones: section(&g.midtones),
        highlights: section(&g.highlights),
    }
}

fn smaa_preset(name: &str) -> SmaaPreset {
    match name {
        "Low" => SmaaPreset::Low,
        "Medium" => SmaaPreset::Medium,
        "Ultra" => SmaaPreset::Ultra,
        _ => SmaaPreset::High,
    }
}

/// Each camera system owns one sky texture for the current look. Keep the
/// handle while the map is open, so returning to the helmet reuses the GPU
/// texture. A desktop expedition can start the bake at the mission menu.
#[derive(Default)]
pub(crate) struct SkyCache {
    ready: Option<Handle<Image>>,
    #[cfg(not(target_arch = "wasm32"))]
    pending: Option<bevy::tasks::Task<Image>>,
}

impl SkyCache {
    pub(crate) fn prepare(
        &mut self,
        look: &Look,
        changed: bool,
        prewarm: bool,
        bake: fn(&Look) -> Image,
        images: &mut ResMut<Assets<Image>>,
    ) {
        if changed {
            *self = Self::default();
            #[cfg(not(target_arch = "wasm32"))]
            if prewarm {
                let settings = look.clone();
                self.pending = Some(
                    bevy::tasks::AsyncComputeTaskPool::get().spawn(async move { bake(&settings) }),
                );
            }
        }
        #[cfg(target_arch = "wasm32")]
        let _ = (look, prewarm, bake, images);
        #[cfg(not(target_arch = "wasm32"))]
        if self.pending.as_ref().is_some_and(|task| task.is_finished()) {
            self.image(look, bake, images);
        }
    }

    pub(crate) fn image(
        &mut self,
        look: &Look,
        bake: fn(&Look) -> Image,
        images: &mut Assets<Image>,
    ) -> Handle<Image> {
        self.ready
            .get_or_insert_with(|| {
                // Immediate first-person captures must see the authored sky on
                // frame one even when there was no time to warm it.
                #[cfg(not(target_arch = "wasm32"))]
                if let Some(task) = self.pending.take() {
                    return images.add(bevy::tasks::block_on(task));
                }
                images.add(bake(look))
            })
            .clone()
    }
}

fn helmet_sky(l: &Look) -> Image {
    ego_sky_cubemap(l, &l.camera.ego(), EGO_SKY_SIZE)
}

/// Set the art camera's render stack from the look: on the first frame
/// and whenever the look changes.
#[allow(clippy::type_complexity)]
#[allow(clippy::too_many_arguments)]
pub(crate) fn apply_camera_look(
    mut commands: Commands,
    look: Res<LookConfig>,
    dolly: Option<Res<crate::camera::Dolly>>,
    rig: Res<CameraRig>,
    mut images: ResMut<Assets<Image>>,
    cameras: Query<Entity, With<IsoCamera>>,
    added: Query<(), Added<IsoCamera>>,
    mut msaa: Query<&mut Msaa, With<IsoCamera>>,
    local: Option<Res<crate::playback::LocalTickFraction>>,
    mut sky: Local<SkyCache>,
    mut was_ego: Local<Option<bool>>,
) {
    sky.prepare(
        &look.look,
        look.is_changed(),
        local.is_some(),
        helmet_sky,
        &mut images,
    );
    let ego = rig.mode.is_ego() || dolly.is_some();
    if cameras.is_empty() || (!look.is_changed() && added.is_empty() && *was_ego == Some(ego)) {
        return;
    }
    *was_ego = Some(ego);
    let l = &look.look;
    // First person draws the sky; its cubemap is also the sky light's
    // specular map there, so reflections show the sky on screen.
    let ego_sky = ego.then(|| sky.image(l, helmet_sky, &mut images));
    let q = &look.quality;
    // The art camera: 4x MSAA, or none with SMAA (WebGL2 cannot
    // multisample an HDR target everywhere, and SSAO needs MSAA off, so
    // first person with SSAO takes SMAA High). The overlay camera keeps its
    // own 4x MSAA on its own texture.
    let ssao = crate::render_tier::ssao(q, ego);
    let smaa = q.smaa.clone().or_else(|| ssao.then(|| "High".to_string()));
    let samples = if smaa.is_some() {
        Msaa::Off
    } else {
        Msaa::Sample4
    };
    for mut m in &mut msaa {
        if *m != samples {
            *m = samples;
        }
    }
    crate::camera::set_pitch(l.camera.pitch_deg, l.camera.scene_pitch_deg);
    for camera in &cameras {
        let mut e = commands.entity(camera);
        e.insert((
            Hdr,
            ShadowFilteringMethod::Gaussian,
            tonemapping(l.tonemapper),
            bevy::camera::Exposure {
                ev100: l.exposure_ev100,
            },
            color_grading(&l.grade),
        ));
        if q.bloom {
            e.insert(Bloom {
                intensity: l.bloom.intensity,
                low_frequency_boost: l.bloom.low_frequency_boost,
                low_frequency_boost_curvature: l.bloom.low_frequency_boost_curvature,
                high_pass_frequency: l.bloom.high_pass_frequency,
                prefilter: BloomPrefilter {
                    threshold: l.bloom.threshold,
                    threshold_softness: l.bloom.threshold_softness,
                },
                composite_mode: if l.bloom.additive {
                    BloomCompositeMode::Additive
                } else {
                    BloomCompositeMode::EnergyConserving
                },
                ..Bloom::NATURAL
            });
        } else {
            e.remove::<Bloom>();
        }
        if q.vignette && l.vignette.intensity > 0.0 {
            e.insert(Vignette {
                intensity: l.vignette.intensity,
                radius: l.vignette.radius,
                smoothness: l.vignette.smoothness,
                roundness: l.vignette.roundness,
                color: l.vignette.color.color(),
                ..default()
            });
        } else {
            e.remove::<Vignette>();
        }
        if q.fog {
            // The ranges are fitted to the view every frame.
            e.insert(DistanceFog {
                color: l.fog.color.color().with_alpha(l.fog.density),
                directional_light_color: l.fog.sun_color.color(),
                directional_light_exponent: l.fog.sun_exponent,
                falloff: FogFalloff::Linear {
                    start: CAMERA_DISTANCE,
                    end: CAMERA_DISTANCE + 1.0,
                },
            });
        } else {
            e.remove::<DistanceFog>();
        }
        match &smaa {
            Some(p) => {
                e.insert(Smaa {
                    preset: smaa_preset(p),
                });
            }
            None => {
                e.remove::<Smaa>();
            }
        }
        if q.sky_light {
            e.insert(sky_light(&mut images, l, ego_sky.clone()));
        } else {
            e.remove::<EnvironmentMapLight>();
        }
        match &ego_sky {
            Some(sky) => {
                e.insert(Skybox {
                    image: Some(sky.clone()),
                    brightness: sky_brightness(l.exposure_ev100 + l.camera.ego().exposure_ev),
                    ..default()
                });
            }
            None => {
                e.remove::<Skybox>();
            }
        }
    }
}

/// The first-person sky's face size, texels: about three pixels a texel
/// at 1280 wide, enough for the red dwarf's limb.
#[cfg(not(target_arch = "wasm32"))]
pub(crate) const EGO_SKY_SIZE: u32 = 512;
#[cfg(target_arch = "wasm32")]
pub(crate) const EGO_SKY_SIZE: u32 = 256;

/// The skybox brightness that draws a texel of the sky cubemap at its own
/// value after exposure (bevy multiplies the two), the space the aerial
/// fog's color is in, so the sky at the horizon equals the haze.
pub fn sky_brightness(ev100: f32) -> f32 {
    1.0 / bevy::camera::Exposure { ev100 }.exposure()
}

/// The sky's radiance toward `dir`, with `blur` from 0 (sharp) to 1 (the
/// whole hemisphere averaged, for diffuse light).
fn sky_radiance(l: &Look, dir: Vec3, blur: f32) -> LinearRgba {
    let s = &l.sky;
    let (zenith, horizon, ground) = (s.zenith.linear(), s.horizon.linear(), s.ground.linear());
    let y = dir.y;
    // The horizon band widens as the map blurs.
    let band = 0.18 + 0.8 * blur;
    let up = (y / band).clamp(0.0, 1.0).powf(0.6);
    let down = (-y / band).clamp(0.0, 1.0);
    let mut c = if y >= 0.0 {
        mix(horizon, zenith, up)
    } else {
        mix(horizon, ground, down)
    };
    let glow = sun_glow(l, dir, blur);
    let g = s.sun_glow.linear();
    c.red += g.red * glow;
    c.green += g.green * glow;
    c.blue += g.blue * glow;
    c
}

/// The share of the sky's sun glow toward `dir`.
fn sun_glow(l: &Look, dir: Vec3, blur: f32) -> f32 {
    let sun = light_direction(&l.sun);
    let width = l.sky.sun_glow_deg.to_radians() * (1.0 + 4.0 * blur);
    let angle = dir.dot(sun).clamp(-1.0, 1.0).acos();
    (-(angle / width.max(1e-3)).powi(2)).exp() / (1.0 + 6.0 * blur)
}

fn mix(a: LinearRgba, b: LinearRgba, t: f32) -> LinearRgba {
    LinearRgba::rgb(
        a.red + (b.red - a.red) * t,
        a.green + (b.green - a.green) * t,
        a.blue + (b.blue - a.blue) * t,
    )
}

/// The direction through a cube face's texel, in the standard cubemap
/// layout (+x, -x, +y, -y, +z, -z).
fn cube_dir(face: usize, u: f32, v: f32) -> Vec3 {
    match face {
        0 => Vec3::new(1.0, -v, -u),
        1 => Vec3::new(-1.0, -v, u),
        2 => Vec3::new(u, 1.0, v),
        3 => Vec3::new(u, -1.0, -v),
        4 => Vec3::new(u, -v, 1.0),
        _ => Vec3::new(-u, -v, -1.0),
    }
    .normalize()
}

/// A cubemap of the sky, with a mip chain whose levels blur from sharp
/// to fully diffuse (the specular map's roughness levels).
fn sky_cubemap(l: &Look, size: u32, blur_from: f32) -> Image {
    cubemap(size, blur_from, |dir, blur| sky_radiance(l, dir, blur))
}

/// The first-person sky: from the haze color at the horizon (and below it)
/// up toward the look's zenith color, with the look's sun glow, in world
/// directions, and the red dwarf
/// as a disk in the sun's direction, its limb darkening to copper. Its mip
/// chain blurs as the sky light's specular map expects, the disk spreading
/// with the blur.
pub fn ego_sky_cubemap(l: &Look, e: &EgoLook, size: u32) -> Image {
    cubemap(size, 0.0, |dir, blur| {
        ego_sky_radiance(l, e, cube_world(dir), blur)
    })
}

/// A cubemap texel's direction in the world: bevy samples skyboxes and
/// environment maps with z negated (cubemaps are left-handed).
fn cube_world(dir: Vec3) -> Vec3 {
    Vec3::new(dir.x, dir.y, -dir.z)
}

/// The first-person sky's radiance toward `dir` (world space).
pub fn ego_sky_radiance(l: &Look, e: &EgoLook, dir: Vec3, blur: f32) -> LinearRgba {
    ego_sky_layers(l, e, dir, blur).full
}

/// Only what the hand drawn sky adds over its gradient, glow and horizon
/// band, over black: the light of the cirrus and the red dwarf's aureole,
/// and its disk whole. Under Bevy's atmosphere (`render_tier.rs`) the
/// skybox draws this and the atmosphere draws the rest, so the disk takes
/// `disk_gain` to stand out of the atmosphere's own glow round the sun.
/// The atmosphere dims what lies behind it by the air's transmittance
/// along the view, most near the horizon; `lift` (a gain per color for the
/// sine of an elevation) undoes that, so the cloud and the haze strata
/// show as they do in the hand drawn sky.
pub fn ego_sky_features_cubemap(
    l: &Look,
    e: &EgoLook,
    size: u32,
    disk_gain: f32,
    lift: impl Fn(f32) -> Vec3,
) -> Image {
    cubemap(size, 0.0, |dir, blur| {
        let world = cube_world(dir);
        let s = ego_sky_layers(l, e, world, blur);
        let k = lift(world.y.max(0.0));
        let added = LinearRgba::rgb(
            (s.full.red - s.base.red).max(0.0) * k.x,
            (s.full.green - s.base.green).max(0.0) * k.y,
            (s.full.blue - s.base.blue).max(0.0) * k.z,
        );
        let disk = LinearRgba::rgb(
            s.full.red * disk_gain,
            s.full.green * disk_gain,
            s.full.blue * disk_gain,
        );
        mix(added, disk, s.disk)
    })
}

/// The first-person sky toward `dir`.
struct EgoSky {
    /// The gradient, the sun's glow and the horizon band.
    base: LinearRgba,
    /// With the cirrus, the aureole and the disk over them.
    full: LinearRgba,
    /// How much of the texel the disk covers.
    disk: f32,
}

fn ego_sky_layers(l: &Look, e: &EgoLook, dir: Vec3, blur: f32) -> EgoSky {
    let haze = e.fog_color.as_ref().unwrap_or(&l.sky.horizon).linear();
    // From the haze at the horizon toward the zenith color, halfway at
    // `horizon_haze`; the blur widens the band as `sky_radiance`'s does.
    let y = dir.y.max(0.0);
    let half = e.horizon_haze.max(1e-3) * (1.0 + 4.0 * blur);
    let mut c = mix(haze, l.sky.zenith.linear(), y / (y + half));
    let mut base = c;
    let mut disk = 0.0;
    let d = &e.sun_disk;
    let sun = light_direction(&l.sun);
    let angle = dir.dot(sun).clamp(-1.0, 1.0).acos();
    if dir.y > 0.0 {
        let glow = sun_glow(l, dir, blur);
        let g = l.sky.sun_glow.linear();
        c.red += g.red * glow;
        c.green += g.green * glow;
        c.blue += g.blue * glow;
        // The sky over the horizon: lighter and warmer toward the sun's
        // side, cooler away from it, in a band a few degrees deep.
        let level = Vec2::new(dir.x, dir.z).normalize_or_zero();
        let toward = level.dot(Vec2::new(sun.x, sun.z).normalize_or_zero()) * 0.5 + 0.5;
        let band = (-(dir.y / (0.09 + 0.3 * blur)).powi(2)).exp() * smooth01(dir.y / 0.012);
        let warm = l.sky.sun_glow.linear();
        let lift = band * e.sky_bands * (0.25 + 0.75 * toward * toward);
        c = mix(
            c,
            LinearRgba::rgb(haze.red * 1.08, haze.green * 1.05, haze.blue),
            lift * 0.7,
        );
        c = mix(c, warm, lift * 0.18 * toward);
        base = c;
        let sharp = 1.0 - blur;
        // Haze strata: thin lit layers of haze stacked over the horizon,
        // each broken along its length, brighter on the sun's side.
        let strata = haze_strata(dir, blur) * e.sky_bands * sharp;
        if strata > 0.0 {
            let lit = LinearRgba::rgb(
                (haze.red * 1.3).min(1.0),
                (haze.green * 1.24).min(1.0),
                (haze.blue * 1.14).min(1.0),
            );
            let layer = mix(lit, warm, 0.35 * toward * toward);
            c = mix(c, layer, strata * (0.3 + 0.7 * toward));
        }
        // The soft high cloud sheet: lit where it faces the sun, shaded
        // where more cloud lies between it and the sun.
        let plane = Vec2::new(dir.x, dir.z) / (dir.y + 0.06);
        let to_sun = Vec2::new(sun.x, sun.z).normalize_or_zero();
        let sheet = cloud_sheet(plane, dir.y) * e.sky_cloud * sharp;
        if sheet > 0.0 {
            let ahead = cloud_sheet(plane + to_sun * 0.22, dir.y) * e.sky_cloud;
            let shade = smooth01((ahead - sheet) * 3.0 + 0.35);
            let scatter = (-(angle / 0.7).powi(2)).exp();
            let white = mix(LinearRgba::rgb(0.86, 0.9, 0.96), warm, 0.5 * scatter);
            let under = mix(haze, l.sky.zenith.linear(), 0.45);
            let under = LinearRgba::rgb(under.red * 0.8, under.green * 0.8, under.blue * 0.86);
            c = mix(c, mix(white, under, shade * 0.75), sheet);
        }
        // High cloud: thin streaks of cirrus on a plane over the world,
        // drawn out along one wind, faded at the horizon and the zenith.
        let cloud = cirrus(dir, blur) * e.sky_bands;
        if cloud > 0.0 {
            let lit = (-(angle / 0.6).powi(2)).exp();
            let white = LinearRgba::rgb(0.9, 0.93, 0.98);
            let shine = mix(white, warm, 0.45 * lit);
            c = mix(c, shine, cloud);
        }
        // The red dwarf's copper aureole: a narrow ring of copper light
        // round the disk, and a fainter wide one, fading over a few degrees.
        let radius = d.radius_deg.to_radians();
        if d.gain > 0.0 && angle > radius {
            let off = angle - radius;
            let k = d.aureole
                * (0.75 * (-off / (0.045 + 0.4 * blur)).exp()
                    + 0.25 * (-off / (0.16 + 0.4 * blur)).exp());
            let limb = d.limb.linear();
            c.red += limb.red * k;
            c.green += limb.green * k;
            c.blue += limb.blue * k;
        }
    }
    let radius = d.radius_deg.to_radians() + blur * 0.5;
    if angle < radius + 0.02 && d.gain > 0.0 {
        // Spread over a wider disk as the map blurs, at the same power.
        let spread = (d.radius_deg.to_radians() / radius).powi(2);
        let edge = 1.0 - smooth01((angle - radius) / 0.008 + 0.5);
        let r = (angle / radius).min(1.0);
        let mu = (1.0 - r * r).max(0.0).sqrt();
        // Limb darkening in three stops: copper at the limb, the core
        // color over most of the face, the hot middle.
        let face = mix(
            mix(d.limb.linear(), d.core.linear(), mu.sqrt()),
            d.hot.linear(),
            0.7 * mu * mu * mu,
        );
        let k = d.gain * (0.55 + 0.45 * mu);
        // The disk is opaque: the sky's haze and glow do not wash it out.
        disk = edge * spread;
        c = mix(
            c,
            LinearRgba::rgb(face.red * k, face.green * k, face.blue * k),
            edge * spread,
        );
    }
    EgoSky {
        base,
        full: c,
        disk,
    }
}

/// The haze strata toward `dir`, 0 to about 0.6: three thin layers at
/// fixed heights over the horizon, each waving a little and broken into
/// long streaks along its length.
fn haze_strata(dir: Vec3, blur: f32) -> f32 {
    if dir.y <= 0.0 {
        return 0.0;
    }
    let around = dir.z.atan2(dir.x);
    // (height, thickness, strength) as sines of elevation.
    const LAYERS: [(f32, f32, f32); 3] = [
        (0.034, 0.011, 0.6),
        (0.075, 0.016, 0.5),
        (0.135, 0.024, 0.36),
    ];
    let mut sum = 0.0;
    for (k, (height, thick, strength)) in LAYERS.iter().enumerate() {
        let salt = 0x2f6b_1d35 ^ (k as u32 * 7919);
        // The angle wraps, so the noise is sampled on a circle.
        let ring = Vec2::from_angle(around) * (2.6 + k as f32 * 1.7);
        let wave = (sky_noise(ring + Vec2::splat(31.0), salt) - 0.5) * thick * 1.6;
        let broken = smooth01((sky_noise(ring * 2.3 + Vec2::splat(7.0), salt ^ 0x51) - 0.3) / 0.4);
        let t = (dir.y - height - wave) / (thick * (1.0 + 6.0 * blur));
        sum += (-t * t).exp() * broken * strength;
    }
    sum * smooth01(dir.y / 0.012)
}

/// The soft cloud sheet's cover at a point of the cloud plane, 0 to 1:
/// broad fractal banks, faded out at the horizon and toward the zenith.
fn cloud_sheet(plane: Vec2, y: f32) -> f32 {
    if y <= 0.0 {
        return 0.0;
    }
    let wind = Vec2::from_angle(0.55);
    let q = Vec2::new(plane.dot(wind) * 0.42, plane.perp_dot(wind) * 0.8);
    let mut n = 0.0;
    let mut amp = 0.5;
    let mut at = q + Vec2::new(4.7, 12.9);
    for octave in 0..4u32 {
        n += sky_noise(at, 0x1b87_3593 ^ octave) * amp;
        amp *= 0.5;
        at = at * 2.07 + Vec2::new(-11.3, 5.9);
    }
    let cover = smooth01((n - 0.5) / 0.22);
    let height = smooth01((y - 0.03) / 0.1) * (1.0 - smooth01((y - 0.5) / 0.4));
    cover * height
}

fn smooth01(x: f32) -> f32 {
    let t = x.clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// A fixed lattice hash, 0 to 1 (the sky's cloud noise; no seed, no frame).
fn sky_hash(x: i32, y: i32, salt: u32) -> f32 {
    let mut v = (x as u32).wrapping_mul(0x9e37_79b9)
        ^ (y as u32).wrapping_mul(0x7feb_352d)
        ^ salt.wrapping_mul(0x846c_a68b);
    v ^= v >> 16;
    v = v.wrapping_mul(0x7feb_352d);
    v ^= v >> 15;
    v = v.wrapping_mul(0x846c_a68b);
    v ^= v >> 16;
    (v & 0x00ff_ffff) as f32 / 16_777_215.0
}

fn sky_noise(p: Vec2, salt: u32) -> f32 {
    let i = p.floor();
    let f = p - i;
    let u = f * f * (Vec2::splat(3.0) - 2.0 * f);
    let (x, y) = (i.x as i32, i.y as i32);
    let a = sky_hash(x, y, salt);
    let b = sky_hash(x + 1, y, salt);
    let c = sky_hash(x, y + 1, salt);
    let d = sky_hash(x + 1, y + 1, salt);
    let ab = a + (b - a) * u.x;
    let cd = c + (d - c) * u.x;
    ab + (cd - ab) * u.y
}

/// The cirrus cover toward `dir`, 0 to about 0.4: fractal noise on a plane
/// over the world, stretched along the wind, thinned as the map blurs.
fn cirrus(dir: Vec3, blur: f32) -> f32 {
    if dir.y <= 0.0 {
        return 0.0;
    }
    let plane = Vec2::new(dir.x, dir.z) / (dir.y + 0.06);
    let wind = Vec2::from_angle(0.55);
    let q = Vec2::new(plane.dot(wind) * 0.7, plane.perp_dot(wind) * 2.2);
    let mut n = 0.0;
    let mut amp = 0.5;
    let mut at = q * 1.3;
    for octave in 0..4u32 {
        n += sky_noise(at, 0x5bd1_e995 ^ octave) * amp;
        amp *= 0.5;
        at = at * 2.03 + Vec2::new(17.3, -9.1);
    }
    let cover = smooth01((n - 0.47) / 0.28);
    let height = smooth01(dir.y / 0.08) * (1.0 - smooth01((dir.y - 0.45) / 0.4));
    cover * height * 0.5 * (1.0 - blur)
}

/// A cubemap from a radiance function of direction and blur, with a mip
/// chain whose levels blur from `blur_from` to fully diffuse.
fn cubemap(size: u32, blur_from: f32, radiance: impl Fn(Vec3, f32) -> LinearRgba) -> Image {
    let levels = size.trailing_zeros() + 1;
    let mut data = Vec::new();
    for face in 0..6 {
        for level in 0..levels {
            let n = (size >> level).max(1);
            let blur = if levels > 1 {
                blur_from + (1.0 - blur_from) * level as f32 / (levels - 1) as f32
            } else {
                blur_from
            };
            for y in 0..n {
                for x in 0..n {
                    let u = 2.0 * (x as f32 + 0.5) / n as f32 - 1.0;
                    let v = 2.0 * (y as f32 + 0.5) / n as f32 - 1.0;
                    let c = radiance(cube_dir(face, u, v), blur);
                    for ch in [c.red, c.green, c.blue, 1.0] {
                        data.extend_from_slice(&half::f16::from_f32(ch).to_le_bytes());
                    }
                }
            }
        }
    }
    let mut image = Image::new_uninit(
        Extent3d {
            width: size,
            height: size,
            depth_or_array_layers: 6,
        },
        TextureDimension::D2,
        TextureFormat::Rgba16Float,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.texture_descriptor.mip_level_count = levels;
    image.data = Some(data);
    image.texture_view_descriptor = Some(TextureViewDescriptor {
        dimension: Some(TextureViewDimension::Cube),
        ..default()
    });
    image
}

/// The sky light; `specular` replaces its specular map (the first-person
/// sky, which the camera also draws).
fn sky_light(
    images: &mut Assets<Image>,
    l: &Look,
    specular: Option<Handle<Image>>,
) -> EnvironmentMapLight {
    EnvironmentMapLight {
        diffuse_map: images.add(sky_cubemap(l, 8, 1.0)),
        specular_map: specular.unwrap_or_else(|| images.add(sky_cubemap(l, 64, 0.0))),
        intensity: l.sky.intensity,
        ..default()
    }
}

/// The authored emissive of each material, before the look's gain, and
/// rule materials still waiting for their texture to load.
#[derive(Resource, Default)]
struct EmissiveBase {
    base: HashMap<AssetId<StandardMaterial>, LinearRgba>,
    pending: Vec<(Handle<StandardMaterial>, usize)>,
}

/// An emissive texture from a base color texture: the texels inside the
/// key keep their color, soft at the edges; the rest are black.
fn keyed_emissive(source: &Image, key: &EmissiveKey) -> Option<Image> {
    let data = source.data.as_ref()?;
    let srgb = match source.texture_descriptor.format {
        TextureFormat::Rgba8UnormSrgb => true,
        TextureFormat::Rgba8Unorm => false,
        _ => return None,
    };
    let mut out = Vec::with_capacity(data.len());
    for px in data.as_chunks::<4>().0 {
        let c = |v: u8| v as f32 / 255.0;
        let rgb = if srgb {
            Srgba::rgb(c(px[0]), c(px[1]), c(px[2]))
        } else {
            Color::linear_rgb(c(px[0]), c(px[1]), c(px[2])).to_srgba()
        };
        let hsv = Hsva::from(rgb);
        let soft = |x: f32, edge: f32, width: f32| ((x - edge) / width + 0.5).clamp(0.0, 1.0);
        let (lo, hi) = key.hue;
        let w = soft(hsv.hue, lo, 4.0)
            * soft(hi, hsv.hue, 4.0)
            * soft(hsv.saturation, key.min_saturation, 0.1)
            * soft(hsv.value, key.min_value, 0.1);
        out.extend_from_slice(&[
            (px[0] as f32 * w) as u8,
            (px[1] as f32 * w) as u8,
            (px[2] as f32 * w) as u8,
            255,
        ]);
    }
    let mut image = Image::new(
        source.texture_descriptor.size,
        TextureDimension::D2,
        out,
        source.texture_descriptor.format,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.sampler = source.sampler.clone();
    Some(image)
}

/// Record a material's emissive before the gain; None while a keyed
/// rule waits for its texture.
fn authored_emissive(
    m: &mut StandardMaterial,
    rule: Option<&EmissiveRule>,
    images: &mut Assets<Image>,
) -> Option<LinearRgba> {
    let Some(r) = rule else {
        return Some(m.emissive);
    };
    let c = r
        .color
        .as_ref()
        .map_or(m.base_color.to_linear(), Hex::linear);
    let glow = LinearRgba::rgb(c.red, c.green, c.blue) * r.strength;
    if let Some(key) = &r.key {
        let texture = m.base_color_texture.clone()?;
        let keyed = keyed_emissive(images.get(&texture)?, key)?;
        m.emissive_texture = Some(images.add(keyed));
    }
    Some(glow)
}

/// Give every emissive material the look's glow: record its authored
/// emissive once (or its rule's, matched on the glTF material name or
/// asset path), then write that times the gain, independent of exposure.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn apply_emissive(
    look: Res<LookConfig>,
    asset_server: Res<AssetServer>,
    mut state: ResMut<EmissiveBase>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
    added: Query<
        (&MeshMaterial3d<StandardMaterial>, Option<&GltfMaterialName>),
        Added<MeshMaterial3d<StandardMaterial>>,
    >,
) {
    let e = &look.look.emissive;
    let mut fresh = Vec::new();
    let mut todo = std::mem::take(&mut state.pending);
    for (handle, name) in &added {
        if state.base.contains_key(&handle.id()) || todo.iter().any(|(h, _)| h == &handle.0) {
            continue;
        }
        let path = asset_server
            .get_path(handle.id())
            .map(|p| p.to_string())
            .unwrap_or_default();
        let name = name.map_or("", |n| n.0.as_str());
        let rule = e.materials.iter().position(|r| {
            !r.material.is_empty() && (name.contains(&r.material) || path.contains(&r.material))
        });
        todo.push((handle.0.clone(), rule.unwrap_or(usize::MAX)));
    }
    for (handle, rule) in todo {
        let id = handle.id();
        if state.base.contains_key(&id) {
            continue;
        }
        let Some(mut m) = materials.get_mut(id) else {
            continue;
        };
        match authored_emissive(&mut m, e.materials.get(rule), &mut images) {
            Some(authored) => {
                state.base.insert(id, authored);
                fresh.push(id);
            }
            None => state.pending.push((handle, rule)),
        }
    }
    let ids: Vec<_> = if look.is_changed() {
        state.base.keys().copied().collect()
    } else {
        fresh
    };
    for id in ids {
        let b = state.base[&id];
        if b.red + b.green + b.blue <= 0.0 {
            continue;
        }
        if let Some(mut m) = materials.get_mut(id) {
            // Alpha 0: emissive light that the exposure does not scale.
            m.emissive = LinearRgba::new(b.red * e.gain, b.green * e.gain, b.blue * e.gain, 0.0);
        }
    }
}

/// Fit the sun's shadow cascades and the haze to the ground the art
/// camera sees, every frame, so shadows keep their resolution at every
/// zoom and the haze runs from the bottom of the screen to the top.
fn fit_shadows_and_fog(
    rig: Res<CameraRig>,
    dolly: Option<Res<crate::camera::Dolly>>,
    look: Res<LookConfig>,
    window: Single<&Window, With<PrimaryWindow>>,
    mut suns: Query<&mut CascadeShadowConfig, With<Sun>>,
    mut fogs: Query<&mut DistanceFog, With<IsoCamera>>,
    air: Res<crate::render_tier::AirSupport>,
) {
    if rig.mode.is_ego() || dolly.is_some() {
        fit_ego_shadows_and_fog(&look, *air, &mut suns, &mut fogs);
        return;
    }
    let squash = rig.squash().clamp(0.05, 0.999);
    let tan = squash / (1.0 - squash * squash).sqrt();
    // Half the screen's height in world units on the ground plane's
    // vertical, and the depth that spans.
    let half_h = window.height().max(1.0) * 0.5 * rig.scale;
    let half_w = window.width().max(1.0) * 0.5 * rig.scale;
    let depth = half_h / tan;
    let near = (CAMERA_DISTANCE - depth - RELIEF_MARGIN).max(1.0);
    let far = CAMERA_DISTANCE + depth + RELIEF_MARGIN + 0.2 * half_w;
    let cascades = look.quality.cascades.max(1);
    for mut config in &mut suns {
        let want = CascadeShadowConfigBuilder {
            num_cascades: cascades,
            minimum_distance: near,
            maximum_distance: far,
            first_cascade_far_bound: near + (far - near) / cascades as f32,
            overlap_proportion: 0.2,
        }
        .build();
        if config.bounds != want.bounds || config.minimum_distance != want.minimum_distance {
            *config = want;
        }
    }
    let f = &look.look.fog;
    // The haze is aerial distance, so it keeps the full map's ranges: a
    // zoomed camera sees only the slice of it around its target.
    let full_depth = window.height().max(1.0) * 0.5 * rig.full_scale.max(rig.scale) / tan;
    let at = |t: f32| CAMERA_DISTANCE - full_depth + 2.0 * full_depth * t;
    for mut fog in &mut fogs {
        let want = FogFalloff::Linear {
            start: at(f.near),
            end: at(f.far).max(at(f.near) + 1.0),
        };
        if let (FogFalloff::Linear { start, end }, FogFalloff::Linear { start: ws, end: we }) =
            (&fog.falloff, &want)
            && start == ws
            && end == we
        {
            continue;
        }
        fog.falloff = want;
    }
}

/// The shadow cascades for the first-person camera: sized to its
/// perspective frustum from the eye, the first one tight round the player.
/// Three where the renderer affords more than one (the orthographic
/// cameras' preset count), one on WebGL2.
pub fn ego_cascades(e: &EgoLook, preset_cascades: usize) -> CascadeShadowConfig {
    let cascades = if preset_cascades > 1 {
        preset_cascades.max(3)
    } else {
        1
    };
    let far = e.shadow_distance.max(e.first_cascade + 1.0);
    CascadeShadowConfigBuilder {
        num_cascades: cascades,
        minimum_distance: crate::ego::NEAR,
        maximum_distance: far,
        first_cascade_far_bound: if cascades == 1 {
            far
        } else {
            e.first_cascade.min(far)
        },
        overlap_proportion: 0.2,
    }
    .build()
}

/// The first-person camera's shadows and haze: cascades from the eye out
/// to `shadow_distance`, and an exponential squared aerial fog in the sky's
/// horizon color that thickens over the far ground.
fn fit_ego_shadows_and_fog(
    look: &LookConfig,
    air: crate::render_tier::AirSupport,
    suns: &mut Query<&mut CascadeShadowConfig, With<Sun>>,
    fogs: &mut Query<&mut DistanceFog, With<IsoCamera>>,
) {
    let e = look.look.camera.ego();
    let want = ego_cascades(&e, look.quality.cascades);
    for mut config in suns.iter_mut() {
        if config.bounds != want.bounds || config.minimum_distance != want.minimum_distance {
            *config = want.clone();
        }
    }
    let color = crate::render_tier::fog_color(look, air)
        .or(e.fog_color.as_ref())
        .unwrap_or(&look.look.sky.horizon)
        .color()
        .with_alpha(1.0);
    let sun = e.fog_sun_color.color();
    for mut fog in fogs.iter_mut() {
        let same = matches!(fog.falloff, FogFalloff::ExponentialSquared { density }
            if density == e.fog_density)
            && fog.color == color
            && fog.directional_light_color == sun
            && fog.directional_light_exponent == e.fog_sun_exponent;
        if same {
            continue;
        }
        fog.falloff = FogFalloff::ExponentialSquared {
            density: e.fog_density,
        };
        fog.color = color;
        fog.directional_light_color = sun;
        fog.directional_light_exponent = e.fog_sun_exponent;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_an_explicit_dx12_software_request_selects_warp() {
        assert!(warp_requested(Some("dx12"), Some("1")));
        assert!(!warp_requested(Some("dx12"), None));
        assert!(!warp_requested(Some("dx12"), Some("0")));
        assert!(!warp_requested(Some("vulkan"), Some("1")));
        let native = parse(EMBEDDED, preset_for(false, false)).unwrap();
        let warp = parse(EMBEDDED, preset_for(false, true)).unwrap();
        assert_eq!(native.preset, "full");
        assert!(warp.quality.shadow_map_size < native.quality.shadow_map_size);
        assert_eq!(warp.quality.cascades, 1);
        assert!(warp.quality.smaa.is_some());
    }

    #[test]
    fn the_ego_look_parses_and_its_cascades_hug_the_eye() {
        let look = parse(EMBEDDED, "full").unwrap();
        let e = look.look.camera.ego();
        assert!(e.fog_density > 0.0);
        let c = ego_cascades(&e, look.quality.cascades);
        assert_eq!(c.bounds.len(), 3);
        assert!(c.bounds[0] <= e.first_cascade + 1e-3);
        assert!((c.bounds[2] - e.shadow_distance).abs() < 1e-3);
        let web = parse(EMBEDDED, "webgl2").unwrap();
        let c = ego_cascades(&e, web.quality.cascades);
        assert_eq!(c.bounds.len(), 1);
    }

    #[test]
    fn cloud_banks_cover_their_whole_edge() {
        for edge in [EdgeCloud::Left, EdgeCloud::Top] {
            let image = cloud_image(edge);
            let w = image.texture_descriptor.size.width as usize;
            let h = image.texture_descriptor.size.height as usize;
            let data = image.data.unwrap();
            // Along the edge, every eighth of its length has some cloud.
            let along = if edge == EdgeCloud::Left { h } else { w };
            for k in 0..8 {
                let i = along * k / 8 + along / 16;
                let (x, y) = if edge == EdgeCloud::Left {
                    (1, i)
                } else {
                    (i, 1)
                };
                assert!(data[(y * w + x) * 4 + 3] > 40, "{k}");
            }
        }
    }

    #[test]
    fn suit_lamps_burn_only_at_night_and_hide_with_their_scientist() {
        let day = parse_hours(EMBEDDED, "webgl2").unwrap();
        let mut app = App::new();
        app.insert_resource(day.at(HourOfDay(Some("night"))))
            .add_systems(Update, (apply_lamps, hold_suit_lamps));
        fn apply_lamps(
            look: Res<LookConfig>,
            mut lamps: Query<(&LookPointLight, &mut PointLight)>,
        ) {
            for (kind, mut light) in &mut lamps {
                *light = kind.light(&look.look);
            }
        }
        let turned = Quat::from_rotation_y(2.0);
        let root = app
            .world_mut()
            .spawn((Transform::from_rotation(turned), Visibility::Hidden))
            .id();
        let lamp = app
            .world_mut()
            .spawn((
                LookPointLight::Suit,
                PointLight::default(),
                Transform::default(),
                Visibility::Hidden,
                ChildOf(root),
            ))
            .id();
        app.update();
        let get = |app: &App| {
            let lamp = app.world().entity(lamp);
            (
                *lamp.get::<Visibility>().unwrap(),
                lamp.get::<PointLight>().unwrap().intensity,
                turned * lamp.get::<Transform>().unwrap().translation,
            )
        };
        let (visibility, lit, at) = get(&app);
        // Inherited, so a scientist the seat cannot see lights nothing.
        assert_eq!(visibility, Visibility::Inherited);
        assert!(lit > 0.0);
        // On the camera's side, whichever way the scientist faces.
        assert!(at.x < 0.0 && at.z > 0.0 && at.y > 0.0, "{at}");
        app.insert_resource(day.at(HourOfDay(None)));
        app.update();
        let (visibility, lit, _) = get(&app);
        assert_eq!((visibility, lit), (Visibility::Hidden, 0.0));
    }

    #[test]
    fn an_hour_changes_the_light_and_day_comes_back() {
        let mut app = App::new();
        let day = parse_hours(EMBEDDED, "full").unwrap();
        app.insert_resource(day.day.clone())
            .insert_resource(day.clone())
            .insert_resource(HourOfDay(Some("night")))
            .add_systems(Update, set_hour);
        app.update();
        let night = app.world().resource::<LookConfig>().clone();
        assert!(night.look.sun.lux < day.day.look.sun.lux * 0.5);
        // Every camera takes the hour's key.
        let key = Some(night.look.sun.color.clone());
        assert_eq!(night.look.camera.scene_sun_color, key);
        assert_eq!(night.look.camera.full_sun_color, key);
        assert_eq!(night.look.camera.ego().sun_color, key);
        assert_eq!(night.look.camera.scene_fill, None);
        // The windows and the materials are the look's own.
        assert_eq!(night.look.emissive, day.day.look.emissive);
        app.insert_resource(HourOfDay(None));
        app.update();
        assert_eq!(*app.world().resource::<LookConfig>(), day.day);
    }

    #[test]
    fn the_first_person_haze_is_thinner_by_day_than_at_night() {
        let look = parse_hours(EMBEDDED, "full").unwrap();
        let day = look.at(HourOfDay(None));
        let night = look.at(HourOfDay(Some("night")));
        // By day the mountains keep their shape. At night thicker haze
        // covers the stepped rock and the swirls in the far ice.
        assert_eq!(day.look.camera.ego().fog_density, 0.0014);
        assert_eq!(night.look.camera.ego().fog_density, 0.0024);
    }

    #[test]
    fn the_compiled_in_look_parses_with_every_preset() {
        for preset in ["full", "webgl2"] {
            let look = parse(EMBEDDED, preset).unwrap();
            assert_eq!(look.preset, preset);
        }
        assert!(parse(EMBEDDED, "nope").is_err());
    }

    #[test]
    fn webgl2_keeps_to_one_cascade_one_sun_and_no_compute() {
        let q = parse(EMBEDDED, "webgl2").unwrap().quality;
        assert_eq!(q.cascades, 1);
        assert!(!q.fill_light);
        assert!(!q.ssao);
    }

    #[test]
    fn light_azimuth_is_relative_to_the_view() {
        let dir = |azimuth_deg| {
            light_direction(&DirLight {
                azimuth_deg,
                elevation_deg: 0.0,
                color: Hex("#ffffff".into()),
                lux: 1.0,
            })
        };
        // 0 is from the camera, which sits back along -x, +z.
        assert!(dir(0.0).dot(Vec3::new(-1.0, 0.0, 1.0).normalize()) > 0.999);
        assert!(dir(180.0).dot(Vec3::new(1.0, 0.0, -1.0).normalize()) > 0.999);
    }

    #[test]
    fn the_sky_cubemap_has_a_full_mip_chain() {
        let look = parse(EMBEDDED, "full").unwrap().look;
        let image = sky_cubemap(&look, 16, 0.0);
        assert_eq!(image.texture_descriptor.mip_level_count, 5);
        let texels: usize = (0..5).map(|l| (16usize >> l).pow(2)).sum();
        assert_eq!(image.data.unwrap().len(), texels * 6 * 8);
    }

    #[test]
    fn the_first_person_sky_meets_the_haze_and_shows_the_red_dwarf() {
        let look = parse(EMBEDDED, "full").unwrap().look;
        let e = look.camera.ego();
        let haze = e.fog_color.as_ref().unwrap_or(&look.sky.horizon).linear();
        // At and below the horizon the sky is the haze color, so far ground
        // the haze takes meets it without a seam (away from the sun glow).
        let sun = light_direction(&look.sun);
        let away = Vec3::new(-sun.x, 0.0, -sun.z).normalize();
        for dir in [away, Vec3::new(away.x, -0.4, away.z).normalize()] {
            let c = ego_sky_radiance(&look, &e, dir, 0.0);
            assert!((c.red - haze.red).abs() < 1e-4 && (c.blue - haze.blue).abs() < 1e-4);
        }
        // Higher up it moves toward the zenith color.
        let up = ego_sky_radiance(
            &look,
            &e,
            Vec3::new(away.x * 0.5, 0.85, away.z * 0.5).normalize(),
            0.0,
        );
        let zenith = look.sky.zenith.linear();
        assert!((up.green - zenith.green).abs() < (haze.green - zenith.green).abs());
        // The disk: warm (red over blue), brighter than the sky round it,
        // and darker at the limb than at the center.
        let center = ego_sky_radiance(&look, &e, sun, 0.0);
        let r = e.sun_disk.radius_deg.to_radians();
        let side = sun.cross(Vec3::Y).normalize();
        let limb = ego_sky_radiance(&look, &e, Quat::from_axis_angle(side, r * 0.95) * sun, 0.0);
        let outside = ego_sky_radiance(&look, &e, Quat::from_axis_angle(side, r * 1.5) * sun, 0.0);
        assert!(center.red > 2.0 * center.blue);
        assert!(center.red > outside.red && center.red > limb.red);
        assert!(limb.red > outside.red);
    }

    #[test]
    fn the_first_person_sky_puts_the_disk_where_bevy_samples_the_sun() {
        // Bevy samples cubemaps with z negated: the texel whose direction is
        // the sun's with z flipped holds the disk.
        let look = parse(EMBEDDED, "full").unwrap().look;
        let e = look.camera.ego();
        let sun = light_direction(&look.sun);
        assert_eq!(cube_world(Vec3::new(sun.x, sun.y, -sun.z)), sun);
        let size = 64;
        let image = ego_sky_cubemap(&look, &e, size);
        let data = image.data.unwrap();
        let levels = size.trailing_zeros() + 1;
        let face_len: usize = (0..levels)
            .map(|l| ((size >> l) as usize).pow(2))
            .sum::<usize>()
            * 8;
        let red = |face: usize, x: u32, y: u32| {
            let at = face * face_len + ((y * size + x) as usize) * 8;
            half::f16::from_le_bytes([data[at], data[at + 1]]).to_f32()
        };
        let mut best = (0.0, Vec3::ZERO);
        for face in 0..6 {
            for y in 0..size {
                for x in 0..size {
                    let u = 2.0 * (x as f32 + 0.5) / size as f32 - 1.0;
                    let v = 2.0 * (y as f32 + 0.5) / size as f32 - 1.0;
                    let r = red(face, x, y);
                    if r > best.0 {
                        best = (r, cube_world(cube_dir(face, u, v)));
                    }
                }
            }
        }
        assert!(
            best.1.angle_between(sun) < 0.06,
            "brightest texel at {}",
            best.1
        );
    }

    #[test]
    fn the_red_dwarf_has_a_copper_aureole_and_the_sky_high_cloud() {
        let look = parse(EMBEDDED, "full").unwrap().look;
        // The aureole by itself, with no cloud across it.
        let mut e = look.camera.ego();
        e.sky_cloud = 0.0;
        e.sky_bands = 0.0;
        let sun = light_direction(&look.sun);
        let r = e.sun_disk.radius_deg.to_radians();
        let side = sun.cross(Vec3::Y).normalize();
        let at =
            |k: f32| ego_sky_radiance(&look, &e, Quat::from_axis_angle(side, r * k) * sun, 0.0);
        let mut plain = e.clone();
        plain.sun_disk.aureole = 0.0;
        let without = ego_sky_radiance(
            &look,
            &plain,
            Quat::from_axis_angle(side, r * 1.3) * sun,
            0.0,
        );
        let near = at(1.3);
        // Copper: the aureole adds more red than green, more green than blue,
        // and fades with the angle from the limb.
        let added = (
            near.red - without.red,
            near.green - without.green,
            near.blue - without.blue,
        );
        assert!(
            added.0 > 0.1 && added.0 > added.1 && added.1 > added.2,
            "{added:?}"
        );
        assert!(near.red > at(3.0).red && at(3.0).red > at(6.0).red);
        // High cloud is somewhere over the horizon, nowhere below it.
        let mut cloudy = 0;
        for k in 0..360 {
            let a = (k as f32).to_radians();
            for y in [0.15_f32, 0.3] {
                let dir = Vec3::new(a.cos(), y, a.sin()).normalize();
                if cirrus(dir, 0.0) > 0.05 {
                    cloudy += 1;
                }
            }
            assert_eq!(
                cirrus(Vec3::new(a.cos(), -0.1, a.sin()).normalize(), 0.0),
                0.0
            );
        }
        assert!(
            cloudy > 20 && cloudy < 650,
            "{cloudy} cloudy samples of 720"
        );
    }

    fn region(zone: u32, x: f32, biome: crate::art::regions::Biome) -> crate::art::regions::Region {
        crate::art::regions::Region {
            zone,
            center: Vec2::new(x, 0.0),
            radius: 40.0,
            biome,
        }
    }

    #[test]
    fn the_scene_place_follows_the_aim_and_fades_between_zones() {
        use crate::art::regions::Biome;
        let look = parse(EMBEDDED, "full").unwrap().look;
        let biomes = &look.camera.scene_biomes;
        let vent = biomes["vent_field"];
        assert!(vent.exposure_ev > 0.0, "the vent bowl is exposed darker");
        assert!(
            !biomes.contains_key("ice_sheet"),
            "the test needs a biome the look leaves unnamed"
        );
        let regions = [
            region(0, 0.0, Biome::VentField),
            region(1, 400.0, Biome::IceSheet),
        ];
        let at = |x: f32| scene_place(biomes, &regions, Vec2::new(x, 0.0));
        // A named biome takes its own values.
        let camp = [region(0, 0.0, Biome::Camp)];
        let got = scene_place(biomes, &camp, Vec2::ZERO);
        let want = biomes["camp"];
        for (g, w) in [
            (got.exposure_ev, want.exposure_ev),
            (got.sun_gain, want.sun_gain),
            (got.fill_gain, want.fill_gain),
            (got.sky_gain, want.sky_gain),
            (got.highlights_gain, want.highlights_gain),
        ] {
            assert!((g - w).abs() < 1e-5, "the camp seat takes the camp entry");
        }
        // Whole inside the zone, the look's own values far from any zone and
        // over a biome the look does not name.
        assert_eq!(at(0.0), vent);
        assert_eq!(at(30.0), vent);
        assert_eq!(at(200.0), ScenePlace::default());
        assert_eq!(at(400.0), ScenePlace::default());
        // In between it eases, with no step a pan could show as a pop.
        let mut last = at(40.0).exposure_ev;
        for k in 1..=200 {
            let ev = at(40.0 + k as f32 * 0.3).exposure_ev;
            assert!(ev <= last + 1e-6 && last - ev < 0.01, "{k}: {last} to {ev}");
            last = ev;
        }
        assert_eq!(last, 0.0);
        // No named biomes, no change anywhere.
        assert_eq!(
            scene_place(&BTreeMap::new(), &regions, Vec2::ZERO),
            ScenePlace::default()
        );
    }

    #[test]
    fn a_place_cannot_fold_the_highlights() {
        // The grade blends from the midtones to the highlights across
        // levels 0.6 to 0.8; with the least gain the curve still rises.
        let g = HIGHLIGHT_GAIN_MIN;
        let curve = |x: f32| {
            let w = ((x - 0.7) / 0.2 + 0.5).clamp(0.0, 1.0);
            x * (1.0 + (g - 1.0) * w)
        };
        let mut last = 0.0;
        for k in 0..=400 {
            let y = curve(k as f32 * 0.005);
            assert!(y >= last - 1e-6, "level {}", k as f32 * 0.005);
            last = y;
        }
        let look = parse(EMBEDDED, "full").unwrap().look;
        let scene = look.camera.scene_grade.as_ref().unwrap_or(&look.grade);
        for place in look.camera.scene_biomes.values() {
            assert!(place.highlights_gain > 0.0 && place.highlights_gain <= 1.5);
            assert!(place.sun_gain > 0.0 && place.sky_gain >= 0.0 && place.fill_gain >= 0.0);
            assert!(scene.highlights.gain >= HIGHLIGHT_GAIN_MIN);
        }
    }

    #[test]
    fn a_low_sun_raises_the_light_that_is_not_the_sun() {
        let look = parse(EMBEDDED, "full").unwrap().look;
        let low = look.low_sun;
        // The stock sun stands at the reference: nothing changes.
        assert_eq!(low.gains(look.sun.elevation_deg), (1.0, 1.0, 1.0));
        assert_eq!(low.gains(60.0), (1.0, 1.0, 1.0));
        let (sky, fill, ambient) = low.gains(9.0);
        assert!(
            sky > 1.5 && fill > 1.0 && ambient > 1.5,
            "{sky} {fill} {ambient}"
        );
        // It rises steadily as the sun sinks and stops at the horizon.
        let mut last = 1.0;
        for deg in (0..=35).rev() {
            let (sky, ..) = low.gains(deg as f32);
            assert!(sky >= last);
            last = sky;
        }
        assert_eq!(low.gains(0.0), low.gains(-5.0));
        assert!((low.gains(0.0).0 - low.sky_gain).abs() < 1e-5);
        // A look that does not name it has none.
        assert_eq!(LowSun::default().gains(5.0), (1.0, 1.0, 1.0));
    }

    #[test]
    fn the_first_person_sky_has_strata_and_lit_cloud_above_the_horizon_only() {
        let look = parse(EMBEDDED, "full").unwrap().look;
        let e = look.camera.ego();
        let mut plain = e.clone();
        plain.sky_bands = 0.0;
        plain.sky_cloud = 0.0;
        let luma = |c: LinearRgba| 0.2126 * c.red + 0.7152 * c.green + 0.0722 * c.blue;
        let (mut strata, mut cloud, mut brighter) = (0, 0, 0);
        let (mut dim, mut bright) = (f32::MAX, 0.0_f32);
        for k in 0..720 {
            let a = (k as f32 * 0.5).to_radians();
            for y in [0.034_f32, 0.075, 0.2, 0.35] {
                let dir = Vec3::new(a.cos(), y, a.sin()).normalize();
                if haze_strata(dir, 0.0) > 0.15 {
                    strata += 1;
                }
                let plane = Vec2::new(dir.x, dir.z) / (dir.y + 0.06);
                let sheet = cloud_sheet(plane, dir.y);
                if sheet > 0.3 {
                    cloud += 1;
                }
                let with = luma(ego_sky_radiance(&look, &e, dir, 0.0));
                let without = luma(ego_sky_radiance(&look, &plain, dir, 0.0));
                if with > without * 1.08 {
                    brighter += 1;
                }
                // Thick cloud away from the sun's glow: its lit and shaded
                // sides.
                if sheet > 0.8 && dir.dot(light_direction(&look.sun)) < 0.5 {
                    dim = dim.min(with);
                    bright = bright.max(with);
                }
            }
            // Nothing at or under the horizon, where the sky meets the haze.
            for y in [0.0_f32, -0.2] {
                let dir = Vec3::new(a.cos(), y, a.sin()).normalize();
                assert_eq!(haze_strata(dir, 0.0), 0.0);
                assert_eq!(cloud_sheet(Vec2::new(dir.x, dir.z), dir.y), 0.0);
            }
        }
        // Structure, not a veil: a part of the sky, with clear sky between,
        // and cloud that is lit on one side and shaded on the other.
        assert!(strata > 150 && strata < 1400, "{strata} strata samples");
        assert!(cloud > 150 && cloud < 1900, "{cloud} cloud samples");
        assert!(brighter > 300, "{brighter} lit samples");
        assert!(bright > 1.2 * dim, "thick cloud from {dim} to {bright}");
        // A fixed pattern: the same direction gives the same sky.
        let dir = Vec3::new(0.3, 0.2, -0.6).normalize();
        assert_eq!(
            ego_sky_radiance(&look, &e, dir, 0.0),
            ego_sky_radiance(&look, &e, dir, 0.0)
        );
        // The diffuse end of the mip chain carries no cloud pattern.
        let blurred = ego_sky_radiance(&look, &e, dir, 1.0);
        let blurred_plain = ego_sky_radiance(&look, &plain, dir, 1.0);
        assert!((luma(blurred) - luma(blurred_plain)).abs() < 0.05);
    }

    #[test]
    fn the_red_dwarf_is_a_shaded_ball_that_does_not_clip() {
        let look = parse(EMBEDDED, "full").unwrap().look;
        let e = look.camera.ego();
        let sun = light_direction(&look.sun);
        let r = e.sun_disk.radius_deg.to_radians();
        let side = sun.cross(Vec3::Y).normalize();
        let at =
            |k: f32| ego_sky_radiance(&look, &e, Quat::from_axis_angle(side, r * k) * sun, 0.0);
        // Brightest in the middle, falling steadily to the limb.
        let (center, mid, limb) = (at(0.0), at(0.6), at(0.92));
        assert!(center.red > mid.red && mid.red > limb.red);
        assert!(
            center.green > 1.6 * limb.green,
            "the limb is darker and redder"
        );
        assert!(limb.red / limb.blue.max(1e-3) > center.red / center.blue.max(1e-3));
        // The middle keeps its color under the tonemapper: no channel far
        // past the others, and the blue well under the red.
        assert!(center.blue < 0.75 * center.red);
    }

    #[test]
    fn the_skybox_brightness_undoes_the_exposure() {
        for ev in [9.0, 10.6, 12.0] {
            let e = bevy::camera::Exposure { ev100: ev }.exposure();
            assert!((sky_brightness(ev) * e - 1.0).abs() < 1e-5);
        }
    }
}
