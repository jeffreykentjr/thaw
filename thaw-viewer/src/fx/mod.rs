//! Visual effects, motion and readability for the mesh world.
//!
//! - `particles`: the stateless CPU particle buffer and its two batched
//!   meshes (camera-facing quads and ground decals) over one atlas.
//! - `atlas`: the cells of `assets/fx/fx_atlas.png`.
//! - `ambient`: snow, spindrift, vent steam, flood foam, footsteps and
//!   fauna dust.
//! - `beats`: presentation-time beats for Gather, Deposit, Process and
//!   Repel, which replace the old line cues.
//! - `bones`: procedural bone bends that give the beats a gather, carry
//!   and repel pose on the shared rig.
//! - `decals`: contact shadows, role-colored selection rings and threat
//!   telegraphs.
//! - `readability`: actor scale by zoom.
//! - `station`: the kit's stack steam, window glow and door anchors.
//! - `world`: storms over zones and routes, and pollution's stain, source,
//!   spread and cleanup.
//! - `shake`: camera shake and screen flash for big events.
//!
//! Every effect is a function of the replay tick (`FxClock`), so pausing,
//! seeking and a second capture of a tick agree, and no effect changes a
//! recorded position or any sim state. Every effect that depends on replay
//! state passes the same view checks as the object it decorates, so a
//! restricted seat sees no effect of anything it has not seen.

pub mod ambient;
pub mod atlas;
pub mod beats;
pub mod bones;
mod clearance;
pub mod contact;
pub mod decals;
pub mod footing;
pub mod particles;
mod paws;
pub mod physics;
pub mod readability;
pub mod shake;
pub mod station;
pub mod world;

use bevy::prelude::*;

use crate::live::ViewState;
use crate::overlay_fog::FogCompute;
use crate::playback::{PULSE_MAX_SPEED, Playback};

/// The sim tick rate of a recording that does not state one.
pub const DEFAULT_TICK_RATE: f32 = 60.0;

/// Replay ticks per second of world time: the episode's tick rate. Effect
/// timings are in world seconds, so the art bible's timings hold at 1x
/// playback and effects speed up with the world at faster speeds.
pub fn tick_rate(episode: &crate::replay::EpisodeInfo) -> f32 {
    episode.tick_rate.unwrap_or(DEFAULT_TICK_RATE).max(1.0)
}

/// The presentation clock for this frame.
#[derive(Resource, Clone, Copy)]
pub struct FxClock {
    /// World seconds: the replay tick over `rate`.
    pub t: f32,
    /// Replay ticks per world second (`tick_rate`).
    pub rate: f32,
    /// Playing too fast for event effects to read; they hold off.
    pub fast: bool,
    /// Unit direction toward the key light, for steam lit on the CPU.
    pub sun: Vec3,
    /// How far the camera has pulled back from the follow zoom: 1 at
    /// follow, up to `MAX_PULL_BACK` at the full map. Steam columns grow by
    /// it, so a vent still reads at the full-map camera, as actors do.
    pub pull_back: f32,
}

impl Default for FxClock {
    fn default() -> Self {
        FxClock {
            t: 0.0,
            rate: DEFAULT_TICK_RATE,
            fast: false,
            sun: Vec3::ZERO,
            pull_back: 0.0,
        }
    }
}

/// The steam growth at the full-map zoom.
pub const MAX_PULL_BACK: f32 = 2.8;

/// The pull-back factor for camera `scale` over the full-map `full_scale`.
pub fn pull_back(scale: f32, full_scale: f32) -> f32 {
    let ratio = scale / full_scale.max(1e-6);
    let t = ((ratio - 0.5) / 0.45).clamp(0.0, 1.0);
    1.0 + (MAX_PULL_BACK - 1.0) * t * t * (3.0 - 2.0 * t)
}

/// Effect switches and strengths. Captures turn the shake and the flash off
/// unless asked (`FxSettings::capture`).
#[derive(Resource, Clone, Copy, Debug)]
pub struct FxSettings {
    /// Camera shake strength; 0 turns it off.
    pub shake: f32,
    /// Screen flash strength; 0 turns it off.
    pub flash: f32,
    /// Ambient snow density; 0 turns it off.
    pub snow: f32,
    /// The smallest a scientist may appear, as a fraction of the viewport
    /// height (art bible section 7: floor 4.5%, full-map target 5.5%). The
    /// measured model runs a little under its nominal height, so this sits
    /// above the target to hold at least 4.6% on screen.
    pub actor_floor: f32,
}

impl Default for FxSettings {
    fn default() -> Self {
        FxSettings {
            shake: 1.0,
            flash: 1.0,
            snow: 1.0,
            actor_floor: 0.064,
        }
    }
}

impl FxSettings {
    /// A capture's settings at shake strength `shake` (0 for a still, so a
    /// frame shows the scene); the flash follows the shake.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub fn capture(shake: f32) -> Self {
        FxSettings {
            shake,
            flash: shake.min(1.0),
            ..default()
        }
    }
}

/// Hide the ice-blue ground rings that mark the selected scientist and a
/// move's destination (`--no-idle-rings`), for world shots that should
/// carry no game furniture. The amber and red threat telegraphs and the
/// strike marks stay. Off by default, so the game is unchanged.
#[derive(Resource, Default, Clone, Copy, Debug)]
pub struct HideIdleRings(pub bool);

/// The frame is a `--world-only` capture (training data): readout emitters
/// (corruption blight, the quarantine cordon, noise and leviathan zone
/// rings) draw nothing, as the HUD and the intent and ping marks hide.
/// `devtools::WorldOnlyPlugin` sets it. Off by default.
#[derive(Resource, Default, Clone, Copy, Debug)]
pub struct WorldOnlyFrame(pub bool);

/// Emitters run in this set, between clearing and building the buffer.
#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct FxEmit;

fn tick_clock(
    replay: Option<Res<crate::replay::ReplayRes>>,
    pb: Res<Playback>,
    rig: Option<Res<crate::camera::CameraRig>>,
    lights: Query<(&DirectionalLight, &GlobalTransform)>,
    mut clock: ResMut<FxClock>,
) {
    // First person is closer than the follow camera: no pull-back growth.
    clock.pull_back = rig.map_or(1.0, |r| {
        if r.mode.is_ego() {
            1.0
        } else {
            pull_back(r.scale, r.full_scale)
        }
    });
    clock.rate = replay.map_or(DEFAULT_TICK_RATE, |r| tick_rate(&r.episode));
    clock.t = pb.tick.max(0.0) / clock.rate;
    clock.fast = pb.playing && pb.speed() > PULSE_MAX_SPEED;
    // The key light is the brightest directional light (the look adds a
    // dimmer fill).
    clock.sun = lights
        .iter()
        .max_by(|a, b| a.0.illuminance.total_cmp(&b.0.illuminance))
        .map(|(_, t)| -t.forward().as_vec3())
        .unwrap_or(Vec3::new(-0.5, 0.6, 0.3))
        .normalize_or_zero();
}

/// Steam colors (art bible section 4): lit #F5EEDD, shade #AFA093, as
/// rendered screen colors. Unlit particles pass through the tonemapper,
/// which darkens a linear 1 to about 0.8 on screen, so the lit side is
/// lifted by 1.3 to land on its token, and the shade side likewise.
pub const STEAM_LIT: LinearRgba = LinearRgba::rgb(0.913 * 1.3, 0.855 * 1.3, 0.723 * 1.3);
pub const STEAM_SHADE: LinearRgba = LinearRgba::rgb(0.429 * 1.3, 0.356 * 1.3, 0.292 * 1.3);

/// Steam lit on the CPU: the side of a plume facing the sun takes the lit
/// token, the far side the shade token, by the particle's horizontal offset
/// from the column's axis against the sun's horizontal direction. Height
/// does not count, so a tall column keeps a shaded side along its length
/// and reads against pale ground.
pub fn steam_color(offset: Vec3, sun: Vec3) -> LinearRgba {
    let across = Vec2::new(offset.x, offset.z);
    let toward = Vec2::new(sun.x, sun.z);
    let side = across.normalize_or_zero().dot(toward.normalize_or_zero());
    STEAM_SHADE.mix(&STEAM_LIT, (0.6 + 0.45 * side).clamp(0.0, 1.0))
}

/// A vent plume's shaded flank (#8E8578), darker than the steam token so a
/// white plume holds an edge against pale snow (art bible section 8, logged
/// deviation). The lit flank keeps #F5EEDD.
pub const PLUME_SHADE: LinearRgba = LinearRgba::rgb(0.270 * 1.3, 0.235 * 1.3, 0.188 * 1.3);

/// A vent plume's color: `steam_color` with the darker shaded flank.
pub fn plume_color(offset: Vec3, sun: Vec3) -> LinearRgba {
    let across = Vec2::new(offset.x, offset.z);
    let toward = Vec2::new(sun.x, sun.z);
    let side = across.normalize_or_zero().dot(toward.normalize_or_zero());
    // Lit over most of the plume; the shade token only on the far flank.
    PLUME_SHADE.mix(&STEAM_LIT, (0.85 + 0.5 * side).clamp(0.0, 1.0))
}

pub struct FxPlugin;

/// Leaves the fixture's suits in their clips' own poses.
#[cfg(all(test, not(target_arch = "wasm32")))]
#[derive(Resource)]
pub(crate) struct ClipsOnly;

/// CPU fixture uses the production pose systems without render emitters.
#[cfg(all(test, not(target_arch = "wasm32")))]
pub(crate) fn add_pose_fixture_systems(app: &mut App) {
    use crate::art::iso_world;
    app.init_resource::<particles::FxBuffer>()
        .init_resource::<FxClock>()
        .init_resource::<FxSettings>()
        .init_resource::<bones::BeatPoses>()
        .init_resource::<bones::Reaches>()
        .init_resource::<bones::BeatTargets>()
        .init_resource::<bones::IdlePoses>()
        .init_resource::<station::StationAnchors>()
        .init_resource::<station::WindowBoost>()
        .add_systems(
            Update,
            (
                particles::clear_buffer,
                tick_clock,
                station::find_anchors,
                readability::scale_actors,
                bones::tag_bones,
                clearance::find_bodies,
                beats::play_beats,
                bones::idle_poses,
            )
                .chain()
                .after(iso_world::update_world)
                .after(iso_world::update_rig_animations),
        )
        .add_systems(Update, footing::find_legs.after(iso_world::update_world))
        .add_systems(
            PostUpdate,
            footing::place_feet
                .after(bevy::app::AnimationSystems)
                .before(bones::rest_cargo)
                .run_if(not(resource_exists::<ClipsOnly>)),
        )
        .add_systems(
            PostUpdate,
            (
                bones::rest_cargo,
                bones::pose_bones,
                clearance::face_panels,
                bones::reach_arms,
                clearance::clear_arms,
                clearance::join_boots,
                bones::load_cargo,
                physics::cargo_sway,
            )
                .chain()
                .after(bevy::app::AnimationSystems)
                .before(bevy::transform::TransformSystems::Propagate),
        );
}

impl Plugin for FxPlugin {
    fn build(&self, app: &mut App) {
        use crate::art::{beasts, iso_world};
        app.init_resource::<particles::FxBuffer>()
            .init_resource::<FxClock>()
            .init_resource::<shake::ShakeState>()
            .init_resource::<bones::BeatPoses>()
            .init_resource::<bones::Reaches>()
            .init_resource::<bones::BeatTargets>()
            .init_resource::<bones::IdlePoses>()
            .init_resource::<station::StationAnchors>()
            .init_resource::<station::WindowBoost>()
            .init_resource::<station::WindowMaterial>();
        if !app.world().contains_resource::<FxSettings>() {
            app.init_resource::<FxSettings>();
        }
        crate::art::water::register(app);
        crate::art::overgrowth::register(app);
        app.add_systems(
            Update,
            (
                crate::art::water::update_water,
                crate::art::presentation::update_scaffolds,
            )
                .after(FxEmit)
                .after(FogCompute)
                .run_if(in_state(ViewState::Ready))
                .run_if(resource_exists::<Playback>),
        );
        app.add_systems(
            OnEnter(ViewState::Ready),
            (
                beats::register_table,
                particles::spawn_batches,
                ambient::spawn_vent_pools,
                shake::spawn_flash,
                physics::spawn_rubble,
            ),
        )
        .add_systems(
            Update,
            (
                (
                    particles::clear_buffer,
                    tick_clock,
                    station::find_anchors,
                    crate::worldstate::register_history,
                )
                    .before(FxEmit),
                (
                    station::isolate_windows,
                    station::prepare_window_depth,
                    station::boost_windows,
                )
                    .chain()
                    .after(crate::art::station_layout::update_layout)
                    .after(FxEmit),
                beasts::leviathan_shadows.after(iso_world::update_world),
                decals::hide_flat_cues
                    .after(beasts::update_beasts)
                    .after(beasts::update_effects)
                    .after(crate::art::weather::update_weather),
                (
                    readability::scale_actors,
                    bones::tag_bones,
                    clearance::find_bodies,
                    // The emitters share the effect buffer; a fixed order
                    // keeps the draw order of the effects the same frame to
                    // frame.
                    (
                        beats::play_beats,
                        bones::idle_poses,
                        beats::gather_bursts,
                        ambient::snow,
                        ambient::vent_steam,
                        ambient::vent_fields,
                        station::station_steam,
                        station::process_puffs,
                        station::station_threat,
                        ambient::flood_foam,
                        world::pollution,
                        (world::storms, world::surges).chain(),
                        world::structures,
                        ambient::footsteps,
                        ambient::fauna_dust,
                        ambient::departures,
                        physics::quake_rubble,
                        decals::actor_decals,
                        decals::threat_telegraphs,
                        decals::move_markers,
                    )
                        .chain()
                        .after(readability::scale_actors),
                    shake::trigger,
                    // After the chain's last emitter, so their marks keep
                    // one place in the draw order.
                    (
                        beats::work_beats,
                        world::scientist_status,
                        world::zone_noise,
                    )
                        .chain()
                        .after(decals::move_markers),
                )
                    .in_set(FxEmit)
                    .after(FogCompute)
                    .after(iso_world::update_world)
                    .after(iso_world::update_rig_animations)
                    .after(beasts::update_beasts),
            )
                .run_if(in_state(ViewState::Ready))
                .run_if(resource_exists::<Playback>),
        )
        .add_systems(
            Update,
            (footing::find_legs, paws::find_paws).run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            PostUpdate,
            footing::place_feet
                .after(bevy::app::AnimationSystems)
                .before(bones::rest_cargo)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            PostUpdate,
            (
                bones::rest_cargo,
                bones::pose_bones,
                clearance::face_panels,
                bones::reach_arms,
                clearance::clear_arms,
                clearance::join_boots,
                bones::load_cargo,
                physics::cargo_sway,
            )
                .chain()
                .after(bevy::app::AnimationSystems)
                .before(bevy::transform::TransformSystems::Propagate)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(
            PostUpdate,
            (physics::fauna_recoil, paws::place_paws)
                .chain()
                .after(bevy::app::AnimationSystems)
                .before(bevy::transform::TransformSystems::Propagate)
                .run_if(in_state(ViewState::Ready))
                .run_if(resource_exists::<Playback>),
        )
        .add_systems(
            PostUpdate,
            (shake::apply, particles::build_meshes)
                .chain()
                .after(crate::camera::fit_iso_camera)
                .before(bevy::transform::TransformSystems::Propagate)
                .run_if(in_state(ViewState::Ready)),
        );
    }
}

/// The fog contract for effects: a restricted view gets no effect from
/// state it has not seen.
#[cfg(test)]
mod honesty {
    use bevy::ecs::system::RunSystemOnce;
    use bevy::prelude::*;

    use super::particles::FxBuffer;
    use super::{FxClock, ambient, decals};
    use crate::overlay_fog::{FogState, FogView};
    use crate::playback::Playback;
    use crate::replay::{AgentFrame, FaunaFrame, Frame, Replay, ReplayRes, Zone, ZoneFrame};

    fn world(fog: FogView) -> World {
        let mut world = World::new();
        let replay = Replay {
            frames: vec![Frame {
                tick: 10,
                agents: vec![AgentFrame {
                    x: Some(20.0),
                    y: Some(0.0),
                    ..default()
                }],
                fauna: vec![FaunaFrame {
                    id: 7,
                    kind: "stalker".into(),
                    x: 0.0,
                    y: 0.0,
                    state: "attacking".into(),
                    target: Some(0),
                    ..default()
                }],
                zones: Some(vec![ZoneFrame {
                    id: 1,
                    terrain: "flooded".into(),
                    thaw: 1.0,
                    bio: 0.0,
                }]),
                ..default()
            }],
            ..default()
        };
        let mut replay = replay;
        replay.map.zones.push(Zone {
            id: 1,
            name: "Zone 1".into(),
            x: 100.0,
            y: 100.0,
            is_outpost: false,
            terrain: None,
        });
        replay.episode.agent_count = 1;
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick: 10.0,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(fog);
        world.insert_resource(FxClock {
            t: 2.0,
            rate: super::DEFAULT_TICK_RATE,
            fast: false,
            sun: Vec3::Y,
            pull_back: 1.0,
        });
        world.insert_resource(FxBuffer::default());
        world
    }

    fn restricted() -> FogView {
        let mut fog = FogView {
            on: true,
            focus: Some(0),
            ..default()
        };
        fog.zones.insert(1, FogState::Remembered);
        fog.hidden_fauna.insert(7);
        fog
    }

    #[test]
    fn telegraphs_need_the_animal_in_view() {
        let mut open = world(FogView::default());
        open.run_system_once(decals::threat_telegraphs).unwrap();
        assert!(!open.resource::<FxBuffer>().decals.is_empty());

        let mut seat = world(restricted());
        seat.run_system_once(decals::threat_telegraphs).unwrap();
        assert!(seat.resource::<FxBuffer>().decals.is_empty());
    }

    #[test]
    fn strike_marks_need_the_target_in_view() {
        let mut fog = restricted();
        fog.hidden_fauna.clear();
        fog.dimmed_agents.insert(0);
        let mut seat = world(fog);
        seat.run_system_once(decals::threat_telegraphs).unwrap();
        // The hunter's own zone shows; the strike mark on the unseen
        // teammate does not.
        assert_eq!(seat.resource::<FxBuffer>().decals.len(), 1);
    }

    #[test]
    fn foam_needs_the_flood_in_view() {
        let mut open = world(FogView::default());
        open.run_system_once(ambient::flood_foam).unwrap();
        assert!(!open.resource::<FxBuffer>().particles.is_empty());

        let mut seat = world(restricted());
        seat.run_system_once(ambient::flood_foam).unwrap();
        assert!(seat.resource::<FxBuffer>().particles.is_empty());
    }
}

/// Effects are a function of the replay tick only: not of how many frames
/// ran before, the wall clock, or the view's overlay settings.
#[cfg(test)]
mod determinism {
    use std::time::Duration;

    use bevy::ecs::system::RunSystemOnce;
    use bevy::prelude::*;

    use super::particles::FxBuffer;
    use super::station::StationAnchors;
    use super::{FxClock, FxSettings, ambient, decals, station};
    use crate::art::props::{NodeLook, NodeLooks};
    use crate::camera::CameraRig;
    use crate::focus::Layers;
    use crate::overlay_fog::FogView;
    use crate::playback::Playback;
    use crate::replay::{FaunaFrame, Frame, Replay, ReplayRes, ResourceNode, Zone, ZoneFrame};

    fn world() -> World {
        let mut replay = Replay::default();
        for tick in [0u64, 200, 400] {
            replay.frames.push(Frame {
                tick,
                fauna: vec![FaunaFrame {
                    id: 3,
                    kind: "leviathan".into(),
                    x: 40.0,
                    y: -30.0,
                    state: "hunting".into(),
                    ..default()
                }],
                zones: Some(vec![ZoneFrame {
                    id: 1,
                    terrain: "flooded".into(),
                    thaw: 1.0,
                    bio: 0.0,
                }]),
                power_ok: Some(true),
                ..default()
            });
        }
        for (id, x, y, outpost) in [
            (0, 0.0, 0.0, true),
            (1, 100.0, 100.0, false),
            (2, -90.0, 20.0, false),
        ] {
            replay.map.zones.push(Zone {
                id,
                name: format!("Zone {id}"),
                x,
                y,
                is_outpost: outpost,
                terrain: None,
            });
        }
        replay.map.resources.push(
            serde_json::from_str::<ResourceNode>(
                r#"{"id": 9, "zone_id": 2, "resource_type": "geothermal_ore", "x": -90.0, "y": 24.0}"#,
            )
            .unwrap(),
        );
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick: 250.0,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(FogView::default());
        world.insert_resource(Layers::default());
        world.insert_resource(CameraRig::default());
        world.insert_resource(FxSettings::capture(0.0));
        world.insert_resource(FxClock::default());
        world.insert_resource(FxBuffer::default());
        world.insert_resource(StationAnchors::default());
        world.insert_resource(Time::<()>::default());
        let mut looks = NodeLooks::default();
        looks.0.insert(
            9,
            (
                NodeLook {
                    stage: "full",
                    ice: 0.0,
                    wither: 0.0,
                    plagued: false,
                    frac: 1.0,
                },
                1.0,
            ),
        );
        world.insert_resource(looks);
        world
    }

    /// One frame of the emitters; the particle and decal state as bits.
    fn frame(world: &mut World) -> Vec<u32> {
        world
            .run_system_once(super::particles::clear_buffer)
            .unwrap();
        world.run_system_once(super::tick_clock).unwrap();
        world.run_system_once(ambient::snow).unwrap();
        world.run_system_once(ambient::vent_steam).unwrap();
        world.run_system_once(ambient::vent_fields).unwrap();
        world.run_system_once(ambient::flood_foam).unwrap();
        world.run_system_once(decals::threat_telegraphs).unwrap();
        world.run_system_once(station::station_steam).unwrap();
        let buffer = world.resource::<FxBuffer>();
        let mut out = Vec::new();
        for p in &buffer.particles {
            for v in [
                p.pos.x,
                p.pos.y,
                p.pos.z,
                p.size.x,
                p.size.y,
                p.spin,
                p.color.alpha,
            ] {
                out.push(v.to_bits());
            }
        }
        for d in &buffer.decals {
            for v in [d.center.x, d.center.y, d.radius, d.rotation, d.color.alpha] {
                out.push(v.to_bits());
            }
        }
        out
    }

    #[test]
    fn effects_ignore_warm_up_wall_time_and_overlays() {
        let mut first = world();
        let once = frame(&mut first);
        assert!(once.len() > 100, "the scene emits particles");

        // Many frames of wall time and a different overlay setting, then
        // the same tick.
        let mut second = world();
        second.resource_mut::<Layers>().analysis = true;
        for step in 0..37 {
            second
                .resource_mut::<Time>()
                .advance_by(Duration::from_millis(7 + step * 13));
            frame(&mut second);
        }
        assert_eq!(frame(&mut second), once);
    }

    #[test]
    fn a_seek_away_and_back_lands_on_the_same_effects() {
        let mut w = world();
        let before = frame(&mut w);
        w.resource_mut::<Playback>().tick = 390.0;
        let away = frame(&mut w);
        assert_ne!(away, before, "effects move with the tick");
        w.resource_mut::<Playback>().tick = 250.0;
        assert_eq!(frame(&mut w), before);
    }
}
