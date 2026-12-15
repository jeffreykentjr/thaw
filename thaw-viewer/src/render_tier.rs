//! What the full tier adds to the look (`look.rs`) in first person:
//! screen-space ambient occlusion, contact shadows and Bevy's atmosphere.
//!
//! All three are first person only. Bevy 0.19's SSAO and contact shadows
//! reconstruct view space as a perspective projection (SSAO divides its
//! sample radius by view depth, and contact shadows march the depth buffer
//! with the perspective near plane), so on the orthographic map, follow and
//! seat cameras they draw nothing useful; those cameras keep the shadow
//! maps and the blob shadows. The atmosphere draws a sky, which only first
//! person sees.
//!
//! - SSAO needs compute and MSAA off: native only (Bevy does not run it on
//!   WebGPU), and first person then anti-aliases with SMAA.
//! - Contact shadows march the depth prepass toward the sun: native and
//!   WebGPU.
//! - The atmosphere (Hillaire's LUTs, compute): native and WebGPU. It draws
//!   only the sky. The map spans a few meters of its air
//!   (`world_per_meter`), so its own haze on the ground is nil, and the
//!   look's aerial fog stays the haze, in `fog_color`, the atmosphere's
//!   horizon color away from the sun, so the far ground meets the sky.
//!   The red dwarf's disk, its copper aureole and the cirrus are the hand
//!   drawn sky's (`look::ego_sky_features_cubemap`), added over it. Bevy
//!   dims every directional light on the ground by the air's transmittance
//!   toward it; `through_air` raises the light's color by the same
//!   amount, so the ground is lit as on the other tiers.
//!
//! Everything here is added on entering first person and taken off on
//! leaving it (the art camera is one entity in every mode), so the other
//! cameras draw exactly as without the tier;
//! `tools/viewer/ego_toggle_check.py` checks it.
//!
//! The WebGL2 tier keeps the hand drawn sky cubemap and none of these.
//! Only presentation: nothing here reads replay or seat state.

use bevy::core_pipeline::Skybox;
use bevy::core_pipeline::prepass::{DepthPrepass, NormalPrepass};
use bevy::light::atmosphere::{Falloff, PhaseFunction, ScatteringMedium, ScatteringTerm};
use bevy::light::{Atmosphere, SunDisk};
use bevy::pbr::resources::{
    AtmosphereBuffer, AtmosphereTextures, AtmosphereTransformsOffset, GpuAtmosphere,
};
use bevy::pbr::{
    AtmosphereSettings, ContactShadows, ExtractedAtmosphere, GpuAtmosphereSettings,
    ScreenSpaceAmbientOcclusion, ScreenSpaceAmbientOcclusionQualityLevel,
};
use bevy::prelude::*;
use bevy::render::uniform::DynamicUniformIndex;
use bevy::render::{Render, RenderApp, RenderSystems};
use serde::Deserialize;

use crate::camera::{CameraRig, IsoCamera};
use crate::look::{Hex, LookConfig, Quality, Sun};

/// The tier features' values (`look.tier` in `assets/look.ron`); the
/// presets say which ones a renderer draws.
#[derive(Deserialize, Clone, Debug, PartialEq, Default)]
#[serde(default)]
pub struct TierLook {
    pub ssao: SsaoLook,
    pub contact_shadows: ContactShadowLook,
    pub atmosphere: AtmosphereLook,
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
#[serde(default)]
pub struct SsaoLook {
    /// Low, Medium, High or Ultra.
    pub quality: String,
    /// How thick, in world units, the occluder in front of a sample is
    /// taken to be.
    pub thickness: f32,
}

impl Default for SsaoLook {
    fn default() -> Self {
        SsaoLook {
            quality: "High".into(),
            thickness: 0.25,
        }
    }
}

#[derive(Deserialize, Clone, Debug, PartialEq)]
#[serde(default)]
pub struct ContactShadowLook {
    /// Depth samples along the ray toward the sun.
    pub steps: u32,
    /// The thickness a depth sample is taken to have (Bevy's scaled
    /// linear depth).
    pub thickness: f32,
    /// The ray's length, world units.
    pub length: f32,
}

impl Default for ContactShadowLook {
    fn default() -> Self {
        ContactShadowLook {
            steps: 16,
            thickness: 0.1,
            length: 0.3,
        }
    }
}

/// The air of the red dwarf's world: a gas that scatters blue most and a
/// fine copper dust low down that scatters forward round the sun.
/// Densities are per megameter (1e-6 per meter of the atmosphere).
#[derive(Deserialize, Clone, Debug, PartialEq)]
#[serde(default)]
pub struct AtmosphereLook {
    /// World units per meter of the atmosphere.
    pub world_per_meter: f32,
    pub planet_radius_km: f32,
    pub height_km: f32,
    /// The ground's average color, for light scattered more than once.
    pub ground_albedo: Hex,
    pub gas_scattering: (f32, f32, f32),
    pub gas_absorption: (f32, f32, f32),
    /// The gas's scale height, km.
    pub gas_scale_km: f32,
    pub dust_scattering: (f32, f32, f32),
    pub dust_absorption: (f32, f32, f32),
    pub dust_scale_km: f32,
    /// The dust's forward scattering, 0 (even) to 1.
    pub dust_asymmetry: f32,
    /// The red dwarf's disk over the hand drawn sky's brightness: the
    /// atmosphere's dust glows round it and would wash it out.
    pub disk_gain: f32,
    /// The aerial fog's color under this sky, in place of the first-person
    /// fog color: the atmosphere's horizon away from the sun.
    pub fog_color: Option<Hex>,
}

impl Default for AtmosphereLook {
    fn default() -> Self {
        AtmosphereLook {
            world_per_meter: 100.0,
            planet_radius_km: 6360.0,
            height_km: 60.0,
            ground_albedo: Hex("#8a8f94".into()),
            gas_scattering: (5.802, 13.558, 33.1),
            gas_absorption: (0.0, 0.0, 0.0),
            gas_scale_km: 8.0,
            dust_scattering: (3.0, 2.4, 1.8),
            dust_absorption: (0.4, 1.2, 2.4),
            dust_scale_km: 1.2,
            dust_asymmetry: 0.8,
            disk_gain: 1.0,
            fog_color: None,
        }
    }
}

fn vec3((x, y, z): (f32, f32, f32)) -> Vec3 {
    Vec3::new(x, y, z) * 1e-6
}

impl AtmosphereLook {
    fn terms(&self) -> [ScatteringTerm; 2] {
        let h = self.height_km.max(1e-3);
        [
            ScatteringTerm {
                absorption: vec3(self.gas_absorption),
                scattering: vec3(self.gas_scattering),
                falloff: Falloff::Exponential {
                    scale: self.gas_scale_km / h,
                },
                phase: PhaseFunction::Rayleigh,
            },
            ScatteringTerm {
                absorption: vec3(self.dust_absorption),
                scattering: vec3(self.dust_scattering),
                falloff: Falloff::Exponential {
                    scale: self.dust_scale_km / h,
                },
                phase: PhaseFunction::Mie {
                    asymmetry: self.dust_asymmetry,
                },
            },
        ]
    }

    fn medium(&self) -> ScatteringMedium {
        ScatteringMedium::new(256, 256, self.terms()).with_label("thaw_red_dwarf_air")
    }

    fn atmosphere(&self, medium: Handle<ScatteringMedium>) -> Atmosphere {
        let inner = self.planet_radius_km * 1000.0;
        Atmosphere {
            inner_radius: inner,
            outer_radius: inner + self.height_km * 1000.0,
            ground_albedo: self.ground_albedo.color().to_linear().to_vec3(),
            medium,
        }
    }

    /// The planet's center below the map, at the atmosphere's scale.
    fn transform(&self) -> Transform {
        let s = self.world_per_meter;
        Transform::from_translation(-Vec3::Y * self.planet_radius_km * 1000.0 * s)
            .with_scale(Vec3::splat(s))
    }

    /// The air's transmittance from the ground up toward a light at
    /// `elevation_deg`, per channel: the integral Bevy's transmittance LUT
    /// holds, for the same medium.
    pub fn transmittance(&self, elevation_deg: f32) -> Vec3 {
        let inner = self.planet_radius_km * 1000.0;
        let height = self.height_km * 1000.0;
        let outer = inner + height;
        let mu = elevation_deg.to_radians().sin().max(0.0);
        // Distance from the ground to the top of the air along the ray.
        let t_max = -inner * mu + (inner * inner * (mu * mu - 1.0) + outer * outer).sqrt();
        let terms = self.terms();
        let steps = 400;
        let dt = t_max / steps as f32;
        let mut depth = Vec3::ZERO;
        for i in 0..steps {
            let t = (i as f32 + 0.5) * dt;
            let r = (inner * inner + t * t + 2.0 * inner * t * mu).sqrt();
            let p = 1.0 - ((r - inner) / height).clamp(0.0, 1.0);
            for term in &terms {
                depth += (term.absorption + term.scattering) * term.falloff.sample(p) * dt;
            }
        }
        Vec3::new((-depth.x).exp(), (-depth.y).exp(), (-depth.z).exp())
    }

    /// The gain that carries the hand drawn sky's features through this
    /// air, at evenly spaced sines of elevation from the horizon to the
    /// zenith: one over the transmittance, held to `FEATURE_LIFT_MAX` so
    /// the thick air at the horizon does not turn faint haze into glare.
    pub fn feature_lift(&self) -> Vec<Vec3> {
        const STEPS: usize = 24;
        (0..=STEPS)
            .map(|i| {
                let elevation = (i as f32 / STEPS as f32).asin().to_degrees();
                let t = self.transmittance(elevation).max(Vec3::splat(1e-3));
                (Vec3::ONE / t).min(Vec3::splat(FEATURE_LIFT_MAX))
            })
            .collect()
    }
}

/// The most the sky's features are raised to show through the air.
const FEATURE_LIFT_MAX: f32 = 5.0;

/// Native only: Bevy does not run SSAO on WebGPU.
fn ssao_supported() -> bool {
    cfg!(not(target_arch = "wasm32"))
}

/// Whether this renderer draws SSAO in this view.
pub fn ssao(q: &Quality, ego: bool) -> bool {
    q.ssao && ego && ssao_supported()
}

/// Whether the sun casts contact shadows in this view.
pub fn contact_shadows(q: &Quality, ego: bool) -> bool {
    q.contact_shadows && ego
}

/// Whether Bevy's atmosphere runs on this renderer: its plugin loads only
/// with compute shaders, storage textures and `Rgba16Float` storage, and
/// skips itself with a warning otherwise. Set when the app finishes
/// building; false until then and in apps without a renderer.
#[derive(Resource, Clone, Copy, Debug, Default, PartialEq)]
pub struct AirSupport(pub bool);

/// Whether the atmosphere draws the sky in this view. A preset that asks
/// for it on a renderer that cannot run it draws the hand drawn sky, with
/// the light and haze that go with it.
pub fn atmosphere(q: &Quality, air: AirSupport, ego: bool) -> bool {
    q.atmosphere && air.0 && ego
}

/// The most a light is raised to pass through the air. The stock sun at 35
/// degrees needs about 2.4; a sun near the horizon would need twenty times
/// and more in the blue, which blew lit snow out to white and turned
/// materials that skip the air's dimming violet. Past the cap the low sun
/// simply arrives dimmer and redder, as a low sun does.
pub const THROUGH_AIR_MAX: f32 = 3.0;

/// A directional light's color, raised by the air's transmittance toward
/// it, so it lights the ground as it does without the atmosphere (up to
/// `THROUGH_AIR_MAX`, the color balance kept).
pub fn through_air(
    look: &LookConfig,
    air: AirSupport,
    ego: bool,
    color: Color,
    elevation_deg: f32,
) -> Color {
    if !atmosphere(&look.quality, air, ego) {
        return color;
    }
    let t = look
        .look
        .tier
        .atmosphere
        .transmittance(elevation_deg)
        .max(Vec3::splat(1e-3));
    let gain = Vec3::ONE / t;
    let gain = gain * (THROUGH_AIR_MAX / gain.max_element()).min(1.0);
    let c = color.to_linear();
    Color::linear_rgb(c.red * gain.x, c.green * gain.y, c.blue * gain.z)
}

/// The first-person fog color under the atmosphere, if it has its own.
pub fn fog_color(look: &LookConfig, air: AirSupport) -> Option<&Hex> {
    if !(look.quality.atmosphere && air.0) {
        return None;
    }
    look.look.tier.atmosphere.fog_color.as_ref()
}

pub struct RenderTierPlugin;

impl Plugin for RenderTierPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<AirSupport>();
        app.add_systems(PostUpdate, apply_light_tier);
        if let Some(render_app) = app.get_sub_app_mut(RenderApp) {
            render_app.add_systems(
                Render,
                drop_stale_atmosphere
                    .after(RenderSystems::ExtractCommands)
                    .before(RenderSystems::PrepareResources),
            );
        }
    }

    fn finish(&self, app: &mut App) {
        let supported = Self::air_support(app);
        app.insert_resource(AirSupport(supported));
    }
}

impl RenderTierPlugin {
    /// Bevy's own test in `AtmospherePlugin::finish`, which has run by now
    /// (the default plugins finish before this one).
    fn air_support(app: &App) -> bool {
        use bevy::render::render_resource::{DownlevelFlags, TextureFormat, TextureUsages};
        use bevy::render::renderer::{RenderAdapter, RenderDevice};
        let Some(render_app) = app.get_sub_app(RenderApp) else {
            return false;
        };
        let world = render_app.world();
        let (Some(adapter), Some(device)) = (
            world.get_resource::<RenderAdapter>(),
            world.get_resource::<RenderDevice>(),
        ) else {
            return false;
        };
        adapter
            .get_downlevel_capabilities()
            .flags
            .contains(DownlevelFlags::COMPUTE_SHADERS)
            && adapter
                .get_texture_format_features(TextureFormat::Rgba16Float)
                .allowed_usages
                .contains(TextureUsages::STORAGE_BINDING)
            && device.limits().max_storage_textures_per_shader_stage > 0
    }
}

/// The engine removes stale atmosphere state during extraction in 0.20.
/// Run after those commands apply and also retire each view's atmosphere
/// buffer, which is now a camera component. Never touch another camera's
/// buffer or an atmosphere shared by active views.
#[allow(clippy::type_complexity)]
fn drop_stale_atmosphere(
    mut commands: Commands,
    stale: Query<
        Entity,
        (
            Without<GpuAtmosphereSettings>,
            Or<(
                With<ExtractedAtmosphere>,
                With<DynamicUniformIndex<GpuAtmosphereSettings>>,
                With<AtmosphereTextures>,
                With<AtmosphereBuffer>,
            )>,
        ),
    >,
) {
    for entity in &stale {
        commands.entity(entity).remove::<(
            ExtractedAtmosphere,
            GpuAtmosphere,
            DynamicUniformIndex<GpuAtmosphere>,
            DynamicUniformIndex<GpuAtmosphereSettings>,
            AtmosphereTextures,
            AtmosphereTransformsOffset,
            AtmosphereBuffer,
        )>();
    }
}

/// The atmosphere's entity and its medium.
#[derive(Component)]
pub struct Air;

fn helmet_features(l: &crate::look::Look) -> Image {
    let t = &l.tier;
    let lift = t.atmosphere.feature_lift();
    crate::look::ego_sky_features_cubemap(
        l,
        &l.camera.ego(),
        crate::look::EGO_SKY_SIZE,
        t.atmosphere.disk_gain,
        |sin| {
            let at = sin.clamp(0.0, 1.0) * (lift.len() - 1) as f32;
            let i = (at as usize).min(lift.len() - 2);
            lift[i].lerp(lift[i + 1], at - i as f32)
        },
    )
}

/// Set the tier's features on the art camera, on the first frame and
/// whenever the look or the view changes (after `look::apply_camera_look`,
/// whose sky it replaces under the atmosphere).
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn apply_render_tier(
    mut commands: Commands,
    look: Res<LookConfig>,
    air_support: Res<AirSupport>,
    rig: Res<CameraRig>,
    mut images: ResMut<Assets<Image>>,
    mut media: ResMut<Assets<ScatteringMedium>>,
    cameras: Query<(Entity, Option<&Skybox>), With<IsoCamera>>,
    added: Query<(), Added<IsoCamera>>,
    mut air: Query<(Entity, &mut Atmosphere, &mut Transform), With<Air>>,
    local: Option<Res<crate::playback::LocalTickFraction>>,
    mut sky: Local<crate::look::SkyCache>,
    mut was_ego: Local<Option<bool>>,
    // Held across leaving first person: the render world can still read
    // the medium the frame the atmosphere goes.
    mut medium: Local<Option<Handle<ScatteringMedium>>>,
) {
    let changed = look.is_changed() || air_support.is_changed();
    sky.prepare(
        &look.look,
        changed,
        local.is_some() && atmosphere(&look.quality, *air_support, true),
        helmet_features,
        &mut images,
    );
    let ego = rig.mode.is_ego();
    if cameras.is_empty() || (!changed && added.is_empty() && *was_ego == Some(ego)) {
        return;
    }
    *was_ego = Some(ego);
    let q = &look.quality;
    let t = &look.look.tier;
    let atmosphere = atmosphere(q, *air_support, ego);
    // The atmosphere exists only in first person: while any `Atmosphere`
    // entity does, Bevy keeps the extracted atmosphere on every camera that
    // ever had `AtmosphereSettings` and dims its directional lights.
    if atmosphere {
        let a = &t.atmosphere;
        let handle = match medium.as_ref() {
            Some(h) => {
                if let Some(mut m) = media.get_mut(h) {
                    *m = a.medium();
                }
                h.clone()
            }
            None => medium.insert(media.add(a.medium())).clone(),
        };
        match air.single_mut() {
            Ok((_, mut atmo, mut transform)) => {
                *atmo = a.atmosphere(handle);
                *transform = a.transform();
            }
            Err(_) => {
                commands.spawn((Air, a.atmosphere(handle), a.transform()));
            }
        }
    } else {
        for (entity, ..) in &air {
            commands.entity(entity).despawn();
        }
    }
    let features = atmosphere.then(|| sky.image(&look.look, helmet_features, &mut images));
    for (camera, skybox) in &cameras {
        let mut e = commands.entity(camera);
        if ssao(q, ego) {
            e.insert(ScreenSpaceAmbientOcclusion {
                quality_level: ssao_quality(&t.ssao.quality),
                constant_object_thickness: t.ssao.thickness,
                ..default()
            });
        } else {
            e.remove::<ScreenSpaceAmbientOcclusion>();
        }
        if contact_shadows(q, ego) {
            let c = &t.contact_shadows;
            e.insert(ContactShadows {
                linear_steps: c.steps,
                thickness: c.thickness,
                length: c.length,
            });
        } else {
            e.remove::<ContactShadows>();
        }
        if atmosphere {
            e.insert(AtmosphereSettings {
                // The dust's scale height is a hundredth of the air's: the
                // default 40 samples step over it and pass the sun through
                // the dust, which would leave the ground brighter than
                // `through_air` expects.
                transmittance_lut_samples: 256,
                ..default()
            });
            if let (Some(sky), Some(image)) = (skybox, &features) {
                e.insert(Skybox {
                    image: Some(image.clone()),
                    ..sky.clone()
                });
            }
        } else {
            e.remove::<AtmosphereSettings>();
        }
        // SSAO and contact shadows require the prepasses and removing them
        // leaves those behind; no other camera uses a prepass.
        if !ssao(q, ego) && !contact_shadows(q, ego) {
            e.remove::<(DepthPrepass, NormalPrepass)>();
        }
    }
}

/// The lights' part, every frame (the lights spawn after the camera): the
/// sun casts contact shadows in first person, and under the atmosphere no
/// light draws Bevy's sun disk (the hand drawn sky has the red dwarf).
#[allow(clippy::type_complexity)]
fn apply_light_tier(
    mut commands: Commands,
    look: Res<LookConfig>,
    air_support: Res<AirSupport>,
    rig: Res<CameraRig>,
    mut lights: Query<(Entity, &mut DirectionalLight, Has<Sun>, Has<SunDisk>)>,
) {
    let q = &look.quality;
    let ego = rig.mode.is_ego();
    let contact = contact_shadows(q, ego);
    let air = atmosphere(q, *air_support, ego);
    for (entity, mut light, sun, disk) in &mut lights {
        if light.contact_shadows_enabled != (contact && sun) {
            light.contact_shadows_enabled = contact && sun;
        }
        if air && !disk {
            commands.entity(entity).insert(SunDisk::OFF);
        } else if !air && disk {
            commands.entity(entity).remove::<SunDisk>();
        }
    }
}

fn ssao_quality(name: &str) -> ScreenSpaceAmbientOcclusionQualityLevel {
    match name {
        "Low" => ScreenSpaceAmbientOcclusionQualityLevel::Low,
        "Medium" => ScreenSpaceAmbientOcclusionQualityLevel::Medium,
        "Ultra" => ScreenSpaceAmbientOcclusionQualityLevel::Ultra,
        _ => ScreenSpaceAmbientOcclusionQualityLevel::High,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_air_lets_most_sunlight_through_and_reddens_it() {
        let a = AtmosphereLook::default();
        let high = a.transmittance(90.0);
        let low = a.transmittance(10.0);
        for t in [high, low] {
            assert!(t.max_element() <= 1.0 && t.min_element() > 0.0, "{t}");
            // Blue is scattered out more than red.
            assert!(t.z < t.x, "{t}");
        }
        assert!(low.z < high.z);
    }

    #[test]
    fn through_air_undoes_the_transmittance_only_with_the_atmosphere() {
        let mut look = crate::look::parse(crate::look::EMBEDDED, "full").unwrap();
        look.quality.atmosphere = true;
        let white = Color::WHITE;
        let (on, off) = (AirSupport(true), AirSupport(false));
        assert_eq!(through_air(&look, on, false, white, 35.0), white);
        let raised = through_air(&look, on, true, white, 35.0).to_linear();
        let t = look.look.tier.atmosphere.transmittance(35.0);
        assert!((raised.blue * t.z - 1.0).abs() < 1e-4);
        // A sun at the horizon is not raised without bound.
        let low = through_air(&look, on, true, white, 3.0).to_linear();
        let most = low.red.max(low.green).max(low.blue);
        assert!((most - THROUGH_AIR_MAX).abs() < 1e-3, "{most}");
        // A renderer without the atmosphere lights the ground as before.
        assert_eq!(through_air(&look, off, true, white, 35.0), white);
        look.quality.atmosphere = false;
        assert_eq!(through_air(&look, on, true, white, 35.0), white);
    }

    #[test]
    fn webgl2_draws_none_of_the_tier_features() {
        let web = crate::look::parse(crate::look::EMBEDDED, "webgl2").unwrap();
        let q = &web.quality;
        assert!(!q.ssao && !q.contact_shadows && !q.atmosphere);
        assert!(!ssao(q, true) && !atmosphere(q, AirSupport(true), true));
    }

    #[test]
    fn the_full_tier_draws_them_in_first_person_only() {
        let full = crate::look::parse(crate::look::EMBEDDED, "full").unwrap();
        let q = &full.quality;
        assert!(q.contact_shadows && q.atmosphere);
        let air = AirSupport(true);
        assert!(atmosphere(q, air, true) && !atmosphere(q, air, false));
        assert!(!atmosphere(q, AirSupport(false), true));
        assert!(contact_shadows(q, true) && !contact_shadows(q, false));
        assert_eq!(ssao(q, true), cfg!(not(target_arch = "wasm32")));
        assert!(!ssao(q, false));
    }

    /// The look and tier systems on a bare camera and sun, in `mode`, on a
    /// renderer that runs the atmosphere.
    fn app(mode_ego: bool) -> (App, Entity, Entity) {
        let look = crate::look::parse(crate::look::EMBEDDED, "full").unwrap();
        app_with(look, AirSupport(true), mode_ego)
    }

    fn app_with(look: LookConfig, air: AirSupport, mode_ego: bool) -> (App, Entity, Entity) {
        let mut app = App::new();
        let mut rig = CameraRig::default();
        if mode_ego {
            rig.toggle_ego();
        }
        app.insert_resource(look)
            .insert_resource(air)
            .insert_resource(rig)
            .insert_resource(Assets::<Image>::default())
            .insert_resource(Assets::<ScatteringMedium>::default())
            .add_systems(
                Update,
                (
                    crate::look::apply_camera_look,
                    apply_render_tier,
                    apply_light_tier,
                )
                    .chain(),
            );
        let camera = app.world_mut().spawn((IsoCamera, Msaa::Sample4)).id();
        let sun = app
            .world_mut()
            .spawn((Sun, DirectionalLight::default()))
            .id();
        (app, camera, sun)
    }

    /// Everything first person adds to the camera, the lights and the world.
    fn tier_left(app: &mut App, camera: Entity, sun: Entity) -> Vec<&'static str> {
        let w = app.world_mut();
        let e = w.entity(camera);
        let mut left = Vec::new();
        for (name, has) in [
            ("atmosphere settings", e.contains::<AtmosphereSettings>()),
            ("ssao", e.contains::<ScreenSpaceAmbientOcclusion>()),
            ("contact shadows", e.contains::<ContactShadows>()),
            ("depth prepass", e.contains::<DepthPrepass>()),
            ("normal prepass", e.contains::<NormalPrepass>()),
            ("skybox", e.contains::<Skybox>()),
            ("smaa", e.contains::<bevy::anti_alias::smaa::Smaa>()),
            ("msaa off", e.get::<Msaa>() != Some(&Msaa::Sample4)),
            ("sun disk", w.entity(sun).contains::<SunDisk>()),
            (
                "sun contact shadows",
                w.entity(sun)
                    .get::<DirectionalLight>()
                    .is_some_and(|l| l.contact_shadows_enabled),
            ),
        ] {
            if has {
                left.push(name);
            }
        }
        if w.query::<&Atmosphere>().iter(w).next().is_some() {
            left.push("atmosphere");
        }
        left
    }

    #[test]
    fn leaving_first_person_leaves_nothing_of_the_tier_behind() {
        let (mut app, camera, sun) = app(true);
        app.update();
        let textures = |app: &App| {
            let camera = app.world().entity(camera);
            (
                camera.get::<Skybox>().unwrap().image.as_ref().unwrap().id(),
                camera
                    .get::<bevy::light::EnvironmentMapLight>()
                    .unwrap()
                    .specular_map
                    .id(),
            )
        };
        let first = textures(&app);
        let on = tier_left(&mut app, camera, sun);
        for want in [
            "atmosphere settings",
            "contact shadows",
            "depth prepass",
            "skybox",
            "sun disk",
            "sun contact shadows",
            "atmosphere",
        ] {
            assert!(on.contains(&want), "{want} missing in first person: {on:?}");
        }
        // Native SSAO turns MSAA off and SMAA on.
        if cfg!(not(target_arch = "wasm32")) {
            for want in ["ssao", "normal prepass", "smaa", "msaa off"] {
                assert!(on.contains(&want), "{want} missing in first person: {on:?}");
            }
        }
        app.world_mut().resource_mut::<CameraRig>().toggle_ego();
        app.update();
        assert_eq!(tier_left(&mut app, camera, sun), Vec::<&str>::new());
        app.world_mut().resource_mut::<CameraRig>().toggle_ego();
        app.update();
        assert_eq!(textures(&app), first);
    }

    #[test]
    fn the_other_cameras_never_get_the_tier() {
        let (mut app, camera, sun) = app(false);
        app.update();
        app.update();
        assert_eq!(tier_left(&mut app, camera, sun), Vec::<&str>::new());
    }

    /// The first-person camera's components and its sky's pixels, after
    /// the look and tier systems ran.
    fn first_person(look: LookConfig, air: AirSupport) -> (Vec<&'static str>, Option<Vec<u8>>) {
        let (mut app, camera, sun) = app_with(look, air, true);
        app.update();
        let left = tier_left(&mut app, camera, sun);
        let w = app.world();
        let sky = w.entity(camera).get::<Skybox>().and_then(|s| {
            let image = s.image.as_ref()?;
            w.resource::<Assets<Image>>().get(image)?.data.clone()
        });
        (left, sky)
    }

    #[test]
    fn a_renderer_without_the_atmosphere_draws_the_hand_drawn_sky() {
        let full = crate::look::parse(crate::look::EMBEDDED, "full").unwrap();
        assert!(full.quality.atmosphere);
        let mut cubemap = full.clone();
        cubemap.quality.atmosphere = false;
        // The preset asks for the atmosphere, the renderer cannot run it.
        let (left, sky) = first_person(full.clone(), AirSupport(false));
        let (want_left, want_sky) = first_person(cubemap, AirSupport(true));
        assert!(!left.contains(&"atmosphere") && !left.contains(&"sun disk"));
        assert!(!left.contains(&"atmosphere settings"), "{left:?}");
        assert_eq!(left, want_left);
        assert!(sky.is_some());
        assert!(sky == want_sky, "the skybox is not the hand drawn sky");
        // Its light and haze are the cubemap path's.
        let white = Color::WHITE;
        assert_eq!(
            through_air(&full, AirSupport(false), true, white, 35.0),
            white
        );
        assert_eq!(fog_color(&full, AirSupport(false)), None);
        assert!(fog_color(&full, AirSupport(true)).is_some());
    }

    #[test]
    fn atmosphere_extraction_selects_and_cleans_each_camera_independently() {
        use bevy::ecs::system::RunSystemOnce;
        use bevy::render::{MainWorld, sync_world::RenderEntity};
        let mut render = World::new();
        let first = render.spawn_empty().id();
        let second = render.spawn_empty().id();
        let mut main = MainWorld::default();
        let atmosphere = || AtmosphereLook::default().atmosphere(Handle::default());
        // Atmosphere's on-add hook places an identity transform below the
        // origin. An explicit nonidentity center isolates nearest selection.
        main.spawn((atmosphere(), GlobalTransform::from_translation(Vec3::Y)));
        main.spawn((
            atmosphere(),
            GlobalTransform::from_translation(Vec3::X * 100.0),
        ));
        let first_camera = main
            .spawn((
                Camera3d::default(),
                AtmosphereSettings::default(),
                GlobalTransform::default(),
                RenderEntity::from(first),
            ))
            .id();
        let second_camera = main
            .spawn((
                Camera3d::default(),
                AtmosphereSettings::default(),
                GlobalTransform::from_translation(Vec3::X * 100.0),
                RenderEntity::from(second),
            ))
            .id();
        assert_eq!(
            main.get::<GlobalTransform>(first_camera)
                .unwrap()
                .translation(),
            Vec3::ZERO
        );
        assert_eq!(
            main.get::<GlobalTransform>(second_camera)
                .unwrap()
                .translation(),
            Vec3::X * 100.0
        );
        assert_eq!(main.get::<RenderEntity>(first_camera).unwrap().id(), first);
        assert_eq!(
            main.get::<RenderEntity>(second_camera).unwrap().id(),
            second
        );
        render.insert_resource(main);
        render
            .run_system_once(bevy::pbr::extract_atmosphere)
            .unwrap();
        assert_eq!(
            render
                .get::<ExtractedAtmosphere>(first)
                .unwrap()
                .world_to_atmosphere,
            Mat4::from_translation(-Vec3::Y)
        );
        assert_eq!(
            render
                .get::<ExtractedAtmosphere>(second)
                .unwrap()
                .world_to_atmosphere,
            Mat4::from_translation(Vec3::X * -100.0)
        );
        render
            .resource_mut::<MainWorld>()
            .entity_mut(first_camera)
            .remove::<AtmosphereSettings>();
        render
            .run_system_once(bevy::pbr::extract_atmosphere)
            .unwrap();
        render.run_system_once(drop_stale_atmosphere).unwrap();
        assert!(!render.entity(first).contains::<ExtractedAtmosphere>());
        assert!(render.entity(second).contains::<ExtractedAtmosphere>());
        render
            .resource_mut::<MainWorld>()
            .entity_mut(second_camera)
            .remove::<AtmosphereSettings>();
        render
            .run_system_once(bevy::pbr::extract_atmosphere)
            .unwrap();
        assert!(!render.entity(second).contains::<ExtractedAtmosphere>());
    }

    #[test]
    fn stale_atmosphere_state_comes_off_a_view_without_settings() {
        use bevy::ecs::system::RunSystemOnce;
        // The uniform indices, the transforms offset and the LUT textures
        // have private fields or need a GPU, so only the extracted
        // atmosphere and its uniform stand in for the state here;
        // `ego_toggle_check.py` covers the rest on a real renderer.
        let extracted = || ExtractedAtmosphere {
            inner_radius: 1.0,
            outer_radius: 2.0,
            ground_albedo: Vec3::ONE,
            medium: AssetId::default(),
            world_to_atmosphere: Mat4::IDENTITY,
        };
        let gpu = || GpuAtmosphere {
            ground_albedo: Vec3::ONE,
            inner_radius: 1.0,
            outer_radius: 2.0,
            world_to_atmosphere: Mat4::IDENTITY,
        };
        let mut world = World::new();
        let left = world.spawn((extracted(), gpu())).id();
        let live = world
            .spawn((extracted(), gpu(), GpuAtmosphereSettings::default()))
            .id();
        world.run_system_once(drop_stale_atmosphere).unwrap();
        let e = world.entity(left);
        assert!(!e.contains::<ExtractedAtmosphere>() && !e.contains::<GpuAtmosphere>());
        let e = world.entity(live);
        assert!(e.contains::<ExtractedAtmosphere>() && e.contains::<GpuAtmosphere>());
    }
}
