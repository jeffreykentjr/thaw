//! The layered terrain material. Seven surface layers (rock, gravel, snow,
//! blue ice, wet ground, moss and vent crust) share two stacked texture
//! arrays: albedo with a blend height, and normal, roughness and cavity. The
//! CPU writes one weight per layer and a baked cavity term into two vertex
//! attributes (`iso_terrain_splat`) from the heightfield and from the state
//! the seat can see; the shader height-blends the layers, projects steep faces
//! triplanar and adds the snow and ice shading. Every look value sits in
//! `TerrainParams`, so the art bible can retune them without code changes.
//!
//! Vertex color alpha still carries the seat-known thermal exposure for the
//! scanned coastal face, and the public route-distance image shapes the tread
//! per fragment.

use bevy::asset::{RenderAssetUsages, uuid_handle};
use bevy::image::{
    CompressedImageFormats, ImageAddressMode, ImageFilterMode, ImageSampler,
    ImageSamplerDescriptor, ImageType,
};
use bevy::mesh::{MeshVertexAttribute, MeshVertexBufferLayoutRef, VertexFormat};
use bevy::pbr::{
    ExtendedMaterial, MaterialExtension, MaterialExtensionKey, MaterialExtensionPipeline,
};
use bevy::prelude::*;
use bevy::render::render_resource::{
    AsBindGroup, Extent3d, RenderPipelineDescriptor, ShaderType, SpecializedMeshPipelineError,
    TextureDataOrder, TextureDimension, TextureFormat, TextureViewDescriptor, TextureViewDimension,
};
use bevy::shader::{Shader, ShaderRef};

const TERRAIN_SHADER: Handle<Shader> = uuid_handle!("7f2de0a1-5b67-4db2-9663-5b409c2f3881");

/// Layer indices, in the order of the stacked textures and `TerrainParams`.
pub const LAYER_ROCK: usize = 0;
pub const LAYER_GRAVEL: usize = 1;
pub const LAYER_SNOW: usize = 2;
pub const LAYER_ICE: usize = 3;
pub const LAYER_WET: usize = 4;
pub const LAYER_MOSS: usize = 5;
pub const LAYER_VENT: usize = 6;
pub const LAYER_COUNT: usize = 7;

/// Weights for rock, gravel, snow and ice.
pub const ATTRIBUTE_SPLAT_A: MeshVertexAttribute = MeshVertexAttribute::new(
    "TerrainSplatA",
    0x7f2d_e0a1_5b67_4db2,
    VertexFormat::Float32x4,
);
/// Weights for wet ground, moss and vent crust, then the baked cavity term
/// (1 is open ground, 0 a closed crease).
pub const ATTRIBUTE_SPLAT_B: MeshVertexAttribute = MeshVertexAttribute::new(
    "TerrainSplatB",
    0x9663_5b40_9c2f_3882,
    VertexFormat::Float32x4,
);

// Fetched with the art on the web (asset_source::RAW).
fn layer_albedo_png() -> &'static [u8] {
    crate::asset_source::raw("assets/terrain/layers_albedo_height.png")
}
fn layer_normal_png() -> &'static [u8] {
    crate::asset_source::raw("assets/terrain/layers_normal_rough.png")
}

/// Every tunable value of the terrain look. Colors are linear RGB.
#[derive(Clone, Copy, Debug, Reflect, ShaderType)]
pub struct TerrainParams {
    /// Per layer: palette tint (rgb) and how much of the texture's own
    /// relative detail survives (a, 0 is a flat tint).
    pub tint: [Vec4; LAYER_COUNT],
    /// Per layer: world meters per texture repeat, normal strength,
    /// roughness scale, and the height map's weight in the blend.
    pub surface: [Vec4; LAYER_COUNT],
    /// Height blend depth (x, smaller is a sharper edge), noise on the
    /// vertex weights below the vertex spacing (y), a global scale on the
    /// height maps' share of the blend (z), and the macro brightness
    /// variation (w).
    pub blend: Vec4,
    /// Snow wrap-diffuse width (x), shadow tint strength (y), rim strength
    /// (z) and rim power (w).
    pub snow: Vec4,
    /// The snow shadow token (rgb, linear): snow out of direct light and in
    /// creases takes this hue and saturation at its own luminance times the
    /// lift in alpha, so shadowed snow reads cerulean, not grey.
    pub snow_shadow: Vec4,
    /// Sparkle cells per meter (x), fraction of cells lit (y), glint
    /// intensity (z) and glint radius as a fraction of a cell (w).
    pub sparkle: Vec4,
    /// Ice interior depth in meters (x), number of interior layers (y),
    /// interior strength (z) and the ice reflectance (w).
    pub ice: Vec4,
    /// Deep interior ice color (rgb) and the cavity darkening strength (a).
    pub ice_deep: Vec4,
    /// Route tread gravel strength (x), shoulder strength (y), and the
    /// coastal scan blend (z). The bowl has exposed marine clay (w).
    pub route: Vec4,
    /// Cold rock tint (rgb), a dark blue-grey, used on the Rime field once
    /// it is visible, and at strength a on rock away from any ground the
    /// view knows as warm, so rock in ice country is not the canyon's tan.
    pub rock_cold: Vec4,
    /// Vent crack emissive color (rgb, linear) and strength (a), in display
    /// units before the tonemapper; keep it at least 2x the bloom threshold.
    pub vent_glow: Vec4,
    /// Vent crack reach from the mouth in meters (x), line width at the
    /// mouth in meters (y), brightness at the tips (z), and the albedo scale
    /// of scorched ground at full vertex heat (w).
    pub vent_crack: Vec4,
    /// Per layer share of the sky and ambient fill each layer takes, as
    /// (rock, gravel, snow, ice) and (wet, moss, vent, unused). Warm ground
    /// under less of the blue fill keeps its hue and its shadow depth.
    pub ambient_a: Vec4,
    pub ambient_b: Vec4,
    /// A section's basin floor ice (vertex color green): an albedo
    /// multiplier that darkens and cools it (rgb), and a roughness scale (a).
    pub basin: Vec4,
    /// The rock.shadow token (rgb, linear) that rock out of direct light
    /// takes at its own luminance, and the strength (a), so shaded rock reads
    /// cool rather than olive.
    pub rock_shadow: Vec4,
    /// Snow drift flutes: normal tilt (x) and wavelength in meters (y) of
    /// long waves running down the slope, or across the wind on flats, so a
    /// share of open snow turns away from the sun into its cerulean shadow. How
    /// far sunlit snow takes a cool white in place of the key's color (z),
    /// and how much broader a trail is drawn from the overview, in meters
    /// each side (w).
    pub drift: Vec4,
    /// The rock.lit token (rgb, linear) that sunlit rock takes at its own
    /// luminance, and the strength (a), for a warm lit face over the cool
    /// shadow face.
    pub rock_lit: Vec4,
    /// Snow's second normal octave: repeat as a fraction of the snow
    /// layer's (x) and its strength (y).
    pub snow_detail: Vec4,
    /// Shadow-only fill on snow (rgb, linear, the snow.shadow.open token)
    /// and its strength against the sun (a).
    pub snow_fill: Vec4,
    /// The ice.face.shadow token (rgb, linear) and the luminance lift (a)
    /// for ice faces out of direct light.
    pub ice_shadow: Vec4,
    /// How far sunlit ice drops the key light's hue for its luminance (x),
    /// so a warm or yellow key does not turn blue ice green.
    pub ice_neutral: Vec4,
    /// Per-fragment snow line on the geometric normal: normal.y where snow
    /// is gone (x) and fully held (y), and the noise wobble on it (z).
    pub slope_edge: Vec4,
    /// N.L at which a face counts as fully in the sun (x) for the snow and
    /// ice shadow tints, and how far (y, 0 to 1) the tints use that instead
    /// of plain N.L, so sunlit snow keeps nearer a neutral white and faces
    /// turned from the key or in cast shadow take the cerulean.
    pub snow_fill_falloff: Vec4,
    /// The warm rock.shadow variant (rgb, linear) used round vents, and the
    /// strength (a) of the warm ground bounce on shaded ochre and gravel,
    /// which is also how far rock standing in warm ground takes this
    /// variant in place of the slate one.
    pub rock_shadow_warm: Vec4,
    /// Warm ground turns to rock on steep faces: 1 - normal.y where it
    /// starts (x) and is full (y), its strength (z), and the depth of the
    /// planar strata bands on rock (w).
    pub rock_strata: Vec4,
    /// Broken-rock blocks on steep ground: block size in world units (x),
    /// how far a block's plane turns off the surface (y), and the slope
    /// (1 - normal.y) where bedded, blocky rock begins (z) and is full (w).
    pub facet: Vec4,
    /// Hard layer edges: half-width of the edge in weight share (x), the
    /// noise that breaks the line (y), how strongly facets that face up
    /// keep snow (z), and the depth of the gully streaks (w).
    pub crisp: Vec4,
    /// Bedded rock: thickness in world units of the thick (x) and thin (y)
    /// beds, how far a bed's riser and tread turn the normal (z), and how
    /// much of the ledge the snow line follows (w).
    pub strata: Vec4,
    /// The warm floor: strength of the pale dust and damp earth patches
    /// (x), the snow share of the vertex weights where the hard snow line
    /// falls (y), and moss patch strength (z). w is how much darker rock
    /// in the sun is drawn, to hold it apart from the floor.
    pub ground_var: Vec4,
    /// Cliff ice: how far an ice block's plane turns, as a multiple of the
    /// rock facet turn (x), the brightness
    /// of block edges (y), the ice share of snow where blue ice starts (z),
    /// and the half-width of that edge on flat ground (w), where scoured
    /// ice fades into snow instead of ending on a line.
    pub ice_facet: Vec4,
    /// Flat ice: the share of it under wind-blown snow lanes (x), how much
    /// of the deep fracture pattern it keeps (y, the cliff keeps all), and
    /// how much paler the trodden route is than the ground beside it (z),
    /// and how far ice in the sun fades toward the pale ice.face.lit (w).
    pub ice_flat: Vec4,
    /// The pale, milky tint of flat scoured ice (rgb, linear) and how far
    /// flat ice takes it (a).
    pub ice_flat_tint: Vec4,
    /// The snow's edge: width in meters of the dark damp band on the bare
    /// ground at its foot (x) and that band's depth (y), and the width in
    /// meters of the snow's rolled lip (z) and how far its normal turns (w).
    pub snow_rim: Vec4,
}

impl Default for TerrainParams {
    fn default() -> Self {
        // Linear albedo, from the art bible's albedo hints.
        let tint = |r: f32, g: f32, b: f32, detail: f32| Vec4::new(r, g, b, detail);
        let mut params = Self {
            tint: [Vec4::ZERO; LAYER_COUNT],
            surface: [Vec4::ZERO; LAYER_COUNT],
            blend: Vec4::new(0.45, 0.2, 1.0, 0.22),
            snow: Vec4::new(0.3, 1.0, 0.18, 3.5),
            snow_shadow: {
                // #427396, the art bible's snow.shadow token.
                let c = Color::srgb_u8(0x42, 0x73, 0x96).to_linear();
                Vec4::new(c.red, c.green, c.blue, 1.4)
            },
            sparkle: Vec4::new(8.0, 0.005, 6.0, 0.18),
            ice: Vec4::new(0.9, 3.0, 0.55, 0.62),
            ice_deep: {
                let c = Color::srgb(0.06, 0.18, 0.26).to_linear();
                Vec4::new(c.red, c.green, c.blue, 0.85)
            },
            route: Vec4::new(0.75, 0.35, 0.78, 0.0),
            rock_cold: tint(0.10, 0.11, 0.12, 0.85),
            vent_glow: Vec4::new(1.0, 0.3, 0.02, 2.2),
            vent_crack: Vec4::new(26.0, 0.5, 0.35, 0.22),
            ambient_a: Vec4::new(0.35, 0.35, 0.65, 1.0),
            ambient_b: Vec4::new(0.35, 0.22, 0.22, 1.0),
            basin: Vec4::new(0.40, 0.55, 0.85, 0.35),
            drift: Vec4::new(0.24, 60.0, 0.0, 0.0),
            snow_detail: Vec4::new(0.23, 0.18, 0.0, 0.0),
            ice_neutral: Vec4::new(1.0, 0.0, 0.0, 0.0),
            slope_edge: Vec4::new(0.55, 0.75, 0.12, 0.0),
            snow_fill_falloff: Vec4::new(0.25, 0.0, 0.0, 0.0),
            ice_shadow: {
                // #3C6D90, the ice.face.shadow token, deepened toward the
                // target's cerulean (hue 205, sat .58).
                let c = Color::srgb_u8(0x3c, 0x6d, 0x90).to_linear();
                Vec4::new(c.red, c.green, c.blue, 0.85)
            },
            rock_shadow_warm: {
                // #443827, the warm rock.shadow variant.
                let c = Color::srgb_u8(0x44, 0x38, 0x27).to_linear();
                Vec4::new(c.red, c.green, c.blue, 0.72)
            },
            snow_fill: {
                // #538CB1, the art bible's snow.shadow.open token.
                let c = Color::srgb_u8(0x53, 0x8c, 0xb1).to_linear();
                Vec4::new(c.red, c.green, c.blue, 0.4)
            },
            rock_lit: {
                // #A08153, the art bible's rock.lit token.
                let c = Color::srgb_u8(0xa0, 0x81, 0x53).to_linear();
                Vec4::new(c.red, c.green, c.blue, 0.85)
            },
            rock_strata: Vec4::new(0.27, 0.33, 1.0, 0.12),
            facet: Vec4::new(10.0, 0.4, 0.16, 0.38),
            crisp: Vec4::new(0.15, 0.45, 0.4, 0.32),
            strata: Vec4::new(5.5, 1.7, 0.9, 0.16),
            ground_var: Vec4::new(0.9, 0.66, 0.9, 0.05),
            ice_facet: Vec4::new(0.6, 0.1, 0.48, 0.14),
            ice_flat: Vec4::new(0.85, 0.3, 0.2, 0.45),
            ice_flat_tint: Vec4::new(0.42, 0.6, 0.78, 0.6),
            snow_rim: Vec4::new(1.3, 0.24, 0.9, 0.7),
            rock_shadow: {
                // #2E3E45, the art bible's rock.shadow token.
                let c = Color::srgb_u8(0x2e, 0x3e, 0x45).to_linear();
                Vec4::new(c.red, c.green, c.blue, 0.75)
            },
        };
        params.tint[LAYER_ROCK] = tint(0.16, 0.105, 0.045, 0.45);
        params.tint[LAYER_GRAVEL] = tint(0.23, 0.185, 0.11, 0.6);
        params.tint[LAYER_SNOW] = tint(0.6072, 0.736, 0.6808, 0.25);
        params.tint[LAYER_ICE] = tint(0.185, 0.48, 0.79, 0.22);
        params.tint[LAYER_WET] = tint(0.06, 0.06, 0.05, 0.7);
        params.tint[LAYER_MOSS] = tint(0.15, 0.118, 0.012, 0.9);
        params.tint[LAYER_VENT] = tint(0.195, 0.142, 0.048, 0.6);
        params.surface[LAYER_ROCK] = Vec4::new(26.0, 1.2, 0.85, 0.6);
        params.surface[LAYER_GRAVEL] = Vec4::new(6.0, 0.8, 1.0, 0.8);
        params.surface[LAYER_SNOW] = Vec4::new(18.0, 0.8, 1.5, 0.35);
        params.surface[LAYER_ICE] = Vec4::new(16.0, 0.2, 1.0, 0.5);
        params.surface[LAYER_WET] = Vec4::new(9.0, 0.6, 0.35, 0.5);
        params.surface[LAYER_MOSS] = Vec4::new(10.0, 0.8, 1.0, 0.9);
        params.surface[LAYER_VENT] = Vec4::new(12.0, 0.9, 0.9, 0.9);
        params
    }
}

impl TerrainParams {
    /// Keep the palette of the expedition across the whole relief, including
    /// the frozen horizon. The shader only shows a warm material where
    /// the existing, observation-filtered ground layers already allow it.
    pub(super) fn for_map(map: &crate::replay::MapData) -> Self {
        use super::iso_mass::{Landscape, landscape};
        let mut look = Self::default();
        match landscape(map) {
            Landscape::Original => {}
            Landscape::Bowl => {
                // The shallow basin exposes bands of clay through the snow.
                look.tint[LAYER_SNOW] = Vec4::new(0.48, 0.67, 0.77, 0.36);
                look.tint[LAYER_GRAVEL] = Vec4::new(0.22, 0.157, 0.091, 0.69);
                look.tint[LAYER_MOSS] = Vec4::new(0.115, 0.15, 0.038, 0.71);
                look.ice_flat = Vec4::new(0.38, 0.64, 0.43, 0.32);
                look.ice_flat_tint = Vec4::new(0.16, 0.47, 0.66, 0.71);
                look.ice_facet = Vec4::new(0.75, 0.17, 0.34, 0.095);
                look.snow_rim = Vec4::new(2.6, 0.37, 1.8, 0.8);
                look.drift = Vec4::new(0.32, 39.0, 0.0, 0.0);
                look.route = Vec4::new(0.84, 0.25, 0.78, 1.0);
                look.ground_var = Vec4::new(1., 0.7, 1., 0.18);
            }
            Landscape::Ridge => {
                // Wind-exposed cobalt ice and narrow, dark slate beds.
                look.tint[LAYER_SNOW] = Vec4::new(0.47, 0.65, 0.73, 0.31);
                look.ice_flat = Vec4::new(0.37, 0.58, 0.35, 0.28);
                look.ice_flat_tint = Vec4::new(0.19, 0.44, 0.74, 0.67);
                look.rock_lit = Vec4::new(0.14, 0.12, 0.11, 0.74);
                look.strata = Vec4::new(3.8, 1.2, 0.95, 0.21);
                look.drift.x = 0.32;
            }
            Landscape::Valley => {
                // Pale mineral deposits along the exposed melt channels.
                look.tint[LAYER_GRAVEL] = Vec4::new(0.32, 0.25, 0.16, 0.75);
                look.tint[LAYER_WET] = Vec4::new(0.043, 0.095, 0.105, 0.78);
                look.ice_flat_tint = Vec4::new(0.27, 0.54, 0.65, 0.63);
                look.ice_flat.x = 0.59;
                look.snow_rim = Vec4::new(2.4, 0.34, 1.5, 0.59);
            }
            Landscape::Sheltered => {
                // The deeper soil on the lee side holds larger lichen mats.
                look.tint[LAYER_MOSS] = Vec4::new(0.18, 0.21, 0.042, 0.69);
                look.tint[LAYER_VENT] = Vec4::new(0.17, 0.14, 0.053, 0.73);
                look.surface[LAYER_MOSS].x = 15.0;
                look.ground_var.z = 1.0;
                look.ambient_b.y = 0.39;
                look.drift.x = 0.16;
            }
            Landscape::Exposed => {
                // Ochre scree, rusty sediment and black basalt in the west.
                look.tint[LAYER_ROCK] = Vec4::new(0.10, 0.068, 0.049, 0.54);
                look.rock_lit = Vec4::new(0.27, 0.15, 0.084, 0.74);
                look.tint[LAYER_GRAVEL] = Vec4::new(0.24, 0.14, 0.082, 0.72);
                look.tint[LAYER_VENT] = Vec4::new(0.18, 0.094, 0.039, 0.68);
                look.strata = Vec4::new(7.1, 2.45, 0.9, 0.18);
                look.vent_crack.y = 0.71;
                look.vent_glow.w = 3.25;
                look.ground_var.z = 0.49;
            }
        }
        if super::basin::matches(map) {
            // Open snow fills this view, and the warm key turns it cream.
            // The flutes turn with the slope, so across this map they
            // close into rings like a fingerprint.
            look.drift = Vec4::new(0.0, look.drift.y, 0.95, 1.6);
        }
        look
    }
}

#[derive(Asset, AsBindGroup, Reflect, Debug, Clone)]
pub struct ThermalExtension {
    #[texture(100, dimension = "2d_array")]
    #[sampler(101)]
    pub layers_albedo: Handle<Image>,
    #[texture(102, dimension = "2d_array")]
    #[sampler(103)]
    pub layers_normal: Handle<Image>,
    #[texture(104)]
    #[sampler(105)]
    pub macro_noise: Handle<Image>,
    #[texture(106)]
    #[sampler(107)]
    pub route_distance: Handle<Image>,
    #[texture(108)]
    #[sampler(109)]
    pub coastal_face: Handle<Image>,
    /// One uniform block: WebGL2 allows only 12 per fragment shader and
    /// the view bindings already use most of them.
    #[uniform(110)]
    pub uniform: TerrainUniform,
}

#[derive(Clone, Copy, Debug, Default, Reflect, ShaderType)]
pub struct TerrainUniform {
    pub look: TerrainParams,
    pub site: TerrainSite,
}

/// World data the material needs, set by `iso_world`, not look values.
#[derive(Clone, Copy, Debug, Default, Reflect, ShaderType)]
pub struct TerrainSite {
    /// Ember origin and unit vector toward Cinder in the public map plane.
    pub coastal_axis: Vec4,
    /// Outboard side vector, route length, and an availability bit.
    pub coastal_side: Vec4,
    /// Public terrain minimum and extent for route-distance sampling.
    pub route_rect: Vec4,
    /// x is 1 once the baked Rime field is visible to this view.
    pub field_enabled: Vec4,
    /// The vent mouths whose nodes are in current view: position (xy), 1 when the
    /// slot is used (z) and a per-mouth seed for its crack pattern (w).
    pub vent_mouths: [Vec4; VENT_MOUTHS],
}

/// Vent mouth slots in the terrain uniform (VENT_MOUTHS in the shader).
pub const VENT_MOUTHS: usize = 8;

/// The uniform's vent mouth slots for the given mouths (the first eight).
pub fn site_mouths(mouths: impl IntoIterator<Item = Vec2>) -> [Vec4; VENT_MOUTHS] {
    let mut slots = [Vec4::ZERO; VENT_MOUTHS];
    for (slot, at) in slots.iter_mut().zip(mouths) {
        *slot = Vec4::new(at.x, at.y, 1.0, (at.x * 0.37 + at.y * 0.71).sin() * 3.0);
    }
    slots
}

impl MaterialExtension for ThermalExtension {
    fn vertex_shader() -> ShaderRef {
        TERRAIN_SHADER.into()
    }

    fn fragment_shader() -> ShaderRef {
        TERRAIN_SHADER.into()
    }

    fn specialize(
        _pipeline: &MaterialExtensionPipeline,
        descriptor: &mut RenderPipelineDescriptor,
        layout: &MeshVertexBufferLayoutRef,
        _key: MaterialExtensionKey<Self>,
    ) -> Result<(), SpecializedMeshPipelineError> {
        // Only the main pass runs the terrain vertex shader. Shadow and depth
        // prepasses keep Bevy's own vertex stage and its buffer layout.
        if descriptor.vertex.shader != TERRAIN_SHADER {
            return Ok(());
        }
        let vertex_layout = layout.0.get_layout(&[
            Mesh::ATTRIBUTE_POSITION.at_shader_location(0),
            Mesh::ATTRIBUTE_NORMAL.at_shader_location(1),
            Mesh::ATTRIBUTE_COLOR.at_shader_location(5),
            ATTRIBUTE_SPLAT_A.at_shader_location(8),
            ATTRIBUTE_SPLAT_B.at_shader_location(9),
        ])?;
        descriptor.vertex.buffers = vec![vertex_layout];
        Ok(())
    }
}

pub type ThermalTerrainMaterial = ExtendedMaterial<StandardMaterial, ThermalExtension>;

pub fn register(app: &mut App) {
    app.add_plugins(MaterialPlugin::<ThermalTerrainMaterial>::default());
    crate::asset_source::internal_shader(
        app,
        TERRAIN_SHADER,
        "src/art/iso_thermal_material.wesl",
        crate::asset_source::embed_str!("src/art/iso_thermal_material.wesl"),
    );
}

fn repeat_sampler() -> ImageSampler {
    let mut sampler = ImageSamplerDescriptor {
        mag_filter: ImageFilterMode::Linear,
        min_filter: ImageFilterMode::Linear,
        mipmap_filter: ImageFilterMode::Linear,
        anisotropy_clamp: 8,
        ..default()
    };
    sampler.set_address_mode(ImageAddressMode::Repeat);
    ImageSampler::Descriptor(sampler)
}

fn srgb_to_linear(value: u8) -> f32 {
    Color::srgb_u8(value, 0, 0).to_linear().red
}

fn linear_to_srgb(value: f32) -> u8 {
    (Color::LinearRgba(LinearRgba::new(value, 0.0, 0.0, 1.0))
        .to_srgba()
        .red
        .clamp(0.0, 1.0)
        * 255.0)
        .round() as u8
}

/// A full mip chain for one square RGBA8 tile. sRGB color channels average
/// in linear light; alpha and every channel of a linear image average
/// directly.
fn mip_chain(tile: &[u8], size: usize, srgb: bool) -> Vec<Vec<u8>> {
    let lut: Vec<f32> = (0..=255).map(srgb_to_linear).collect();
    let mut levels = vec![tile.to_vec()];
    let mut side = size;
    while side > 1 {
        let next = side / 2;
        let src = levels.last().expect("at least one level");
        let mut out = vec![0u8; next * next * 4];
        for y in 0..next {
            for x in 0..next {
                for c in 0..4 {
                    let texel =
                        |dx: usize, dy: usize| src[((y * 2 + dy) * side + x * 2 + dx) * 4 + c];
                    let samples = [texel(0, 0), texel(1, 0), texel(0, 1), texel(1, 1)];
                    out[(y * next + x) * 4 + c] = if srgb && c < 3 {
                        linear_to_srgb(samples.iter().map(|&s| lut[s as usize]).sum::<f32>() / 4.0)
                    } else {
                        (samples.iter().map(|&s| s as u32).sum::<u32>() as f32 / 4.0).round() as u8
                    };
                }
            }
        }
        levels.push(out);
        side = next;
    }
    levels
}

/// Decode a vertical strip of square tiles into a mipmapped 2D array.
fn layer_array(png: &[u8], srgb: bool) -> Image {
    let decoded = Image::from_buffer(
        png,
        ImageType::Extension("png"),
        CompressedImageFormats::NONE,
        srgb,
        ImageSampler::Default,
        RenderAssetUsages::RENDER_WORLD,
    )
    .expect("embedded terrain layer strip decodes");
    let format = if srgb {
        TextureFormat::Rgba8UnormSrgb
    } else {
        TextureFormat::Rgba8Unorm
    };
    assert_eq!(
        decoded.texture_descriptor.format, format,
        "terrain layer strips are RGBA8 PNGs"
    );
    let size = decoded.width() as usize;
    let layers = decoded.height() as usize / size;
    let pixels = decoded.data.as_ref().expect("decoded pixels");
    let mut data = Vec::new();
    let mut mip_count = 0;
    for layer in 0..layers {
        let tile = &pixels[layer * size * size * 4..(layer + 1) * size * size * 4];
        let chain = mip_chain(tile, size, srgb);
        mip_count = chain.len() as u32;
        for level in chain {
            data.extend_from_slice(&level);
        }
    }
    // `Image::new` checks the data against the base level only.
    let mut image = Image::new_uninit(
        Extent3d {
            width: size as u32,
            height: size as u32,
            depth_or_array_layers: layers as u32,
        },
        TextureDimension::D2,
        format,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.data = Some(data);
    image.texture_descriptor.mip_level_count = mip_count;
    image.data_order = TextureDataOrder::LayerMajor;
    image.texture_view_descriptor = Some(TextureViewDescriptor {
        dimension: Some(TextureViewDimension::D2Array),
        ..default()
    });
    image.sampler = repeat_sampler();
    image
}

/// A decoded square RGBA8 tile as a mipmapped, repeating 2D texture.
pub(crate) fn mipmapped_tile(decoded: &Image, srgb: bool) -> Image {
    let format = if srgb {
        TextureFormat::Rgba8UnormSrgb
    } else {
        TextureFormat::Rgba8Unorm
    };
    assert_eq!(
        decoded.texture_descriptor.format, format,
        "tiles are RGBA8 PNGs"
    );
    let size = decoded.width() as usize;
    assert_eq!(size, decoded.height() as usize, "tiles are square");
    let chain = mip_chain(decoded.data.as_ref().expect("decoded pixels"), size, srgb);
    let mip_count = chain.len() as u32;
    let mut image = Image::new_uninit(
        Extent3d {
            width: size as u32,
            height: size as u32,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        format,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.data = Some(chain.concat());
    image.texture_descriptor.mip_level_count = mip_count;
    image.sampler = repeat_sampler();
    image
}

/// Tileable value-noise octaves for breaking up layer repetition: four
/// independent channels at 4, 9, 17 and 31 cells per tile.
fn macro_noise() -> Image {
    const SIZE: usize = 256;
    let hash = |x: i32, y: i32, salt: u32| {
        let mut h = (x as u32).wrapping_mul(0x8da6_b343)
            ^ (y as u32).wrapping_mul(0xd816_3841)
            ^ salt.wrapping_mul(0xcb1a_b31f);
        h ^= h >> 13;
        h = h.wrapping_mul(0x5bd1_e995);
        h ^= h >> 15;
        (h & 0xffff) as f32 / 65535.0
    };
    let noise = |u: f32, v: f32, cells: i32, salt: u32| {
        let (x, y) = (u * cells as f32, v * cells as f32);
        let (x0, y0) = (x.floor() as i32, y.floor() as i32);
        let (fx, fy) = (x - x0 as f32, y - y0 as f32);
        let (sx, sy) = (fx * fx * (3.0 - 2.0 * fx), fy * fy * (3.0 - 2.0 * fy));
        let at = |dx: i32, dy: i32| hash((x0 + dx) % cells, (y0 + dy) % cells, salt);
        let top = at(0, 0) + (at(1, 0) - at(0, 0)) * sx;
        let bottom = at(0, 1) + (at(1, 1) - at(0, 1)) * sx;
        top + (bottom - top) * sy
    };
    let mut data = Vec::with_capacity(SIZE * SIZE * 4);
    for row in 0..SIZE {
        for col in 0..SIZE {
            let (u, v) = (col as f32 / SIZE as f32, row as f32 / SIZE as f32);
            for (channel, cells) in [4, 9, 17, 31].into_iter().enumerate() {
                let value = noise(u, v, cells, channel as u32 + 1) * 0.65
                    + noise(u, v, cells * 2, channel as u32 + 11) * 0.35;
                data.push((value.clamp(0.0, 1.0) * 255.0).round() as u8);
            }
        }
    }
    let chain = mip_chain(&data, SIZE, false);
    let mip_count = chain.len() as u32;
    let mut image = Image::new_uninit(
        Extent3d {
            width: SIZE as u32,
            height: SIZE as u32,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        TextureFormat::Rgba8Unorm,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.data = Some(chain.concat());
    image.texture_descriptor.mip_level_count = mip_count;
    image.sampler = repeat_sampler();
    image
}

/// The shared texture set for the terrain material.
pub struct TerrainTextures {
    pub layers_albedo: Handle<Image>,
    pub layers_normal: Handle<Image>,
    pub macro_noise: Handle<Image>,
}

pub fn terrain_textures(images: &mut Assets<Image>) -> TerrainTextures {
    TerrainTextures {
        layers_albedo: images.add(layer_array(layer_albedo_png(), true)),
        layers_normal: images.add(layer_array(layer_normal_png(), false)),
        macro_noise: images.add(macro_noise()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn layer_strips_hold_one_square_tile_per_layer_with_mips() {
        for (png, srgb) in [(layer_albedo_png(), true), (layer_normal_png(), false)] {
            let image = layer_array(png, srgb);
            let size = image.texture_descriptor.size;
            assert_eq!(size.depth_or_array_layers as usize, LAYER_COUNT);
            assert_eq!(size.width, size.height);
            let expected: usize = (0..image.texture_descriptor.mip_level_count)
                .map(|level| ((size.width >> level).max(1) as usize).pow(2) * 4)
                .sum::<usize>()
                * LAYER_COUNT;
            assert_eq!(image.data.as_ref().map(Vec::len), Some(expected));
        }
    }

    #[test]
    fn srgb_mips_average_in_linear_light() {
        let tile = [
            0u8, 0, 0, 255, 255, 255, 255, 255, 0, 0, 0, 255, 255, 255, 255, 255,
        ];
        let chain = mip_chain(&tile, 2, true);
        // Half black, half white is 0.5 in linear light, about 188 in sRGB.
        assert_eq!(chain[1][0], 188);
        assert_eq!(chain[1][3], 255);
    }
}
