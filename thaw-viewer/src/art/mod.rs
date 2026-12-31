//! The art theme (`docs/reboot/art_design.md`), the default look (D9). The
//! classic theme (`--classic`, `?classic=1` on the web) draws exactly as
//! the viewer did before the art pass, for analysis screenshots.
//!
//! Three layers in a fixed order: the world (ground and props, z below 0),
//! the actors (scientists, fauna, the station, z 12 to 29) and the analysis
//! layer (overlays, labels, HUD), which always draws on top and keeps its
//! palette. The world carries mood only; identity and state stay on the
//! actors and in the analysis layer, so a viewer with the art off loses no
//! information.
//!
//! - `tokens`: the world tokens and the contrast rules.
//! - `ground`: the ground layer from the thaw field.
//! - `actors`: scientists' suits.
//! - `registry`: the sprite registry over the art atlas, with fallbacks.
//! - `front`: the thaw front line in the HUD.
//! - `beasts`: fauna, the leviathan's countdown and repel, strikes (ART-5).
//! - `look`: the game look at full-map zoom: the analysis marks (zone rings
//!   and ids, node chips and bars, route lengths, terrain lines, the legend)
//!   hide until the analysis layer is on (key A, `--layers analysis`).

#[cfg(test)]
mod crew_pose_probe;

pub mod actors;
pub mod avoidance;
pub(crate) mod basin;
pub mod beasts;
mod blight;
pub(crate) mod cargo;
pub(crate) mod discovery;
mod drifts;
pub mod fauna_finish;
pub(crate) mod fauna_footprint;
mod fauna_motion;
mod fieldworks;
pub mod front;
pub(crate) mod geometry;
pub mod ground;
mod ground_swatch;
pub(crate) mod installed_terrain;
pub mod iso_corridor;
pub mod iso_dressing;
pub mod iso_effects;
pub mod iso_eye_ground;
pub mod iso_eye_zone;
pub mod iso_geothermal_site;
pub mod iso_horizon;
pub mod iso_mass;
pub mod iso_resource_site;
pub mod iso_richness;
pub mod iso_rime_region;
pub mod iso_routes;
pub mod iso_station_life;
pub mod iso_station_site;
pub mod iso_surface;
pub mod iso_terrain_splat;
pub mod iso_thermal_material;
pub mod iso_thermal_mesh;
pub mod iso_transect;
pub mod iso_world;
#[cfg(all(feature = "dev-landform-export", not(target_arch = "wasm32")))]
pub mod landform_export;
pub mod landform_patch;
pub(crate) mod locomotion;
pub mod look;
pub(crate) mod melt;
pub mod mesh_mips;
pub mod motion_plan;
pub(crate) mod overgrowth;
pub(crate) mod places;
pub mod player_readiness;
pub(crate) mod presence;
pub mod presentation;
pub mod props;
pub mod regions;
pub mod registry;
#[cfg(test)]
mod scenery_check;
pub(crate) mod scientist_clips;
pub(crate) mod seating;
#[allow(clippy::approx_constant)] // Measured mesh coordinates, rounded to two decimal places.
mod seating_feet;
pub(crate) mod station_foundation;
pub(crate) mod station_layout;
pub mod station_service;
mod surface_layers;
mod surface_prepare;
pub(crate) mod surge;
mod terrain_bank;
mod terrain_pipeline;
mod terrain_prepare;
pub(crate) mod threat;
pub mod tokens;
pub mod water;
pub mod weather;
pub(crate) mod work_surface;

use bevy::prelude::*;

use crate::focus::Layers;
use crate::live::ViewState;
use crate::overlay_fog::FogCompute;

/// The viewer's theme, chosen once at startup.
#[derive(Resource, Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Theme {
    /// The analysis look from before the art pass (`--classic`). The
    /// resource's default, so tests and a bare app draw classic; `main`
    /// picks the art theme unless `--classic` is given.
    #[default]
    Classic,
    /// The art theme, the viewer's default look.
    Art,
}

impl Theme {
    pub fn from_flag(art: bool) -> Self {
        if art { Theme::Art } else { Theme::Classic }
    }

    pub fn is_art(self) -> bool {
        self == Theme::Art
    }
}

fn art_on(theme: Res<Theme>) -> bool {
    theme.is_art()
}

/// A map mark that belongs to the analysis layer: always drawn in the
/// classic theme, and in the art theme only with the analysis layer on.
#[derive(Component)]
pub struct AnalysisOnly;

/// Whether the map's analysis marks show: always in the classic theme, and
/// in the art theme with the analysis layer on.
pub fn analysis_shown(layers: &Layers) -> bool {
    !crate::palette::art() || layers.analysis
}

pub struct ArtPlugin;

impl Plugin for ArtPlugin {
    fn build(&self, app: &mut App) {
        // The token table's contrast rules (also a unit test): a broken
        // table warns at startup instead of shipping unnoticed.
        for broken in tokens::check(&tokens::WORLD, &crate::palette::AGENTS_ART) {
            warn!("art token rule broken: {broken}");
        }
        ground::register(app);
        app.init_resource::<discovery::DiscoveryRefresh>()
            .add_systems(OnEnter(ViewState::Ready), discovery::initial)
            .add_systems(OnExit(ViewState::Ready), discovery::clear)
            .add_systems(
                Update,
                (
                    discovery::begin,
                    crate::map::refresh_nodes.run_if(discovery::active),
                    props::spawn_props.run_if(discovery::active).run_if(art_on),
                    regions::spawn_regions
                        .run_if(discovery::active)
                        .run_if(art_on),
                    weather::spawn_weather
                        .run_if(discovery::active)
                        .run_if(art_on),
                )
                    .chain()
                    .run_if(in_state(ViewState::Ready))
                    .after(FogCompute)
                    .before(props::update_props),
            );

        if !crate::palette::isometric() {
            app.add_systems(
                Update,
                discovery::finish
                    .after(weather::spawn_weather)
                    .run_if(in_state(ViewState::Ready)),
            );
        }
        player_readiness::register(app);
        app.init_resource::<Theme>()
            .init_resource::<props::NodeHistory>()
            .init_resource::<props::NodeLooks>()
            .init_resource::<regions::Regions>()
            .init_resource::<beasts::FaunaHistory>()
            .init_resource::<fauna_footprint::Footprints>()
            .add_systems(Startup, registry::load_registry.run_if(art_on))
            .add_systems(
                Update,
                mesh_mips::add_mesh_texture_mips.run_if(resource_exists::<Assets<Image>>),
            )
            .add_systems(
                OnEnter(ViewState::Ready),
                (
                    ground::spawn_ground,
                    actors::dress_agents.after(crate::agents::spawn_agents),
                    props::spawn_props.after(crate::map::spawn_map),
                    regions::spawn_regions,
                    weather::spawn_weather
                        .after(regions::spawn_regions)
                        .after(props::spawn_props),
                    beasts::spawn_beasts,
                )
                    .run_if(art_on),
            )
            .add_systems(
                Update,
                (
                    ground::update_ground
                        .after(FogCompute)
                        .after(props::update_props),
                    regions::update_regions.after(props::update_props),
                    weather::update_weather.after(props::update_props),
                    actors::update_suits,
                    props::update_props.after(FogCompute),
                    props::update_station,
                    look::show_analysis,
                    look::update_route_segments,
                    look::update_legend.after(crate::hud::HudUpdate),
                    beasts::update_beasts.after(FogCompute),
                    beasts::update_effects.after(beasts::update_beasts),
                    beasts::update_schedule.after(FogCompute),
                )
                    .run_if(in_state(ViewState::Ready))
                    .run_if(art_on),
            );
        if crate::palette::isometric() {
            app.add_systems(
                Update,
                (
                    iso_world::refresh_region_scenery,
                    iso_dressing::spawn_dressing,
                    iso_richness::spawn_richness,
                    iso_resource_site::spawn_sites,
                    iso_geothermal_site::spawn_sites,
                )
                    .chain()
                    .run_if(discovery::active)
                    .run_if(in_state(ViewState::Ready))
                    .after(weather::spawn_weather)
                    .before(iso_world::update_world),
            );
            app.add_systems(
                Update,
                discovery::finish
                    .after(iso_geothermal_site::spawn_sites)
                    .run_if(in_state(ViewState::Ready)),
            );
            app.init_resource::<melt::Melting>();
            app.add_systems(
                Startup,
                (
                    locomotion::register,
                    presence::register,
                    crate::agents::spots::register,
                    crate::agents::apart::register,
                    places::register,
                    threat::register,
                    fieldworks::register,
                    drifts::register,
                    blight::register,
                    cargo::load,
                    installed_terrain::register,
                    station_layout::register,
                ),
            );
            app.add_systems(
                OnExit(ViewState::Ready),
                (installed_terrain::clear, station_layout::clear),
            );
            iso_thermal_material::register(app);
            geometry::register(app);
            surface_prepare::register(app);
            // Particles, beats, ground marks and shake (`crate::fx`).
            app.add_plugins(crate::fx::FxPlugin);
            app.add_systems(
                OnEnter(ViewState::Ready),
                (
                    iso_world::spawn_world,
                    landform_patch::spawn_detail,
                    iso_dressing::spawn_dressing.after(iso_world::spawn_world),
                    iso_richness::spawn_richness.after(iso_world::spawn_world),
                    iso_resource_site::spawn_sites.after(iso_world::spawn_world),
                    iso_geothermal_site::spawn_sites.after(iso_world::spawn_world),
                    iso_surface::spawn_surfaces.after(iso_world::spawn_world),
                ),
            )
            .add_systems(
                Update,
                (
                    iso_world::sync_fauna_models.after(FogCompute),
                    fauna_footprint::update_footprints.after(iso_world::sync_fauna_models),
                    (
                        crate::agents::apart::keep_apart,
                        places::keep_places,
                        iso_world::update_world,
                    )
                        .chain()
                        .after(FogCompute)
                        .after(fauna_footprint::update_footprints),
                    (
                        presentation::update_sites,
                        presentation::update_structure_states,
                        presentation::scorch_damaged,
                        blight::wither,
                    )
                        .chain()
                        .after(FogCompute),
                    landform_patch::update_detail
                        .after(FogCompute)
                        .run_if(resource_exists::<landform_patch::LandformDetail>),
                    scientist_clips::build_resting_clips.before(iso_world::update_rig_animations),
                    iso_world::update_rig_animations.after(iso_world::update_world),
                    iso_world::mount_cargo_on_spine.after(iso_world::update_world),
                    iso_world::attach_authored_fauna_rigs.after(iso_world::sync_fauna_models),
                    iso_world::update_fauna_rig_animations
                        .after(iso_world::update_world)
                        .after(iso_world::attach_authored_fauna_rigs),
                    iso_world::update_leviathan_rig_animations.after(iso_world::update_world),
                    (iso_dressing::update_dressing, melt::sink_shards).after(FogCompute),
                    ground_swatch::update_ground_swatches.after(iso_world::update_world),
                    (
                        (
                            iso_richness::update_richness,
                            iso_richness::update_plants,
                            overgrowth::update_overgrowth,
                        )
                            .after(FogCompute),
                        surge::update
                            .after(FogCompute)
                            .after(iso_world::update_world),
                        overgrowth::tread_overgrowth
                            .after(overgrowth::update_overgrowth)
                            .after(iso_world::update_world),
                    ),
                    iso_resource_site::update_sites.after(FogCompute),
                    iso_geothermal_site::update_sites.after(FogCompute),
                    iso_surface::update_surfaces.after(FogCompute),
                    iso_station_life::update_station_life.after(FogCompute),
                    iso_eye_ground::show_eye_ground,
                    crate::ego::hide_own_body
                        .after(iso_world::update_world)
                        .before(crate::fx::FxEmit),
                )
                    .run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                Update,
                fauna_finish::finish_fauna_materials.run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                Update,
                (
                    cargo::dress.after(iso_world::update_world),
                    cargo::stock,
                    presence::fade_suits.after(iso_world::update_world),
                )
                    .after(FogCompute)
                    .run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                Update,
                fieldworks::update
                    .after(iso_world::update_world)
                    .after(presentation::update_sites)
                    .run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                Update,
                drifts::update
                    .after(iso_world::update_world)
                    .after(FogCompute)
                    .run_if(in_state(ViewState::Ready))
                    .run_if(crate::palette::isometric),
            );
            app.add_systems(
                Update,
                station_layout::update_layout
                    .after(crate::fx::station::find_anchors)
                    .after(FogCompute)
                    .before(iso_world::update_world)
                    .before(station_service::update_service)
                    .before(crate::fx::FxEmit)
                    .run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                Update,
                station_service::update_service
                    .after(crate::fx::station::find_anchors)
                    .after(FogCompute)
                    .after(iso_world::update_world)
                    .before(crate::fx::FxEmit)
                    .run_if(in_state(ViewState::Ready)),
            );
            // First person's per-camera scale and the zones' near field.
            app.add_systems(
                Update,
                (
                    iso_eye_ground::apply_eye_scale,
                    iso_eye_zone::show_eye_zones.after(FogCompute),
                )
                    .run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                PostUpdate,
                iso_world::lift_leviathan_wings
                    .after(bevy::app::AnimationSystems)
                    .before(bevy::transform::TransformSystems::Propagate)
                    .run_if(in_state(ViewState::Ready)),
            );
            app.add_systems(
                PostUpdate,
                fieldworks::connect_repairs
                    .after(bevy::transform::TransformSystems::Propagate)
                    .before(bevy::camera::visibility::VisibilitySystems::CheckVisibility)
                    .run_if(in_state(ViewState::Ready)),
            );
            #[cfg(all(feature = "dev-landform-export", not(target_arch = "wasm32")))]
            if landform_export::export_dir().is_some() {
                app.add_systems(
                    Last,
                    (landform_export::export, landform_export::probe)
                        .run_if(in_state(ViewState::Ready)),
                );
            }
        }
    }
}

/// The legend swatch of a terrain in the art theme: its ground color.
pub fn legend_swatch(terrain: &str) -> Color {
    match terrain {
        "thawing" => tokens::SLUSH.color(),
        "thawed" => tokens::SOIL.color(),
        "flooded" => tokens::WATER.color(),
        "overgrown" => tokens::OVERGROWN.color(),
        _ => tokens::SNOW.color(),
    }
}

/// Zone fill in the art theme: a faint clearing over the ground, blue for
/// a flood and violet for overgrowth.
pub fn zone_fill(terrain: &str) -> Color {
    match terrain {
        "flooded" => tokens::WATER.color().with_alpha(0.55),
        "overgrown" => Color::srgb_u8(70, 44, 104).with_alpha(0.45),
        _ => Color::srgb_u8(160, 186, 206).with_alpha(0.10),
    }
}
